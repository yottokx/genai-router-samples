"""声の見本の追加分：栞（普段の話し声）と、湊の別パターン。"""
import sys
from genai import run_jobs

M = "irodori-v5-small-bf16"
SHIORI_TEXT = ("[shy, hesitant]あ、あの……七瀬先輩、ですよね。[brief pause]ハルさんから、聞いてます。"
               "[soft inhalation][gentle, conversational]荷物、ありがとうございます。そこの机に置いてもらえたら、助かります。"
               "[brief pause][bashful]……すみません、わたし、人と話すの、あんまり得意じゃなくて。")
SHIORI_VOICE = "十六歳の物静かな女の子の声。柔らかく澄んだ、やや高めの細い声。"
SHIORI_STYLE = "普段の会話。少し人見知りで控えめだが、自然で素朴な話し方。普通の速さ。"

MINATO_TEXT = ("[calm, conversational]俺は七瀬湊。この夏は、ばあちゃんの家で過ごすことになった。[brief pause]"
               "正直、何をすればいいのか、まだよく分からない。[soft sigh][wry]でも、海はきれいだし、風は気持ちいい。"
               "……まあ、悪くない夏になるといいな。")
MINATO = {
    "a": ("十七歳の男子高校生の声。明るく爽やかな、やや高めの若い男性の声。", "素直で親しみやすい、自然な話し方。"),
    "b": ("十七歳の男子高校生の声。柔らかく優しい、少し中性的な若い男性の声。", "穏やかで落ち着いた、やさしい話し方。"),
    "c": ("十七歳の男子高校生の声。ややハスキーで低めの、少しかすれた若い男性の声。", "そっけなくぶっきらぼうだが、根は優しい話し方。"),
    "d": ("十七歳の男子高校生の声。澄んだ中くらいの高さの、芯のある若い男性の声。", "落ち着いていて誠実な、はっきりした話し方。"),
}

jobs = []
for i in range(3):
    jobs.append({"name": f"shiori_talk_{i}", "task": "speech.synthesize", "model": M,
                 "params": {"text": SHIORI_TEXT, "voice_description": SHIORI_VOICE, "style_description": SHIORI_STYLE,
                            "seed": 11 + i * 101},
                 "out": f"work/voice_ref/shiori_talk_{i}.wav"})
for k, (v, s) in MINATO.items():
    for i in range(2):
        jobs.append({"name": f"minato_{k}{i}", "task": "speech.synthesize", "model": M,
                     "params": {"text": MINATO_TEXT, "voice_description": v, "style_description": s, "seed": 23 + i * 211},
                     "out": f"work/voice_ref/minato_{k}{i}.wav"})

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    run_jobs(jobs, workers=4)
