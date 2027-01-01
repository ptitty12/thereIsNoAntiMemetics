"""Shared Blender helpers: scene reset, procedural materials, primitives, the tall figure."""
import bpy, math, random, pathlib
from mathutils import Vector
ROOT = pathlib.Path(__file__).resolve().parents[1]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def reset(w, h, fps, samples, exposure=0.0, world=(0, 0, 0)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils; addon_utils.enable("cycles")
    s = bpy.context.scene
    s.render.engine = "CYCLES"; s.cycles.device = "CPU"
    s.cycles.samples = samples; s.cycles.use_denoising = True
    s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = 0.05
    s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 2
    s.cycles.sample_clamp_indirect = 3; s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False
    s.render.use_persistent_data = True
    s.render.resolution_x, s.render.resolution_y, s.render.fps = w, h, fps
    s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 95
    s.view_settings.exposure = exposure
    wd = bpy.data.worlds.new("w"); s.world = wd; wd.use_nodes = True
    wd.node_tree.nodes["Background"].inputs[0].default_value = (*world, 1)
    return s

def mat(name, c1, c2=None, scale=4, rough=.8, bump=.2, metal=0, stretch=(1, 1, 1), spec=.3, detail=8, emit=None, sss=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Base Color"].default_value = (*c1, 1)
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (.05, .02, .01)
    if emit:
        b.inputs["Emission Color"].default_value = (*c1, 1); b.inputs["Emission Strength"].default_value = emit
    if c2:
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = stretch
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = .65
        r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .68
        r.color_ramp.elements[0].color = (*c2, 1); r.color_ramp.elements[1].color = (*c1, 1)
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .02
        L = nt.links.new
        L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], n.inputs["Vector"])
        L(n.outputs[0], r.inputs[0]); L(r.outputs[0], b.inputs["Base Color"])
        L(n.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
    return m

def box(name, size, loc, m, rot=(0, 0, 0), bevel=0, parent=None):
    """Box with real-size mesh (so object-space textures don't stretch)."""
    x, y, z = [s / 2 for s in size]
    v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2
    if parent: o.parent = parent
    return o

def lathe(name, prof, loc, m, seg=40, parent=None):
    """Surface of revolution from [(radius, z)...]."""
    v, f = [], []
    for r, z in prof:
        v += [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z) for i in range(seg)]
    for j in range(len(prof) - 1):
        for i in range(seg):
            k = (i + 1) % seg; f.append((j * seg + i, j * seg + k, (j + 1) * seg + k, (j + 1) * seg + i))
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m)
    me.polygons.foreach_set("use_smooth", [True] * len(f))
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o

def text(s, loc, rot, size, m, font=None, align="LEFT", extrude=0):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.size = size; c.align_x = align; c.extrude = extrude
    if font: c.font = bpy.data.fonts.load(font, check_existing=True)
    c.materials.append(m); o = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot; return o

def light(kind, loc, energy, color=(1, 1, 1), size=.3, rot=(0, 0, 0), parent=None, **kw):
    d = bpy.data.lights.new("l", kind); d.energy = energy; d.color = color
    if kind == "AREA": d.size = size
    else: d.shadow_soft_size = size
    for k, v in kw.items(): setattr(d, k, v)
    o = bpy.data.objects.new("l", d); bpy.context.collection.objects.link(o); o.location, o.rotation_euler = loc, rot
    if parent: o.parent = parent
    return o

def skin(name, joints, bones, m, sub=2):
    """Organic body from a stick skeleton: joints {name:(pos, radius)}, bones [(a,b)]."""
    names = list(joints); me = bpy.data.meshes.new(name)
    me.from_pydata([joints[n][0] for n in names], [(names.index(a), names.index(b)) for a, b in bones], [])
    me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    sk = o.modifiers.new("s", "SKIN"); sk.use_smooth_shade = True
    for i, n in enumerate(names):
        r = joints[n][1]; d = me.skin_vertices[0].data[i]
        d.radius = r if isinstance(r, tuple) else (r, r); d.use_root = (i == 0)
    sb = o.modifiers.new("ss", "SUBSURF"); sb.levels = sb.render_levels = sub
    return o

