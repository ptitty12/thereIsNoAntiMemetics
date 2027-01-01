"""Edit list for SUB-LEVEL TWO. Shot lengths derive from the recorded line lengths."""
import pathlib, subprocess
AUD = pathlib.Path(__file__).resolve().parents[1] / "build/audio"
D = {p.stem: float(subprocess.check_output(["ffprobe", "-v", "0", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]))
     for p in AUD.glob("[a-f][0-9].mp3")}
FPS = 15
D_TURN = D["d1"] + 1.2
SHOTS = [("a", max(12.5, D["a1"] + D["a2"] + D["a3"] + 3)), ("b", D["b1"] + D["b2"] + D["b3"] + 4.5),
         ("c", D["c1"] + D["c2"] + 4.5), ("d", D_TURN + D["d2"] + 5.5),
         ("e", D["e1"] + D["e2"] + 4.0), ("f", D["f1"] + D["f2"] + 3.2)]
STAMP = {"a": ("MAR 03", 2, 14, 5), "b": ("MAR 03", 2, 31, 40), "c": ("MAR 05", 4, 7, 12),
         "d": ("MAR 05", 4, 9, 55), "e": ("MAR 12", 3, 33, 33), "f": ("MAR 12", 2, 14, 5)}
