window.GAME_CG_LIST = ["cg_prologue", "cg_akari_meet", "cg_kaho_port", "cg_shiori_mic", "cg_lantern_make", "cg_toro",
  "cg_kaho_beach", "cg_kaho_kakigori", "cg_kaho_swim", "cg_kaho_confess", "cg_kaho_end",
  "cg_shiori_letters", "cg_shiori_roof", "cg_shiori_broadcast", "cg_shiori_end",
  "cg_photo", "cg_akari_night", "cg_hospital", "cg_beam", "cg_akari_fade", "cg_bad", "cg_true_end"];
window.GAME_META = {
  title: "夏灯 -なつあかり-",
  endings: [
    { id: "solitary", label: "END 1", name: "ひとりの夏" },
    { id: "kaho_normal", label: "夏帆 NORMAL", name: "港の約束" },
    { id: "kaho_good", label: "夏帆 GOOD", name: "きみと泳ぐ海" },
    { id: "shiori_normal", label: "栞 NORMAL", name: "最後の夜凪ラジオ" },
    { id: "shiori_good", label: "栞 GOOD", name: "きみに届く周波数" },
    { id: "akari_bad", label: "灯 BAD", name: "夜明けの来ない灯台" },
    { id: "true", label: "TRUE END", name: "おかえり、灯" }
  ],
  music: [
    { id: "song:op", title: "夏灯", desc: "オープニングテーマ（ボーカル）" },
    { id: "title", title: "灯台の見える場所", desc: "メインテーマ" },
    { id: "daily", title: "潮風と自転車", desc: "日常" },
    { id: "kaho_theme", title: "サンライト・ストローク", desc: "夏帆のテーマ" },
    { id: "shiori_theme", title: "夜凪の周波数", desc: "栞のテーマ" },
    { id: "akari_theme", title: "黄昏ワルツ", desc: "灯のテーマ" },
    { id: "morning", title: "朝凪", desc: "朝" },
    { id: "night", title: "縁側の夜", desc: "夜" },
    { id: "memory", title: "褪せた写真", desc: "回想" },
    { id: "mystery", title: "消えた灯り", desc: "謎" },
    { id: "festival", title: "灯籠祭り", desc: "祭り" },
    { id: "sad", title: "言えなかった言葉", desc: "悲しみ" },
    { id: "storm", title: "嵐の岬", desc: "嵐" },
    { id: "emotional", title: "きみが帰る日まで", desc: "クライマックス" },
    { id: "song:ed", title: "灯台の歌", desc: "エンディングテーマ（ボーカル）" }
  ],
  // ムービーで使う絵
  opImages: ["bg:lighthouse_dusk", "bg:ferry_deck", "cg:cg_kaho_port", "bg:studio_night", "cg:cg_shiori_mic", "bg:beach_evening",
             "cg:cg_akari_meet", "bg:shrine_festival", "cg:cg_toro", "bg:lighthouse_night"],
  edImages: ["cg:cg_prologue", "cg:cg_photo", "cg:cg_akari_meet", "cg:cg_kaho_port", "cg:cg_shiori_mic", "cg:cg_lantern_make",
             "cg:cg_akari_night", "cg:cg_hospital", "cg:cg_beam", "cg:cg_akari_fade", "cg:cg_toro", "cg:cg_true_end"],
  edLyrics: [
    "ちいさな　てのひら　ならべて", "ゆうやけ　かぞえた　みさきで", "あしたの　ふねを　みおくると", "きみは　わらって　ゆびきりした", "",
    "迷ったら　灯りを見て", "わたしは　ここで　照らしてる", "夜が長くても　波が高くても", "きみが帰る　その日まで", "",
    "ながい　ながい　夢のなか", "とおく　きこえた　あの歌", "名前を　よぶ　声がして", "わたしは　やっと　目をさます", "",
    "ありがとう　見つけてくれて", "いってきます　また　会おうね", "",
    "迷ったら　灯りを見て", "きみは　そこで　照らしてた", "夜が明けたら　波がやんだら", "ただいまって　言えるように"
  ],
  // [役割, 名前, （あれば）クレジット画面で名前の横に出すリンク [[表示, URL], ...]]
  staff: [
    ["シナリオ・プログラム", "Claude（Anthropic）"],
    ["キャラクター・背景・イベントCG", "Anima Base v1.0（CircleStone Labs）\nQwen-Image-2.1-Turbo（Qwen）"],
    ["ボイス", "Irodori-TTS v5 Small（Aratako）"],
    ["音楽", "ACE Music v1 Flash（https://acemusic.ai）\nStable Audio 3.0 Medium（Powered by Stability AI）"],
    ["効果音・環境音", "Stable Audio 3.0 Medium（Powered by Stability AI）"],
    ["主題歌", "「夏灯」「灯台の歌」\n作詞 Claude ／ 作曲・歌 ACE Music v1 Flash"],
    ["制作環境", "Gen AI Router（Claude が MCP と API で使用）"],
    ["キャスト", "七瀬 湊 ／ 早瀬 夏帆 ／ 真壁 栞 ／ 灯\n七瀬 ハル ／ 志賀 源三 ／ 汐見 澄子"],
    ["Claudeに指示しただけの人", "yotto", [["X", "https://x.com/yotto69866655"], ["GitHub", "https://github.com/yottokx"]]]
  ],
  // クレジット画面の「ライセンス」欄（自分で書いた固定の HTML）
  licenses: [
    ["この作品について",
     "本作は、<b>AI エージェントから Gen AI Router を使ったサンプル</b>です。Claude（Claude Code）に Gen AI Router の MCP サーバーをつないで作りました。シナリオとプログラムは Claude Code が書き、絵・音楽・ボイスは Claude の指示で Gen AI Router のモデルが生成しました。<br>" +
     "本作は<b>非商用</b>の作品です。<b>Gen AI Router の評価のため</b>に作りました。販売や、有料での配布はできません。<br>" +
     "画像の一部に使った Qwen-Image-2.1-Turbo は、Qwen Research License により、非商用で、研究または評価の用途に限って使えるモデルです。"],
    ["画像",
     "Anima Base v1.0 — CircleStone Labs Non-Commercial License<br>" +
     "Qwen-Image-2.1-Turbo — <a href=\"https://huggingface.co/Qwen/Qwen-Image-2.1-Turbo/blob/main/LICENSE\" target=\"_blank\" rel=\"noopener\">Qwen Research License</a>"],
    ["音楽・効果音",
     "<a href=\"https://acemusic.ai\" target=\"_blank\" rel=\"noopener\">ACE Music v1 Flash</a> — ACE Music v1 Flash Community License<br>" +
     "Powered by Stability AI — Stable Audio 3.0 Medium, <a href=\"https://huggingface.co/stabilityai/stable-audio-3-medium/blob/main/LICENSE.md\" target=\"_blank\" rel=\"noopener\">Stability AI Community License</a>"],
    ["ボイス",
     "Irodori-TTS v5 Small — MIT License<br>" +
     "声はすべて、文章で説明して作った架空の声です。実在の人物の声ではありません。音声には、聞こえない電子透かし（SilentCipher）が入っています。"],
    ["お願い",
     "収録している画像・音楽・音声を、AI モデルの学習に使わないでください。"]
  ]
};
