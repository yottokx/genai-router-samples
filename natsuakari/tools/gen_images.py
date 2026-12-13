"""背景とイベント CG を作る。

段1: Anima で元の絵（背景は1枚、CG は候補2枚）→ work/img_raw/
段2: 時間帯の違う背景を、元の背景から Qwen の image.edit で作る
最後: 1280x720 の WebP にして game/img/bg, game/img/cg へ（CG は PICK の候補番号）
python tools/gen_images.py [gen|edit|export]
"""
import json
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import genai  # noqa: E402

RAW = "work/img_raw"
ANIMA = "anima-base-v1-2048"
QWEN = "qwen-image-2.1-turbo-24gb"
Q = "masterpiece, best quality, score_7, safe, newest"
NEG = ("worst quality, low quality, score_1, score_2, score_3, artist name, signature, watermark, text, logo, "
       "blurry, jpeg artifacts, chromatic aberration")
BGTAIL = "no humans, scenery, detailed background, anime background art, visual novel background, wide shot"

BG = {
    "ferry_deck": "ferry deck with white railing and benches, the Seto Inland Sea, many small green islands, blue sky, cumulonimbus clouds, bright summer sunlight, wake on the water",
    "port_day": "small fishing port of a Japanese island, concrete pier, small fishing boats, old warehouses, green hills, blue sky, cumulonimbus clouds, summer, bollards",
    "road_day": "seaside road along the coast of a Japanese island, white guardrail, utility poles, calm blue sea on the right, green hills on the left, blue sky, cumulonimbus, summer, a small white lighthouse on a distant cape",
    "house_ext": "old Japanese wooden house, tiled roof, small garden, potted morning glories, sliding glass doors, low stone wall, summer, blue sky, rural Japanese island",
    "room_day": "Japanese tatami bedroom, folded futon, low wooden desk, sliding paper doors, open window with a view of the sea, summer sunlight, electric fan",
    "living_day": "Japanese living room, round chabudai low table, tatami floor, old television, sliding doors open to a small garden, summer daytime, glass wind chime",
    "engawa_night": "engawa wooden veranda of an old Japanese house at night, glass wind chime, mosquito coil on a plate, dark garden, starry night sky, warm light from the room inside, summer night",
    "diner_day": "interior of a small retro Japanese diner shokudo, counter seats, wooden tables, handwritten menu tags on the wall, noren curtain, kitchen behind the counter, warm daylight",
    "beach_day": "sandy beach, clear blue sea, gentle waves, a small rocky islet offshore, a white lighthouse on a green cape in the distance, blue sky, cumulonimbus clouds, summer",
    "lighthouse_day": "old white lighthouse standing on a grassy cliff cape, iron railing balcony near the top, blue sky, sea below, summer grass, a narrow path leading to the lighthouse",
    "lighthouse_inside": "inside an old lighthouse, white spiral staircase going up, iron railings, small round window, beams of light with floating dust, quiet",
    "lamp_room": "lamp room at the top of a lighthouse at night, a huge glass fresnel lens in the center, glass windows all around, starry night sky outside, dim moonlight, iron frame",
    "studio_day": "small community radio station studio, microphone on a boom arm, mixing console, shelves full of cassette tapes and vinyl records, headphones, posters, cozy, daytime window light",
    "station_roof_night": "rooftop of a small building at night, a tall radio antenna tower, starry sky, milky way, metal railing, small island town lights below, summer night",
    "shrine_day": "small Japanese shrine on an island, stone steps, red torii gate, stone lanterns, a huge camphor tree, summer, sunlight through leaves",
    "street_day": "small old shopping street of a Japanese island town, small shops with signboards, shutters, bicycles, telephone poles, summer, blue sky",
    "cape_storm": "a cape with an old white lighthouse in a violent typhoon at night, dark heavy clouds, heavy rain, huge waves crashing on the rocks, dramatic",
    "hospital_room": "hospital room, white bed, white curtain, large window with summer sky, flowers in a vase, medical monitor, quiet, bright daylight",
    "hospital_corridor": "hospital corridor, long hallway, white walls, handrails, sunlight from windows on the floor, quiet and clean",
    "tokyo_pool": "indoor competition swimming pool of a university, lane ropes, starting blocks, high ceiling, sunlight through big windows, clear blue water",
    "train_window": "view from inside a train, window frame, sunset countryside and sea passing by outside, train seats, golden evening light",
}

# 時間帯の違う背景（元の背景, 指示）
EVENING = ("Change the time of day to evening at sunset: warm orange and pink sky, golden low sunlight, long shadows, "
           "slightly darker. Keep the same place, composition, buildings and art style.")
NIGHT = ("Change the time of day to a calm summer night: dark blue night sky with stars, moonlight, dim lighting, "
         "warm lights in windows and street lamps where they exist. Keep the same place, composition and art style.")
