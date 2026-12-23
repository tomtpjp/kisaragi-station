"""きさらぎ駅の「記録写真」を Blender (Cycles) で撮るための部品集。

使い方は tools/render/README.md。単位はメートル、x=右 / y=奥 / z=上。
新しい小物や建物を作ったら、その日の scene だけに置かず、ここへ関数として足していく
（翌日の自分が、昨日より良い写真を撮れるようにするため）。
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

FONT = os.environ.get("KSR_FONT", "/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")


# ---------- 撮影の準備と書き出し ----------
def reset(seed=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(seed)
    return bpy.context.scene


def world(color=(0.004, 0.007, 0.016), strength=1.0):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*color, 1)
    bg.inputs[1].default_value = strength


def camera(loc, target, lens=28, fstop=2.8, focus=None, roll=0.0):
    c = bpy.data.cameras.new("cam")
    o = bpy.data.objects.new("cam", c)
    bpy.context.collection.objects.link(o)
    o.location = loc
    q = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y")
    o.rotation_euler = q.to_euler()
    o.rotation_euler.rotate_axis("Z", math.radians(roll))
    c.lens = lens
    c.dof.use_dof = True
    c.dof.aperture_fstop = fstop
    c.dof.focus_distance = (Vector(focus or target) - Vector(loc)).length
    bpy.context.scene.camera = o
    return o


def render(path, w=1600, h=1040, samples=128, exposure=0.0, look="AgX - Medium High Contrast"):
    """PNG に書き出す。下見は KSR_DRAFT=1（1/3 サイズ・少サンプル）。"""
    s = bpy.context.scene
    draft = os.environ.get("KSR_DRAFT")
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = 24 if draft else samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.02
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 8
    s.cycles.transparent_max_bounces = 16
    s.cycles.sample_clamp_indirect = 4
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.resolution_percentage = 40 if draft else 100
    if os.environ.get("KSR_BORDER"):                 # 一部だけ撮り直す: 左,右,下,上（0〜1）。残りは黒いまま出る
        s.render.use_border = True
        b = [float(v) for v in os.environ["KSR_BORDER"].split(",")]
        s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = b
    s.view_settings.view_transform = "AgX"
    try:
        s.view_settings.look = look
    except TypeError:
        pass
    s.view_settings.exposure = exposure
    s.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)


# ---------- 材質 ----------
def mat(name, color, rough=0.5, metal=0.0, bump=0.0, bump_scale=40, vary=0.0, vary_scale=4,
        sheen=0.0, coat=0.0, stretch=(1, 1, 1), color2=None):
    """基本の材質。vary=色むら、bump=細かい凹凸、stretch=木目のように模様を伸ばす向き。"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Sheen Weight"].default_value = sheen
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = 0.12
    if vary or bump:
        tc = n.new("ShaderNodeTexCoord")
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = stretch
        l.new(tc.outputs["Object"], mp.inputs[0])
    if vary:
        t = n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = vary_scale
        t.inputs["Detail"].default_value = 8
        l.new(mp.outputs[0], t.inputs["Vector"])
        r = n.new("ShaderNodeValToRGB")
        c2 = color2 or tuple(c * (1 - vary) for c in color)
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.32, 0.68
        r.color_ramp.elements[0].color = (*c2, 1)
        r.color_ramp.elements[1].color = (*color, 1)
        l.new(t.outputs[0], r.inputs[0])
        l.new(r.outputs[0], p.inputs["Base Color"])
        mr = n.new("ShaderNodeMapRange")
        mr.inputs[3].default_value = min(1, rough * 1.25)
        mr.inputs[4].default_value = rough * 0.8
        l.new(t.outputs[0], mr.inputs[0])
        l.new(mr.outputs[0], p.inputs["Roughness"])
    if bump:
        t2 = n.new("ShaderNodeTexNoise")
        t2.inputs["Scale"].default_value = bump_scale
        t2.inputs["Detail"].default_value = 6
        l.new(mp.outputs[0], t2.inputs["Vector"])
        b = n.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        b.inputs["Distance"].default_value = 0.01
        l.new(t2.outputs[0], b.inputs["Height"])
        l.new(b.outputs[0], p.inputs["Normal"])
    return m


def emit(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    e = n.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*color, 1)
    e.inputs[1].default_value = strength
    l.new(e.outputs[0], n["Material Output"].inputs[0])
    return m


