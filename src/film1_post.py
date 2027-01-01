"""SUB-LEVEL TWO - post: VHS look, camcorder display, tape glitches, sound mix, encode."""
import sys, subprocess, pathlib, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, sosfilt, fftconvolve
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import film1_edit as E
ROOT = pathlib.Path(__file__).resolve().parents[1]; B = ROOT / "build"; F = E.FPS; W, H = 960, 720; SR = 44100
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
f30, f22, f54 = [ImageFont.truetype(MONO, s) for s in (34, 26, 50)]
GL = .45                     # seconds of static between recordings
TITLE, CARD, END = 4.0, 4.2, 6.0
SCHED, t = {}, TITLE
for n, d in E.SHOTS: SCHED[n] = t; t += round(d * F) / F + GL
T_END = t; TOTAL = T_END + CARD + END

def osd(img, name, lt):
    d = ImageDraw.Draw(img); day, h, m, s = E.STAMP[name]
    sec = h * 3600 + m * 60 + s + int(lt); h, m, s = sec // 3600, sec // 60 % 60, sec % 60
    c = (232, 232, 222)
    if int(lt * 1.5) % 2 == 0: d.ellipse((58, 53, 80, 75), fill=(210, 30, 25))
    d.text((92, 44), "REC", font=f30, fill=c); d.text((58, 612), day, font=f30, fill=c)
    d.text((58, 650), f"AM {h}:{m:02d}:{s:02d}", font=f30, fill=c)
    lvl = {"a": 4, "b": 3, "c": 2, "d": 2, "e": 0, "f": 4}[name]; x = 838
    d.rectangle((x, 50, x + 58, 76), outline=c, width=3); d.rectangle((x + 58, 57, x + 63, 69), fill=c)
    if lvl or int(lt * 2) % 2:
        for i in range(max(lvl, 1)): d.rectangle((x + 6 + i * 12, 56, x + 14 + i * 12, 70), fill=c)

