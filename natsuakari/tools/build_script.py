"""scenario/*.txt を読んで、エンジン用の game/data/script.js と、声の一覧 work/voice_lines.json を作る。

python tools/build_script.py [--check]
  --check: 書き出さずに点検だけする
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from assets_manifest import BG, CG, BGM, AMB, SE, EXPR, CHAR_NAMES, VOICED  # noqa: E402

DIALOGUE = re.compile(r"^([a-z_]+)(?::([a-z]+))?(?:@([^「]+))?「(.*)」\s*$")
TAG = re.compile(r"\[[^\]]*\]|</?(?:whisper|soft|slow|fast|forceful|emphasis|stress)>")
READING = re.compile(r"\{([^|{}]+)\|([^|{}]+)\}")

# 声に読ませる前に置き換える読み（表示はそのまま）
READ_DICT = [
    ("夏灯", "なつあかり"), ("凪島", "なぎしま"), ("夜凪", "よなぎ"), ("汐見", "しおみ"), ("真壁", "まかべ"),
    ("早瀬", "はやせ"), ("七瀬", "ななせ"), ("源三", "げんぞう"), ("澄子", "すみこ"), ("夏帆", "かほ"),
    ("灯籠", "とうろう"), ("灯台守", "とうだいもり"), ("灯台", "とうだい"), ("灯室", "とうしつ"), ("灯器", "とうき"),
    ("栞", "しおり"), ("湊", "みなと"), ("透", "とおる"),
]
AKARI_RE = re.compile(r"灯(?![台籠りるっ室器火])")


def display_text(s):
    s = READING.sub(lambda m: m.group(1), s)
    s = TAG.sub("", s)
    return s.strip()


def tts_text(s):
    s = READING.sub(lambda m: m.group(2), s)
    # タグの中身は守る
    parts = re.split(r"(\[[^\]]*\]|</?[a-z]+>)", s)
    out = []
    for p in parts:
        if p.startswith("[") or (p.startswith("<") and p.endswith(">")):
            out.append(p)
            continue
        for a, b in READ_DICT:
            p = p.replace(a, b)
        p = AKARI_RE.sub("あかり", p)
        out.append(p)
    return "".join(out).strip()


# 声のエフェクト（gen_voices.py が MP3 に焼き込む）
VOICE_FX = ("radio", "phone")


def parse_file(path, errors):
    fname = os.path.splitext(os.path.basename(path))[0]
    cmds = []
    labels = {}
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    i = 0
    vcount = 0
    vfx = None  # @voicefx の状態: (種類, 話者) か None
    while i < len(lines):
        raw = lines[i]
        ln = i + 1
        s = raw.strip()
        i += 1
        if not s or s.startswith("#"):
            continue
        where = f"{os.path.basename(path)}:{ln}"
        if s.startswith("*"):
            name = s[1:].strip()
            labels[name] = len(cmds)
            cmds.append({"t": "label", "name": name, "src": where})
            continue
        if s.startswith("@"):
            parts = s[1:].split()
            op = parts[0]
            args = parts[1:]
            c = {"t": op, "src": where}
            if op in ("bg", "cg"):
                c["id"] = args[0] if args else ""
                c["fx"] = args[1] if len(args) > 1 else "fade"
                table = BG if op == "bg" else CG
                if c["id"] not in table:
                    errors.append(f"{where}: unknown {op} '{c['id']}'")
            elif op == "show":
                c["ch"] = args[0]
                c["ex"] = args[1] if len(args) > 1 else "normal"
                c["pos"] = "center"
                c["ghost"] = False
                for a in args[2:]:
                    if a == "ghost":
                        c["ghost"] = True
                    else:
                        c["pos"] = a
                if c["ch"] not in EXPR:
                    errors.append(f"{where}: no sprite for '{c['ch']}'")
                elif c["ex"] not in EXPR[c["ch"]]:
                    errors.append(f"{where}: unknown expression '{c['ch']} {c['ex']}'")
                if c["pos"] not in ("left", "center", "right"):
                    errors.append(f"{where}: bad position '{c['pos']}'")
            elif op == "hide":
                c["ch"] = args[0] if args else "all"
            elif op in ("bgm", "amb"):
                c["id"] = args[0] if args else "stop"
                table = BGM if op == "bgm" else AMB
                if c["id"] != "stop" and c["id"] not in table:
                    errors.append(f"{where}: unknown {op} '{c['id']}'")
            elif op == "se":
                c["id"] = args[0] if args else ""
                if c["id"] not in SE:
                    errors.append(f"{where}: unknown se '{c['id']}'")
            elif op == "wait":
                try:
                    c["sec"] = float(args[0])
                except Exception:  # noqa: BLE001
                    errors.append(f"{where}: bad wait")
                    c["sec"] = 1.0
            elif op == "voicefx":
                # @voicefx radio shiori / @voicefx phone kaho / @voicefx off
                if args and args[0] == "off":
                    vfx = None
                elif len(args) == 2 and args[0] in VOICE_FX and args[1] in CHAR_NAMES:
                    vfx = (args[0], args[1])
                else:
                    errors.append(f"{where}: bad @voicefx")
                continue
            elif op == "effect":
                c["kind"] = args[0] if args else "shake"
            elif op == "chapter":
                c["text"] = s[len("@chapter"):].strip()
            elif op == "set":
                c["expr"] = s[len("@set"):].strip()
            elif op == "jump":
                c["to"] = args[0]
            elif op == "if":
                m = re.match(r"@if\s+(.+?)\s*=>\s*(\S+)\s*$", s)
                if not m:
                    errors.append(f"{where}: bad @if")
                    continue
                c["cond"], c["to"] = m.group(1), m.group(2)
            elif op == "choice":
                opts = []
                while i < len(lines) and lines[i].strip().startswith("-"):
                    o = lines[i].strip()[1:].strip()
                    i += 1
                    segs = [x.strip() for x in o.split("|")]
                    m = re.match(r"(.+?)\s*=>\s*(\S+)$", segs[0])
                    if not m:
                        errors.append(f"{where}: bad choice option '{o}'")
                        continue
                    opt = {"text": m.group(1), "to": m.group(2), "set": [], "if": None}
                    for sg in segs[1:]:
                        if sg.startswith("if "):
                            opt["if"] = sg[3:].strip()
                        elif sg:
                            opt["set"].append(sg)
                    opts.append(opt)
                c["opts"] = opts
                if not opts:
                    errors.append(f"{where}: empty choice")
            elif op == "ending":
                c["id"] = args[0] if args else ""
            elif op in ("op", "credits", "title"):
                pass
            else:
                errors.append(f"{where}: unknown command '@{op}'")
            cmds.append(c)
            continue
        m = DIALOGUE.match(s)
        if m:
            ch, ex, nm, body = m.groups()
            if ch not in CHAR_NAMES:
                errors.append(f"{where}: unknown speaker '{ch}'")
            if ex and (ch not in EXPR or ex not in EXPR[ch]):
                errors.append(f"{where}: unknown expression '{ch}:{ex}'")
            disp = display_text(body)
            c = {"t": "say", "ch": ch, "name": nm or CHAR_NAMES.get(ch, ch), "text": disp, "src": where}
            if ex:
                c["ex"] = ex
            if ch in VOICED:
                vcount += 1
                vid = f"{fname}_{vcount:04d}"
                c["voice"] = vid
                c["tts"] = tts_text(body)
                if vfx and vfx[1] == ch:
                    c["vfx"] = vfx[0]
                if not re.match(r"^\s*(<[a-z]+>)?\s*\[", body):
                    errors.append(f"{where}: dialogue without delivery tag")
                if len(disp) > 95:
                    errors.append(f"{where}: dialogue too long ({len(disp)} chars)")
            cmds.append(c)
            continue
        if "「" in s and s.endswith("」") and re.match(r"^[a-z_:@]", s):
            errors.append(f"{where}: malformed dialogue line")
        cmds.append({"t": "text", "text": display_text(s), "src": where})
    return cmds, labels


def build(check_only=False):
    errors = []
    all_cmds = []
    labels = {}
    files = sorted(glob.glob(os.path.join(ROOT, "scenario", "*.txt")))
    for p in files:
        cmds, lab = parse_file(p, errors)
        base = len(all_cmds)
        for k, v in lab.items():
            if k in labels:
                errors.append(f"duplicate label {k}")
            labels[k] = base + v
        all_cmds.extend(cmds)
        all_cmds.append({"t": "eof", "src": os.path.basename(p)})
    for c in all_cmds:
        for to in [c.get("to")] + [o["to"] for o in c.get("opts", [])]:
            if to and to not in labels:
                errors.append(f"{c.get('src')}: jump to unknown label '{to}'")
    voice_lines = [{"id": c["voice"], "ch": c["ch"], "tts": c["tts"], "text": c["text"], "fx": c.get("vfx")}
                   for c in all_cmds if c.get("voice")]
    stats = {}
    for p in files:
        b = os.path.basename(p)
        n = [c for c in all_cmds if c.get("src", "").startswith(b + ":") and c["t"] in ("say", "text")]
        stats[b] = (len(n), sum(len(c["text"]) for c in n), sum(1 for c in n if c["t"] == "say"))
    if not check_only:
        out = [{k: v for k, v in c.items() if k not in ("tts",)} for c in all_cmds]
        os.makedirs(os.path.join(ROOT, "game", "data"), exist_ok=True)
        with open(os.path.join(ROOT, "game", "data", "script.js"), "w", encoding="utf-8") as f:
            f.write("window.GAME_SCRIPT=")
            json.dump({"cmds": out, "labels": labels}, f, ensure_ascii=False, separators=(",", ":"))
            f.write(";\n")
        os.makedirs(os.path.join(ROOT, "work"), exist_ok=True)
        with open(os.path.join(ROOT, "work", "voice_lines.json"), "w", encoding="utf-8") as f:
            json.dump(voice_lines, f, ensure_ascii=False, indent=0)
    return errors, stats, voice_lines


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    errs, stats, vl = build("--check" in sys.argv)
    for b, (n, chars, says) in stats.items():
        print(f"{b}: {n} lines, {chars} chars, {says} dialogue")
    print(f"voice lines: {len(vl)}")
    for e in errs:
        print("ERROR", e)
    print(f"{len(errs)} errors")
