# Dual N-Back TUI

[日本語](README.md) · [Tests](https://github.com/akasataikisiti/dual-n-back-tui/actions/workflows/tests.yml) · [MIT License](LICENSE)

Play Dual N-Back in a Linux terminal or tmux. Watch the grid and listen to spoken letters. Press a key for each feature that matches the one **N turns ago**. You can add shapes and colors for a harder round.

The interface is in Japanese. The tables below translate the controls and settings.

<img src="docs/gameplay.gif" width="560" alt="A 2-back game with three consecutive matches. The player presses A for position, S for shape, then D for color and scores 180 points.">

*In this silent demo, the yellow triangle matches the purple square's position two turns earlier. The red circle then matches the orange circle's shape, and the yellow star matches the triangle's color.*

## Run

Use Python 3.9+ with curses and a UTF-8 terminal with 256 colors, Japanese and Unicode block glyphs, and at least 54 columns by 20 rows. A taller window gives the tiles more detail.

For audio, install `espeak-ng` and `paplay` and use a PulseAudio-compatible server such as PipeWire with pipewire-pulse. On Arch Linux the packages are `espeak-ng` and `libpulse`. No pip packages are required.

```sh
git clone https://github.com/akasataikisiti/dual-n-back-tui.git
cd dual-n-back-tui
./dnb
```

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
