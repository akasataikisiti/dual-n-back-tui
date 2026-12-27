"""Command-line entry point for both source and installed distributions."""

import argparse
import curses
import locale
import os
import shutil
import sys

from . import __version__
from .cues import Audio, players, voice
from .ui import UI, read


def language():
    for key in ("LC_ALL", "LC_MESSAGES", "LANG"):
        value = os.getenv(key, "").lower()
        if value and value.split(".")[0] not in ("c", "posix"):
            return "ja" if value.startswith("ja") else "en"
    return "en"


def doctor(lang):
    print(f"dnb {__version__} | {sys.platform} | {lang}")
    print("Locale:", locale.getpreferredencoding(False))
    cols, rows = shutil.get_terminal_size((0, 0))
    print(f"Terminal: {os.getenv('TERM', '?')} {cols}x{rows} (minimum 54x20)")
    try:
        curses.setupterm()
        print("Colors:", curses.tigetnum("colors"), "(minimum 256)")
    except curses.error:
        print("No terminal information")
    print("Voice clips:", sum(bool(voice(letter)) for letter in "ABCDEFGH"), "/ 8")
    print("Audio commands:", ", ".join(c[0] for c in players()) or "none")
    print(
        "t で試聴 / dnb --silent で無音起動"
        if lang == "ja"
        else "Press t in settings to test audio, or run dnb --silent."
    )


def main():
    parser = argparse.ArgumentParser(
        prog="dnb", description="Play Dual N-Back in your terminal."
    )
    parser.add_argument("--version", action="version", version=f"dnb {__version__}")
    parser.add_argument(
        "--lang", choices=["en", "ja"], help="interface language for this session"
    )
    parser.add_argument(
        "--doctor", action="store_true", help="show terminal and audio diagnostics"
    )
    parser.add_argument(
        "--silent",
        action="store_true",
        help="start with both sounds off for this session",
    )
    parser.add_argument(
        "--stats", action="store_true", help="open activity and performance statistics"
    )
    args = parser.parse_args()
    lang = args.lang or read("language.json", None) or language()
    if args.doctor:
        doctor(lang)
        return
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        parser.error("Run dnb in an interactive terminal.")
    audio = Audio()
    try:
        curses.wrapper(lambda win: UI(win, audio, lang, args.silent).run(args.stats))
    except KeyboardInterrupt:
        pass
    except curses.error as exc:
        raise SystemExit(f"Terminal error: {exc}. Try dnb --doctor.") from exc
    finally:
        audio.close()
