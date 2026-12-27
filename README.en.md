# Dual N-Back TUI

[日本語](https://github.com/akasataikisiti/dual-n-back-tui/blob/main/README.md) · [Tests](https://github.com/akasataikisiti/dual-n-back-tui/actions/workflows/tests.yml) · [MIT License](https://github.com/akasataikisiti/dual-n-back-tui/blob/main/LICENSE)

Play Dual N-Back in a Linux or macOS terminal or tmux. Watch the grid and listen to spoken letters. Press a key for each feature that matches the one **N turns ago**. You can add shapes and colors for a harder round.

The interface follows your locale. Press **Shift+L** in settings to switch between English and Japanese. This choice is saved. Use `dnb --lang en` or `dnb --lang ja` for a single session.

<img src="https://raw.githubusercontent.com/akasataikisiti/dual-n-back-tui/main/docs/gameplay.gif" width="560" alt="A 2-back game with three consecutive matches. The player presses A for position, S for shape, then D for color and scores 180 points.">

*In this silent demo, the yellow triangle matches the purple square's position two turns earlier. The red circle then matches the orange circle's shape, and the yellow star matches the triangle's color.*

## Quick start

Try it with [uv](https://docs.astral.sh/uv/) without installing a permanent command.

```sh
uvx --from https://github.com/akasataikisiti/dual-n-back-tui/releases/download/v1.0.0/dual_n_back_tui-1.0.0-py3-none-any.whl dnb
```

To keep the command available from any directory, install the wheel.

```sh
uv tool install https://github.com/akasataikisiti/dual-n-back-tui/releases/download/v1.0.0/dual_n_back_tui-1.0.0-py3-none-any.whl
dnb
```

If uv warns about PATH, run `uv tool update-shell` and reopen your terminal. To remove the tool, run `uv tool uninstall dual-n-back-tui`.

**Without Python or uv**, download the Linux x86_64 or macOS Apple Silicon archive (`dnb-*.tar.gz`) from [GitHub Releases](https://github.com/akasataikisiti/dual-n-back-tui/releases/latest). Extract it into an empty directory and run `./dnb`. The macOS executable is unsigned. If macOS blocks it, use the wheel above.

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

Each active feature independently has a 30% chance of matching. Each hit earns **10 × N × number of active features** points. Misses and false alarms cost no points. The percentage (正答率) counts hits divided by all scored turns for that feature, including turns without a match in the denominator.

Settings and the last 50 completed sessions are stored in `$XDG_STATE_HOME/dual-n-back/` (default `~/.local/state/dual-n-back/`). The chart shows the last 20 scores.

Run the game logic and tile tests with `python3 -m unittest discover -v`. Tests require no display or audio server.
