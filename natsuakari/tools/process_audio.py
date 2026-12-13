"""work/audio_raw の WAV を、ゲーム用の MP3 にする。

- BGM: 末尾の無音を切り、頭と終わりを短くフェードして、音量をそろえる（ループ再生用）
- 主題歌: 音量をそろえる（OP は song_op_<n>、ED は song_ed_<n> のうち SONG_PICK の番号）
- 環境音: 終わりと頭を重ねて、継ぎ目なくループするようにする
- 効果音: 音量をそろえる
"""
import os
import subprocess
import sys

import numpy as np

RAW = "work/audio_raw"
OUT = "game/audio"
SONG_PICK = {"op": 0, "ed": 0}
# 曲の終わりを切る位置（秒）。song_op_0 は 104.2 秒から次の音が鳴りかけて途切れるので、余韻の終わりで切る
SONG_END = {"song_op_0": 104.0}


def decode(path, sr=44100):
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(sr), "-"],
                       capture_output=True, check=True)
    return np.frombuffer(p.stdout, dtype=np.float32).reshape(-1, 2).copy(), sr


def encode(x, sr, dst, br="160k", mono=False):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    ch = 2
    if mono:
        x = x.mean(axis=1, keepdims=True)
        ch = 1
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ac", str(ch), "-ar", str(sr), "-i", "-",
                    "-codec:a", "libmp3lame", "-b:a", br, dst], input=np.ascontiguousarray(x, dtype=np.float32).tobytes(),
                   check=True)


def loudnorm_file(src, dst, target, br, extra=""):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    af = (extra + "," if extra else "") + f"loudnorm=I={target}:TP=-1.0:LRA=14"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", af, "-ar", "44100",
                    "-codec:a", "libmp3lame", "-b:a", br, dst], check=True)


def trim_tail(x, sr, thr=0.003):
    a = np.abs(x).max(axis=1)
    idx = np.where(a > thr)[0]
    if len(idx) == 0:
        return x
    return x[: min(len(x), idx[-1] + int(sr * 0.3))]


def fade(x, sr, fin=0.02, fout=2.5):
    n_in, n_out = int(sr * fin), int(sr * fout)
    x[:n_in] *= np.linspace(0, 1, n_in)[:, None]
    x[-n_out:] *= np.linspace(1, 0, n_out)[:, None]
    return x


def rms_norm(x, target_db, peak=0.95):
    r = np.sqrt((x ** 2).mean()) + 1e-9
    g = 10 ** (target_db / 20) / r
    g = min(g, peak / (np.abs(x).max() + 1e-9))
    return x * g


def seamless_loop(x, sr, cross=3.0):
    c = int(sr * cross)
    t = np.linspace(0, 1, c)[:, None]
    blend = x[-c:] * np.sqrt(1 - t) + x[:c] * np.sqrt(t)
    return np.concatenate([blend, x[c:-c]], axis=0)


def main():
    files = sorted(os.listdir(RAW))
    for f in files:
        if not f.endswith(".wav"):
            continue
        name = f[:-4]
        src = f"{RAW}/{f}"
        if name.startswith("bgm_"):
            x, sr = decode(src)
            x = fade(trim_tail(x, sr), sr)
            tmp = f"{RAW}/_tmp_{name}.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ac", "2", "-ar", str(sr), "-i", "-", tmp],
                           input=x.tobytes(), check=True)
            loudnorm_file(tmp, f"{OUT}/bgm/{name[4:]}.mp3", -20, "160k")
            os.remove(tmp)
        elif name.startswith("song_"):
            _, kind, n = name.split("_")
            if int(n) == SONG_PICK[kind]:
                extra = ""
                if name in SONG_END:
                    e = SONG_END[name]
                    extra = f"atrim=0:{e},afade=t=out:st={e - 1.6}:d=1.6"
                loudnorm_file(src, f"{OUT}/song/{kind}.mp3", -16, "192k", extra)
        elif name.startswith("amb_"):
            x, sr = decode(src)
            x = rms_norm(seamless_loop(x, sr), -26)
            encode(x, sr, f"{OUT}/amb/{name[4:]}.mp3", "128k")
        elif name.startswith("se_"):
            x, sr = decode(src)
            x = trim_tail(x, sr, 0.002)
            n_out = min(len(x) // 4, int(sr * 0.25))
            x[-n_out:] *= np.linspace(1, 0, n_out)[:, None]
            x = rms_norm(x, -20)
            encode(x, sr, f"{OUT}/se/{name[3:]}.mp3", "128k")
        print("ok", name)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
