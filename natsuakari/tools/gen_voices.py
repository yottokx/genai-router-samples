"""全台詞のボイスを作る。work/voice_lines.json（build_script.py が作る）を読む。

- 声は、キャラごとに選んだ参照音声（VOICE_REF）を真似る。
- 台詞の文が変わった行だけ作り直す（work/voice_raw/<id>.json の text と比べる）。
- できた WAV は、無音を詰めて MP3 にし、game/audio/voice/<id>.mp3 に置く。
- ラジオや電話越しの台詞（台本の @voicefx）には、そのエフェクトを MP3 に焼き込む。
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
import genai  # noqa: E402

M = "irodori-v5-small-bf16"
RAW = "work/voice_raw"
OUT = "game/audio/voice"

# キャラごとの声（work/voice_ref の候補から選んだもの）
VOICE_REF = {
    "minato": "minato_1", "kaho": "kaho_1", "shiori": "shiori_talk_1", "akari": "akari_1", "haru": "haru_2",
    "genzo": "genzo_2", "sumiko": "sumiko_1", "kid_minato": "kid_minato_1", "kid_akari": "kid_akari_2",
    "kid_kaho": "kid_kaho_2", "mob_m": "mob_m_0", "mob_f": "mob_f_1",
}


def jobs_for(lines):
    jobs = []
    for ln in lines:
        out = f"{RAW}/{ln['id']}.wav"
        meta = f"{RAW}/{ln['id']}.json"
        if os.path.exists(out) and os.path.exists(meta):
            old = json.load(open(meta, encoding="utf-8"))
            if old.get("params", {}).get("text") != ln["tts"] or old.get("ref") != VOICE_REF[ln["ch"]]:
                os.remove(out)
        jobs.append({"name": ln["id"], "task": "speech.synthesize", "model": M,
                     "params": {"text": ln["tts"], "seed": 1},
                     "inputs": {"reference_audio": {"file": f"work/voice_ref/{VOICE_REF[ln['ch']]}.wav"}},
                     "out": out, "ref": VOICE_REF[ln["ch"]]})
    return jobs


# 声のエフェクト（ffmpeg のフィルタ）
FX = {
    # ラジオ：低音と高音を削り、中域を持ち上げ、強めに圧縮。少しだけ歪ませる
    "radio": ("highpass=f=280:p=2,highpass=f=280:p=2,lowpass=f=4200:p=2,lowpass=f=4200:p=2,"
              "equalizer=f=1600:t=q:w=1.2:g=5,acompressor=threshold=-24dB:ratio=6:attack=5:release=80,"
              "acrusher=bits=11:mode=log:mix=0.12"),
    # 電話：さらに帯域を狭く（300〜3400Hz）して、こもった感じに
    "phone": ("highpass=f=380:p=2,highpass=f=380:p=2,lowpass=f=3300:p=2,lowpass=f=3300:p=2,"
              "equalizer=f=1900:t=q:w=1:g=6,acompressor=threshold=-22dB:ratio=8:attack=3:release=60,"
              "acrusher=bits=10:mode=log:mix=0.18"),
}
FX_STATE = "work/voice_fx.json"  # いまの MP3 に焼き込んだエフェクト（作り直しの判定用）


def to_mp3(vid, fx=None, fx_state=None):
    src = f"{RAW}/{vid}.wav"
    dst = f"{OUT}/{vid}.mp3"
    same_fx = fx_state is None or fx_state.get(vid) == fx
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src) and same_fx:
        return
    os.makedirs(OUT, exist_ok=True)
    # 前後の無音を詰め、（あれば）エフェクトを掛けて、音量をそろえる
    af = ("silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05,"
          "areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.15,areverse,"
          + (FX[fx] + "," if fx else "") +
          "loudnorm=I=-18:TP=-1.5:LRA=11")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", af, "-ac", "1", "-ar", "44100",
                    "-codec:a", "libmp3lame", "-b:a", "80k", dst], check=True)
    # 「……」のような息だけの台詞は、無音を詰めると全部消えてしまう。そのときは詰めずに変換し直す
    if os.path.getsize(dst) < 2000:
        af = (FX[fx] + "," if fx else "") + "volume=6dB,alimiter=limit=0.9"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", af, "-ac", "1", "-ar", "44100",
                        "-codec:a", "libmp3lame", "-b:a", "80k", dst], check=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    lines = json.load(open("work/voice_lines.json", encoding="utf-8"))
    only = set(sys.argv[1:])
    if only:
        lines = [ln for ln in lines if ln["ch"] in only or ln["id"] in only]
    jobs = jobs_for(lines)
    genai.run_jobs(jobs, workers=4, log=lambda s: None if s.startswith("[ok]") else print(s, flush=True))
    # 参照音声の名前を記録（作り直しの判定用）
    for j in jobs:
        meta = os.path.splitext(j["out"])[0] + ".json"
        if os.path.exists(meta):
            d = json.load(open(meta, encoding="utf-8"))
            if d.get("ref") != j["ref"]:
                d["ref"] = j["ref"]
                json.dump(d, open(meta, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    fx_state = json.load(open(FX_STATE, encoding="utf-8")) if os.path.exists(FX_STATE) else {}
    n = 0
    for ln in lines:
        if os.path.exists(f"{RAW}/{ln['id']}.wav"):
            to_mp3(ln["id"], ln.get("fx"), fx_state)
            if ln.get("fx"):
                fx_state[ln["id"]] = ln["fx"]
            else:
                fx_state.pop(ln["id"], None)
            n += 1
    json.dump(fx_state, open(FX_STATE, "w", encoding="utf-8"), indent=0)
    print(f"mp3: {n}/{len(lines)}")
