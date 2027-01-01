"""Generate every voice line and sound effect with ElevenLabs (cached in build/audio).
Auth: needs an xi-api-key header; set ELEVENLABS_API_KEY (or let a proxy inject it)."""
import json, os, subprocess, sys, pathlib
OUT = pathlib.Path(__file__).resolve().parents[1] / "build/audio"; OUT.mkdir(parents=True, exist_ok=True)
KEY = os.environ.get("ELEVENLABS_API_KEY", "proxy-injected")
SURVEYOR, MOTHER, CHILD, PRESENTER = ("EXAVITQu4vr4xnSDxMaL", "XrExE9yKIg1WjnnlVkGX",
                                      "jBpfuIE2acCO8z3wKNLl", "onwK4e9ZLuTAKqWW03F9")
LINES = {
 # --- 1. SUB-LEVEL TWO
 "a1": (SURVEYOR, "[casual, a little tired] Okay, um... building survey, sub-level two. It's two fourteen a.m."),
 "a2": (SURVEYOR, "[casual] Corridor's empty. Counting doors."),
 "a3": (SURVEYOR, "[muttering] One... two... three..."),
 "b1": (SURVEYOR, "[casual, a little tired] Okay, um... building survey, sub-level two. Corridor's empty."),
 "b2": (SURVEYOR, "[muttering] Counting doors. One... two..."),
 "b3": (SURVEYOR, "[puzzled] ...Did I already do this?"),
 "c1": (SURVEYOR, "[uneasy] Huh. Somebody's written on the wall."),
 "c2": (SURVEYOR, "[whispering, frightened] That's... that's my handwriting."),
 "d1": (SURVEYOR, "[nervous laugh] Okay. Okay. It's fine. There's nothing down here."),
 "d2": (SURVEYOR, "[flat, calm, relaxed] Corridor's empty."),
 "e1": (SURVEYOR, "[whispering, crying] If you find this tape... count the people in the shot. I only ever count me."),
 "e2": (SURVEYOR, "[whispering, terrified] The camera says I've been down here for nine days."),
 "f1": (SURVEYOR, "[casual, a little tired] Okay, um... building survey, sub-level two. It's two fourteen a.m."),
 "f2": (SURVEYOR, "[casual] Corridor's empty."),
 # --- 2. SET FOR FOUR
 "m1": (MOTHER, "[soft, composed] There are three of us. There have always been three of us."),
 "m2": (MOTHER, "[quiet, puzzled] I don't know why we own four chairs."),
 "m3": (MOTHER, "[quiet] There are pencil marks on the kitchen door frame. Somebody was growing."),
 "m4": (MOTHER, "[unsettled] There's a name beside them. I have read it eleven times today. I couldn't tell you what it says."),
 "m5": (MOTHER, "[soft] In the photograph, my hand is resting on nothing. I look so happy."),
 "k1": (CHILD, "[small, scared little girl] Mom? ... I'm in my chair."),
 "m6": (MOTHER, "[calm] Sometimes, at dinner, the chair moves. Old houses do that."),
 "k2": (CHILD, "[little girl whispering, scared] Mommy... it says you can't hear me any more."),
 "m7": (MOTHER, "[soft, composed] There are two of us. There have always been two of us."),
 "m8": (MOTHER, "[hollow, whispering] There is one of me."),
 # --- 3. NOTHING TO WORRY ABOUT
 "p1": (PRESENTER, "[cheerful 1970s public information film narrator] Hello! Have you ever walked into a room, and forgotten why?"),
 "p2": (PRESENTER, "[cheerful] This is perfectly normal. You went in to get away from something. And now you've forgotten it! Well done."),
 "p3": (PRESENTER, "[cheerful] Let's play a game. How many people are in this picture?"),
 "p4": (PRESENTER, "[delighted] Did you say four? Very good!"),
 "p5": (PRESENTER, "[quieter, still pleasant] Count again. ... Did you say four? Good. It prefers four."),
 "p6": (PRESENTER, "[cheerful] Remember the three rules! Don't remark on it. Don't describe it. And never, ever, wave back."),
 "p7": (PRESENTER, "[pleasant] This film is one minute long. You have been watching it for six hours."),
 "p8": (PRESENTER, "[gentle, slow, low] If there is somebody standing behind you, this is perfectly normal."),
 "p9": (PRESENTER, "[very quiet, slow] Go on. Turn around. ... There. You've already forgotten."),
 "p10": (PRESENTER, "[cheerful 1970s public information film narrator] Hello! Have you ever walked into a room, and"),
}
FX = {
 "drone": ("deep ominous basement ventilation drone, distant pipes, horror ambience, loopable", 20),
 "steps": ("slow footsteps of one person in boots on concrete in an empty basement corridor, echo", 12),
 "breath": ("wet slow inhuman breathing very close to microphone, horror creature", 8),
 "glitch": ("VHS tape glitch, static burst and tracking noise", 1.5),
 "creak": ("bones cracking and joints slowly popping, creature unfolding, horror", 5),
 "drag": ("heavy slow bare feet dragging across concrete floor, horror", 7),
 "sting": ("sudden low horror impact boom with dissonant metallic tail", 4),
 "tape": ("camcorder tape motor whirr and hiss, steady", 12),
 "room": ("quiet dining room at night, slow ticking clock, faint rain on window", 20),
 "strings": ("slow sorrowful dissonant cello and low strings drone, film score, dread building", 22),
 "scrape": ("wooden dining chair scraping slowly across wooden floor, single, quiet room", 3),
 "plate": ("ceramic plate set down gently on wooden table, single", 1),
 "click": ("old lamp switch click, single", 0.6),
 "muzak": ("cheerful 1970s educational film library music, vibraphone, flute and light drums, upbeat", 22),
 "muzak_low": ("cheerful vibraphone tune slowed down, warped and detuned, sinister, decaying tape", 22),
 "projector": ("16mm film projector running, steady mechanical clatter", 15),
}
def call(url, body, dst):
    if dst.exists(): return
    tmp = dst.with_suffix(".part")
    r = subprocess.run(["curl","-s","-m","180","-X","POST","https://api.elevenlabs.io/v1/"+url,"-H","content-type: application/json",
        "-H","xi-api-key: "+KEY,"-d",json.dumps(body),"-o",str(tmp),"-w","%{http_code}"],capture_output=True,text=True)
    if r.stdout != "200":
        print("FAIL", dst.name, r.stdout, tmp.read_text(errors="ignore")[:300] if tmp.exists() else ""); return
    tmp.rename(dst)
for k,(v,t) in LINES.items():
    call(f"text-to-speech/{v}", {"text":t,"model_id":"eleven_v3","voice_settings":{"stability":0.5}}, OUT/f"{k}.mp3")
for k,(t,d) in FX.items():
    call("sound-generation", {"text":t,"duration_seconds":d,"prompt_influence":0.5}, OUT/f"fx_{k}.mp3")
dur = {p.stem: float(subprocess.check_output(["ffprobe","-v","0","-show_entries","format=duration","-of","csv=p=0",str(p)]))
       for p in sorted(OUT.glob("*.mp3"))}
(OUT/"durations.json").write_text(json.dumps(dur, indent=1)); print(dur)
