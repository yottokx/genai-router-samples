"""シナリオが使う素材が game/ にそろっているかを点検する。"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from assets_manifest import BG, CG, BGM, AMB, SE, EXPR  # noqa: E402
from build_script import build  # noqa: E402

G = "game"
missing = []


def need(p):
    if not os.path.exists(os.path.join(G, p)):
        missing.append(p)


for b in BG:
    if b not in ("black", "white"):
        need(f"img/bg/{b}.webp")
for c in CG:
    need(f"img/cg/{c}.webp")
for ch, exs in EXPR.items():
    for e in exs:
        need(f"img/chara/{ch}_{e}.webp")
for b in BGM:
    need(f"audio/bgm/{b}.mp3")
for a in AMB:
    need(f"audio/amb/{a}.mp3")
for s in SE:
    need(f"audio/se/{s}.mp3")
need("audio/song/op.mp3")
need("audio/song/ed.mp3")
errs, stats, vl = build(check_only=True)
for v in vl:
    need(f"audio/voice/{v['id']}.mp3")
meta = open(os.path.join(G, "data", "meta.js"), encoding="utf-8").read()
for k, i in re.findall(r'"(bg|cg):(\w+)"', meta):
    need(f"img/{k}/{i}.webp")

sys.stdout.reconfigure(encoding="utf-8")
print(f"script errors: {len(errs)}")
print(f"missing: {len(missing)}")
for m in missing[:40]:
    print("  ", m)
total = 0
for root, _, files in os.walk(G):
    for f in files:
        total += os.path.getsize(os.path.join(root, f))
print(f"game size: {total / 1e6:.1f} MB")
