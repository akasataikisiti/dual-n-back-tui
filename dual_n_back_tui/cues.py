"""Pre-render mono PCM cues so speech synthesis never blocks a trial."""

import shutil
import sys
import math
import subprocess as sp
import tempfile
import wave
from array import array
from functools import lru_cache
from pathlib import Path

RATE = 22050


@lru_cache(maxsize=8)
def voice(letter):
    path = Path(__file__).parent / "sounds" / f"{letter}.wav"
    with wave.open(str(path)) as wav:
        if (wav.getframerate(), wav.getsampwidth(), wav.getnchannels()) != (RATE, 2, 1):
            raise ValueError("Unsupported speech format")
        return array("h", wav.readframes(RATE * 2))


def render(letter, click):
    samples = array("h", voice(letter)) if letter else array("h")
    if click:
        length = int(0.15 * RATE)
        samples.extend([0] * max(0, length - len(samples)))
        phase = 0
        for i in range(length):
            t = i / RATE
            phase += math.tau * 660 * (440 / 660) ** min(1, t / 0.08) / RATE
            env = t / 0.01 if t < 0.01 else (1 / 120) ** ((t - 0.01) / 0.14)
            value = samples[i] + int(3900 * math.sin(phase) * env)
            samples[i] = max(-32768, min(32767, value))
    return samples.tobytes()


class AudioError(Exception):
    pass


def players():
    commands = [
        [
            "paplay",
            "--client-name=Dual N-Back",
            "--stream-name=Dual N-Back",
            "--latency-msec=30",
        ],
        ["pw-play"],
        ["aplay", "-q"],
    ]
    if sys.platform == "darwin":
        commands.insert(0, ["afplay"])
    return [cmd for cmd in commands if shutil.which(cmd[0])]


class Audio:
    def __init__(self):
        self.temp = tempfile.TemporaryDirectory(prefix="dnb-")
        self.player = None
        self.commands = players()
        self.enabled = False

    def prepare(self, sound, click):
        self.enabled = sound or click
        if not self.enabled:
            return
        if not self.commands:
            raise AudioError()
        for letter in "ABCDEFGH" if sound else [""]:
            path = Path(self.temp.name, (letter or "tick") + ".wav")
            with wave.open(str(path), "wb") as wav:
                wav.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
                wav.writeframes(render(letter, click))

    def play(self, letter):
        if not self.enabled:
            return
        self.stop()
        self.path = str(Path(self.temp.name, (letter or "tick") + ".wav"))
        self._start()

    def _start(self):
        while self.commands:
            try:
                self.player = sp.Popen(
                    [*self.commands[0], self.path],
                    stdin=sp.DEVNULL,
                    stdout=sp.DEVNULL,
                    stderr=sp.DEVNULL,
                )
                return
            except OSError:
                self.commands.pop(0)
        raise AudioError()

    def check(self):
        if self.player and self.player.poll() not in (None, 0):
            self.player = None
            self.commands.pop(0)
            self._start()

    def stop(self):
        if self.player:
            if self.player.poll() is None:
                self.player.terminate()
            self.player.wait()
            self.player = None

    def close(self):
        self.stop()
        self.temp.cleanup()