VARIANTS = {
    "port_evening": ("port_day", EVENING),
    "port_night": ("port_day", NIGHT),
    "road_evening": ("road_day", EVENING),
    "road_night": ("road_day", NIGHT),
    "room_night": ("room_day", "Change the time to night: dark room lit by a small desk lamp, moonlight and a dark sea outside the window. Keep the same room, composition and art style."),
    "living_night": ("living_day", "Change the time to night: warm ceiling light on, dark garden outside the open doors. Keep the same room, composition and art style."),
    "diner_night": ("diner_day", "Change the time to night after closing: dim warm lights over the counter only, dark windows, quiet empty diner. Keep the same room, composition and art style."),
    "beach_evening": ("beach_day", EVENING),
    "beach_night": ("beach_day", "Change the time to night: dark blue sky full of stars, moonlight reflecting on the sea, the lighthouse is dark and unlit. Keep the same place, composition and art style."),
    "lighthouse_dusk": ("lighthouse_day", "Change the time to dusk: dramatic orange and purple sunset sky, the white lighthouse glowing in golden light, long shadows. Keep the same place, composition and art style."),
    "lighthouse_night": ("lighthouse_day", "Change the time to night: dark blue starry sky, moonlight, the lighthouse is dark and its lamp is off. Keep the same place, composition and art style."),
    "studio_night": ("studio_day", "Change the time to late night: dark window, warm desk lamp and the glowing lights of the mixing console. Keep the same room, composition and art style."),
    "shrine_festival": ("shrine_day", "Change it to a summer festival night: many glowing red and white paper lanterns hanging along the path, dark sky, warm festive light. Keep the same place, composition and art style."),
    "street_festival": ("street_day", "Change it to a summer festival night: glowing paper lanterns hanging over the street, food stall lights, dark sky, warm festive light. Keep the same place, composition and art style."),
}

KAHO = "1girl, short hair, messy brown hair, hairclip, amber eyes, light tan"
SHIORI = "1girl, black hair, long hair, single braid over shoulder, round glasses, dark blue eyes, pale skin"
AKARI = "1girl, very long hair, straight hair, light brown hair, blue hair ribbon, hazel eyes, fair skin"

CG = {
    "cg_prologue": "2children, 1girl, 1boy, from behind, sitting side by side on a grassy cliff, a little girl with long light brown hair and white dress, a little boy with black hair, white lighthouse, sunset, orange sky, sea, nostalgic, wide shot",
    "cg_akari_meet": f"{AKARI}, white sundress, standing on the iron railing balcony of a white lighthouse, wind, hair blowing, dress fluttering, sunset, golden hour, looking down at viewer, gentle smile, from below, sea, lens flare",
    "cg_kaho_port": f"{KAHO}, white t-shirt, denim shorts, riding a bicycle, waving at viewer, big smile, fishing port, summer, blue sky, cumulonimbus, boxes on the rear rack, dynamic angle",
    "cg_shiori_mic": f"{SHIORI}, light blue cardigan, wearing headphones, sitting at a radio studio desk, speaking into a microphone, soft smile, mixing console, warm desk lamp, night, cozy, upper body",
    "cg_lantern_make": "2girls, sitting at a wooden table in a shrine, making paper lanterns together, laughing, summer, the girl on the left has short messy brown hair, light tan and a white t-shirt, the girl on the right has a long black braid, round glasses and a light blue cardigan, paper, brushes",
    "cg_toro": "no humans, scenery, many floating paper lanterns, toro nagashi, glowing on the dark sea at night, warm light reflections, silhouette of a distant lighthouse on a cape, starry sky",
    "cg_kaho_beach": f"{KAHO}, white rash guard, black swim shorts, standing knee-deep in the sea, looking back over shoulder, sunset, evening, waves, wistful smile",
    "cg_kaho_kakigori": f"{KAHO}, white t-shirt, sitting at the counter of a small diner at night, eating shaved ice kakigori with strawberry syrup, holding a spoon, laughing, warm light",
    "cg_kaho_swim": f"{KAHO}, swimming freestyle in the sea, splashing water, determined expression, a white lighthouse on a cape in the distance, sunny summer day, dynamic angle",
    "cg_kaho_confess": f"{KAHO}, white t-shirt, standing on a beach at night, fireworks in the sky, deep blush, teary eyes, smile, looking at viewer, hands clasped in front of chest",
    "cg_kaho_end": f"{KAHO}, wet hair, navy competition swimsuit, towel on shoulders, sitting at the poolside of an indoor pool, big smile, peace sign, sunlight",
    "cg_shiori_letters": "no humans, still life, close-up, five postcards with elegant handwriting spread on a wooden desk, an old cassette tape, a microphone in the background, warm lamp light",
    "cg_shiori_roof": f"{SHIORI}, light blue cardigan, long navy skirt, standing on a rooftop at night, looking up at the starry sky, milky way, radio antenna tower, from side, wind, peaceful",
    "cg_shiori_broadcast": f"{SHIORI}, wearing headphones, sitting with portable radio equipment at the foot of a white lighthouse at night, speaking into a microphone, glowing paper lanterns around, determined smile",
    "cg_shiori_end": f"{SHIORI}, headphones around neck, light blue cardigan, in a small radio studio in the morning, sunlight through the window, gentle happy smile, looking at viewer, holding a mug",
    "cg_photo": "old photograph, faded colors, vintage photo, white border, 3children, 2girls, 1boy, standing in front of a white lighthouse, a little boy with black hair, a little girl with short brown hair and tan skin, a little girl with long light brown hair, white dress and blue ribbon, smiling, peace sign, summer",
    "cg_akari_night": f"{AKARI}, white sundress, standing at the railing of a lighthouse balcony at night, starry sky, milky way, moonlight, faintly glowing, slightly transparent, gentle smile, looking at viewer",
    "cg_hospital": "1girl, very long light brown hair, sleeping in a hospital bed, eyes closed, thin, hospital gown, oxygen tube, window light, white curtains, peaceful, quiet",
    "cg_beam": "no humans, scenery, an old white lighthouse shining a powerful beam of light across a stormy sea at night, dark clouds, rain, many glowing paper lanterns held on the cape, dramatic, epic",
    "cg_akari_fade": f"{AKARI}, white sundress, dissolving into glowing particles of light, tears, crying with a smile, night, lighthouse lamp room, light rays, transparent body, ethereal",
    "cg_bad": "no humans, scenery, a dark unlit lighthouse on a cliff, endless night, black sea, no stars, lonely, cold, gloomy",
    "cg_true_end": f"{AKARI}, light blue sundress, holding a walking cane, standing on a grassy cape at sunset, looking back over shoulder, gentle smile, teary eyes, white lighthouse behind, summer, wind",
}
# CG の候補番号（見比べて決める）
PICK = {"cg_prologue": 1, "cg_akari_meet": 0, "cg_kaho_port": 0, "cg_shiori_mic": 0, "cg_lantern_make": 0, "cg_toro": 1,
        "cg_kaho_beach": 0, "cg_kaho_kakigori": 1, "cg_kaho_swim": 1, "cg_kaho_confess": 1, "cg_kaho_end": 1,
        "cg_shiori_letters": 1, "cg_shiori_roof": 0, "cg_shiori_broadcast": 1, "cg_shiori_end": 1, "cg_photo": 0,
        "cg_akari_night": 0, "cg_hospital": 0, "cg_beam": 1, "cg_akari_fade": 0, "cg_bad": 1, "cg_true_end": 0}


