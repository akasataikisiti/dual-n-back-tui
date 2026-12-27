<p align="center"><img src="https://raw.githubusercontent.com/akasataikisiti/dual-n-back-tui/main/docs/logo.png" width="124" alt="Dual N-Back TUI"></p>
<h1 align="center">Dual N-Back TUI</h1>
<p align="center">
  <a href="https://github.com/akasataikisiti/dual-n-back-tui/actions/workflows/tests.yml"><img src="https://github.com/akasataikisiti/dual-n-back-tui/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://github.com/akasataikisiti/dual-n-back-tui/releases/latest"><img src="https://img.shields.io/github/v/release/akasataikisiti/dual-n-back-tui?color=2dbba2" alt="Release"></a>
  <a href="https://github.com/akasataikisiti/dual-n-back-tui/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-a78bfa" alt="MIT"></a>
</p>

[English](https://github.com/akasataikisiti/dual-n-back-tui#readme) · [日本語](https://github.com/akasataikisiti/dual-n-back-tui/blob/main/README.ja.md) · [Changelog](https://github.com/akasataikisiti/dual-n-back-tui/blob/main/CHANGELOG.md)

Play Dual N-Back in a Linux or macOS terminal or tmux. Watch the grid and listen to spoken letters. Press a key for each feature that matches the one **N turns ago**. You can add shapes and colors for a harder round.

The interface follows your locale. Press **Shift+L** in settings to switch between English and Japanese. This choice is saved. Use `dnb --lang en` or `dnb --lang ja` for a single session.

<img src="https://raw.githubusercontent.com/akasataikisiti/dual-n-back-tui/main/docs/gameplay.gif" width="560" alt="A 2-back game with three consecutive matches. The player presses A for position, S for shape, then D for color and scores 180 points.">

*In this silent demo, the yellow triangle matches the purple square's position two turns earlier. The red circle then matches the orange circle's shape, and the yellow star matches the triangle's color.*

## Training activity

Press **S** in settings or run `dnb --stats` to see 22 weeks of completed sessions. Press **C** in settings to cycle through three themes. The screenshots use sample history.

| Mint | Dusk | Amber |
| :---: | :---: | :---: |
| ![Mint](https://raw.githubusercontent.com/akasataikisiti/dual-n-back-tui/main/docs/mint.png) | ![Dusk](https://raw.githubusercontent.com/akasataikisiti/dual-n-back-tui/main/docs/dusk.png) | ![Amber](https://raw.githubusercontent.com/akasataikisiti/dual-n-back-tui/main/docs/amber.png) |

<img src="https://raw.githubusercontent.com/akasataikisiti/dual-n-back-tui/main/docs/stats.png" width="510" alt="Performance by feature / 項目ごとの詳細統計">

- Move by week with **← →** or by day with **↑ ↓**. Scroll back past the first column for earlier weeks. Press **0** for today or **Enter** for the selected day's performance.
- **Tab** switches views. In Performance, use **← →** to compare all time, the last 30 days, the latest session, the selected day and the current mode. Press **S** on the results screen to review the round you just played.
- Hit rate uses matching trials. False alarm rate uses nonmatches. Accuracy includes correct skips. Reaction time averages the final key press on hits only. A dash means there are no applicable data.
- A streak through yesterday stays active today. The game estimates missing years in v1.0 records from file dates and session order. Those records have no reaction times.

## Quick start

Try it with [uv](https://docs.astral.sh/uv/) without installing a permanent command.

```sh
uvx --from https://github.com/akasataikisiti/dual-n-back-tui/releases/download/v1.1.0/dual_n_back_tui-1.1.0-py3-none-any.whl dnb
```

To keep the command available from any directory, install the wheel.

```sh
uv tool install https://github.com/akasataikisiti/dual-n-back-tui/releases/download/v1.1.0/dual_n_back_tui-1.1.0-py3-none-any.whl
dnb
```

If uv warns about PATH, run `uv tool update-shell` and reopen your terminal. To remove the tool, run `uv tool uninstall dual-n-back-tui`.

### Standalone downloads

Extract the [release archive](https://github.com/akasataikisiti/dual-n-back-tui/releases/latest) into an empty directory, then run `./dnb`. No Python or uv installation is required.

| Platform | Download |
| --- | --- |
| Linux x86_64 | [dnb-linux-x86_64.tar.gz](https://github.com/akasataikisiti/dual-n-back-tui/releases/latest/download/dnb-linux-x86_64.tar.gz) |
| macOS Apple Silicon | [dnb-macos-arm64.tar.gz](https://github.com/akasataikisiti/dual-n-back-tui/releases/latest/download/dnb-macos-arm64.tar.gz) |

The macOS executable is unsigned. If macOS blocks it, use the wheel above.

On Arch Linux you can also [build a native package locally](https://github.com/akasataikisiti/dual-n-back-tui/tree/main/packaging/aur) without signing in. The recipe is not yet on the AUR.

## Requirements

- Use a UTF-8 terminal with 256 colors, Unicode block glyphs and at least 54 columns by 20 rows. Japanese mode also needs a Japanese font.
- The eight letter clips were generated with eSpeak NG and are bundled. On Linux the game tries `paplay`, `pw-play`, then `aplay`. On macOS it tries `afplay` first.
- Run `dnb --doctor` to check terminal capabilities and installed audio commands. Press **t** in settings to hear a sample. Use `dnb --silent` to start without audio while preserving your saved sound preferences.
- To run from source, use Python 3.9+ with curses and run `./dnb` in the repository root. No pip packages are required.

## First round

Press **t** to preview a spoken letter, then **Enter** to start. By default, you play 2-back with position and sound enabled. Memorize the first two turns (記憶). Starting on turn three (問題), compare each cue with the one two turns earlier.

| Key | Feature | Press when these match |
| --- | --- | --- |
| A | 位置 | Grid cell |
| S | 形 | Shape |
| D | 色 | Color |
| F | 音 | Spoken letter |

Press all matching keys while the tile is visible. Press the same key again to undo an answer. If nothing matches, wait. **Esc** ends the round early. After a completed round, press **Enter** to replay or **Esc** to return to settings.

## Settings

Use **j / k** or **↓ / ↑** to move and **h / l** or **← / →** to change a value. **Shift+K** remaps the four keys in the order shown above. **Shift+H** opens history. **q** quits from settings.

| Menu item | Options |
| --- | --- |
| N レベル | 1–9 turns back |
| 盤面サイズ | 3×3, 4×4 or 5×5 |
| 問題数 | 5–100 scored turns after N warm-up turns |
| 形 / 色 / 音声 A-H | Toggle shape, color and speech independently. Position stays on. |
| 回答時間補正 | Adjust the response window by −300 to +2,000 ms |
| タイマー / 切替音 | Toggle the timer bar and the cue sound |

For silent play, turn off both **音声 A-H** and **切替音**.

## Scoring and history

Each active feature independently has a 30% chance of matching. Each hit earns **10 × N × number of active features** points. Misses and false alarms cost no points. The results screen percentage (正答率) counts hits divided by all scored turns for that feature, including turns without a match in the denominator.

Settings and all completed sessions are stored in `$XDG_STATE_HOME/dual-n-back/` (default `~/.local/state/dual-n-back/`). The chart shows the last 20 scores.

Run the game logic and tile tests with `python3 -m unittest discover -v`. Tests require no display or audio server.
