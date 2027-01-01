"""SUB-LEVEL TWO - found footage. Usage: film1_render.py [--test]"""
import sys, math, random, json; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import *
import film1_edit as E
FPS = E.FPS; TEST = "--test" in sys.argv
s = reset(512, 384, FPS, 10, exposure=.5)
W, H, L = 2.3, 2.55, 26
random.seed(4)
plaster = mat("plaster", (.50, .50, .42), (.20, .19, .14), 1.3, .85, .35)
lower = mat("lower", (.12, .20, .17), (.05, .07, .06), 2.2, .5, .25)
floor = mat("floor", (.22, .21, .19), (.07, .07, .065), 1.6, .35, .15)
ceil = mat("ceil", (.36, .35, .31), (.15, .13, .10), 1.1, .9, .3)
door = mat("door", (.20, .16, .12), (.10, .07, .05), 3, .45, .15, stretch=(6, 6, .6))
metal = mat("metal", (.35, .34, .32), (.20, .11, .06), 5, .4, .2, metal=.8)
pipe = mat("pipe", (.30, .27, .24), (.16, .08, .05), 6, .5, .3, metal=.4)
paper = mat("paper", (.65, .62, .52)); ink = mat("ink", (.012, .01, .01), rough=.6)
pale = mat("pale", (.34, .31, .29), (.13, .10, .10), 5, .45, .4)          # face: candle-wax grey
ash = mat("ash", (.085, .075, .075), (.018, .016, .018), 6, .38, .6, spec=.6)  # body: wet charcoal
box("floor", (W, L, .1), (0, L / 2, -.05), floor); box("ceil", (W, L, .1), (0, L / 2, H + .05), ceil)
for x in (-1, 1):
    box("wall", (.1, L, H - 1.1), (x * (W / 2 + .05), L / 2, 1.1 + (H - 1.1) / 2), plaster)
    box("dado", (.13, L, 1.1), (x * (W / 2 + .05), L / 2, .55), lower)
    box("rail", (.03, L, .04), (x * (W / 2 - .02), L / 2, 1.11), metal)
box("end", (W, .1, H), (0, L, H / 2), plaster); box("start", (W, .1, H), (0, -.05, H / 2), plaster)
DOORS = [(-1, 4.2), (1, 6.6), (-1, 9.5), (1, 12.4), (-1, 15.5), (1, 18.5)]
for i, (x, y) in enumerate(DOORS):
    X = x * W / 2
    box("frame", (.10, 1.10, 2.16), (X, y, 1.08), metal, bevel=.01)
    box("door", (.13, .92, 2.04), (X, y, 1.02), door, bevel=.008)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.035, location=(X - x * .11, y + .36, 1.0)); bpy.context.object.data.materials.append(metal)
    box("plate", (.012, .22, .11), (X - x * .072, y, 1.62), paper)
    text(f"B2-{i+1:02d}", (X - x * .080, y + x * .085, 1.59), (math.pi / 2, 0, -x * math.pi / 2), .075, ink)