def gen_jobs():
    jobs = []
    for k, p in BG.items():
        jobs.append({"name": k, "task": "image.generate", "model": ANIMA,
                     "params": {"prompt": f"{Q}, {BGTAIL}, {p}", "negative_prompt": NEG + ", people, person, 1girl, 1boy",
                                "width": 1344, "height": 768, "seed": 77},
                     "out": f"{RAW}/bg_{k}.png"})
    for k, p in CG.items():
        for i in range(2):
            neg = NEG + (", people, person" if p.startswith("no humans") else ", multiple views")
            jobs.append({"name": f"{k}_{i}", "task": "image.generate", "model": ANIMA,
                         "params": {"prompt": f"{Q}, {p}, anime screenshot, detailed background, cinematic lighting",
                                    "negative_prompt": neg, "width": 1344, "height": 768, "seed": 500 + i * 13},
                         "out": f"{RAW}/{k}_{i}.png"})
    return jobs


def edit_jobs():
    jobs = []
    for k, (src, prompt) in VARIANTS.items():
        jobs.append({"name": k, "task": "image.edit", "model": QWEN,
                     "params": {"prompt": prompt, "width": 1344, "height": 768, "seed": 9},
                     "inputs": {"images": [{"file": f"{RAW}/bg_{src}.png"}]},
                     "out": f"{RAW}/bg_{k}.png"})
    return jobs


def to_webp(src, dst):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    tw, th = 1280, 720
    s = max(tw / w, th / h)
    im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    l, t = (im.width - tw) // 2, (im.height - th) // 2
    im = im.crop((l, t, l + tw, t + th))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, "WEBP", quality=88, method=6)


def export():
    for k in list(BG) + list(VARIANTS):
        src = f"{RAW}/bg_{k}.png"
        if os.path.exists(src):
            to_webp(src, f"game/img/bg/{k}.webp")
    for k in CG:
        src = f"{RAW}/{k}_{PICK.get(k, 0)}.png"
        if os.path.exists(src):
            to_webp(src, f"game/img/cg/{k}.webp")
    print("exported")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    step = sys.argv[1] if len(sys.argv) > 1 else "gen"
    if step == "gen":
        genai.run_jobs(gen_jobs(), workers=3)
    elif step == "edit":
        genai.run_jobs(edit_jobs(), workers=3)
    elif step == "export":
        export()
