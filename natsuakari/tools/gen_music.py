"""BGM・ボーカル曲・環境音・効果音を作る（元の WAV は work/audio_raw/）。"""
import sys
from genai import run_jobs

ACE = "ace-music-v1-flash-bf16"
SA = "stable-audio3-medium-fp32"
OUT = "work/audio_raw"

OP_LYRICS = """[Intro - Piano and Strings, Bright]

[Verse 1 - Clear Female Vocal]
しおかぜが ページをめくる
わすれてた なつのにおい
ガードレール つづくさかみち
だれかのこえが よんでいる

[Pre-Chorus]
おもいだせない なまえひとつ
むねのおくで ひかってる

[Chorus - Full Band, Soaring]
なつあかり きえないで
ゆうやけの むこうまで
まよったら あかりをみて
きみがまつ あのみさきへ
ねえ まだ まにあうかな
こんどは ちゃんと いえるかな

[Outro - Piano]
"""

ED_LYRICS = """[Intro - Music Box]

[Verse 1 - Soft Female Vocal, Piano Only]
ちいさな てのひら ならべて
ゆうやけ かぞえた みさきで
あしたの ふねを みおくると
きみは わらって ゆびきりした

[Chorus - Piano and Strings]
まよったら あかりをみて
わたしは ここで てらしてる
よるが ながくても なみが たかくても
きみが かえる そのひまで

[Verse 2 - Soft Female Vocal]
ながい ながい ゆめのなか
とおく きこえた あのうた
なまえを よぶ こえがして
わたしは やっと めをさます

[Chorus - Piano and Strings]
まよったら あかりをみて
わたしは ここで てらしてる
よるが ながくても なみが たかくても
きみが かえる そのひまで

[Bridge - Strings Swell]
ありがとう みつけてくれて
いってきます また あおうね

[Final Chorus - Full Arrangement, Emotional]
まよったら あかりをみて
きみは そこで てらしてた
よるが あけたら なみが やんだら
ただいまって いえるように

[Outro - Music Box, Fading]
"""

ace_bgm = {
    "title": ("instrumental, nostalgic Japanese visual novel main theme, solo piano melody with warm string ensemble, "
              "gentle and bittersweet, summer memories by the sea, clear memorable melody, soft reverb", 76, "D major", 4, 120),
    "daily": ("instrumental, bright acoustic slice-of-life background music, acoustic guitar strumming, ukulele, "
              "glockenspiel melody, light shaker and cajon, sunny island summer day, cheerful and relaxed", 104, "G major", 4, 100),
    "kaho_theme": ("instrumental, upbeat guitar pop, bright electric and acoustic guitars, bass, energetic drums, "
                   "catchy synth lead melody, sporty and youthful summer, sunshine and sea breeze", 132, "A major", 4, 100),
    "shiori_theme": ("instrumental, gentle lo-fi piano, soft Rhodes electric piano melody, mellow brushed drums, warm bass, "
                     "quiet late night radio booth, tender and shy, cozy", 82, "F major", 4, 110),
    "akari_theme": ("instrumental, ethereal waltz, music box melody, soft celesta, string quartet, harp arpeggios, "
                    "fragile and beautiful, twilight at a lighthouse, dreamy and wistful", 84, "A minor", 3, 110),
    "festival": ("instrumental, Japanese summer festival matsuri music, taiko drums, shinobue bamboo flute melody, "
                 "shamisen, hand clapping, lively and festive night", 120, "D major", 4, 90),
    "emotional": ("instrumental, emotional climax, cinematic piano and full string orchestra, soaring melody, "
                  "building to a powerful crescendo, tearful and hopeful", 72, "E♭ major", 4, 130),
    "sad": ("instrumental, solo piano, slow sorrowful melody, sparse and quiet, melancholic, rain on the window, "
            "intimate and fragile", 64, "A minor", 4, 110),
}

sa_bgm = {
    "night": ("calm ambient soundscape, soft warm synth pads, distant gentle piano notes, peaceful summer night by the sea, "
              "slow and spacious, 60 BPM", 120),
    "mystery": ("dark ambient, low drones, sparse eerie bell tones, soft reversed textures, uneasy and mysterious, "
                "an abandoned lighthouse at dusk, 60 BPM", 120),
    "memory": ("hazy dreamy ambient, washed-out reverb piano, soft tape hiss, warm pads, faded childhood memories "
               "of summer, 70 BPM", 120),
    "storm": ("tense cinematic ambient, pulsing low strings, rumbling taiko-like percussion, rising tension, "
              "an approaching typhoon at sea at night, 90 BPM", 100),
    "morning": ("gentle morning ambient, soft acoustic guitar harmonics, airy pads, light chimes, calm and fresh "
                "summer morning in a seaside village, 72 BPM", 110),
}