for x, z, r in ((-.85, 2.38, .07), (-.66, 2.43, .045), (.9, 2.40, .055)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=L, location=(x, L / 2, z), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(pipe)
    for k in range(9): box("br", (r * 2.5, .05, r * 2.5), (x, 1.5 + k * 3, z), metal)
for k in range(5): box("tube", (.16, 1.2, .07), (.1, 3 + k * 5, H - .04), paper)
for k in range(26):   # litter
    a = random.choice((-1, 1)); box("lit", (random.uniform(.05, .22), random.uniform(.05, .28), .004), (a * random.uniform(.35, 1.05), random.uniform(1, 22), .004), paper, (0, 0, random.uniform(0, 3)))
# The wall she has written on, left side between doors 3 and 5
WY = 12.3; fx = -W / 2 + .004
WRITING = []
# single-stroke letters on a 1x1 grid, drawn with a shaky hand
S = {"D": [[(0,0),(0,1),(.5,.9),(.7,.5),(.5,.1),(0,0)]], "O": [[(.35,1),(.02,.7),(.05,.2),(.4,0),(.7,.3),(.65,.8),(.3,1)]],
     "N": [[(0,0),(0,1),(.6,0),(.62,1)]], "'": [[(.1,1),(.05,.75)]], "T": [[(0,1),(.7,.97)],[(.35,1),(.33,0)]],
     "S": [[(.6,.9),(.3,1),(.05,.78),(.3,.52),(.6,.28),(.35,0),(0,.1)]], "A": [[(0,0),(.35,1),(.68,0)],[(.14,.4),(.56,.38)]],
     "Y": [[(0,1),(.33,.5)],[(.68,1),(.2,0)]], "I": [[(.1,1),(.1,0)]], "E": [[(.55,1),(0,.98),(0,0),(.6,.02)],[(0,.5),(.45,.52)]],
     "M": [[(0,0),(.05,1),(.38,.35),(.7,1),(.76,0)]], "P": [[(0,0),(0,1),(.5,.92),(.52,.6),(0,.48)]],
     "L": [[(0,1),(0,0),(.55,.02)]], "K": [[(0,1),(0,0)],[(.55,1),(0,.45),(.6,0)]], "H": [[(0,1),(0,0)],[(.6,1),(.6,0)],[(0,.5),(.6,.52)]]}
def stroke(pts, w):
    c = bpy.data.curves.new("st", "CURVE"); c.dimensions = "3D"; c.bevel_depth = w; c.bevel_resolution = 1
    sp = c.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for q, (y, z) in zip(sp.points, pts): q.co = (fx, y, z, 1); q.radius = random.uniform(.6, 1.35)
    c.materials.append(ink); o = bpy.data.objects.new("st", c); bpy.context.collection.objects.link(o); WRITING.append(o)
def scrawl(txt, y, z, size):
    for ch in txt:
        if ch != " ":
            k = size * random.uniform(.86, 1.14); dz = random.uniform(-.03, .03)
            for ln in S[ch]:
                P = []
                for (u0, v0), (u1, v1) in zip(ln, ln[1:]):
                    P += [(u0 + (u1 - u0) * i / 4, v0 + (v1 - v0) * i / 4) for i in range(4)]
                P.append(ln[-1])
                for rep in range(2):    # gone over twice
                    stroke([(y + (u + v * .12 + random.uniform(-.03, .03)) * k, z + dz + (v + random.uniform(-.03, .03)) * k) for u, v in P], size * .028)
        y += size * (.42 if ch in "I' " else .88)
scrawl("DON'T SAY", WY - .85, 1.78, .23); scrawl("IT'S EMPTY", WY - .88, 1.43, .23); scrawl("IT LIKES THAT", WY - .42, 1.25, .11)
for g in range(22):
    gy = WY - 1.15 + (g % 11) * .215; gz = 2.13 + (g // 11) * .15
    for k in range(3 if g == 21 else 5):
        j = lambda: random.uniform(-.012, .012)
        if k < 4: stroke([(gy + k * .032 + j(), gz - .055 + j()), (gy + k * .032 + j(), gz + .055 + j())], .004)
        else: stroke([(gy - .03, gz - .04 + j()), (gy + .13, gz + .04 + j())], .004)
T1 = tall_one(ash, pale); T2 = tall_one(ash, pale, stoop=.36, hand_l=(.42, -.2, .55)); HIDE = (0, 80, 0)
cam = camera(26); cam.data.sensor_width = 32
lamp = light("SPOT", (.07, .09, 0), 190, (1, .93, .80), .03, parent=cam, spot_size=1.25, spot_blend=.85)
fill = light("POINT", (0, 0, .1), 1.3, (.8, .9, 1), .2, parent=cam)

def pose(shot, t, d):
    """Camera position / target / roll and creature placement for local time t of d."""
    for o in WRITING: o.hide_render = shot in "ab"
    T1.location = T2.location = HIDE; T1.rotation_euler = T2.rotation_euler = (0, 0, 0); T1.scale = (1, 1, 1)
    hh = lambda a, sd: wob(t, sd) * a
    step = abs(math.sin(t * 4.2)) * .025; roll = hh(.035, 3)
    if shot in ("a", "f"):
        y = .8 + t * (.50 if shot == "a" else .30); px = hh(.07, 1)
        g = smooth((t - 6.5) / 1.2) - smooth((t - 8.3) / 1.2) if shot == "a" else 0
        g2 = smooth((t - 9.3) / 1.0) - smooth((t - 11.0) / 1.2) if shot == "a" else 0
        tgt = (-1.6 * g + 1.6 * g2 + hh(.35, 5), y + 6 - 2.5 * (g + g2), 1.35 + hh(.22, 7))
        T1.location = (.35, 20.5 if shot == "a" else 10.0, 0)
        if shot == "f": T2.location = (-.55, 8.9, 0); T2.rotation_euler = (0, 0, .12); T2.scale = (.70, .70, .70)
    elif shot == "b":
        y = 1.2 + 7.55 * min(1, t / (d - 1.5)); px = hh(.08, 2); g = smooth((t - 4.2) / 1) - smooth((t - 6.2) / 1)
        T1.location = (.62, 11.0, 0); T1.rotation_euler = (0, 0, -.25)
        tgt = (-1.5 * g + hh(.3, 6), y + 5 - 2 * g, 1.45 + hh(.2, 8))
        e = smooth((t - d + 3.2) / 1.6); tgt = lerp(tgt, (.55, 11, 2.0), e)
    elif shot == "c":
        y = 11.0 + .9 * smooth(t / 3); px = .30 + .5 * smooth(t / 3) + hh(.05, 3)
        k = smooth((t - 1.0) / 1.6); up = smooth((t - 4.2) / 1.5)
        tgt = lerp((hh(.3, 4), y + 5, 1.3), (-W / 2, WY - .02 + hh(.06, 5), 1.72 + .08 * up + hh(.06, 6)), k); step *= .2
    elif shot == "d":
        y = 12.3; px = hh(.05, 4); step *= .1
        tu = smooth((t - E.D_TURN) / .75)            # whip round to look back up the corridor
        a = math.pi / 2 - math.pi * tu
        tgt = (px + math.cos(a) * 4, y + math.sin(a) * 4, 1.40 + .62 * smooth((t - E.D_TURN - .5) / 1.3) + hh(.06, 6))
        lean = smooth((t - E.D_TURN - 3.2) / 3.0); T1.location = (-.02, y - 1.35 + .50 * lean, -.52 - .12 * lean); T1.rotation_euler = (0, 0, math.pi)
        hd = bpy.data.objects[T1["head"]]; hd.rotation_euler = (.28, .06 + .34 * smooth((t - E.D_TURN - 2.2) / 2.6), 0)
    elif shot == "e":
        y = 6; px = .2; cam.location = (.45, 6, .12)
        look(cam, (.05, 10, .55), 1.32 + .004 * math.sin(t * 9))
        k = smooth((t - 4.0) / (d - 4.2)); T1.location = (-.32, 12.5 - 5.2 * k, .012 * abs(math.sin(t * 2)))
        T1.rotation_euler = (0, .03 * math.sin(t * 2), .05 * math.sin(t * 1.3)); lamp.data.energy = 120 * (1 if (t * 7) % 9 > .8 else .35); return
    lamp.data.energy = 190 * (1 - .5 * (shot == "b" and 3.2 < t < 3.35)) * (.42 if shot == "c" else (.5 - .36 * smooth((t - E.D_TURN - 3.2) / 3.0) * 1) if shot == "d" else 1)
    cam.location = (px, y, 1.56 + step + hh(.03, 9)); look(cam, tgt, roll)
    if shot != "d": bpy.data.objects[T1["head"]].rotation_euler = (.28, .16, 0)

out = ROOT / ("build/test1" if TEST else "build/f1"); out.mkdir(parents=True, exist_ok=True)
import time; t0 = time.time()
ONLY = [a for a in sys.argv[1:] if not a.startswith("-")]
for name, d in E.SHOTS:
    if ONLY and name not in ONLY: continue
    n = round(d * FPS)
    fr = [int(n * q) for q in ((.25, .6, .93) if TEST else ())] or range(n)
    for i in fr:
        p = out / f"{name}_{i:04d}.jpg"
        if p.exists() and not TEST: continue
        pose(name, i / FPS, d); s.cycles.seed = i; s.render.filepath = str(p); bpy.ops.render.render(write_still=True)
    print("SHOT", name, n, round(time.time() - t0), flush=True)