def vhs(a, k, rng, burst=0.0):
    """a: float HxWx3 0..1. Soft luma, smeared and shifted chroma, line jitter, noise, head-switch tear."""
    y = a @ np.array([.299, .587, .114]); cb, cr = a[..., 2] - y, a[..., 0] - y
    y = gaussian_filter1d(y, 1.3, axis=1); y = y + .45 * (y - gaussian_filter1d(y, 3.5, axis=1))
    cb = np.roll(gaussian_filter1d(cb, 9, axis=1), 6, 1); cr = np.roll(gaussian_filter1d(cr, 9, axis=1), 7, 1)
    r = y + cr; b = y + cb; g = (y - .299 * r - .114 * b) / .587; a = np.stack([r, g, b], -1)
    sh = gaussian_filter1d(rng.normal(0, 1, H), 2) * (1.0 + 60 * burst)
    sh += burst * 90 * np.sin(np.arange(H) / 37 + k)
    sh[-16:] += np.linspace(5, 46, 16) + rng.normal(0, 3, 16)
    a = a[np.arange(H)[:, None], (np.arange(W)[None] + sh.astype(int)[:, None]) % W]
    n = gaussian_filter1d(rng.normal(0, 1, (H // 2, W)), 1.2, axis=1).repeat(2, 0)
    a = a + (n * (.030 + .5 * burst))[..., None] + .018
    for _ in range(rng.poisson(.5 + 40 * burst)):      # dropouts
        yy, xx, ln = rng.integers(0, H - 3), rng.integers(0, W - 60), rng.integers(20, 200); a[yy:yy + 2, xx:xx + ln] += .5
    roll = (k * 3.1) % (H + 260) - 130                    # slow tracking band
    a *= (1 + .07 * np.exp(-((np.arange(H) - roll) / 34) ** 2))[:, None, None]
    a *= np.where(np.arange(H) % 2, .955, 1)[:, None, None]
    return (np.clip(a, 0, 1) * 255).astype(np.uint8)

def card(lines, a=1.0):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for txt, font, y in lines: d.text((W / 2, y), txt, font=font, fill=tuple(int(v * a) for v in (215, 215, 205)), anchor="mm")
    return np.asarray(im) / 255.

def video(dst):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(F), "-i", "-",
        "-c:v", "libx264", "-crf", "26", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30", str(dst)], stdin=subprocess.PIPE)
    k = 0
    def put(a, burst=0.0):
        nonlocal k; p.stdin.write(vhs(a, k, np.random.default_rng(k), burst).tobytes()); k += 1
    blank = np.zeros((H, W, 3))
    for i in range(round(TITLE * F)):
        q = i / F
        put(card([("SUB-LEVEL TWO", f54, 330), ("recovered tape", f22, 395)], min(1, q / .8)) if q < TITLE - .5 else blank, .5 if q > TITLE - .3 else 0)
    for name, _ in E.SHOTS:
        fs = sorted((B / "f1").glob(name + "_*.jpg")); last = None
        for i, fp in enumerate(fs):
            im = Image.open(fp).convert("RGB").resize((W, H), Image.BICUBIC)
            osd(im, name, i / F); last = np.asarray(im) / 255.
            bst = .35 if i < 3 else 0
            if name == "d" and 0 <= i / F - E.D_TURN < .25: bst = .25
            if name == "e" and i / F % 3.1 < .12: bst = .15
            put(last, bst)
        for i in range(round(GL * F)): put(last * .5 if name != "f" else blank, 1.0 if name != "f" else .3)
    for i in range(round(CARD * F)):
        put(card([("PEOPLE COUNTED BY OPERATOR:  1", f22, 320), ("PEOPLE PRESENT ON TAPE:  3", f22, 370)], min(1, i / F / .6)))
    for i in range(round(END * F)):
        put(card([("SUB-LEVEL TWO", f30, 290), ("an original short about antimemes", f22, 345),
                  ("picture: Blender    voice and sound: ElevenLabs", f22, 420)], min(1, i / F / .6, (END - i / F) / .8)))
    p.stdin.close(); assert p.wait() == 0
    return k / F

def load(n):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(B / "audio" / f"{n}.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    x = np.frombuffer(raw, np.float32).astype(float); return x / (np.abs(x).max() + 1e-9)

def mix():
    N = int(TOTAL * SR) + SR; vo, fx = np.zeros(N), np.zeros(N); rng = np.random.default_rng(1)
    def add(bus, x, t, g=1.0, fi=.01, fo=.05):
        x = x * g; a, b = int(fi * SR), int(fo * SR); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b)
        i = int(t * SR); x = x[:N - i]; bus[i:i + len(x)] += x
    def loop(n, d):
        x = load(n); o = int(.5 * SR); r = np.linspace(0, 1, o); out = x.copy()
        while len(out) < d * SR:
            y = x.copy(); y[:o] = y[:o] * r + out[-o:] * (1 - r); out = np.concatenate([out[:-o], y])
        return out[:int(d * SR)]
    S, D = SCHED, E.D; dur = dict(E.SHOTS)
    v = lambda n, t, g=.8: add(vo, load(n), t, g)
    t = S["a"] + .8; v("a1", t); t += D["a1"] + .4; v("a2", t); t += D["a2"] + .5; v("a3", t)
    t = S["b"] + .6; v("b1", t); t += D["b1"] + .3; v("b2", t); v("b3", S["b"] + dur["b"] - D["b3"] - .8)
    v("c1", S["c"] + 1.0); v("c2", S["c"] + 1.0 + D["c1"] + 1.6)
    v("d1", S["d"] + .5); v("d2", S["d"] + E.D_TURN + 2.6)
    v("e1", S["e"] + .8); v("e2", S["e"] + .8 + D["e1"] + .8)
    v("f1", S["f"] + .7); v("f2", S["f"] + .7 + D["f1"] + .5)
    for n, g in (("a", .16), ("b", .2), ("c", .2), ("d", .24), ("e", .3), ("f", .2)):
        add(fx, loop("fx_drone", dur[n]), S[n], g, .1, .05); add(fx, loop("fx_tape", dur[n]), S[n], .05, .02, .02)
    for n, d in (("a", dur["a"]), ("b", dur["b"] - 1.5), ("c", 3), ("f", dur["f"])): add(fx, loop("fx_steps", d), S[n], .2, .2, .3)
    for n in S: add(fx, load("fx_glitch")[:int((GL + .25) * SR)], S[n] - GL, .5)
    add(fx, load("fx_creak"), S["b"] + 9.5, .16, .4, .5)
    add(fx, load("fx_breath"), S["c"] + 4.5, .12, 1.5, .1)
    add(fx, load("fx_sting"), S["d"] + E.D_TURN + .35, .75)
    add(fx, loop("fx_breath", dur["d"] - E.D_TURN - .5), S["d"] + E.D_TURN + .5, .5, .5, .03)
    add(fx, load("fx_creak"), S["d"] + E.D_TURN + 2.4, .45)
    add(fx, loop("fx_drag", dur["e"] - 3.5), S["e"] + 3.5, .42, 3, .03)
    add(fx, load("fx_breath"), S["e"] + dur["e"] - 5, .5, 3, .03)
    add(fx, load("fx_sting"), T_END + .1, .3)
    add(fx, loop("fx_drone", CARD + END), T_END, .12, .5, 3)
    ir = rng.normal(0, 1, int(.9 * SR)) * np.exp(-np.arange(int(.9 * SR)) / (.17 * SR)); ir /= np.sqrt((ir ** 2).sum())
    wet = fftconvolve(vo, ir)[:N]
    vo = sosfilt(butter(2, [140, 6500], "band", fs=SR, output="sos"), vo + .22 * wet)   # camcorder microphone
    fx = sosfilt(butter(2, 9000, "low", fs=SR, output="sos"), fx)
    out = np.tanh(1.25 * (vo + fx) + .0025 * rng.normal(0, 1, N)); out = out / np.abs(out).max() * .9
    out[int(T_END * SR) - int(GL * SR):int(T_END * SR)] *= .1
    return out[:int(TOTAL * SR)]

if __name__ == "__main__":
    import soundfile as sf
    sf.write(B / "mix.wav", mix(), SR)
    if "--audio" not in sys.argv:
        n = video(B / "f1_silent.mp4"); print("video", n, "planned", TOTAL)
        (ROOT / "films").mkdir(exist_ok=True)
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", str(B / "f1_silent.mp4"), "-i", str(B / "mix.wav"), "-c:v", "copy",
            "-af", "loudnorm=I=-17:TP=-1.5:LRA=14", "-ar", "44100", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(ROOT / "films/sub-level-two.mp4")])
