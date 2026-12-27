import curses as c
import json
import os
import time
import unicodedata
from collections import Counter
from dataclasses import asdict
from functools import cache
from pathlib import Path
from tempfile import NamedTemporaryFile

from .cues import AudioError, players
from .game import Settings, generate, judge

ROOT = Path(os.getenv("XDG_STATE_HOME") or Path.home() / ".local/state") / "dual-n-back"
EN_OPTIONS = [
    "N level",
    "Grid size",
    "Trials",
    "Shape",
    "Color",
    "Sound A-H",
    "Response offset",
    "Timer",
    "Click",
]
OPTIONS = [
    ("n", "N レベル", 1, 9),
    ("size", "盤面サイズ", 3, 5),
    ("count", "問題数", 5, 100),
    ("shape", "形", 0, 1),
    ("color", "色", 0, 1),
    ("sound", "音声 A-H", 0, 1),
    ("offset", "回答時間補正", -300, 2000),
    ("timer", "タイマー", 0, 1),
    ("click", "切替音", 0, 1),
]
# Each row stores the number of lit half-columns on either side of
# the center. A tuple leaves a central gap between the star's legs.
SMALL = (
    (3, 6, 7, 7, 6, 3),
    (1, 2, 3, 4, 5, 7),
    (5, 6, 6, 6, 6, 5),
    (1, 2, 7, 4, (4, 1), (5, 3)),
)
LARGE = (
    (4, 7, 9, 10, 10, 10, 10, 9, 7, 4),
    (1, 2, 3, 4, 5, 6, 7, 8, 9, 10),
    (9, 10, 10, 10, 10, 10, 10, 10, 10, 9),
    (1, 2, 3, 11, 9, 6, 6, (6, 1), (7, 3), (7, 5)),
)
# Bit order: top left, top right, bottom left, bottom right.
QUADRANTS = " ▘▝▀▖▌▞▛▗▚▐▜▄▙▟█"
INK, MUTED, CYAN, GOLD, GREEN, RED, SELECT, TILE, DOT = range(1, 10)
FACE, RIM, GLOW, FLASH = 10, 16, 22, 28
NAV = dict(zip(map(ord, "hjkl"), (c.KEY_LEFT, c.KEY_DOWN, c.KEY_UP, c.KEY_RIGHT)))


@cache
def glyph(shape, large):
    width = 11 if large else 7
    rows = []
    for span in (LARGE if large else SMALL)[shape]:
        outer, inner = span if isinstance(span, tuple) else (span, 0)
        half = [inner <= i < outer for i in range(width)]
        rows.append(half[::-1] + half)

    return tuple(
        "".join(
            QUADRANTS[top[x] + 2 * top[x + 1] + 4 * bottom[x] + 8 * bottom[x + 1]]
            for x in range(0, width * 2, 2)
        )
        for top, bottom in zip(rows[::2], rows[1::2])
    )


ENTER = (10, 13, c.KEY_ENTER)


def read(name, default):
    try:
        return json.loads((ROOT / name).read_text())
    except (OSError, ValueError):
        return default


def save(name, value):
    ROOT.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", dir=ROOT, delete=False) as f:
        json.dump(value, f)
    os.replace(f.name, ROOT / name)


def width(s):
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in s)


def palette():
    c.use_default_colors()
    pairs = [
        (253, -1),
        (246, -1),
        (80, -1),
        (221, -1),
        (84, -1),
        (210, -1),
        (16, 80),
        (239, 234),
        (242, 234),
    ]
    colors = (203, 75, 84, 227, 177, 208)
    shades = (52, 17, 22, 58, 53, 94)
    pairs += list(zip(colors, shades))
    pairs += [(v, 234) for v in colors]
    pairs += list(zip(colors, shades))
    pairs += [(231, bg) for bg in shades]
    for i, pair in enumerate(pairs, 1):
        c.init_pair(i, *pair)


