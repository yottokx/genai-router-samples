"""素材 ID の一覧（docs/bible.md の 6. と同じ）。シナリオの点検とエンジンの設定の両方がこれを使う。"""

BG = ["black", "white", "ferry_deck", "port_day", "port_evening", "port_night", "road_day", "road_evening",
      "road_night", "house_ext", "room_day", "room_night", "living_day", "living_night", "engawa_night",
      "diner_day", "diner_night", "beach_day", "beach_evening", "beach_night", "lighthouse_day",
      "lighthouse_dusk", "lighthouse_night", "lighthouse_inside", "lamp_room", "studio_day", "studio_night",
      "station_roof_night", "shrine_day", "shrine_festival", "street_day", "street_festival", "cape_storm",
      "hospital_room", "hospital_corridor", "tokyo_pool", "train_window"]

CG = ["cg_prologue", "cg_akari_meet", "cg_kaho_port", "cg_shiori_mic", "cg_lantern_make", "cg_toro",
      "cg_kaho_beach", "cg_kaho_kakigori", "cg_kaho_swim", "cg_kaho_confess", "cg_kaho_end",
      "cg_shiori_letters", "cg_shiori_roof", "cg_shiori_broadcast", "cg_shiori_end", "cg_photo",
      "cg_akari_night", "cg_hospital", "cg_beam", "cg_akari_fade", "cg_bad", "cg_true_end"]

BGM = ["title", "daily", "kaho_theme", "shiori_theme", "akari_theme", "festival", "emotional", "sad",
       "night", "mystery", "memory", "storm", "morning"]

AMB = ["waves", "cicadas", "wind", "rain", "night_insects", "crowd", "storm"]

SE = ["ferry_horn", "door_slide", "footsteps", "running", "bicycle_bell", "phone", "splash", "dive",
      "radio_static", "radio_jingle", "fireworks", "thunder", "heartbeat", "wind_chime", "shrine_bell", "paper",
      "knock", "generator", "lamp_on", "cassette", "bubbles", "sparkle"]

HEROINE_EX = ["normal", "smile", "laugh", "sad", "surprised", "angry", "blush", "cry"]
ELDER_EX = ["normal", "smile", "sad", "serious"]
EXPR = {"kaho": HEROINE_EX, "shiori": HEROINE_EX, "akari": HEROINE_EX, "haru": ELDER_EX, "genzo": ELDER_EX}

CHAR_NAMES = {
    "minato": "湊", "kaho": "夏帆", "shiori": "栞", "akari": "灯", "haru": "ハル", "genzo": "源三",
    "sumiko": "澄子", "kid_minato": "幼い湊", "kid_akari": "幼い灯", "kid_kaho": "幼い夏帆",
    "mob_m": "島の人", "mob_f": "島の人",
}
VOICED = set(CHAR_NAMES)
