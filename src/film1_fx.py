"""Sound effects for SUB-LEVEL TWO via ElevenLabs (cached in build/audio)."""
import json, os, pathlib, subprocess
OUT = pathlib.Path(__file__).resolve().parents[1] / "build/audio"; OUT.mkdir(parents=True, exist_ok=True)
KEY = os.environ.get("ELEVENLABS_API_KEY", "proxy-injected")
FX = {
 "drone": ("deep ominous basement ventilation drone, distant pipes, horror ambience, loopable", 20),
 "steps": ("slow footsteps of one person in boots on concrete in an empty basement corridor, echo", 12),
 "breath": ("wet slow inhuman breathing very close to microphone, horror creature", 8),
 "glitch": ("VHS tape glitch, static burst and tracking noise", 1.5),
 "creak": ("bones cracking and joints slowly popping, creature unfolding, horror", 5),
 "drag": ("heavy slow bare feet dragging across concrete floor, horror", 7),
 "sting": ("sudden low horror impact boom with dissonant metallic tail", 4),
 "tape": ("camcorder tape motor whirr and hiss, steady", 12),
}
for k, (t, d) in FX.items():
    dst = OUT / f"fx_{k}.mp3"
    if dst.exists(): continue
    r = subprocess.run(["curl", "-s", "-m", "120", "-X", "POST", "https://api.elevenlabs.io/v1/sound-generation",
        "-H", "content-type: application/json", "-H", "xi-api-key: " + KEY,
        "-d", json.dumps({"text": t, "duration_seconds": d, "prompt_influence": .5})], capture_output=True)
    if r.stdout[:3] == b"ID3": dst.write_bytes(r.stdout); print("ok", k, flush=True)
    else: print("FAIL", k, r.stdout[:300])
