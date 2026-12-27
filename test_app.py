import json
import os
import pty
import select
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from dual_n_back_tui import cli, cues, ui


class AppTests(unittest.TestCase):
    def test_locale(self):
        for lang, expected in [
            ("en_US.UTF-8", "en"),
            ("ja_JP.UTF-8", "ja"),
            ("fr_FR", "en"),
        ]:
            with patch.dict(os.environ, {"LANG": lang}, clear=True):
                self.assertEqual(cli.language(), expected)

    def test_audio(self):
        clips = set()
        for letter in "ABCDEFGH":
            data = cues.render(letter, False)
            self.assertTrue(any(data))
            self.assertNotEqual(data, cues.render(letter, True))
            clips.add(data)
        self.assertEqual(len(clips), 8)
        self.assertTrue(any(cues.render("", True)))

    def test_fallback(self):
        audio = cues.Audio()
        self.addCleanup(audio.close)
        audio.commands = [["first"], ["second"]]
        audio.prepare(True, True)
        with patch.object(cues.sp, "Popen") as spawn:
            spawn.return_value.poll.return_value = 1
            audio.play("B")
            audio.check()
            self.assertEqual(spawn.call_args.args[0][0], "second")
            with self.assertRaises(cues.AudioError):
                audio.check()

    def test_no_player(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(ui, "ROOT", Path(folder)),
            patch.object(cues, "players", return_value=[]),
        ):
            audio = cues.Audio()
            self.addCleanup(audio.close)
            app = ui.UI(None, audio, "en", False)
            self.assertEqual(app.cfg.active, [0])
            self.assertFalse(app.cfg.click)
            self.assertIn("Silent", app.note)
            app.save_settings()
            self.assertTrue(ui.read("settings.json", {})["sound"])

    def test_terminal(self):
        import fcntl
        import termios
        import time

        with tempfile.TemporaryDirectory() as folder:
            master, slave = pty.openpty()
            self.addCleanup(os.close, master)
            self.addCleanup(os.close, slave)
            fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
            env = dict(
                os.environ,
                TERM="xterm-256color",
                XDG_STATE_HOME=folder,
                LC_ALL="en_US.UTF-8" if sys.platform == "darwin" else "C.UTF-8",
            )
            cmd = (
                [os.environ["DNB_BINARY"]]
                if "DNB_BINARY" in env
                else [sys.executable, "-m", "dual_n_back_tui"]
            )
            proc = subprocess.Popen(
                cmd + ["--silent", "--lang", "en"],
                env=env,
                stdin=slave,
                stdout=slave,
                stderr=slave,
            )

            def expect(marker):
                output = b""
                deadline = time.monotonic() + 10
                while marker.encode() not in output:
                    if time.monotonic() > deadline or proc.poll() is not None:
                        self.fail(f"{marker} missing: {output[-500:]!r}")
                    if select.select([master], [], [], 0.1)[0]:
                        output += os.read(master, 16384)
                return output.decode(errors="replace")

            try:
                self.assertNotRegex(expect("Quit"), "[ぁ-龯]")
                os.write(master, b"cs")
                expect("TRAINING ACTIVITY")
                os.write(master, b"h\r")
                expect("PERFORMANCE")
                os.write(master, b"\t")
                expect("TRAINING ACTIVITY")
                os.write(master, b"\x1b")
                expect("Quit")
                os.write(master, b"L")
                expect("試聴")
                os.write(master, b"lhjjkl\r")
                expect("記憶")
                os.write(master, b"\x1b")
                expect("試聴")
                os.write(master, b"q")
                # macOS waits for pending terminal output during curses teardown.
                deadline = time.monotonic() + 10
                while proc.poll() is None and time.monotonic() < deadline:
                    if select.select([master], [], [], 0.1)[0]:
                        os.read(master, 16384)
                self.assertEqual(proc.poll(), 0)
                root = Path(folder, "dual-n-back")
                self.assertEqual(json.loads((root / "language.json").read_text()), "ja")
                cfg = json.loads((root / "settings.json").read_text())
                self.assertEqual(cfg["size"], 4)
                self.assertTrue(cfg["sound"])
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    proc.wait(timeout=5)
