# 夏灯 -なつあかり-

> **AI エージェントから Gen AI Router を使ったサンプルです。**
> Claude（Claude Code）に Gen AI Router の MCP サーバーをつないで作りました。シナリオとプログラムは Claude Code が書き、絵・音楽・ボイスは Claude の指示で Gen AI Router のモデルが生成しました。
>
> 本作は非商用の作品です。Gen AI Router の評価のために作りました。
> 販売や、有料での配布はできません（理由は「[ライセンス](#ライセンス)」にあります）。

瀬戸内の小さな島・凪島で過ごす、七日間の夏のノベルゲームです。
フルボイスで、1 周はおよそ 1 時間。エンディングは 7 つあります。

## あらすじ

十年ぶりに、祖母の住む凪島へ帰ってきた高校二年生の七瀬湊。
幼なじみの夏帆、閉局間近のラジオ局でマイクに向かう栞、
そして、夕暮れの灯台にだけ現れる、白いワンピースの少女・灯。
忘れていた十年前の夏の約束が、少しずつ、波の音に混じって戻ってくる。

## 遊び方

1. このフォルダ（`game`）の中の **`index.html`** を、Chrome か Edge で開きます（ダブルクリックで開けます）。
2. 「クリックしてはじめる」をクリックすると、タイトル画面になります。

音が出ます（ボイス・BGM・効果音）。音量は、タイトル画面かゲーム中の「設定」で変えられます。

### うまく動かないとき

ブラウザによっては、ファイルを直接開くと動かないことがあります。そのときは、Python が入っていれば、このフォルダで次を実行し、ブラウザで http://localhost:8731/ を開いてください。

```
python -m http.server 8731
```

### 操作

| 操作 | できること |
|---|---|
| クリック / Enter / Space | 次へ進む |
| Ctrl（押している間） | スキップ |
| A | オート（ボイスが終わると自動で進む） |
| ホイールを上 / L | ログ（ログからボイスを聞き直せます） |
| 右クリック | テキスト枠を隠す |
| Esc | メニューを閉じる |

画面右下のメニューから、ログ・オート・スキップ・セーブ・ロード・設定などが使えます。

### セーブ

- セーブは 18 枠と、クイックセーブが 1 枠あります。タイトル画面の「クイックロード」で、クイックセーブから再開できます。
- セーブは、**ブラウザの中**に保存されます。ブラウザを変えたり、開き方（ファイルを直接開くか、サーバーを使うか）を変えたりすると、別のセーブになります。ブラウザの閲覧データを消すと、セーブも消えます。

### 進め方のヒント（ネタバレ控えめ）

- 選択肢によって、夏帆のルートか栞のルートに進みます。どちらにも進まないエンディングもあります。
- 夏帆と栞、二人のエンディングを見たあとで、もう一度はじめると……。
- 既読の文章は Ctrl でスキップできます。見たエンディングは、タイトル画面の「エンディング」で確かめられます。

## 動作環境

- Windows / Mac の Chrome または Edge（最新版）をおすすめします。
- 画面は 1280×720 を基準に、ウィンドウに合わせて拡大・縮小します。全画面表示は「設定」からできます。
- インターネットには接続しません。

## クレジット

| 役割 | |
|---|---|
| シナリオ・プログラム | Claude（Anthropic） |
| キャラクター・背景・イベント CG | Anima Base v1.0（CircleStone Labs）、Qwen-Image-2.1-Turbo（Qwen） |
| ボイス | Irodori-TTS v5 Small（Aratako） |
| 音楽 | [ACE Music v1 Flash](https://acemusic.ai)、Stable Audio 3.0 Medium（Powered by Stability AI） |
| 効果音・環境音 | Stable Audio 3.0 Medium（Powered by Stability AI） |
| 主題歌「夏灯」「灯台の歌」 | 作詞 Claude ／ 作曲・歌 [ACE Music v1 Flash](https://acemusic.ai) |
| 制作環境 | Gen AI Router（Claude が MCP と API で使用） |
| Claudeに指示しただけの人 | yotto（[X](https://x.com/yotto69866655) ・ [GitHub](https://github.com/yottokx)） |

キャスト：七瀬 湊 ／ 早瀬 夏帆 ／ 真壁 栞 ／ 灯 ／ 七瀬 ハル ／ 志賀 源三 ／ 汐見 澄子

**Music: [ACE Music v1 Flash](https://acemusic.ai)**　／　**Powered by Stability AI**

## ライセンス

ゲームのプログラム（HTML・CSS・JavaScript）は MIT License です（[LICENSE](LICENSE)）。
絵・音楽・音声は MIT License の対象外で、すべて生成 AI で作りました。使ったモデルと、そのライセンスは次のとおりです。

| 素材 | モデル | ライセンス |
|---|---|---|
| 立ち絵・背景・イベント CG | Anima Base v1.0 | CircleStone Labs Non-Commercial License |
| 立ち絵の表情差分・背景の夕方と夜の描き分け | Qwen-Image-2.1-Turbo | [Qwen Research License](https://huggingface.co/Qwen/Qwen-Image-2.1-Turbo/blob/main/LICENSE) |
| BGM（メロディのある曲）・主題歌 | ACE Music v1 Flash | ACE Music v1 Flash Community License |
| BGM（アンビエント）・効果音・環境音 | Stable Audio 3.0 Medium | [Stability AI Community License](https://huggingface.co/stabilityai/stable-audio-3-medium/blob/main/LICENSE.md) |
| ボイス | Irodori-TTS v5 Small | MIT License |

立ち絵の切り抜きと顔の位置の検出には、isnet-anime と anime-face-detection を使いました。

### 非商用であること

- **Qwen-Image-2.1-Turbo** は、Qwen Research License により、**非商用で、研究または評価の用途に限って**使えるモデルです。本作は、**Gen AI Router の評価**のために作った非商用の作品です。
- そのため本作は、販売・有料配布・広告収入を得る形での公開など、商用の目的には使えません。

### 表記

- **Music: ACE Music v1 Flash**（https://acemusic.ai）— ACE Music v1 Flash Community License による表記です。
- **Powered by Stability AI** — Stable Audio 3.0 Medium（Stability AI Community License）による表記です。

ゲームの中でも、タイトル画面とクレジット画面、エンディングのスタッフロールに表記しています。

### ボイスについて

- 声はすべて、文章で「こういう声」と説明して作った架空の声です。実在の人物（声優など）の声をまねたものではありません。
- Irodori-TTS v5 の仕様により、音声には聞こえない電子透かし（SilentCipher）が入っています。

### お願い

- 収録している画像・音楽・音声を、**AI モデルの学習に使わないでください**（ACE Music v1 Flash と Stable Audio 3.0 Medium のライセンスで、出力を使ったモデルの学習や改良が禁じられています）。
- このゲームを人に渡すときは、この README を含めた `game` フォルダを、そのまま、無償で渡してください。