class UI:
    def __init__(self, screen, audio, lang, silent):
        self.lang = lang
        self.win = screen
        self.audio = audio
        self.cfg = Settings(**read("settings.json", {}))
        self.history = read("history.json", [])
        self.row = 0
        self.note = ""
        self.preview = 0

        self.original_audio = None
        if silent or (not audio.commands and (self.cfg.sound or self.cfg.click)):
            self.mute()
            if not silent:
                self.note = self.tr(
                    "音声環境なし・無音で開始できます",
                    "No player found. Silent mode enabled.",
                )

    def tr(self, ja, en):
        return ja if self.lang == "ja" else en

    @property
    def names(self):
        return self.tr(["位置", "形", "色", "音"], ["Pos", "Shape", "Color", "Sound"])

    def mute(self):
        if self.original_audio is None:
            self.original_audio = (self.cfg.sound, self.cfg.click)
        self.cfg.sound = self.cfg.click = False

    def save_settings(self):
        values = asdict(self.cfg)
        if self.original_audio is not None:
            values["sound"], values["click"] = self.original_audio
        save("settings.json", values)

    def frame(self, height=20):
        self.win.erase()
        h, w = self.win.getmaxyx()
        self.x, self.y = (w - 52) // 2, (h - height) // 2
        return w >= 54 and h >= height

    def put(self, y, s, color=INK, x=None, bold=False):
        if x is None:
            x = (52 - width(s)) // 2
        try:
            self.win.addstr(
                self.y + y,
                self.x + x,
                s,
                c.color_pair(color) | (c.A_BOLD if bold else 0),
            )
        except c.error:
            pass  # A resize can arrive mid-frame.

    def key(self, ms=-1):
        self.win.timeout(ms)
        return self.win.getch()

    def menu(self):
        cfg = self.cfg
        self.put(0, "D U A L   /   N - B A C K", CYAN, bold=True)
        self.put(
            2,
            self.tr("位置は常に有効    ", "Active    ")
            + "  ".join(cfg.keys[i].upper() + " " + self.names[i] for i in cfg.active),
            GOLD,
        )
        for i, (field, label, _, _) in enumerate(OPTIONS):
            label = self.tr(label, EN_OPTIONS[i])
            val = getattr(cfg, field)
            if type(val) is bool:
                val = "ON" if val else "off"
            elif field == "size":
                val = f"{val} x {val}"
            elif field == "offset":
                val = f"{val:+} ms"
            line = ("  >  " if i == self.row else "     ") + label
            self.put(
                4 + i,
                line.ljust(26 - width(label) + len(label)) + f"< {str(val):^9} >   ",
                SELECT if i == self.row else INK,
                4,
            )
        a, b = cfg.timing
        seconds = round((cfg.n + cfg.count) * (a + b) / 1000)
        self.put(
            14,
            self.tr(
                f"表示 {a / 1000:g} 秒   間隔 {b / 1000:g} 秒   約 {seconds} 秒",
                f"Show {a / 1000:g}s   Gap {b / 1000:g}s   ~{seconds}s",
            ),
            MUTED,
        )
        self.put(
            15,
            self.note
            or self.tr(
                f"{cfg.n} 個前と同じ項目だけキーを押す",
                f"Press keys for matches {cfg.n} turns back",
            ),
            GOLD,
        )
        self.put(
            17,
            self.tr(
                "Enter 開始   ↑↓ / k j 選択   ←→ / h l 変更",
                "Enter Start   ↑↓ / k j Select   ←→ / h l Change",
            ),
            CYAN,
            bold=True,
        )
        self.put(
            19,
            self.tr(
                "t 試聴   K キー設定   H 履歴   L English   q 終了",
                "t Audio   K Keys   H History   L JA   q Quit",
            ),
        )

    def bindings(self):
        keys = ""
        while len(keys) < 4:
            self.frame()
            self.put(
                5,
                self.tr(
                    "キー設定  /  英数字を重複なしで入力",
                    "Keys  /  Choose four distinct letters or digits",
                ),
                CYAN,
            )
            self.put(
                8,
                "   ".join(
                    f"{v} [{k}]" for v, k in zip(self.names, keys.upper().ljust(4, "_"))
                ),
            )
            self.put(
                11,
                self.tr(
                    self.names[len(keys)] + " のキーを押してください",
                    "Press a key for " + self.names[len(keys)],
                ),
            )
            self.put(15, self.tr("Esc キャンセル", "Esc Cancel"), MUTED)
            k = self.key()
            if k == 27:
                return
            if 0 <= k < 128 and chr(k).isalnum() and chr(k).lower() not in keys:
                keys += chr(k).lower()
        self.cfg.keys = keys

    def board(self, item, elapsed, gap, top_row, height):
        n = self.cfg.size
        w = min(2 * height + 3, 13, 51 // n - 1)
        left = (52 - (w + 1) * n + 1) // 2
        for pos in range(n * n):
            row, col = divmod(pos, n)
            x = left + col * (w + 1)
            y = top_row + row * (height + gap)
            active = item is not None and pos == item[0]
            rim, face = TILE, DOT
            pixels = ["·"]
            if active:
                _, shape, color, _ = item
                pixels = glyph(shape, height == 7)
                face = FACE + color
                rim = (
                    FLASH if elapsed < 0.08 else GLOW if elapsed < 0.21 else RIM
                ) + color

            start = (height - len(pixels)) // 2
            for line in range(height):
                edges = "╭╮" if line == 0 else "╰╯" if line == height - 1 else "││"
                if not start <= line < start + len(pixels) and line in (0, height - 1):
                    self.put(y + line, edges[0] + "─" * (w - 2) + edges[1], rim, x)
                else:
                    content = (
                        pixels[line - start]
                        if start <= line < start + len(pixels)
                        else ""
                    )
                    self.put(y + line, edges[0], rim, x)
                    self.put(y + line, content.center(w - 2), face, x + 1)
                    self.put(y + line, edges[1], rim, x + w - 1)

    def draw_trial(self, t, item, answers, feedback, score, progress, elapsed):
        cfg = self.cfg
        rows = self.win.getmaxyx()[0]
        compact = rows < 22 and cfg.size == 5
        top_row = 1 if compact else 2
        available = rows - (5 if compact else 7)
        height = (
            7
            if cfg.size == 3 and available >= 21
            else 5
            if available >= 5 * cfg.size
            else 3
        )
        gap = int(available >= (height + 1) * cfg.size - 1)
        end = top_row + cfg.size * (height + gap) - gap
        footer = end + (3 if compact else 4)
        if not self.frame(footer + 1):
            self.note = self.tr(
                "画面が小さいため中断しました", "Screen too small. Session stopped."
            )
            return False
        warm = t < cfg.n
        title = (
            self.tr(f"記憶 {t + 1}/{cfg.n}", f"Remember {t + 1}/{cfg.n}")
            if warm
            else self.tr(
                f"問題 {t - cfg.n + 1}/{cfg.count}",
                f"Trial {t - cfg.n + 1}/{cfg.count}",
            )
        )
        self.put(0, title, GOLD if warm else CYAN, 1, True)
        self.put(0, f"{cfg.n}-BACK", INK, bold=True)
        self.put(0, f"{score:>7} pt", GREEN, 41)
        self.board(item, elapsed, gap, top_row, height)
        if cfg.timer:
            length = round(50 * (1 - progress))
            self.put(end, "─" * 50, MUTED, 1)
            self.put(end, "━" * length, CYAN if item else GOLD, 1)
        states = {
            "hit": (self.tr("正解", "Hit"), GREEN),
            "miss": (self.tr("見逃", "Miss"), GOLD),
            "false": (self.tr("誤答", "False"), RED),
            "reject": ("  - ", MUTED),
        }
        for j, i in enumerate(cfg.active):
            label, color = states.get(
                feedback.get(i),
                (self.names[i], SELECT if i in answers else MUTED if warm else INK),
            )
            self.put(
                end + 2,
                f" [{cfg.keys[i].upper()}] {label} " + " " * (5 - width(label)),
                color,
                26 - 6 * len(cfg.active) + 12 * j,
                True,
            )
        hint = (
            self.tr("次の出題まで", "Next cue")
            if not item
            else self.tr("覚えてください", "Remember this cue")
            if warm
            else self.tr(
                "一致したら押す / 再押しで取消",
                "Press for a match / Press again to undo",
            )
        )
        self.put(footer, hint + self.tr("    Esc 中断", "    Esc Stop"), MUTED)
        return True

    def play(self):
        cfg = self.cfg
        seq = generate(cfg)
        score = 0
        totals = [Counter() for _ in self.names]
        self.audio.prepare(cfg.sound, cfg.click)
        c.flushinp()
        for t, stim in enumerate(seq):
            answers, feedback = set(), {}
            self.audio.play(stim[3] if cfg.sound else "")
            for blank, ms in enumerate(cfg.timing):
                start = time.monotonic()
                deadline = start + ms / 1000
                while (now := time.monotonic()) < deadline:
                    self.audio.check()
                    if not self.draw_trial(
                        t,
                        None if blank else stim,
                        answers,
                        feedback,
                        score,
                        (now - start) * 1000 / ms,
                        now - start,
                    ):
                        return
                    k = self.key(max(1, min(32, int(1000 * (deadline - now)))))
                    if k == 27:
                        return
                    if (
                        not blank
                        and t >= cfg.n
                        and 0 <= k < 128
                        and time.monotonic() < deadline
                    ):
                        i = cfg.keys.find(chr(k).lower())
                        if i in cfg.active:
                            answers.symmetric_difference_update([i])
                if not blank:
                    feedback, gain = judge(cfg, seq, t, answers)
                    score += gain
                    for i, status in feedback.items():
                        totals[i][status] += 1
        best = max(
            (r["score"] for r in self.history if r["mode"] == cfg.mode), default=None
        )
        self.history.insert(
            0,
            dict(
                date=time.strftime("%m/%d %H:%M"),
                mode=cfg.mode,
                score=score,
                stats=totals,
            ),
        )
        self.history = self.history[:50]
        save("history.json", self.history)
        return self.results(score, totals, best)

    def results(self, score, totals, best):
        record = best is not None and score > best
        start = time.monotonic()
        while True:
            self.frame()
            self.put(
                1,
                self.tr("NEW RECORD  /  自己ベスト更新", "NEW PERSONAL BEST")
                if record
                else self.tr("SESSION  /  結果", "SESSION RESULTS"),
                GOLD,
            )
            p = min(1, (time.monotonic() - start) * 2)
            self.put(4, f"{round(score * (1 - (1 - p) ** 3))} pt", CYAN, bold=True)
            self.put(
                6,
                f"{self.cfg.n}-BACK    {self.cfg.count} " + self.tr("問", "trials"),
                MUTED,
            )
            self.put(
                8,
                self.tr(
                    "種類      正解    見逃し    誤答    正答率",
                    "Type       Hits    Misses   False   Hit %",
                ),
            )
            for j, i in enumerate(self.cfg.active):
                stats = totals[i]
                pct = int(100 * stats["hit"] / self.cfg.count + 0.5)
                self.put(10 + j, self.names[i], CYAN, 5)
                self.put(
                    10 + j,
                    f"{stats['hit']:4}      {stats['miss']:4}    {stats['false']:4}     {pct:3}%",
                    INK,
                    15,
                )
            self.put(
                15,
                self.tr(
                    "正答率 = 一致を当てた数 / 問題数", "Hit % = hits / scored trials"
                ),
                MUTED,
            )
            self.put(
                18,
                self.tr(
                    "Enter 再挑戦    H 履歴    Esc 設定",
                    "Enter Retry    H History    Esc Settings",
                ),
                CYAN,
            )
            k = self.key(32 if p < 1 else -1)
            if k in ENTER:
                return True
            if k in (27, 113):
                return False
            if k in (ord("h"), ord("H")):
                self.records()

    def records(self):
        offset = 0
        while True:
            self.frame()
            self.put(
                0,
                self.tr(
                    f"履歴  /  {len(self.history)} 回",
                    f"History  /  {len(self.history)} sessions",
                ),
                CYAN,
            )
            recent = self.history[:20][::-1]
            peak = max([1] + [r["score"] for r in recent])
            self.put(
                2,
                self.tr("直近20回   古 → 新", "Last 20 scores   Old → New")
                if recent
                else self.tr("まだ記録がありません", "No completed sessions yet"),
                MUTED,
            )
            for i, r in enumerate(recent):
                self.put(3, "▁▂▃▄▅▆▇█"[round(7 * r["score"] / peak)], CYAN, 6 + i * 2)
            for j, r in enumerate(self.history[offset : offset + 10]):
                n, b, total, active = r["mode"]
                labels = "".join(self.tr("位形色音", "PSCA")[i] for i in active)
                self.put(
                    6 + j,
                    f"{r['date']}   N{n}   {b}x{b}  {total:3}"
                    + self.tr("問", " Q")
                    + f"  {labels}",
                    INK,
                    1,
                )
                self.put(6 + j, f"{r['score']:6} pt", GOLD, 42)
            self.put(
                18,
                self.tr(
                    "↑↓ / k j スクロール     Esc 戻る", "↑↓ / k j Scroll     Esc Back"
                ),
                CYAN,
            )
            k = self.key()
            if k in (27, 113, *ENTER):
                return
            k = NAV.get(k, k)
            offset = max(
                0,
                min(
                    len(self.history) - 10, offset + (k == c.KEY_DOWN) - (k == c.KEY_UP)
                ),
            )

    def run(self):
        c.curs_set(0)
        if hasattr(c, "set_escdelay"):
            c.set_escdelay(35)
        if not c.has_colors() or c.COLORS < 256:
            raise SystemExit(
                self.tr(
                    "256色対応の端末を使用してください",
                    "A 256-color terminal is required.",
                )
            )
        palette()
        while True:
            if not self.frame():
                self.win.addnstr(
                    0,
                    0,
                    "Resize to 54 x 20 (Q quit)",
                    max(0, self.win.getmaxyx()[1] - 1),
                )
                if self.key() in (113, 81):
                    break
                continue
            self.menu()
            k = self.key(100 if self.audio.player else -1)
            try:
                self.audio.check()
                if self.audio.player and self.audio.player.poll() == 0:
                    self.audio.stop()
                if k < 0:
                    continue
                self.note = ""
                if k in (113, 81, 27):
                    break
                k = NAV.get(k, k)
                if k in (c.KEY_DOWN, c.KEY_UP):
                    self.row = (self.row + (1 if k == c.KEY_DOWN else -1)) % len(
                        OPTIONS
                    )
                elif k in (c.KEY_LEFT, c.KEY_RIGHT, 32):
                    name, _, lo, hi = OPTIONS[self.row]
                    val = getattr(self.cfg, name)
                    delta = (-1 if k == c.KEY_LEFT else 1) * (
                        100 if name == "offset" else 1
                    )
                    setattr(
                        self.cfg,
                        name,
                        not val
                        if isinstance(val, bool)
                        else max(lo, min(hi, val + delta)),
                    )
                elif k == ord("L"):
                    self.lang = self.tr("en", "ja")
                    save("language.json", self.lang)
                elif k == ord("K"):
                    self.bindings()
                elif k == ord("H"):
                    self.records()
                elif k in (116, 84):
                    letter = "ABCDEFGH"[self.preview % 8]
                    self.preview += 1
                    self.audio.stop()
                    self.audio.prepare(True, self.cfg.click)
                    self.audio.play(letter)
                    self.note = self.tr("試聴  ", "Preview  ") + letter
                elif k in ENTER:
                    self.audio.stop()
                    self.save_settings()
                    while self.play():
                        pass
                    self.audio.stop()
            except AudioError:
                self.audio.stop()
                self.audio.commands = players()
                self.mute()
                self.note = self.tr(
                    "音声エラー・Enter で無音プレイ",
                    "Audio unavailable. Enter to play silently.",
                )
            except OSError as error:
                self.audio.stop()
                self.note = (
                    self.tr("ファイルエラー", "File error") + f" ({error.errno})"
                )
        self.save_settings()
