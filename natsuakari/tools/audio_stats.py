"""WAV の長さ・音量・声の高さ（中央値 F0）をざっくり測る。"""
import sys, wave, glob
import numpy as np

def load(p):
    w = wave.open(p)
    n = w.getnframes(); sr = w.getframerate(); ch = w.getnchannels(); sw = w.getsampwidth()
    raw = w.readframes(n)
    dt = {2: np.int16, 4: np.int32}[sw]
    x = np.frombuffer(raw, dtype=dt).astype(np.float32) / (2 ** (8 * sw - 1))
    if ch > 1: x = x.reshape(-1, ch).mean(axis=1)
    return x, sr

def f0(x, sr):
    fr = int(sr * 0.04); hop = int(sr * 0.02); vals = []
    lo, hi = int(sr / 500), int(sr / 70)
    for i in range(0, len(x) - fr, hop):
        s = x[i:i + fr]
        if np.sqrt((s ** 2).mean()) < 0.02: continue
        s = s - s.mean()
        ac = np.correlate(s, s, 'full')[fr - 1:]
        if ac[0] <= 0: continue
        k = lo + np.argmax(ac[lo:hi])
        if ac[k] / ac[0] > 0.45: vals.append(sr / k)
    return np.median(vals) if vals else 0

if __name__ == '__main__':
    for p in sys.argv[1:]:
        for q in sorted(glob.glob(p)):
            x, sr = load(q)
            rms = np.sqrt((x ** 2).mean()); peak = np.abs(x).max()
            print(f"{q.split('/')[-1]:28s} {len(x)/sr:6.1f}s rms={20*np.log10(rms+1e-9):6.1f}dB peak={peak:.2f} f0={f0(x[:sr*30], sr):5.0f}Hz")
