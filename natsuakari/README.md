# 夏灯 -なつあかり-

> **AI エージェントから Gen AI Router を使ったサンプル。**
> Claude Code に Gen AI Router の MCP サーバーをつなぎ、「1 時間ほどのフルボイスのノベルゲームを作って」と頼んで、
> シナリオとプログラムは Claude Code が書き、絵・音楽・ボイスは Claude の指示で Gen AI Router のモデルが生成した。
> Claude は Gen AI Router のソースコードを読まず、MCP（モデルの一覧と使い方）と、Gen AI Router が公開している API の説明だけで使った。

瀬戸内の小さな島「凪島」で過ごす、7日間の夏のノベルゲーム。フルボイス。

- 1周：約1時間（共通ルート＋個別ルート）
- ルート：夏帆ルート、栞ルート、灯ルート（夏帆と栞のルートを見ると解放）
- エンディング：7種（トゥルーエンドはボーカル曲付きのエンディング）
- オープニングとトゥルーエンドに主題歌

## 遊び方

`game/index.html` を Chrome か Edge で開く。

うまく音や画像が出ないときは、ローカルのサーバーで開く：

```powershell
python -m http.server 8731 --directory game
```

ブラウザで http://localhost:8731/ を開く。

| 操作 | |
|---|---|
| クリック / Enter / Space | 次へ |
| Ctrl（押している間） | スキップ |
| A | オート |
| 右クリック | テキスト枠を隠す |
| ホイール上 / L | ログ（ボイスの聞き直しもできる） |
| Esc | メニューを閉じる |

セーブ・ロード・設定は、テキスト枠の右下のメニューから。記録はブラウザに保存される（開き方ごとに別の記録になる）。

## フォルダ

| 場所 | 中身 |
|---|---|
| `game/` | ゲーム本体（これだけで遊べる） |
| `scenario/` | シナリオの原稿（書式は `docs/bible.md` の 7.） |
| `docs/bible.md` | 設計書（登場人物、あらすじ、分岐、素材 ID） |
| `tools/` | 生成とビルドのスクリプト |
| `work/` | 生成の途中のファイル（候補画像、元の WAV、声の見本など）。大きいのでリポジトリには入れていない。作り直すときは、各スクリプトがここに作る |

## 作り直し方

Gen AI Router（http://127.0.0.1:8100）が動いている必要がある。

```powershell
python tools/build_script.py          # シナリオ → game/data/script.js、声の一覧
python tools/gen_voices.py            # 文が変わった台詞だけボイスを作り直す
python tools/gen_voices.py kaho       # キャラを指定して作り直す
python tools/gen_sprites.py kaho      # 立ち絵の表情差分を作り直す
python tools/gen_images.py export     # 背景・CG を書き出す（CG の候補は PICK で選ぶ）
python tools/gen_music.py             # BGM・主題歌・効果音（消したファイルだけ作り直す）
python tools/process_audio.py         # 音をゲーム用に変換
```

- 声を変えるときは `tools/gen_voices.py` の `VOICE_REF` を、`work/voice_ref/` の別の候補に変える。
- 主題歌は候補が2曲ずつある（`work/audio_raw/song_op_0/1.wav`、`song_ed_0/1.wav`）。差し替えは `tools/process_audio.py` の `SONG_PICK`。

## クレジット・ライセンス

コードは MIT License（リポジトリ直下の [LICENSE](../LICENSE)）。生成した素材は MIT の対象外で、下のモデルのライセンスに従う。

**非商用作品（Gen AI Router の評価用）。** 遊ぶ人向けのクレジットとライセンスの説明は [game/README.md](game/README.md) にある。

- シナリオ・プログラム：Claude（Anthropic）
- 画像：Anima Base v1.0（CircleStone Labs Non-Commercial License）／ Qwen-Image-2.1-Turbo（Qwen Research License：非商用の研究・評価用途に限る）
- ボイス：Irodori-TTS v5 Small（MIT。生成した音声には電子透かしが入っている）
- 音楽：ACE Music v1 Flash（https://acemusic.ai、ACE Music v1 Flash Community License）／ Stable Audio 3.0 Medium（Powered by Stability AI、Stability AI Community License）
- Claudeに指示しただけの人：yotto（[X](https://x.com/yotto69866655) ・ [GitHub](https://github.com/yottokx)）
- 表記の置き場所：タイトル画面の左下、クレジット画面、ED のスタッフロール（`game/data/meta.js` の `staff` と `licenses`）
- 生成物を AI モデルの学習に使わない（ACE Music v1 Flash と Stable Audio 3.0 Medium のライセンス）