def tall_one(m, face, hand_l=(.50, -.08, .62), hand_r=(-.50, -.08, .62), stoop=.30, elbow_out=.16):
    """Original creature, 'the Unremarked': ~2.45 m, no face, an extra elbow in each arm,
    fingers too long. Faces -Y, feet at the origin. Returns a parent empty."""
    root = bpy.data.objects.new("tall", None); bpy.context.collection.objects.link(root)
    J = {"hip": ((0, 0, 1.22), (.13, .10)), "waist": ((0, .03, 1.42), (.085, .07)), "chest": ((0, 0, 1.75), (.16, .11)),
         "neck0": ((0, -stoop * .35, 2.0), (.08, .07)), "neck1": ((0, -stoop * .8, 2.14), .045)}
    B = [("hip", "waist"), ("waist", "chest"), ("chest", "neck0"), ("neck0", "neck1")]
    for s, S in ((1, "l"), (-1, "r")):
        h = Vector(hand_l if s > 0 else hand_r)
        sh = Vector((s * .23, -.03, 1.90)); d = h - sh
        e1 = sh + d * .33 + Vector((s * elbow_out, .10, 0)); e2 = sh + d * .68 + Vector((-s * .02, -.10, .03))
        for n, p, r, prev in (("sh", sh, .065, "neck0"), ("e1", e1, .034, "sh" + S), ("e2", e2, .03, "e1" + S), ("h", h, (.042, .022), "e2" + S)):
            J[n + S] = (tuple(p), r); B.append((prev, n + S))
        for i in range(4):
            a = (i - 1.5) * .024; dn = d.normalized()
            k1 = h + Vector((a * 1.3, -.02 + abs(a) * .2, 0)) + dn * .13; k2 = k1 + dn * .16 + Vector((a * .4, -.035, 0))
            J[f"f{i}{S}"] = (tuple(k1), .011); J[f"g{i}{S}"] = (tuple(k2), .006)
            B += [("h" + S, f"f{i}{S}"), (f"f{i}{S}", f"g{i}{S}")]
        for n, p, r, prev in (("th", (s * .13, 0, 1.12), .085, "hip"), ("kn", (s * .15, -.07, .62), .045, "th" + S),
                              ("an", (s * .15, .04, .09), .033, "kn" + S), ("to", (s * .17, -.20, .03), (.04, .02), "an" + S)):
            J[n + S] = (p, r); B.append((prev, n + S))
    body = skin("body", J, B, m)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(body.evaluated_get(dg))  # bake: faster frames
    body.modifiers.clear(); body.data = me; body.parent = root
    # Smooth egg of a head: brow shelf, two shallow dents where eyes should be, nothing else.
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=40, radius=1)
    hd = bpy.context.object; hd.data.materials.append(face)
    for v in hd.data.vertices:
        x, y, z = v.co
        r = 1.0
        if y < 0:
            for ex in (-.40, .40): r -= .42 * math.exp(-(((x - ex) / .20) ** 2 + ((z - .12) / .22) ** 2))
            r -= .13 * math.exp(-((x / .30) ** 2 + ((z + .50) / .07) ** 2))
            r += .05 * math.exp(-((x / .10) ** 2 + ((z + .10) / .25) ** 2))
        taper = 1 - .26 * max(0, -z)
        v.co = (x * r * taper * .105, y * r * taper * .125, z * .185)
    bpy.ops.object.shade_smooth()
    hd.location = (0, -stoop * .95, 2.27); hd.rotation_euler = (.28, .16, 0); hd.parent = root; hd.name = "head"
    root["head"] = hd.name
    return root

def look(o, target, roll=0):
    q = (Vector(target) - o.location).to_track_quat("-Z", "Y"); o.rotation_euler = q.to_euler()
    if roll: o.rotation_euler.rotate_axis("Z", roll)

def camera(lens=35, fstop=None):
    c = bpy.data.cameras.new("cam"); o = bpy.data.objects.new("cam", c); bpy.context.collection.objects.link(o)
    bpy.context.scene.camera = o; c.lens = lens; c.clip_start = .02
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop
    return o

def smooth(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def wob(t, seed, f=1.0):
    """Handheld drift: sum of incommensurate sines, roughly in [-1,1]."""
    return (math.sin(t * 1.1 * f + seed) + .6 * math.sin(t * 2.3 * f + seed * 2.1) + .35 * math.sin(t * 5.1 * f + seed * 3.7)) / 1.95