def window_glass(name="glass", frost=0.0, size=(1, 1), reflect=1.0):
    """薄い板ガラス。角度に応じて映り込み、frost>0 で縁に霜。UV は pane() が付ける。"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    tr, gl, mx = n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeBsdfGlossy"), n.new("ShaderNodeMixShader")
    gl.inputs["Roughness"].default_value = 0.015
    fr = n.new("ShaderNodeFresnel")
    fr.inputs[0].default_value = 1.5
    mu = n.new("ShaderNodeMath")
    mu.operation = "MULTIPLY"
    mu.inputs[1].default_value = 1.8 * reflect
    mu.use_clamp = True
    l.new(fr.outputs[0], mu.inputs[0])
    l.new(mu.outputs[0], mx.inputs[0])
    l.new(tr.outputs[0], mx.inputs[1])
    l.new(gl.outputs[0], mx.inputs[2])
    out = mx
    if frost:
        uv = n.new("ShaderNodeTexCoord")
        sx = n.new("ShaderNodeSeparateXYZ")
        l.new(uv.outputs["UV"], sx.inputs[0])

        def op(kind, a, b=None):
            q = n.new("ShaderNodeMath")
            q.operation = kind
            for i, v in enumerate((a, b)):
                if v is None:
                    continue
                if isinstance(v, (int, float)):
                    q.inputs[i].default_value = v
                else:
                    l.new(v, q.inputs[i])
            return q.outputs[0]
        dx = op("MULTIPLY", op("ABSOLUTE", op("SUBTRACT", sx.outputs[0], 0.5)), 2)
        dy = op("ABSOLUTE", op("SUBTRACT", sx.outputs[1], 1.0))
        edge = op("MAXIMUM", op("POWER", dx, 5), op("POWER", dy, 3))
        t = n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = 9
        t.inputs["Detail"].default_value = 12
        t.inputs["Roughness"].default_value = 0.72
        l.new(uv.outputs["Object"], t.inputs["Vector"])
        f = op("SUBTRACT", op("ADD", edge, op("MULTIPLY", t.outputs[0], 0.9)), 1.0)
        f = op("MINIMUM", op("MAXIMUM", op("MULTIPLY", f, 2.2 * frost), 0.0), 0.8)
        df = n.new("ShaderNodeBsdfTranslucent")
        dd = n.new("ShaderNodeBsdfDiffuse")
        for d in (df, dd):
            d.inputs[0].default_value = (0.75, 0.83, 0.9, 1)
        ad = n.new("ShaderNodeMixShader")
        l.new(df.outputs[0], ad.inputs[1])
        l.new(dd.outputs[0], ad.inputs[2])
        m2 = n.new("ShaderNodeMixShader")
        l.new(f, m2.inputs[0])
        l.new(mx.outputs[0], m2.inputs[1])
        l.new(ad.outputs[0], m2.inputs[2])
        out = m2
    l.new(out.outputs[0], n["Material Output"].inputs[0])
    return m


# ---------- 形 ----------
def _finish(o, m, bevel=0.0, seg=3, smooth=False, parent=None):
    if m:
        o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments, b.limit_method = bevel, seg, "ANGLE"
    if smooth or bevel:
        for p in o.data.polygons:
            p.use_smooth = True
        if bevel:
            w = o.modifiers.new("wn", "WEIGHTED_NORMAL")
            w.keep_sharp = True
    if parent:
        o.parent = parent
    return o


def box(x0, x1, y0, y1, z0, z1, m, bevel=0.0, seg=3, rot=None, parent=None):
    """端の座標で置く直方体。rot は中心まわりの回転（度）。"""
    c = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    d = [abs(x1 - x0) / 2, abs(y1 - y0) / 2, abs(z1 - z0) / 2]
    v = [(sx * d[0], sy * d[1], sz * d[2]) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new("box")
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new("box", me)
    bpy.context.collection.objects.link(o)
    o.location = c
    if rot:
        o.rotation_euler = [math.radians(a) for a in rot]
    return _finish(o, m, bevel, seg, parent=parent)


def mesh(verts, faces, m, smooth=False, solid=0.0):
    me = bpy.data.meshes.new("m")
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new("m", me)
    bpy.context.collection.objects.link(o)
    if solid:
        s = o.modifiers.new("s", "SOLIDIFY")
        s.thickness = solid
    return _finish(o, m, smooth=smooth)


def pane(corners, m):
    """4隅（左下・右下・右上・左上）で置く UV 付きの面。ガラスや掲示物用。"""
    o = mesh(corners, [(0, 1, 2, 3)], m)
    uv = o.data.uv_layers.new(name="UVMap")
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    return o


def ball(loc, r, m, scale=(1, 1, 1), seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.object
    o.scale = scale
    return _finish(o, m, smooth=True)


def tube(points, r, m, res=6, smooth=True):
    """点を結ぶ管。手すり・架線・ガラス管など。"""
    c = bpy.data.curves.new("t", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", r, res
    c.use_fill_caps = True
    s = c.splines.new("POLY")
    s.points.add(len(points) - 1)
    for p, q in zip(s.points, points):
        p.co = (*q, 1)
        p.radius = 1
    o = bpy.data.objects.new("t", c)
    bpy.context.collection.objects.link(o)
    c.materials.append(m)
    return o


def text(body, loc, size, m, rot=(90, 0, 0), depth=0.002, align="CENTER"):
    c = bpy.data.curves.new("txt", "FONT")
    c.body, c.size, c.extrude, c.align_x, c.align_y = body, size, depth, align, "CENTER"
    if os.path.exists(FONT):
        c.font = bpy.data.fonts.load(FONT, check_existing=True)
    o = bpy.data.objects.new("txt", c)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, [math.radians(a) for a in rot]
    c.materials.append(m)
    return o


def point(loc, watts, color=(1, 0.72, 0.42), r=0.06):
    d = bpy.data.lights.new("p", "POINT")
    d.energy, d.color, d.shadow_soft_size = watts, color, r
    o = bpy.data.objects.new("p", d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    return o


def snowfall(n, box_, m, r=(0.006, 0.014), streak=0.0):
    """空中の雪。box_=(x0,x1,y0,y1,z0,z1)、streak>0 で風に流れた筋になる。"""
    base = ball((0, 0, -500), 1, m, seg=8)
    for _ in range(n):
        o = base.copy()
        k = random.uniform(*r)
        o.location = [random.uniform(box_[i], box_[i + 1]) for i in (0, 2, 4)]
        o.scale = (k, k * (1 + streak), k * (1 + streak * 0.6))
        o.rotation_euler = (0.5, 0, random.uniform(-0.2, 0.2))
        bpy.context.collection.objects.link(o)


def only_reflection(objs):
    """鏡やガラスの映り込みにだけ写る物にする（カメラ・影・照り返しからは消える）。"""
    for o in objs:
        o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = False
        o.visible_glossy = True


def person(x, y, z, m_coat, m_skin, m_hair, facing=-1, hat=False, sit=True, h=1.0, tilt=0.0):
    """人影。z は座面（sit）か足元。facing=-1 で手前向き。輪郭で読ませる距離に置くこと。"""
    objs = []
    f = facing
    top = z if sit else z + 0.86 * h
    a = objs.append
    a(ball((x, y, top + 0.24 * h), 0.2, m_coat, (0.95, 0.62, 1.35)))
    a(ball((x, y, top + 0.45 * h), 0.2, m_coat, (1.13, 0.6, 0.62)))
    for s in (-1, 1):
        arm = ([(x + s * 0.21, y, top + 0.47 * h), (x + s * 0.25, y + f * 0.03, top + 0.2 * h), (x + s * 0.12, y + f * 0.24, top + 0.1 * h)]
               if sit else [(x + s * 0.2, y, top + 0.47 * h), (x + s * 0.235, y + f * 0.01, top + 0.2 * h), (x + s * 0.225, y + f * 0.05, top - 0.06)])
        a(tube(arm, 0.052, m_coat))
        if sit:
            a(tube([(x + s * 0.09, y, top + 0.05), (x + s * 0.1, y + f * 0.44, top + 0.05),
                    (x + s * 0.1, y + f * 0.46, top - 0.4)], 0.075, m_coat))
        else:
            a(tube([(x + s * 0.08, y, top + 0.05), (x + s * 0.075, y, z)], 0.07, m_coat))
    if not sit:                                    # 外套の裾
        bpy.ops.mesh.primitive_cone_add(radius1=0.235, radius2=0.17, depth=0.62 * h, location=(x, y, top - 0.06), vertices=40)
        bpy.context.object.scale = (1, 0.7, 1)
        a(_finish(bpy.context.object, m_coat, smooth=True))
    a(tube([(x, y, top + 0.52 * h), (x + tilt * 0.3, y + f * 0.02, top + 0.64 * h)], 0.052, m_skin))
    hx, hy, hz = x + tilt * 0.6, y + f * 0.035, top + 0.74 * h
    a(ball((hx, hy, hz), 0.1, m_skin, (0.8, 0.95, 1.18)))
    a(ball((hx, hy - f * 0.022, hz + 0.022), 0.107, m_hair, (0.88, 0.95, 1.12)))
    if hat:
        a(ball((hx, hy, hz + 0.075), 0.17, m_hair, (1, 1, 0.09)))
        a(ball((hx, hy, hz + 0.11), 0.108, m_hair, (0.95, 1, 0.8)))
    return objs


def snow_field(x0, x1, y0, y1, z, m, step=0.022, prints=(), drift=0.018):
    """雪面。prints=[(x, y, 向き(度)), ...] の位置を靴底の形にくぼませ、縁をわずかに盛り上げる。"""
    from mathutils import noise
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1
    pr = [(x, y, math.cos(math.radians(a)), math.sin(math.radians(a))) for x, y, a in prints]
    buckets = {}
    for p in pr:
        for k in range(int((p[1] - .3) // .3), int((p[1] + .3) // .3) + 1):
            buckets.setdefault(k, []).append(p)
    vs = []
    for j in range(ny):
        y = y0 + (y1 - y0) * j / (ny - 1)
        near = buckets.get(int(y // .3), ())
        for i in range(nx):
            x = x0 + (x1 - x0) * i / (nx - 1)
            h = drift * noise.noise((x * 1.3, y * .9, 0)) + drift * .35 * noise.noise((x * 6, y * 5, 3))
            for px, py, c, s in near:
                u, v_ = (x - px) * c + (y - py) * s, -(x - px) * s + (y - py) * c
                w = .046 + .010 * math.cos((v_ + .02) * 26)     # 土踏まずのくびれ
                d = math.hypot(u / w, v_ / .135)
                if d < 1.7:
                    h += -.078 / (1 + math.exp((d - 1) * 14)) + .018 * math.exp(-((d - 1.22) / .2) ** 2)
            vs.append((x, y, z + h))
    fs = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    return mesh(vs, fs, m, smooth=True)


def stars(n, m, dist=400, az=(-70, 70), el=(3, 60)):
    """星空（+y 方向を中心に散らす）。"""
    base = ball((0, 0, -900), 1, m, seg=6)
    for _ in range(n):
        o = base.copy()
        a, e = math.radians(random.uniform(*az)), math.radians(random.uniform(*el))
        o.location = (dist * math.sin(a) * math.cos(e), dist * math.cos(a) * math.cos(e), dist * math.sin(e))
        k = dist * .00028 * random.choice((1, 1, 1, 1.4, 2.0))
        o.scale = (k, k, k)
        bpy.context.collection.objects.link(o)


def moonlight(strength=0.05, color=(.45, .6, 1), rot=(50, 0, -40)):
    d = bpy.data.lights.new("moon", "SUN")
    d.energy, d.color, d.angle = strength, color, .02
    o = bpy.data.objects.new("moon", d)
    o.rotation_euler = [math.radians(a) for a in rot]
    bpy.context.collection.objects.link(o)


def hills(y, m, height=14, half=260, seed=1, base=-1.2):
    """遠くの山の稜線。"""
    from mathutils import noise
    n = 160
    vs = []
    for i in range(n + 1):
        x = -half + 2 * half * i / n
        vs += [(x, y, base), (x, y, base + height * (.55 + .6 * noise.noise((x * .012, seed, 0)) + .12 * noise.noise((x * .06, seed, 4))))]
    mesh(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], m)


# ---------- 屋内の部品（2026-12-24 駅務室で追加） ----------
def wood(name, dark, light, rough=0.5, axis="x", coat=0.0, scale=5.0, bump=0.25):
    """木の板。axis の向きに木目が流れ、置いた物ごとに目と色が変わる。"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = 0.25
    tc, oi = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeObjectInfo")
    ofs, add, mp = n.new("ShaderNodeVectorMath"), n.new("ShaderNodeVectorMath"), n.new("ShaderNodeMapping")
    ofs.operation = "SCALE"
    ofs.inputs[0].default_value = (17, 31, 23)
    l.new(oi.outputs["Random"], ofs.inputs["Scale"])
    l.new(tc.outputs["Object"], add.inputs[0])
    l.new(ofs.outputs[0], add.inputs[1])
    l.new(add.outputs[0], mp.inputs[0])
    mp.inputs["Scale"].default_value = [.09 if a == axis else 1 for a in "xyz"]
    grain, blot = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value, grain.inputs["Detail"].default_value = scale * 9, 9
    grain.inputs["Distortion"].default_value = .7
    blot.inputs["Scale"].default_value, blot.inputs["Detail"].default_value = scale * .7, 5
    l.new(mp.outputs[0], grain.inputs["Vector"])
    l.new(add.outputs[0], blot.inputs["Vector"])
    r = n.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .33, .70
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*dark, 1), (*light, 1)
    l.new(grain.outputs[0], r.inputs[0])
    tone = n.new("ShaderNodeMapRange")
    tone.inputs[3].default_value, tone.inputs[4].default_value = .62, 1.25
    l.new(oi.outputs["Random"], tone.inputs[0])
    dirt = n.new("ShaderNodeMapRange")
    dirt.inputs[1].default_value, dirt.inputs[2].default_value = .3, .65
    dirt.inputs[3].default_value, dirt.inputs[4].default_value = .5, 1.0
    l.new(blot.outputs[0], dirt.inputs[0])
    mu = n.new("ShaderNodeMath")
    mu.operation = "MULTIPLY"
    l.new(tone.outputs[0], mu.inputs[0])
    l.new(dirt.outputs[0], mu.inputs[1])
    sc = n.new("ShaderNodeVectorMath")
    sc.operation = "SCALE"
    l.new(r.outputs[0], sc.inputs[0])
    l.new(mu.outputs[0], sc.inputs["Scale"])
    l.new(sc.outputs[0], p.inputs["Base Color"])
    rr = n.new("ShaderNodeMapRange")
    rr.inputs[3].default_value, rr.inputs[4].default_value = min(1, rough * 1.4), rough * .75
    l.new(blot.outputs[0], rr.inputs[0])
    l.new(rr.outputs[0], p.inputs["Roughness"])
    b = n.new("ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = bump, .004
    l.new(grain.outputs[0], b.inputs["Height"])
    l.new(b.outputs[0], p.inputs["Normal"])
    return m


def lathe(profile, loc, m, seg=64, rot=None):
    """[(半径, 高さ), ...] を回した形。やかん・湯呑・笠・ストーブなど。"""
    vs, fs, k = [], [], len(profile)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        vs += [(r * math.cos(a), r * math.sin(a), z) for r, z in profile]
    for i in range(seg):
        j = (i + 1) % seg
        fs += [(i * k + q, j * k + q, j * k + q + 1, i * k + q + 1) for q in range(k - 1)]
    o = mesh(vs, fs, m, smooth=True)
    o.location = loc
    if rot:
        o.rotation_euler = [math.radians(a) for a in rot]
    e = o.modifiers.new("e", "EDGE_SPLIT")
    e.split_angle = math.radians(50)
    return o


def wall_clock(x, y, z, hour, minute, m_wood, m_brass, r=0.17):
    """振り子の柱時計（手前=-y 向き）。針は時刻どおり。"""
    face = mat("clockface", (.72, .66, .50), .5, vary=.25, vary_scale=9)
    ink = mat("clockink", (.012, .012, .014), .5)
    dark = mat("clockin", (.025, .015, .01), .7)
    lathe([(0, 0), (r + .05, 0), (r + .05, .05), (r + .035, .075), (r + .008, .075), (r, .055)], (x, y, z), m_wood, rot=(90, 0, 0))
    lathe([(0, .055), (r + .004, .055)], (x, y, z), face, rot=(90, 0, 0))
    lathe([(r - .004, .058), (r + .006, .072), (r + .014, .076)], (x, y, z), m_brass, rot=(90, 0, 0))
    b0, b1 = z - r - .32, z - r - .01
    box(x - .12, x + .12, y - .05, y, b0, b1, m_wood, .008)
    box(x - .085, x + .085, y - .054, y - .049, b0 + .035, b1 - .02, dark)
    tube([(x, y - .058, b1 - .02), (x + .018, y - .058, b0 + .10)], .003, m_brass)
    lathe([(0, .008), (.03, .006), (.036, 0)], (x + .02, y - .058, b0 + .09), m_brass, rot=(90, 0, 0))
    f = y - .0575
    for i in range(60):
        a = math.radians(i * 6)
        L, w = (.02, .003) if i % 5 == 0 else (.008, .0012)
        cx, cz = x + math.sin(a) * (r - .016), z + math.cos(a) * (r - .016)
        box(cx - w, cx + w, f - .001, f, cz - L / 2, cz + L / 2, ink, rot=(0, math.degrees(a), 0))
    for i in range(1, 13):
        a = math.radians(i * 30)
        text(str(i), (x + math.sin(a) * (r - .047), f, z + math.cos(a) * (r - .047)), .036, ink, depth=.0005)
    for ang, L, w, d in ((hour % 12 * 30 + minute * .5, .085, .006, .004), (minute * 6, .132, .004, .008)):
        a = math.radians(ang)
        cx, cz = x + math.sin(a) * L * .42, z + math.cos(a) * L * .42
        box(cx - w, cx + w, f - d - .002, f - d, cz - L * .6, cz + L * .6, ink, .001, rot=(0, ang, 0))
    lathe([(0, .012), (.009, .010), (.011, 0)], (x, f, z), m_brass, rot=(90, 0, 0))


def telephone(x, y, z, m_black, m_brass, turn=0):
    """黒電話。"""
    root = bpy.data.objects.new("tel", None)
    bpy.context.collection.objects.link(root)
    dial = mat("dial", (.55, .52, .44), .4)
    parts = []
    base = [(-.105, -.10, 0), (.105, -.10, 0), (.105, .09, 0), (-.105, .09, 0), (-.095, -.09, .03), (.095, -.09, .03),
            (.095, .08, .04), (-.095, .08, .04), (-.055, .0, .105), (.055, .0, .105), (.055, .06, .105), (-.055, .06, .105)]
    q = [(3, 2, 1, 0)] + [(a + i, a + (i + 1) % 4, a + 4 + (i + 1) % 4, a + 4 + i) for a in (0, 4) for i in range(4)] + [(8, 9, 10, 11)]
    b = mesh(base, q, m_black, smooth=True)
    bv = b.modifiers.new("b", "BEVEL")
    bv.width, bv.segments = .014, 5
    parts.append(b)
    tilt = 48
    c = Vector((0, -.052, .073))
    parts.append(lathe([(0, 0), (.046, 0), (.046, .006), (.02, .009), (0, .009)], c, dial, rot=(tilt, 0, 0)))
    nrm = Vector((0, -math.sin(math.radians(tilt)), math.cos(math.radians(tilt))))
    up = Vector((0, math.cos(math.radians(tilt)), math.sin(math.radians(tilt))))
    for i in range(10):
        a = math.radians(-60 + i * 30)
        parts.append(ball(c + nrm * .0075 + Vector((1, 0, 0)) * math.sin(a) * .034 + up * math.cos(a) * .034, .0062, m_black, seg=12))
    parts.append(tube([(-.075, .03, .128), (-.05, .03, .146), (0, .03, .151), (.05, .03, .146), (.075, .03, .128)], .013, m_black))
    for s in (-1, 1):
        parts.append(lathe([(0, 0), (.029, 0), (.031, .012), (.02, .032), (0, .036)], (s * .092, .03, .108), m_black))
        parts.append(box(s * .045 - .008, s * .045 + .008, .02, .04, .10, .14, m_black, .004))
    for o in parts:
        o.parent = root
    root.location, root.rotation_euler = (x, y, z), (0, 0, math.radians(turn))
    return root


def desk_lamp(x, y, z, m_shade, m_brass, watts=14, reach=(.16, -.10)):
    """琺瑯の笠の卓上灯。reach は笠が台から張り出す向き。"""
    hx, hy, hz = x + reach[0], y + reach[1], z + .36
    lathe([(0, .02), (.05, .02), (.075, .01), (.078, 0)], (x, y, z), m_brass)
    tube([(x, y, z + .01), (x, y, z + .30), (x + reach[0] * .15, y + reach[1] * .15, z + .39), (x + reach[0] * .55, y + reach[1] * .55, z + .43), (hx, hy, hz + .05)], .007, m_brass)
    lathe([(.018, .07), (.03, .062), (.06, .035), (.115, -.012), (.118, -.012), (.064, .042), (.03, .070), (.018, .075)], (hx, hy, hz), m_shade)
    ball((hx, hy, hz + .012), .024, emit("deskbulb", (1, .66, .34), 45), seg=16)
    point((hx, hy, hz - .02), watts, (1, .62, .32), .03)


def stove(x, y, m_iron, top=2.75, glow=1.0):
    """だるまストーブと、やかん・煙突。"""
    lathe([(0, .10), (.17, .10), (.19, .13), (.175, .16), (.20, .30), (.215, .42), (.20, .55), (.17, .62), (.185, .64), (.20, .66), (.20, .68), (0, .69)], (x, y, 0), m_iron)
    for i in range(3):
        a = math.radians(90 + 120 * i)
        tube([(x + .13 * math.cos(a), y + .13 * math.sin(a), .13), (x + .19 * math.cos(a), y + .19 * math.sin(a), 0)], .016, m_iron)
    box(x - .30, x + .30, y - .32, y + .28, 0, .012, mat("tray", (.05, .05, .055), .5, .7, vary=.4, bump=.2), .004)
    hot = emit("hot", (1, .13, .012), 2.6 * glow)
    d = Vector((-.55, -.83, 0)).normalized()                    # 焚き口は部屋の側へ向ける
    s = Vector((-d.y, d.x, 0))
    for k in range(5):
        c = Vector((x, y, .315 + k * .025)) + d * (.204 + .012 * k / 4)
        tube([c - s * .055, c + s * .055], .0055, hot, 2)
    point(Vector((x, y, .36)) + d * .30, 9 * glow, (1, .28, .06), .05)
    tube([(x, y + .08, .66), (x, y + .08, 1.95), (x, y + .12, 2.06), (x, y + .6, 2.12)], .05, m_iron)
    k = mat("kettle", (.34, .33, .31), .32, 1, vary=.35, vary_scale=9, bump=.12, bump_scale=60)
    lathe([(0, 0), (.085, 0), (.10, .03), (.096, .075), (.06, .115), (.045, .12), (.043, .128), (.012, .138), (.014, .152), (0, .156)], (x, y - .05, .69), k)
    tube([(x - .085, y - .07, .74), (x - .125, y - .08, .77), (x - .15, y - .087, .815)], .012, k)
    tube([(x - .07, y - .05, .80), (x - .055, y - .05, .88), (x, y - .05, .905), (x + .055, y - .05, .88), (x + .07, y - .05, .80)], .005, k)


def chair(x, y, m, turn=0, seat=.44):
    """木の事務椅子（背は -y 側。机=+y に向く）。戻り値は親の空オブジェクト。"""
    root = bpy.data.objects.new("chair", None)
    bpy.context.collection.objects.link(root)
    o = [box(-.21, .21, -.20, .21, seat - .035, seat, m, .012)]
    for sx in (-1, 1):
        o.append(tube([(sx * .18, .18, seat - .02), (sx * .19, .20, 0)], .017, m))
        o.append(tube([(sx * .19, -.26, 0), (sx * .18, -.18, seat), (sx * .175, -.22, seat + .22), (sx * .17, -.27, seat + .46)], .017, m))
        o.append(tube([(sx * .185, .19, .17), (sx * .185, -.22, .17)], .010, m))
    for i in range(5):
        k = -.11 + i * .055
        o.append(tube([(k, -.185, seat), (k, -.225, seat + .22), (k, -.265, seat + .42)], .008, m))
    o.append(box(-.20, .20, -.285, -.255, seat + .38, seat + .48, m, .012, rot=(7, 0, 0)))
    for q in o:
        q.parent = root
    root.location, root.rotation_euler = (x, y, 0), (0, 0, math.radians(turn))
    return root


def officer(x, y, z, m_coat, m_skin, m_dark, m_brass, sit=True, facing=1, lean=0.0, bow=0.0, turn=0.0):
    """制帽と外套の係員。体をひと続きの布の形に融かすので、近くでも継ぎ目が出ない。
    z は座面（sit）か足元。lean=前かがみ(m)、bow=うつむき(m)。戻り値は (部品, 体のメッシュ)。"""
    body, f, t = [], 1, z if sit else z + .86
    L = lambda k: lean * k                                       # 高さに応じて前へ
    body += [ball((0, L(.1), t + .10), .19, m_coat, (.98, .78, .8)), ball((0, L(.45), t + .28), .19, m_coat, (.95, .66, 1.1)),
             ball((0, L(.85), t + .44), .19, m_coat, (1.10, .62, .62))]
    for s in (-1, 1):
        body.append(ball((s * .185, L(.9), t + .47), .068, m_coat))
        arm = [(s * .195, L(.9), t + .46), (s * .25, L(.6) + .05, t + .22), (s * .14, L(1) + .30, t + .23)] if sit else [(s * .195, 0, t + .46), (s * .235, .01, t + .2), (s * .225, .05, t - .06)]
        body.append(tube(arm, .055, m_coat))
        body.append(tube([(s * .09, 0, t + .06), (s * .10, .42, t + .06), (s * .10, .44, t - .40)] if sit else [(s * .08, 0, t), (s * .08, 0, z + .02)], .072, m_coat))
    body.append(tube([(0, L(.95), t + .52), (0, L(1) + bow * .2, t + .575)], .066, m_coat))   # 立てた襟
    if not sit:
        bpy.ops.mesh.primitive_cone_add(radius1=.235, radius2=.18, depth=.66, location=(0, 0, t - .10), vertices=48)
        bpy.context.object.scale = (1, .72, 1)
        body.append(_finish(bpy.context.object, m_coat, smooth=True))
    bpy.ops.object.select_all(action="DESELECT")
    for o in body:
        o.select_set(True)
    bpy.context.view_layer.objects.active = body[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    b = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    rm = b.modifiers.new("r", "REMESH")
    rm.mode, rm.voxel_size, rm.use_smooth_shade = "VOXEL", .012, True
    sm = b.modifiers.new("s", "SMOOTH")
    sm.factor, sm.iterations = .5, 9
    tx = bpy.data.textures.new("fold", "CLOUDS")
    tx.noise_scale = .11
    dp = b.modifiers.new("d", "DISPLACE")
    dp.texture, dp.strength, dp.mid_level = tx, .022, .5
    hy, hz = L(1.05) + .03 + bow, t + .70 - abs(bow) * .55
    parts = [b, tube([(0, L(.95), t + .50), (0, hy - .03, hz - .04)], .052, m_skin),
             ball((0, hy + .012, hz), .1, m_skin, (.78, .94, 1.15)), ball((0, hy - .014, hz + .02), .1, m_dark, (.86, .98, 1.05))]
    for s in (-1, 1):
        parts.append(ball((s * .083, hy + .005, hz - .005), .026, m_skin, (.4, .75, 1.15), 16))
    pitch = -math.degrees(math.atan2(bow, .35))
    cap = [lathe([(.098, 0), (.101, .035), (.128, .062), (.130, .072), (.115, .083), (0, .090)], (0, hy, hz + .045), m_dark, rot=(pitch, 0, 0)),
           lathe([(.1015, .004), (.1035, .008), (.1035, .022), (.1015, .026)], (0, hy, hz + .045), mat("capband", (.09, .012, .012), .6), rot=(pitch, 0, 0))]
    cap.append(ball((0, hy + .075, hz + .05), .085, m_dark, (.95, .75, .10)))
    parts += cap
    root = bpy.data.objects.new("officer", None)
    bpy.context.collection.objects.link(root)
    for o in parts:
        o.parent = root
    root.location, root.rotation_euler = (x, y, 0), (0, 0, math.radians(turn + (0 if facing > 0 else 180)))
    return parts, b


def drape(cx, cy, z, w, d, m, over, turn=0, frames=60, cells=56):
    """毛布や布を over（メッシュの一覧）の上に落として、しわを布の計算で作る。"""
    s = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    cols = []
    for o in over:                                               # 当たり判定用の写し（親の回転や修正も込み）
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        c = bpy.data.objects.new("col", me)
        c.matrix_world = o.matrix_world.copy()
        bpy.context.collection.objects.link(c)
        c.modifiers.new("c", "COLLISION")
        c.collision.thickness_outer, c.collision.cloth_friction = .008, 40
        c.hide_render = True
        cols.append(c)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=cells, y_subdivisions=int(cells * d / w), size=1, location=(cx, cy, z))
    o = bpy.context.object
    o.scale, o.rotation_euler = (w, d, 1), (0, 0, math.radians(turn))
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m)
    c = o.modifiers.new("cloth", "CLOTH")
    c.settings.quality, c.settings.mass = 7, 1.0
    c.settings.tension_stiffness = c.settings.compression_stiffness = 60
    c.settings.bending_stiffness, c.settings.air_damping = 14, 3
    c.collision_settings.collision_quality = 4
    c.collision_settings.use_self_collision, c.collision_settings.self_distance_min = True, .006
    c.collision_settings.distance_min = .008
    s.frame_start, s.frame_end = 1, frames
    c.point_cache.frame_end = frames
    for fr in range(1, frames + 1):
        s.frame_set(fr)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me
    for q in cols:
        bpy.data.objects.remove(q)
    so = o.modifiers.new("so", "SOLIDIFY")
    so.thickness = .009
    sb = o.modifiers.new("sb", "SUBSURF")
    sb.levels = sb.render_levels = 1
    for p in o.data.polygons:
        p.use_smooth = True
    return o
