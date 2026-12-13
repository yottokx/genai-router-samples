"""立ち絵の元絵の候補を作る（キャラごとに数枚）。"""
import sys
from genai import run_jobs

Q = "masterpiece, best quality, score_7, safe, newest"
NEG = ("worst quality, low quality, score_1, score_2, score_3, artist name, signature, watermark, text, "
       "blurry, jpeg artifacts, chromatic aberration, multiple views, cropped, holding")
POSE = ("cowboy shot, standing, straight-on, facing viewer, looking at viewer, arms at sides, "
        "white background, simple background, soft lighting, anime coloring, clean lineart")

CHARS = {
    "kaho": ("1girl, solo, 17 years old, short hair, messy brown hair, hairclip, amber eyes, tan skin, "
             "slim athletic body, white t-shirt, rolled sleeves, denim shorts, wristband, light smile, energetic"),
    "shiori": ("1girl, solo, 16 years old, black hair, long hair, single braid over shoulder, round glasses, "
               "dark blue eyes, pale skin, petite, light blue cardigan, white blouse, long navy skirt, "
               "headphones around neck, shy, light smile"),
    "akari": ("1girl, solo, 17 years old, very long hair, straight hair, light brown hair, blue hair ribbon, "
              "hazel eyes, fair skin, white sundress, sleeveless dress, bare shoulders, gentle smile, ethereal, "
              "slender"),
    "haru": ("1girl, solo, old woman, elderly, 78 years old, grey hair, hair bun, wrinkles, kind eyes, "
             "small glasses on nose, lavender blouse, white kappogi apron, gentle smile"),
    "genzo": ("1boy, solo, old man, elderly, 74 years old, short white hair, white stubble, thick eyebrows, "
              "tan skin, wrinkled face, stern, navy blue work jacket, grey shirt, muscular old man"),
}

jobs = []
for cid, desc in CHARS.items():
    for i in range(3):
        jobs.append({
            "name": f"{cid}_{i}",
            "task": "image.generate", "model": "anima-base-v1-2048",
            "params": {"prompt": f"{Q}, {desc}, {POSE}", "negative_prompt": NEG,
                       "width": 832, "height": 1216, "seed": 1000 + i * 17 + len(cid)},
            "out": f"work/sprite_cand/{cid}_{i}.png",
        })

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    run_jobs(jobs, workers=3)
