"""Pre-render mono PCM cues so speech synthesis never blocks a trial."""

import io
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
    data = sp.check_output(
        ["espeak-ng", "-v", "en-us", "-s", "185", "-a", "85", "--stdout", letter],
        stderr=sp.DEVNULL,
        timeout=3,
    )
    with wave.open(io.BytesIO(data)) as wav:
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


class Audio:
    def __init__(self):
        self.temp = tempfile.TemporaryDirectory(prefix="dnb-")
        self.player = None

    def prepare(self, sound, click):
        self.enabled = sound or click
        for letter in "ABCDEFGH" if sound else [""]:
            path = Path(self.temp.name, letter or "tick")
            path.write_bytes(render(letter, click))

    def play(self, letter):
        if not self.enabled:
            return
        self.stop()
        self.player = sp.Popen(
            [
                "paplay",
                # PipeWire restores volume by application name across runs.
                "--client-name=Dual N-Back",
                "--stream-name=Dual N-Back",
                "--raw",
                "--format=s16ne",
                "--channels=1",
                "--rate=22050",
                "--latency-msec=30",
                str(Path(self.temp.name, letter or "tick")),
            ],
            stderr=sp.DEVNULL,
        )

    def check(self):
        if self.player and self.player.poll() not in (None, 0):
            raise OSError("paplay failed")

    def stop(self):
        if self.player:
            if self.player.poll() is None:
                self.player.terminate()
            self.player.wait()
            self.player = None

    def close(self):
        self.stop()
        self.temp.cleanup()