sa_sfx = {
    # 環境音（ループ用）
    "amb_waves": ("gentle ocean waves rolling onto a sandy beach, calm and steady, wide outdoor recording", 40),
    "amb_cicadas": ("loud Japanese cicadas chirping in summer trees, continuous, outdoor field recording", 40),
    "amb_wind": ("steady sea wind blowing across a high cliff, soft gusts, wide outdoor recording", 40),
    "amb_rain": ("steady summer rain falling on a tiled roof and garden, soft and continuous, recorded indoors near a window", 40),
    "amb_night_insects": ("quiet summer night, crickets and bell crickets chirping in grass, distant calm sea, peaceful", 40),
    "amb_crowd": ("lively Japanese summer festival crowd, people chatting and laughing, distant drums, outdoor at night", 40),
    "amb_storm": ("violent typhoon storm, heavy rain and howling wind, crashing waves against rocks, outdoor", 40),
    # 効果音
    "se_ferry_horn": ("a ferry ship horn blowing one long deep blast across the sea, distant echo", 5),
    "se_door_slide": ("an old wooden Japanese sliding door opening, rattling in its track, close recording", 2),
    "se_footsteps": ("calm footsteps walking on a wooden floor, several steps, close recording", 4),
    "se_running": ("fast running footsteps on an asphalt road, getting further away", 4),
    "se_bicycle_bell": ("a bicycle bell ringing twice, bright metallic ring, close recording", 2),
    "se_phone": ("a smartphone vibrating on a wooden table, two short buzzes", 3),
    "se_splash": ("a splash of water as someone steps into the sea, small waves, close recording", 3),
    "se_dive": ("a person diving into the sea with a big splash, then bubbles", 3),
    "se_radio_static": ("old radio tuning static noise, crackling and hissing, then settling", 4),
    "se_fireworks": ("a firework launching with a whistle and exploding in the sky, crackling sparkles, distant echo", 6),
    "se_thunder": ("a loud thunder crack followed by a long rolling rumble", 6),
    "se_heartbeat": ("a slow heavy heartbeat, deep low thumps, four beats", 4),
    "se_wind_chime": ("a Japanese glass wind chime furin tinkling gently in a soft breeze", 4),
    "se_shrine_bell": ("a Japanese shrine bell suzu shaken, rattling jingling sound, then two hand claps", 4),
    "se_paper": ("rustling paper postcards being picked up and shuffled, close recording", 2),
    "se_knock": ("knocking three times on a wooden door, close recording", 2),
    "se_generator": ("a gasoline generator engine pull start, sputtering then running steadily", 6),
    "se_lamp_on": ("a heavy electrical switch clunk, then a rising electric hum of a large lamp powering on, mechanical rotation", 5),
    "se_cassette": ("a cassette tape inserted into a tape deck, click of the play button, tape hiss starts", 2),
    "se_bubbles": ("underwater bubbles rising, muffled underwater ambience", 4),
    "se_sparkle": ("magical shimmering sparkle sound, soft glittering chimes fading away into air", 4),
}

jobs = []
for k, (p, bpm, key, ts, dur) in ace_bgm.items():
    jobs.append({"name": f"bgm_{k}", "task": "music.generate", "model": ACE,
                 "params": {"prompt": p, "bpm": bpm, "keyscale": key, "timesignature": ts, "duration": dur, "seed": 42},
                 "out": f"{OUT}/bgm_{k}.wav"})
for k, (p, dur) in sa_bgm.items():
    jobs.append({"name": f"bgm_{k}", "task": "music.generate", "model": SA,
                 "params": {"prompt": f"TrackType: Music, VocalType: Instrumental, {p}", "duration": dur, "seed": 42},
                 "out": f"{OUT}/bgm_{k}.wav"})
for k, (p, dur) in sa_sfx.items():
    jobs.append({"name": k, "task": "music.generate", "model": SA,
                 "params": {"prompt": f"TrackType: SFX, {p}", "duration": dur, "seed": 7,
                            "quality_check": not k.startswith("se_")},
                 "out": f"{OUT}/{k}.wav"})
# 番組のジングル（短い曲）
jobs.append({"name": "se_radio_jingle", "task": "music.generate", "model": SA,
             "params": {"prompt": "TrackType: Music, VocalType: Instrumental, short bright radio station jingle, "
                                  "soft chimes and warm electric piano, a gentle rising four-note melody, friendly, 100 BPM",
                        "duration": 6, "seed": 7, "quality_check": False},
             "out": f"{OUT}/se_radio_jingle.wav"})
# ボーカル曲（候補を2つずつ）
for i in range(2):
    jobs.append({"name": f"song_op_{i}", "task": "music.generate", "model": ACE,
                 "params": {"prompt": "Japanese anime opening J-pop, bright clear female vocal, piano and acoustic guitar intro, "
                                      "full band with drums, bass and strings in the chorus, nostalgic and hopeful summer, "
                                      "emotional and uplifting, polished production",
                            "lyrics": OP_LYRICS, "bpm": 140, "keyscale": "D major", "timesignature": 4,
                            "duration": 105, "seed": 100 + i},
                 "out": f"{OUT}/song_op_{i}.wav"})
    jobs.append({"name": f"song_ed_{i}", "task": "music.generate", "model": ACE,
                 "params": {"prompt": "Japanese emotional ballad, soft gentle female vocal, music box and piano intro, "
                                      "warm string orchestra, slowly building, tender and tearful, a lullaby-like melody, "
                                      "ending theme of a visual novel",
                            "lyrics": ED_LYRICS, "bpm": 74, "keyscale": "G major", "timesignature": 4,
                            "duration": 230, "seed": 200 + i},
                 "out": f"{OUT}/song_ed_{i}.wav"})

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    run_jobs(jobs, workers=3)
