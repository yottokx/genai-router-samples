"""立ち絵の表情差分を作る。

1. 元絵（work/sprite_base/<ch>.png）の顔を探す（detect-faces-anime）
2. 顔のまわりを正方形に切り出して、Qwen の image.edit で表情だけ変える
3. 元絵に、ぼかしたマスクで貼り戻す（体は動かない）
4. 元絵から背景を消したマスク（remove-background-anime）を、全部の差分に使う
5. game/img/chara/<ch>_<ex>.webp に書き出す
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
import genai  # noqa: E402

BASE = "work/sprite_base"
WORK = "work/sprite_work"
OUT = "game/img/chara"
QWEN = "qwen-image-2.1-turbo-24gb"

KEEP = ("Keep the same face shape, eye color, hairstyle, hair accessories, glasses if any, skin tone, art style, "
        "line art and colors exactly the same. Do not change anything else.")
EX_PROMPTS = {
    "smile": "Change only the facial expression to a gentle, warm smile with soft happy eyes.",
    "laugh": "Change only the facial expression to a big bright laugh with eyes closed in happy arcs and an open mouth.",
    "sad": "Change only the facial expression to a sad, downcast expression with drooping eyebrows, lowered eyes and a small frown.",
    "surprised": "Change only the facial expression to a surprised expression with wide open eyes, raised eyebrows and a small open mouth.",
    "angry": "Change only the facial expression to an angry, pouting expression with furrowed eyebrows, puffed cheeks and a pout.",
    "blush": "Change only the facial expression to a shy, embarrassed expression with deep red blush on the cheeks, eyes looking slightly away and a small nervous smile.",
    "cry": "Change only the facial expression to crying, with tears streaming down the cheeks, teary glistening eyes and trembling lips.",
    "serious": "Change only the facial expression to a serious, solemn expression with a firm closed mouth and steady narrowed eyes.",
}
HEROINE = ["smile", "laugh", "sad", "surprised", "angry", "blush", "cry"]
ELDER = ["smile", "sad", "serious"]
CHARS = {"kaho": HEROINE, "shiori": HEROINE, "akari": HEROINE, "haru": ELDER, "genzo": ELDER}


def detect_face(ch):
    meta = f"{WORK}/{ch}_face.json"
    if os.path.exists(meta):
        return json.load(open(meta))
    jid = genai.submit("image.detect_faces", "detect-faces-anime", {"max_faces": 1},
                       {"image": {"file": f"{BASE}/{ch}.png"}})
    d = genai.wait(jid)
    faces = (d.get("result") or {}).get("faces") or []
    if not faces:
        raise RuntimeError(f"no face for {ch}")
    box = faces[0]["box"]
    json.dump(box, open(meta, "w"))
    return box


def crop_box(ch, box, size):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    side = max(x1 - x0, y1 - y0) * 2.0
    side = min(side, size[0])
    left = int(max(0, min(size[0] - side, cx - side / 2)))
    top = int(max(0, min(size[1] - side, cy - side * 0.45)))
    return (left, top, int(left + side), int(top + side))


def feather_mask(side, box_in_crop):
    """顔のまわりだけを残す楕円のマスク（外側はぼかす）。"""
    m = Image.new("L", (side, side), 0)
    x0, y0, x1, y1 = box_in_crop
    w, h = x1 - x0, y1 - y0
    d = ImageDraw.Draw(m)
    d.ellipse([x0 - w * 0.18, y0 - h * 0.22, x1 + w * 0.18, y1 + h * 0.22], fill=255)
    return m.filter(ImageFilter.GaussianBlur(side * 0.035))


def color_match(src, ref, mask):
    """編集した切り抜きの色味を、マスクの外側の輪っかで元絵に合わせる。"""
    s = np.asarray(src, dtype=np.float32)
    r = np.asarray(ref, dtype=np.float32)
    m = np.asarray(mask, dtype=np.float32) / 255.0
    ring = (m > 0.02) & (m < 0.6)
    if ring.sum() < 100:
        return src
    for c in range(3):
        s[..., c] += (r[..., c][ring].mean() - s[..., c][ring].mean())
    return Image.fromarray(np.clip(s, 0, 255).astype(np.uint8))


def build_jobs():
    jobs = []
    plans = {}
    for ch, exs in CHARS.items():
        base = Image.open(f"{BASE}/{ch}.png").convert("RGB")
        box = detect_face(ch)
        cb = crop_box(ch, box, base.size)
        plans[ch] = (cb, box)
        crop = base.crop(cb).resize((768, 768), Image.LANCZOS)
        cpath = f"{WORK}/{ch}_crop.png"
        crop.save(cpath)
        for ex in exs:
            jobs.append({"name": f"{ch}_{ex}", "task": "image.edit", "model": QWEN,
                         "params": {"prompt": f"{EX_PROMPTS[ex]} {KEEP}", "width": 768, "height": 768, "seed": 21},
                         "inputs": {"images": [{"file": cpath}]},
                         "out": f"{WORK}/{ch}_{ex}_edit.png"})
    return jobs, plans


def alpha_for(ch):
    p = f"{WORK}/{ch}_mask.png"
    if not os.path.exists(p):
        jid = genai.submit("image.remove_background", "remove-background-anime", {"output": "mask"},
                           {"image": {"file": f"{BASE}/{ch}.png"}})
        d = genai.wait(jid)
        genai.download(d["outputs"][0]["asset"], p)
    return Image.open(p).convert("L")


def compose(ch, ex, plan):
    base = Image.open(f"{BASE}/{ch}.png").convert("RGB")
    if ex != "normal":
        cb, box = plan
        side = cb[2] - cb[0]
        ed = Image.open(f"{WORK}/{ch}_{ex}_edit.png").convert("RGB").resize((side, side), Image.LANCZOS)
        orig = base.crop(cb)
        bic = (box[0] - cb[0], box[1] - cb[1], box[2] - cb[0], box[3] - cb[1])
        m = feather_mask(side, bic)
        ed = color_match(ed, orig, m)
        orig.paste(ed, (0, 0), m)
        base.paste(orig, (cb[0], cb[1]))
    a = alpha_for(ch)
    # マスクの縁を少しだけ締めて、白いふちを減らす
    a = a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
    rgba = base.copy()
    rgba.putalpha(a)
    os.makedirs(OUT, exist_ok=True)
    rgba.save(f"{OUT}/{ch}_{ex}.webp", "WEBP", quality=90, method=6)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(WORK, exist_ok=True)
    only = sys.argv[1:]
    jobs, plans = build_jobs()
    if only:
        jobs = [j for j in jobs if j["name"].split("_")[0] in only]
    genai.run_jobs(jobs, workers=4)
    for ch, exs in CHARS.items():
        if only and ch not in only:
            continue
        for ex in ["normal"] + exs:
            if ex == "normal" or os.path.exists(f"{WORK}/{ch}_{ex}_edit.png"):
                compose(ch, ex, plans[ch])
                print("composed", ch, ex)
