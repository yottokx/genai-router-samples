# Gen AI Router samples

> **AI エージェントから Gen AI Router を使ったサンプル集です。**
> Claude（Claude Code）に Gen AI Router の MCP サーバーをつなぎ、作りたいものを伝えて、あとは Claude に作らせました。
> Claude は Gen AI Router のソースコードを読んでいません。MCP と、Gen AI Router 自身が返す説明だけで、使い方を覚えて使いこなしました。

Gen AI Router は、生成 AI のモデル（画像・音声・音楽など）をジョブとして動かすサーバーです。
どれも、Gen AI Router の評価のために作った**非商用**の作品です。

## AI エージェントは、どう使ったか

1. **MCP で調べる**：Claude が MCP のツール（`list_models`・`get_model`）で、使えるモデルと、それぞれのパラメータ・入力・プロンプトの書き方を調べる。
2. **API の説明を読む**：大量の生成をまとめて流すために、Gen AI Router が公開している API の説明（`/openapi.json`）を読む。
3. **スクリプトで生成する**：調べた内容をもとに、Claude が生成の手順（Python スクリプト）を組み立て、API にジョブを送る（ボイス 1,114 本、画像、音楽など）。
4. **人がしたこと**：作りたいものの指示と、できたものへの注文（声の選び直し、BGM の音量など）だけ。

**ブラウザで遊ぶ：https://yottokx.github.io/genai-router-samples/**

| フォルダ | 内容 |
|---|---|
| [natsuakari](natsuakari/) | 『夏灯 -なつあかり-』— フルボイスのノベルゲーム。立ち絵・CG・背景・BGM・主題歌・効果音・ボイスを、すべて Gen AI Router のモデルで生成。ブラウザだけで遊べる（[遊ぶ](https://yottokx.github.io/genai-router-samples/natsuakari/game/)） |

## ライセンスについて

ソースコード（ゲームのエンジン、HTML・CSS・JavaScript、生成用の Python スクリプトなど）は [MIT License](LICENSE) です。

生成 AI で作った素材（`*/game/img/` と `*/game/audio/` の画像・音楽・効果音・音声）は、MIT License の対象外です。
各サンプルの生成物には、生成に使ったモデルのライセンスが関わります。詳しくは、それぞれのフォルダの README を見てください。

- 画像の一部に使った Qwen-Image-2.1-Turbo は、Qwen Research License により、非商用で、研究または評価の用途に限って使えます。そのため、このリポジトリの生成物は、商用の目的には使えません。
- 収録している画像・音楽・音声を、AI モデルの学習に使わないでください。
