# Dual N-Back ターミナル版

[English](README.en.md) · [テスト](https://github.com/akasataikisiti/dual-n-back-tui/actions/workflows/tests.yml) · [MIT License](LICENSE)

位置と英字の音声を覚え、N 個前と一致した項目を答える Linux / macOS 向けのターミナルゲームです。
形と色も追加できます。

<img src="docs/gameplay.gif" width="560" alt="2-backで位置、形、色を順に当てて180点を獲得するプレイ画面">

この録画では、2つ前と位置が同じ黄色い三角で A、形が同じ赤い丸で S、色が同じ黄色い星で D を押しています。

## すぐ遊ぶ

[uv](https://docs.astral.sh/uv/) があれば、次の1行で起動できます。

```sh
uvx --from https://github.com/akasataikisiti/dual-n-back-tui/releases/download/v1.0.0/dual_n_back_tui-1.0.0-py3-none-any.whl dnb
```

どこからでも `dnb` で起動できるようにするには、次のコマンドを実行します。

```sh
uv tool install https://github.com/akasataikisiti/dual-n-back-tui/releases/download/v1.0.0/dual_n_back_tui-1.0.0-py3-none-any.whl
dnb
```

PATH の案内が出た場合は `uv tool update-shell` を実行して端末を開き直してください。削除は `uv tool uninstall dual-n-back-tui` です。

### Python や uv を入れずに遊ぶ

[GitHub Releases](https://github.com/akasataikisiti/dual-n-back-tui/releases/latest) で Linux x86_64 または macOS Apple Silicon 用の `dnb-*.tar.gz` を選び、空のディレクトリに展開して `./dnb` を実行します。macOS 版は未署名です。起動が制限された場合は上記の uv 版をご利用ください。

### 動作環境

- Linux / macOS。UTF-8、256色、54列×20行以上の端末を使用してください。tmux 内でも動作します。
- 言語は自動選択されます。設定画面の Shift+L で日本語と英語を切り替えて保存できます。今回だけ切り替えるには `dnb --lang ja` または `dnb --lang en` を使います。
- A〜H の発音は eSpeak NG で生成済みの音声を同梱しています。Linux は paplay、pw-play、aplay の順で利用できるものを試し、macOS では afplay を優先します。Arch Linux で paplay を追加する場合は libpulse を利用できます。
- `dnb --doctor` で端末や音声コマンドを確認できます。実際の試聴は設定画面の t で行います。`dnb --silent` は保存済みの音声設定を維持して無音で起動します。
- ソースから実行する場合は Python 3.9 以上と curses が必要です。リポジトリのルートで `./dnb` を実行してください。

## 最初の1回

1. T を押すたびに A から H まで順番に試聴できます。Enter で開始します。
2. 最初の2回は位置と読み上げた英字を覚えます。
3. 3回目からは毎回、2回前と位置が同じなら A、英字が同じなら F を押します。
   両方なら両方、どちらも違えば押さずに待ちます。表示中にもう一度押すと取り消せます。
4. Esc で中断します。完走後は Enter で再挑戦、H で履歴、Esc で設定に戻ります。

設定は ↑↓（k / j）で選び、←→（h / l）で変更します。位置は常に有効です。形は S、色は D です。
Shift+H で履歴、Shift+K で4つの回答キーを順に変更できます。Q で設定画面から終了します。
無音で遊ぶ場合は「音声 A-H」と「切替音」の両方を off にしてください。

## ブラウザ版との対応

初回は位置と音声を有効にしています。ブラウザ版と同じ位置のみで始めるには「音声 A-H」を off にします。
N は1〜9、盤面は3〜5マス四方、採点対象は5〜100問です。準備は別に N 回あります。
各項目が N 回前と一致する確率は独立に30%です。1ヒットで 10 × N × 有効項目数 を加点し、減点はありません。
正答率は参照版と同じくヒット数を問題数で割った値です。正しく押さなかった回は分子に含みません。

有効項目が1〜4個の順に、表示時間は1500、1800、2350、2900ms、間隔は500、600、700、800msです。
表示時間のみ -300〜+2000ms の補正ができます。タイルの大きさは端末の行数に合わせて変わります。図形は端末のブロック文字、音声はローカル合成です。
設定と直近50件の結果は `$XDG_STATE_HOME/dual-n-back/`（既定は `~/.local/state/dual-n-back/`）に保存します。
履歴の棒グラフは直近20回です。ブラウザ版のデータとは独立しています。

出題・採点と図形描画のテストは `python3 -m unittest -v` で実行できます。
