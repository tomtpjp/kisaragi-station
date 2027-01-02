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
from mathutils import Matrix, Vector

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


_spheres = {}


def ball(loc, r, m, scale=(1, 1, 1), seg=32):
    """球。bpy.ops を使わず形の写しで置くので、鋲のように何百と並べても組み立てが速い。"""
    import bmesh
    me = _spheres.get(seg)
    try:
        me.name
    except (AttributeError, ReferenceError):         # 初めて使うか、reset() で消えたあと
        me = _spheres[seg] = bpy.data.meshes.new("sphere")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(3, seg // 2), radius=1)
        bm.to_mesh(me)
        bm.free()
    me = me.copy()
    me.transform(Matrix.Scale(r, 4))
    o = bpy.data.objects.new("ball", me)
    bpy.context.collection.objects.link(o)
    o.location, o.scale = loc, scale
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


def snow_field(x0, x1, y0, y1, z, m, step=0.022, prints=(), drift=0.018, depth=.078):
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
                    h += -depth / (1 + math.exp((d - 1) * 14)) + .018 * math.exp(-((d - 1.22) / .2) ** 2)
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


# ---------- 改札口の部品（2026-12-25 で追加） ----------
def fuse(objs, m, voxel=.004, smooth=6):
    """部品をひと続きの形に融かす（手袋や布物の継ぎ目を消す）。"""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    b = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    b.data.materials.clear()
    b.data.materials.append(m)
    r = b.modifiers.new("r", "REMESH")
    r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", voxel, True
    s = b.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = .5, smooth
    return b


def glove(x, y, z, m, turn=0, left=True, curl=.012):
    """置いてある手袋（甲が上、指先が +y）。left=False で右手用。"""
    s = 1 if left else -1                                        # 左手の甲を上にすると親指は右
    p = [ball((0, 0, .016), .046, m, (1, 1.15, .40)), ball((0, -.035, .016), .040, m, (1, 1.2, .42))]
    for i, (fx, L) in enumerate(((.038, .072), (.013, .084), (-.013, .078), (-.038, .058))):
        fx *= s
        p.append(tube([(fx, .03, .015), (fx * 1.2, .03 + L * .55, .015 + curl), (fx * 1.36, .03 + L, .011)], .0098, m))
    p.append(tube([(s * .030, -.028, .015), (s * .062, .004, .017), (s * .073, .036, .013)], .012, m))
    p.append(ball((0, -.092, .015), .036, m, (1, 1.15, .40)))
    b = fuse(p, m, .0025, 3)
    b.location, b.rotation_euler = (x, y, z), (0, 0, math.radians(turn))
    return b


def cap(x, y, z, m, m_brass, turn=0, tilt=0):
    """置いてある制帽（つばが -y）。tilt は手前への傾き。"""
    root = bpy.data.objects.new("cap", None)
    bpy.context.collection.objects.link(root)
    red = mat("capband2", (.16, .014, .014), .7)
    ring = [(.1335 * math.cos(k * math.pi / 32), .1335 * math.sin(k * math.pi / 32), .073) for k in range(65)]
    ps = [lathe([(.098, 0), (.100, .036), (.118, .054), (.131, .067), (.133, .074), (.122, .086), (.085, .099), (.04, .105), (0, .106)], (0, 0, 0), m),
          lathe([(.0995, .003), (.1025, .006), (.1035, .032), (.1005, .036)], (0, 0, 0), red),
          tube(ring, .0022, red),
          ball((0, -.082, .004), .088, mat("peak", (.008, .008, .010), .12, coat=.8), (.98, .85, .09)),
          tube([(-.098, -.030, .010), (-.07, -.082, .012), (0, -.110, .014), (.07, -.082, .012), (.098, -.030, .010)], .0035, m_brass),
          lathe([(0, .009), (.012, .008), (.017, 0)], (0, -.106, .046), m_brass, rot=(80, 0, 0))]
    for o in ps:
        o.parent = root
    root.location, root.rotation_euler = (x, y, z), (math.radians(tilt), 0, math.radians(turn))
    return root


def ticket(x, y, z, turn=0):
    """硬券の乗車券。"""
    t = mat("tick", (.62, .47, .25), .8, vary=.15, vary_scale=60)
    k = mat("tickink", (.03, .03, .05), .7)
    a = math.radians(turn)
    box(x - .029, x + .029, y - .016, y + .016, z, z + .0012, t, rot=(0, 0, turn))
    text("777M", (x - math.sin(a) * .004, y + math.cos(a) * .004, z + .0014), .013, k, rot=(0, 0, turn), depth=.0001)


def train_side(ty, x0, x1, door, plate="777M　比 奈", people=True, seed=3):
    """改札やベンチから見た、横向きに停車中の 777M（側板は y=ty、手前向き）。door=開いている扉の左端の x。"""
    rnd = random.Random(seed)
    green = mat("ts_green", (.035, .085, .065), .3, vary=.35, vary_scale=3, coat=.5, bump=.05, bump_scale=9)
    cream = mat("ts_cream", (.55, .46, .30), .32, vary=.28, vary_scale=3, coat=.5, bump=.05, bump_scale=9)
    fr = wood("ts_frame", (.05, .024, .012), (.16, .08, .036), .45, "z", coat=.2)
    ins = wood("ts_inside", (.20, .10, .045), (.42, .24, .11), .5, "z", coat=.2)
    iron = mat("ts_iron", (.03, .03, .033), .5, .5, bump=.1)
    brass = mat("ts_brass", (.6, .42, .18), .3, 1)
    seat = mat("ts_seat", (.24, .018, .022), .9, sheen=.4)
    linen = mat("ts_linen", (.70, .66, .57), .9)
    white = mat("ts_white", (.75, .73, .66), .45, vary=.12)
    ink = mat("ts_ink", (.012, .012, .014), .5)
    snow = mat("ts_snow", (.78, .82, .9), .75, bump=.9, bump_scale=26)
    skin, hair = mat("ts_skin", (.20, .14, .11), .8), mat("ts_hair", (.008, .008, .009), .7)
    coats = [mat("ts_c%d" % i, c, .9) for i, c in enumerate(((.03, .033, .045), (.06, .045, .033), (.033, .045, .042), (.075, .068, .06)))]
    glass = window_glass("ts_glass", reflect=.30, frost=.25)
    dw, wb, wt, T = .92, .98, 1.80, .05
    wins = []
    x = door - .30
    while x > x0:
        wins.append((x - .82, x))
        x -= .98
    x = door + dw + .30
    while x < x1:
        wins.append((x, x + .82))
        x += .98
    wins.sort()
    # 側板: 窓と扉をよける。鋲と帯
    for a, b in ((x0 - 1, door), (door + dw, x1 + 1)):
        box(a, b, ty, ty + T, -.12, wb - .07, green, .006)
        box(a, b, ty, ty + T, wb - .07, wb, cream)
        for z in (.90, .28):
            tube([(a, ty - .004, z), (b, ty - .004, z)], .010, green)
        q = a + .06
        while q < b:
            for z in (.86, .32):
                ball((q, ty, z), .0065, green, (1, .6, 1), 8)
            q += .115
    box(x0 - 1, x1 + 1, ty, ty + T, 1.92, 2.24, cream)
    tube([(x0 - 1, ty - .004, 1.97), (x1 + 1, ty - .004, 1.97)], .010, cream)
    for a, b in ((x0 - 1, door), (door + dw, x1 + 1)):
        box(a, b, ty, ty + T, wt, 1.92, cream)
    ed = [x0 - 1] + sorted(e for w in wins + [(door, door + dw)] for e in w) + [x1 + 1]
    for a, b in zip(ed[::2], ed[1::2]):
        if b - a > .01:
            box(a, b, ty, ty + T, wb, wt, cream)
    for a, b in wins:
        pane([(a, ty + .035, wb), (b, ty + .035, wb), (b, ty + .035, wt), (a, ty + .035, wt)], glass)
        box(a, b, ty + .012, ty + .05, 1.38, 1.412, fr, .003)
        for u in (a, b - .026):
            box(u, u + .026, ty + .004, ty + .05, wb, wt, fr, .003)
        box(a, b, ty + .004, ty + .05, wt - .026, wt, fr, .003)
        box(a - .03, b + .03, ty - .022, ty + .03, wb - .03, wb, cream, .006)
        box(a - .02, b + .02, ty - .026, ty + .02, wb - .002, wb + .018, snow, .008)
    # 開いた扉と踏み板、手すり
    for u in (door - .035, door + dw):
        box(u, u + .035, ty - .008, ty + .07, -.06, 1.95, fr, .006)
    box(door - .035, door + dw + .035, ty - .008, ty + .07, 1.90, 1.95, fr, .006)
    box(door - .05, door + dw + .05, ty - .17, ty + .03, -.09, -.05, iron, .006)
    for u in (door - .085, door + dw + .085):
        tube([(u, ty - .005, .60), (u, ty - .05, .63), (u, ty - .05, 1.42), (u, ty - .005, 1.45)], .013, brass)
    # 車内
    back = ty + 2.7
    box(x0 - 1, x1 + 1, ty + T, back, -.06, 0, fr)
    box(x0 - 1, x1 + 1, back, back + .05, 0, 2.4, ins)
    box(x0 - 1, x1 + 1, ty + T, back, 2.30, 2.34, cream)
    for u in (door - .16, door + dw + .13):                      # 出入台の仕切り（通路は開いている）
        box(u, u + .03, ty + T, ty + .95, 0, 2.3, ins)
        box(u, u + .03, back - .95, back, 0, 2.3, ins)
    c = door + dw / 2
    box(c - .42, c + .42, back - .03, back, 0, 1.95, fr, .006)   # 反対側の扉
    pane([(c - .27, back - .034, .98), (c + .27, back - .034, .98), (c + .27, back - .034, 1.75), (c - .27, back - .034, 1.75)], mat("ts_night", (.004, .008, .018), .06))
    bulb = emit("ts_bulb", (1, .68, .36), 9)
    ball((c, ty + 1.35, 2.22), .10, bulb, (1, 1, .6), 24)
    point((c, ty + 1.35, 2.05), 62, (1, .66, .34), .10)
    q = c - 2.1
    lamps = []
    while q > x0:
        lamps.append(q)
        q -= 2.1
    q = c + 2.1
    while q < x1:
        lamps.append(q)
        q += 2.1
    for q in lamps:
        ball((q, ty + 1.35, 2.22), .10, bulb, (1, 1, .6), 24)
        point((q, ty + 1.35, 2.05), 48, (1, .66, .34), .10)
    for a, b in wins:
        box(a - .02, a + .12, ty + .12, ty + 1.05, .35, 1.14, seat, .045)
        box(a - .025, a + .125, ty + .17, ty + 1.0, .92, 1.16, linen, .03)
        if people:
            for dy in (.70, 1.95):
                if rnd.random() < (.95 if dy < 1 else .7):
                    person((a + b) / 2 + rnd.uniform(-.1, .14), ty + dy, .50, rnd.choice(coats), skin, hair, facing=-1, hat=rnd.random() < .22, h=rnd.uniform(.95, 1.06), tilt=rnd.uniform(-.05, .05))
    # 屋根と雪、床下
    sec = [(ty + (back - ty) * (1 - math.cos(t)) / 2, 2.22 + .46 * math.sin(t)) for t in [math.pi * k / 24 for k in range(25)]]
    for off, mm, cut in ((0, iron, 0), (.07, snow, 2)):
        ss = [(y, z + off) for y, z in sec[cut:25 - cut]]
        n = len(ss)
        mesh([(u, y, z) for u in (x0 - 1, x1 + 1) for y, z in ss], [(i, i + 1, i + 1 + n, i + n) for i in range(n - 1)], mm, True, .05 if off else 0)
    tube([(x0 - 1, ty - .012, 2.225), (x1 + 1, ty - .012, 2.225)], .018, iron)
    box(x0 - 1, x1 + 1, ty + .15, back - .15, -.95, -.13, ink)
    box(door + dw + .42, door + dw + 1.10, ty - .012, ty, .50, .68, white, .004)
    text(plate, (door + dw + .76, ty - .014, .59), .105, ink)
    box(door - .62, door - .34, ty - .012, ty, .46, .74, white, .004)
    text("3", (door - .48, ty - .014, .60), .24, ink)


def tile(name, color, grout, w=.15, h=.15, axes="yz", rough=.14, dirt=(.10, .07, .035), dirt_amt=.5):
    """目地のあるタイル張り。axes は面の横・縦の向き（壁なら yz か xz、床なら xy）。一枚ごとに色が違い、むらに汚れる。"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    co, sp, cb = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeCombineXYZ")
    l.new(co.outputs["Object"], sp.inputs[0])
    for i, a in enumerate(axes):
        l.new(sp.outputs[a.upper()], cb.inputs[i])
    br = n.new("ShaderNodeTexBrick")
    br.offset, br.squash = 0, 1
    for k, v in (("Scale", 1), ("Mortar Size", .0022), ("Mortar Smooth", .25), ("Bias", 0), ("Brick Width", w), ("Row Height", h)):
        br.inputs[k].default_value = v
    br.inputs["Color1"].default_value = (*color, 1)
    br.inputs["Color2"].default_value = (*[c * .72 for c in color], 1)
    br.inputs["Mortar"].default_value = (*grout, 1)
    l.new(cb.outputs[0], br.inputs["Vector"])
    ns = n.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 1.3, 9
    l.new(co.outputs["Object"], ns.inputs["Vector"])
    rp = n.new("ShaderNodeMapRange")
    for i, v in enumerate((.48, .78, 0, dirt_amt)):
        rp.inputs[i + 1].default_value = v
    l.new(ns.outputs[0], rp.inputs[0])
    mx = n.new("ShaderNodeMixRGB")
    mx.inputs[2].default_value = (*dirt, 1)
    l.new(rp.outputs[0], mx.inputs[0])
    l.new(br.outputs["Color"], mx.inputs[1])
    l.new(mx.outputs[0], b.inputs["Base Color"])
    r = n.new("ShaderNodeMath")
    r.operation, r.inputs[1].default_value, r.inputs[2].default_value = "MULTIPLY_ADD", .75, rough
    l.new(rp.outputs[0], r.inputs[0])
    l.new(r.outputs[0], b.inputs["Roughness"])
    wv = n.new("ShaderNodeTexNoise")                             # 一枚ごとのわずかな歪み
    wv.inputs["Scale"].default_value = 5
    l.new(co.outputs["Object"], wv.inputs["Vector"])
    ad = n.new("ShaderNodeMath")
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", -1
    l.new(br.outputs["Fac"], ad.inputs[0])
    l.new(wv.outputs[0], ad.inputs[2])
    bp = n.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .55, .004
    l.new(ad.outputs[0], bp.inputs["Height"])
    l.new(bp.outputs[0], b.inputs["Normal"])
    return m


def wet_floor(name, dark=(.035, .034, .032), light=(.13, .125, .115), amount=.5, scale=.9):
    """濡れた石の床。水の溜まったところだけ鏡のように映る。amount=濡れている割合。"""
    m = mat(name, light, .6, vary=.5, vary_scale=2.4, bump=.3, bump_scale=26)
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    g, ns, rp = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMapRange")
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = scale, 6
    l.new(g.outputs["Position"], ns.inputs["Vector"])
    for i, v in enumerate((.62 - amount * .3, .72 - amount * .3, .46, .05)):
        rp.inputs[i + 1].default_value = v
    l.new(ns.outputs[0], rp.inputs[0])
    for k in list(b.inputs["Roughness"].links):
        l.remove(k)
    l.new(rp.outputs[0], b.inputs["Roughness"])
    dk = n.new("ShaderNodeMapRange")
    for i, v in enumerate((.05, .46, 0, 1)):
        dk.inputs[i + 1].default_value = v
    l.new(rp.outputs[0], dk.inputs[0])
    mx = n.new("ShaderNodeMixRGB")
    mx.inputs[1].default_value = (*dark, 1)
    src = b.inputs["Base Color"].links
    if src:
        l.new(src[0].from_socket, mx.inputs[2])
    else:
        mx.inputs[2].default_value = (*light, 1)
    l.new(dk.outputs[0], mx.inputs[0])
    l.new(mx.outputs[0], b.inputs["Base Color"])
    return m


# ---------- 郵便（2026-12-27 B出口の外で追加） ----------
def mailbox(x, y, z, m_red, m_iron, m_white, m_ink, m_snow, hour="02:40", turn=0):
    """丸型の郵便ポスト（正面は -y）。雪をかぶり、取集時刻の札が付く。"""
    root = bpy.data.objects.new("post", None)
    bpy.context.collection.objects.link(root)
    R, parts = .195, []
    a = parts.append
    a(lathe([(0, 0), (.235, 0), (.24, .02), (.24, .10), (.225, .125), (.205, .13)], (0, 0, 0), m_iron, 96))
    a(lathe([(.205, .13), (.21, .15), (R, .165), (R, .965), (.204, .972), (.209, .985), (.204, .998), (R + .003, 1.005), (R + .003, 1.165),
             (.21, 1.18), (.247, 1.195), (.254, 1.208), (.25, 1.222), (.235, 1.235), (.20, 1.275), (.13, 1.318), (.05, 1.34), (.04, 1.36), (.03, 1.38), (0, 1.386)], (0, 0, 0), m_red, 128))
    # 差入口: 奥の暗がりと、まぶた形のひさし
    a(box(-.082, .082, -R - .006, -R + .05, 1.070, 1.096, m_ink, .003))
    arc = lambda r, k0, k1, zz, n=14: [(r * math.sin(math.radians(k0 + (k1 - k0) * i / n)), -r * math.cos(math.radians(k0 + (k1 - k0) * i / n)), zz) for i in range(n + 1)]
    for zz, rr, t in ((1.106, .213, .0095), (1.060, .204, .0065)):
        a(tube(arc(rr, -28, 28, zz), t, m_red))
    # 取り出し口の扉（縁・蝶番・鍵穴）
    fr = arc(R + .002, -33, 33, .90) + arc(R + .002, 33, -33, .27)
    a(tube(fr + fr[:1], .0048, m_red))
    for zz in (.38, .79):
        a(tube([(-R * .60, -R * .83, zz - .03), (-R * .60, -R * .83, zz + .03)], .011, m_red))
    a(ball((R * .42, -R * .92, .60), .011, m_iron, seg=16))
    # 取集時刻の札と「郵便」
    a(box(-.066, .066, -R - .012, -R + .02, .335, .545, m_white, .005))
    f = -R - .0125
    a(text("取集時刻", (0, f, .512), .025, m_ink, depth=.0004))
    a(text(hour, (0, f, .455), .046, m_ink, depth=.0004))
    a(text("毎日 一回", (0, f, .400), .023, m_ink, depth=.0004))
    a(text("B出口", (0, f, .362), .021, m_ink, depth=.0004))
    for i, c in enumerate("郵便"):
        a(text(c, (0, -R - .002, .812 - i * .115), .098, m_white, depth=.004))
    a(text("〒", (0, -R - .005, .950), .055, m_white, depth=.003))
    # 積もった雪
    cap_ = [ball((0, 0, 1.30), .235, m_snow, (1, 1, .50), 48), ball((.05, .03, 1.37), .15, m_snow, (1, 1, .52), 32), ball((-.09, .02, 1.33), .14, m_snow, (1, 1, .5), 32)]
    s = fuse(cap_, m_snow, .008, 8)
    tx = bpy.data.textures.new("sn", "CLOUDS")
    tx.noise_scale = .09
    d = s.modifiers.new("d", "DISPLACE")
    d.texture, d.strength = tx, .022
    a(s)
    for o in parts:
        o.parent = root
    root.location, root.rotation_euler = (x, y, z), (0, 0, math.radians(turn))
    return root


def icicles(x0, x1, y, z, m, n=20, axis="x", size=(.04, .22)):
    """軒先のつらら。axis の向きに並べる。"""
    for _ in range(n):
        t, L = random.uniform(x0, x1), random.triangular(*size, size[0])
        r = .006 + L * .045
        lathe([(0, -L), (r * .25, -L * .8), (r * .6, -L * .4), (r, 0), (0, .01)], (t, y, z) if axis == "x" else (y, t, z), m, 12)


def cards(x, y, z, n, m, size=(.10, .148), t=.0011, turn=0, jitter=.0035, string=None):
    """はがきの束。平らに積む。string に材質を渡すと、ひもで十文字に括る。"""
    w, h = size
    for i in range(n):
        box(x - w / 2 + random.gauss(0, jitter), x + w / 2 + random.gauss(0, jitter), y - h / 2, y + h / 2, z + i * t, z + (i + .85) * t,
            m[i % len(m)] if isinstance(m, (list, tuple)) else m, rot=(0, 0, turn + random.gauss(0, jitter * 260)))
    if string:
        T, a = n * t + .001, math.radians(turn)
        for (ux, uy), k in (((math.cos(a), math.sin(a)), w / 2 + .004), ((-math.sin(a), math.cos(a)), h / 2 + .004)):
            q = [(x + ux * s * k, y + uy * s * k, zz) for s, zz in ((-1, z), (-1, z + T), (1, z + T), (1, z))]
            tube(q, .0011, string, 3)
        for s in (-1, 1):
            tube([(x, y, z + T), (x + s * .012, y - .010, z + T + .009), (x + s * .024, y - .016, z + T + .002), (x + s * .008, y - .004, z + T)], .0011, string, 3)


def night_sky(low=(.030, .050, .095), high=(.004, .009, .026), strength=1.0):
    """地平線がほのかに明るい夜空（world の代わりに使う）。"""
    world(high, strength)
    nt = bpy.context.scene.world.node_tree
    n, l = nt.nodes, nt.links
    co, sp, r = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB")
    l.new(co.outputs["Generated"], sp.inputs[0])
    l.new(sp.outputs[2], r.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[1].position = 0, .55
    e[0].color, e[1].color = (*low, 1), (*high, 1)
    m = e.new(.16)
    m.color = (*[a * .42 + b * .58 for a, b in zip(low, high)], 1)
    l.new(r.outputs[0], n["Background"].inputs[0])


def dry_grass(x, y, z, m, n=9, h=.45, spread=.10):
    """雪から出た枯れ草の株。"""
    for _ in range(n):
        a, k, L = random.uniform(0, 6.28), random.uniform(.2, 1), h * random.uniform(.5, 1)
        bx, by = x + random.gauss(0, spread * .4), y + random.gauss(0, spread * .4)
        dx, dy = math.cos(a) * spread * k * 2, math.sin(a) * spread * k * 2
        tube([(bx, by, z - .05), (bx + dx * .25, by + dy * .25, z + L * .5), (bx + dx * .7, by + dy * .7, z + L * .88), (bx + dx * 1.3, by + dy * 1.3, z + L * .97)], .0022, m, 2)


# ---------- 待合室と忘れ物の傘（2026-12-28 で追加） ----------
_beads = {}


def bead(loc, r, m, scale=(1, 1, 1), seg=10):
    """ball と同じ形を、見本の写しで置く。雨粒や雪の粒を何百と撒くときはこちら（組み立てが速い）。"""
    k = (m.name, seg)
    if k not in _beads:
        _beads[k] = ball((0, 0, -700), 1, m, seg=seg)
    o = _beads[k].copy()
    o.location, o.scale = loc, [r * s for s in scale]
    bpy.context.collection.objects.link(o)
    return o


def cloth_umbrella(name, color, wet=0.0, glow=.35):
    """傘の布。灯りが少し透ける。wet>0 で雨に濡れた艶。"""
    m = mat(name, color, .62 - .3 * wet, vary=.22, vary_scale=7, bump=.12, bump_scale=420, sheen=.05, coat=.8 * wet)
    n, l = m.node_tree.nodes, m.node_tree.links
    tr, mx = n.new("ShaderNodeBsdfTranslucent"), n.new("ShaderNodeMixShader")
    tr.inputs[0].default_value = (*[min(1, c * 1.5) for c in color], 1)
    mx.inputs[0].default_value = glow
    l.new(n["Principled BSDF"].outputs[0], mx.inputs[1])
    l.new(tr.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], n["Material Output"].inputs[0])
    return m


def _crook(top, m, r=.0105, side=1):
    """傘の柄（J字）。top は軸の端の高さ、曲がりは side の向き。"""
    pts = [(0, 0, top + .10), (0, 0, top)] + [(side * .036 * (1 - math.cos(a)), 0, top - .036 * math.sin(a)) for a in [math.pi * k / 14 for k in range(1, 15)]]
    pts.append((side * .072, 0, top + .025))
    return tube(pts, r, m)


def umbrella_open(x, y, turn, m_cloth, m_iron, m_handle, m_drop=None, R=.53, L=.56, drops=260):
    """開いて床に置いた傘。骨の先と柄の先で床に着く。石突は turn の向き（度、0=+x）の斜め上を指す。"""
    root = bpy.data.objects.new("umb", None)
    bpy.context.collection.objects.link(root)
    N, dome, top = 8, .235, .235                                  # 軸の座標: 骨の先の輪が z=0、頂が z=top

    def surf(th, t):
        u = (th / (2 * math.pi) * N) % 1                         # 0,1=骨の上 / .5=骨の間
        sag = 4 * u * (1 - u)
        flat = math.cos(math.pi / N) / math.cos((u - .5) * 2 * math.pi / N)
        t *= 1 - .075 * sag                                      # 縁は骨の間でへこむ
        r = R * math.sin(t * 1.16) / math.sin(1.16) * (1 + (flat - 1) * .95 - .018 * sag * t)
        return Vector((r * math.cos(th), r * math.sin(th), top - dome * (1 - math.cos(t * 1.16)) / (1 - math.cos(1.16)) - .010 * sag * math.sin(t * math.pi)))
    A, B = N * 14, 26
    vs = [surf(2 * math.pi * i / A, .02 + .98 * j / B) for j in range(B + 1) for i in range(A)]
    fs = [(j * A + i, j * A + (i + 1) % A, (j + 1) * A + (i + 1) % A, (j + 1) * A + i) for j in range(B) for i in range(A)]
    parts = [mesh(vs, fs, m_cloth, True, .0012)]
    for k in range(N):
        th = 2 * math.pi * k / N
        rib = [surf(th, t / 12) - Vector((0, 0, .005)) for t in range(1, 13)]
        parts.append(tube(rib, .0021, m_iron, 2))
        parts.append(tube([surf(th, .5) - Vector((0, 0, .005)), (0, 0, top - .30)], .0019, m_iron, 2))
        parts.append(ball(surf(th, 1.0), .0052, m_iron, seg=10))
    parts += [tube([(0, 0, top + .055), (0, 0, -L + .08)], .0052, m_iron), lathe([(0, .06), (.006, .058), (.009, 0), (.022, -.004), (.024, -.010)], (0, 0, top), m_iron, 24),
              lathe([(0, .02), (.012, .018), (.012, -.03), (0, -.032)], (0, 0, top - .30), m_iron, 20), _crook(-L, m_handle, side=-1)]
    if m_drop:
        for _ in range(drops):
            th, t = random.uniform(0, 2 * math.pi), math.sqrt(random.uniform(.02, .97))
            p, e = surf(th, t), .01
            nn = (surf(th + e, t) - p).cross(surf(th, t + e) - p).normalized()
            nn = -nn if nn.z < 0 else nn
            o = bead(p + nn * .0008, random.triangular(.0018, .0058, .0024), m_drop, (1, 1, .55), 10)
            o.rotation_euler = nn.to_track_quat("Z", "Y").to_euler()
            parts.append(o)
    for o in parts:
        o.parent = root
    a = math.atan2(R * .985, L + .036)                           # 床に寝かせる角度
    root.rotation_euler = (0, math.pi / 2 - a, math.radians(turn))
    root.location = (x, y, R * math.cos(math.pi / 2 - a) * 1.0 + .004)
    root.rotation_mode = "XYZ"
    return root


def umbrella_hung(x, y, z, m_cloth, m_iron, m_handle, L=.86, turn=0, twist=1.1, fat=1.0, tag=None, m_tag=None, m_ink=None, m_string=None, swing=0):
    """巻いて柄で掛けた傘。z は掛け具の高さ（柄の曲がりの内側）。tag に文字を渡すと荷札が付く。"""
    root = bpy.data.objects.new("umbh", None)
    bpy.context.collection.objects.link(root)
    c0, c1 = -.155, -L + .06                                     # 布の上端（骨の先）と下端
    A, B = 96, 60
    vs = []
    for j in range(B + 1):
        t = j / B
        r0 = (.033 * (1 - t) ** .8 + .0085) * fat * (1 - .16 * math.exp(-((t - .30) / .035) ** 2))
        for i in range(A):
            th = 2 * math.pi * i / A
            ph = 8 * th / 1 + twist * 6 * t
            saw = ((ph / (2 * math.pi)) % 1)                     # 巻きつけた布のひだ（片側が急な波）
            r = r0 * (.80 + .27 * saw ** 1.6 + .03 * math.sin(3 * th + 5 * t))
            dz = .010 * math.cos(ph) * (1 - t) ** 6
            vs.append((r * math.cos(th), r * math.sin(th), c0 + (c1 - c0) * t + dz))
    fs = [(j * A + i, j * A + (i + 1) % A, (j + 1) * A + (i + 1) % A, (j + 1) * A + i) for j in range(B) for i in range(A)]
    body = mesh(vs, fs, m_cloth, True)
    zb = c0 + (c1 - c0) * .30
    parts = [body, tube([(0, 0, -.05), (0, 0, -L)], .0052, m_iron), lathe([(0, -.05), (.0045, -.048), (.006, 0), (.011, .012), (.011, .03)], (0, 0, c1), m_iron, 20),
             lathe([(.0295 * fat, .011), (.0305 * fat, .009), (.0305 * fat, -.009), (.0295 * fat, -.011)], (0, 0, zb), m_cloth, 40),
             ball((.0 , -.031 * fat, zb), .0062, m_iron, (1, .5, 1), 14)]
    for k in range(8):
        a = 2 * math.pi * k / 8 + .3
        parts.append(tube([(.024 * fat * math.cos(a), .024 * fat * math.sin(a), c0 - .02), (.021 * fat * math.cos(a), .021 * fat * math.sin(a), c0 + .012)], .0018, m_iron, 2))
    pts = [(0, 0, -.16), (0, 0, 0)] + [(.034 * (1 - math.cos(q)), 0, .034 * math.sin(q)) for q in [math.pi * k / 14 for k in range(1, 15)]] + [(.068, 0, -.03)]
    parts.append(tube(pts, .0095, m_handle))
    if tag:
        parts.append(tube([(.0, -.011, -.03), (.006, -.022, -.075), (.0, -.042 * fat - .008, -.115)], .0011, m_string, 2))
        parts.append(tube([(-.011, 0, -.028), (0, -.012, -.031), (.011, 0, -.028)], .0013, m_string, 2))
        w, h = .031, .098
        t0 = -.108
        o = mesh([(-w, -.041 * fat - .008, t0 - h), (w, -.041 * fat - .008, t0 - h), (w, -.041 * fat - .008, t0 - .014), (w * .55, -.041 * fat - .008, t0), (-w * .55, -.041 * fat - .008, t0), (-w, -.041 * fat - .008, t0 - .014)], [(0, 1, 2, 3, 4, 5)], m_tag, solid=.0008)
        parts += [o, text(tag, (0, -.0425 * fat - .008, t0 - .058), .052, m_ink, depth=.0002), lathe([(.0035, .0), (.0065, 0)], (0, -.0425 * fat - .008, t0 - .012), m_iron, 16, rot=(90, 0, 0))]
    for o in parts:
        o.parent = root
    root.location, root.rotation_euler = (x - .034, y, z), (0, math.radians(swing), math.radians(turn))
    return root


def puddle(x, y, rx, ry, z, m, seed=1, n=140):
    """床の水たまり（いびつな輪郭の薄い膜）。"""
    from mathutils import noise
    vs = [(x, y, z)]
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + .42 * noise.noise((math.cos(a) * 1.6 + seed, math.sin(a) * 1.6, seed * .7)) + .14 * noise.noise((math.cos(a) * 5, math.sin(a) * 5 + seed, 2))
        vs.append((x + rx * k * math.cos(a), y + ry * k * math.sin(a), z))
    return mesh(vs, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], m)


def water(name="water", tint=(.020, .017, .014), mirror=.42):
    """映り込む浅い水。mirror=まっすぐ見たときの映りの強さ。"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    d, g, mx, lw = n.new("ShaderNodeBsdfDiffuse"), n.new("ShaderNodeBsdfGlossy"), n.new("ShaderNodeMixShader"), n.new("ShaderNodeLayerWeight")
    d.inputs[0].default_value = (*tint, 1)
    g.inputs["Roughness"].default_value = .012
    mr = n.new("ShaderNodeMapRange")
    mr.inputs[3].default_value, mr.inputs[4].default_value = mirror, 1
    l.new(lw.outputs["Fresnel"], mr.inputs[0])
    l.new(mr.outputs[0], mx.inputs[0])
    l.new(d.outputs[0], mx.inputs[1])
    l.new(g.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], n["Material Output"].inputs[0])
    return m


def slat_bench(x0, x1, y, m, m_iron, depth=.42, seat=.43, turn=0):
    """待合室の木の長椅子（背は +y 側）。中心を軸に turn 度回せる。"""
    root = bpy.data.objects.new("bench", None)
    bpy.context.collection.objects.link(root)
    w, o = (x1 - x0) / 2, []
    for i in range(5):
        v = -depth / 2 + i * depth / 5
        o.append(box(-w, w, v + .004, v + depth / 5 - .004, seat - .028, seat, m, .007))
    for i in range(4):
        z = seat + .10 + i * .098
        o.append(box(-w, w, depth / 2 + .012 + i * .016, depth / 2 + .036 + i * .016, z, z + .086, m, .007, rot=(-9, 0, 0)))
    k = max(2, round(2 * w / .9) + 1)
    for i in range(k):
        u = -w + .10 + (2 * w - .20) * i / (k - 1)
        o.append(tube([(u, -depth / 2 + .03, 0), (u, -depth / 2 + .05, seat - .04), (u, depth / 2, seat - .04), (u, depth / 2 + .035, seat + .05), (u, depth / 2 + .10, seat + .50)], .014, m_iron))
        o.append(tube([(u, depth / 2 + .05, 0), (u, depth / 2 - .02, seat - .04)], .014, m_iron))
    for q in o:
        q.parent = root
    root.location, root.rotation_euler = ((x0 + x1) / 2, y, 0), (0, 0, math.radians(turn))
    return root


# ---------- 紙（貼り紙・剥がした跡） ----------
def paper_art(w, h, draw=None, tone=(222, 207, 170), age=.3, seed=0, hole=None, edge=0.0, ragged=9):
    """貼り紙の絵を PIL で作る（しみ・日焼け・破れ）。draw(d, im) に筆を渡すので文字や罫線を書く。
    hole=(cx, cy, rx, ry) は破れた穴（0〜1）、edge はちぎれた外周の幅（0〜1）。戻り値は RGBA の画像。"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    rng = np.random.default_rng(seed)

    def noise(cells, blur=0):
        n = Image.fromarray((rng.random((max(2, cells * h // w), cells)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC)
        return np.asarray(n, "float32") / 255 - .5

    im = Image.new("RGB", (w, h), tone)
    if draw:
        draw(ImageDraw.Draw(im), im)
    a = np.asarray(im, "float32") / 255
    stain = noise(5) * .6 + noise(17) * .3 + noise(70) * .15
    yy, xx = np.mgrid[0:h, 0:w].astype("float32")
    rim = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)) / (.10 * w)
    burn = np.clip(1 - rim, 0, 1) ** 2 * .35 * age + np.clip(stain + .05, 0, 1) * age
    a = a * (1 - burn[..., None] * np.array([.55, .85, 1.25], "float32")) + noise(420)[..., None] * .035
    al = np.ones((h, w), "float32")
    fray = noise(ragged) * .9 + noise(ragged * 4) * .35 + noise(ragged * 16) * .10
    if hole:
        cx, cy, rx, ry = hole
        r = np.sqrt(((xx / w - cx) / rx) ** 2 + ((yy / h - cy) / ry) ** 2)
        r = r + fray * .36
        al = np.clip((r - 1) * 60, 0, 1)
        white = np.clip(1 - (r - 1) / .07, 0, 1) * al             # 裂け目に出る紙の白い芯
        a = a * (1 - white[..., None] * .6) + white[..., None] * .6 * np.array([.90, .85, .74], "float32")
    if edge:
        d = np.minimum(np.minimum(xx / w, 1 - xx / w), np.minimum(yy, h - yy) / w)
        al = al * np.clip((d - edge * (.55 + fray * 1.5)) * 260, 0, 1)
    out = np.dstack([np.clip(a, 0, 1), al])
    return Image.fromarray((out * 255 + .5).astype("uint8"), "RGBA")


def sheet(x0, x1, z0, z1, y, art, name, wrinkle=.004, curl=0.0, tilt=0.0, step=.006, seed=0, roll=None):
    """paper_art の絵を壁（手前=-y 向き）に貼る。wrinkle=しわの深さ、curl=破れた縁のめくれ(m)。
    roll=(半径, 巻き数) を渡すと、床に落ちて丸まった紙になる（位置と向きは戻り値を動かす）。"""
    import tempfile

    import numpy as np
    from PIL import Image, ImageFilter
    from mathutils import noise as mn
    f = os.path.join(tempfile.gettempdir(), "ksr_%s.png" % name)
    art.save(f)
    W, H = x1 - x0, z1 - z0
    nx, nz = max(2, int(W / step)), max(2, int(H / step))
    al = art.getchannel("A").resize((nx + 1, nz + 1), Image.BILINEAR)
    near = np.asarray(al.filter(ImageFilter.GaussianBlur(.028 / step)), "float32") / 255
    vs, uv = [], []
    for j in range(nz + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / nz
            p = Vector((u * W * 3.1 + seed * 7.3, v * H * 5.2, seed))
            k = mn.noise(p) * .6 + abs(mn.noise(p * 2.3)) * .55 + mn.noise(p * 6) * .12
            lift = max(0, 1 - near[nz - j, i]) ** 1.5 * curl * (.45 + 1.4 * abs(mn.noise(p * 1.7)))
            d = wrinkle * k + lift
            if roll:
                r = roll[0] * (1 + .35 * u)
                a = u * roll[1] * 2 * math.pi
                vs.append(((r + d) * math.cos(a), v * H, r + (r + d) * math.sin(a)))
            else:
                vs.append((x0 + u * W, y - max(d, 0), z0 + v * H))
            uv.append((u, v))
    n = nx + 1
    fs = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(nz) for i in range(nx)]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    p = N["Principled BSDF"]
    p.inputs["Roughness"].default_value = .85
    t = N.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(f, check_existing=False)
    t.extension = "EXTEND"
    L.new(t.outputs["Color"], p.inputs["Base Color"])
    L.new(t.outputs["Alpha"], p.inputs["Alpha"])
    b = N.new("ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = .35, .002
    g = N.new("ShaderNodeTexNoise")
    g.inputs["Scale"].default_value, g.inputs["Detail"].default_value = 160, 6
    L.new(g.outputs[0], b.inputs["Height"])
    L.new(b.outputs[0], p.inputs["Normal"])
    o = mesh(vs, fs, m, smooth=True)
    lay = o.data.uv_layers.new(name="UVMap")
    lay.data.foreach_set("uv", [c for poly in o.data.polygons for vi in poly.vertices for c in uv[vi]])
    if tilt:
        o.rotation_euler[1] = math.radians(tilt)
    return o


def wall_lamp(x, y, z, m_shade, m_iron, reach=.62, watts=60, tip=24):
    """壁から腕を伸ばして、掲示を照らす琺瑯の笠の灯（壁は y、手前へ reach 張り出す）。"""
    tube([(x, y, z)] + [(x, y - reach * (1 - math.cos(a)) / 2, z + .20 * math.sin(a)) for a in [math.pi * k / 14 for k in range(1, 14)]] + [(x, y - reach, z - .02)], .011, m_iron)
    lathe([(0, 0), (.05, 0), (.05, .012), (0, .016)], (x, y, z), m_iron, rot=(90, 0, 0))
    lathe([(.02, .10), (.035, .085), (.09, .05), (.17, 0), (.173, 0), (.095, .056), (.035, .095), (.02, .105)], (x, y - reach, z - .12), m_shade, rot=(-tip, 0, 0))
    ball((x, y - reach + .006, z - .105), .030, emit("wallbulb", (1, .66, .36), 24), seg=16)
    point((x, y - reach + .015, z - .15), watts, (1, .64, .36), .045)


def stepladder(x, y, m, m_iron, h=.86, w=.42, turn=0):
    """木の踏み台（三段）。昇る側が -y。"""
    root = bpy.data.objects.new("ladder", None)
    bpy.context.collection.objects.link(root)
    ob = []
    for s in (-1, 1):
        ob.append(mesh([(s * w / 2 + a, b, c) for a in (-.014, .014) for b, c in ((-.34, 0), (-.27, 0), (-.03, h), (-.10, h))],
                       [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m))
        ob.append(tube([(s * (w / 2 - .03), .30, .012), (s * (w / 2 - .03), -.01, h - .03)], .013, m))
        ob.append(tube([(s * (w / 2 - .02), -.20, .36), (s * (w / 2 - .02), .17, .36)], .004, m_iron))
    ob.append(box(-w / 2 + .03, w / 2 - .03, .14, .165, .32, .37, m, .004))
    for k in (.30, .58):
        yy = -.305 + .24 * k / h
        ob.append(box(-w / 2, w / 2, yy - .06, yy + .11, k - .012, k + .012, m, .004))
    ob.append(box(-w / 2 - .03, w / 2 + .03, -.17, .06, h, h + .026, m, .006))
    for o in ob:
        o.parent = root
    root.location, root.rotation_euler = (x, y, 0), (0, 0, math.radians(turn))
    return root


def paste_pail(x, y, z, m_tin, m_paste, m_wood, m_bristle, m_iron):
    """糊のバケツと刷毛。"""
    lathe([(0, 0), (.080, 0), (.102, .15), (.107, .154), (.103, .158), (.097, .15), (.077, .012), (0, .012)], (x, y, z), m_tin)
    lathe([(0, .108), (.090, .108), (.0935, .112)], (x, y, z), m_paste)
    tube([(x + .104 * math.cos(a), y - .02 - .055 * math.sin(a), z + .15 + .05 * math.sin(a)) for a in [math.pi * k / 16 for k in range(17)]], .0025, m_iron)
    b = box(-.055, .055, -.009, .009, 0, .055, m_bristle, .004)
    c = box(-.06, .06, -.012, .012, .05, .10, m_wood, .006)
    d = tube([(0, 0, .09), (0, 0, .25)], .011, m_wood)
    r = bpy.data.objects.new("brush", None)
    bpy.context.collection.objects.link(r)
    for o in (b, c, d):
        o.parent = r
    r.location, r.rotation_euler = (x + .02, y, z + .095), (math.radians(8), math.radians(22), math.radians(20))


# ---------- 梵鐘（2026-12-31） ----------
BELL = [(.385, 0), (.392, .03), (.384, .085), (.366, .10), (.352, .34), (.334, .62), (.312, .86), (.292, .97), (.255, 1.045), (.18, 1.085), (.06, 1.10), (0, 1.10)]


def bell_r(z):
    """鐘の外側の半径（高さ z）。"""
    for (r0, z0), (r1, z1) in zip(BELL, BELL[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / max(z1 - z0, 1e-6)
    return BELL[0][0]


def temple_bell(x, y, z, m, m_new=None, m_rub=None, missing=None, fresh=False, inscription=(), font=None):
    """梵鐘。z は口の高さ、+x 側に撞座。乳（いぼ）は四区画×25＋縦の帯に 8 ＝ 108。
    missing=(区画 0〜3, 段, 列) の一つだけ無い。fresh=True でそこに新しい乳（m_new）が付く。
    inscription=[(区画, [縦書きの行, ...]), ...] を池の間に浮き彫りにする。区画 k の中心は 45+90k 度。"""
    root = bpy.data.objects.new("bell", None)
    bpy.context.collection.objects.link(root)
    P = lambda a, h, d=0: ((bell_r(h) + d) * math.cos(a), (bell_r(h) + d) * math.sin(a), h)
    fine = []
    for (r0, z0), (r1, z1) in zip(BELL, BELL[1:]):
        fine += [(r0 + (r1 - r0) * k / 6, z0 + (z1 - z0) * k / 6) for k in range(6)]
    inner = [(0, 1.02), (.20, 1.0), (.265, .90), (.300, .55), (.318, .20), (.325, 0)]
    ob = [lathe(inner + fine + [BELL[-1]], (0, 0, 0), m, 160)]
    for h, w in ((.115, .007), (.135, .004), (.265, .006), (.285, .004), (.385, .006), (.402, .004), (.655, .006), (.672, .004), (.935, .007), (.952, .004)):
        ob.append(tube([P(2 * math.pi * k / 120, h) for k in range(121)], w, m, 3))
    for q in range(4):
        c = q * math.pi / 2
        for off in (-.165, -.140, .140, .165):                      # 縦の帯
            ob.append(tube([P(c + off * .352 / bell_r(h), h) for h in [.135 + .8 * k / 24 for k in range(25)]], .0045 if abs(off) > .15 else .003, m, 3))
        for h in (.735, .855):
            ob += _knob(P(c, h, 0), c, m)
        for row in range(5):
            for col in range(5):
                a, h = c + math.pi / 4 + (col - 2) * .205, .705 + row * .050
                if missing == (q, row, col):
                    if fresh:
                        ob += _knob(P(a, h), a, m_new or m, 1.06)
                    else:                                            # 付くはずの場所。丸い座だけがある
                        ob.append(tube([_tan(P(a, h, .001), a, .017 * math.cos(t), .017 * math.sin(t)) for t in [2 * math.pi * k / 24 for k in range(25)]], .0016, m, 2))
                    continue
                ob += _knob(P(a, h), a, m)
    for c in (0, math.pi):                                           # 撞座（蓮の花）
        p = P(c, .335, .002)
        for rr, w in ((.070, .006), (.030, .005)):
            ob.append(tube([_tan(p, c, rr * math.cos(t), rr * math.sin(t)) for t in [2 * math.pi * k / 40 for k in range(41)]], w, m, 3))
        for k in range(8):
            t = 2 * math.pi * k / 8
            b = ball(_tan(p, c, .050 * math.cos(t), .050 * math.sin(t)), .017, m_rub or m, (.45, 1, 1), 16)
            b.rotation_euler = (0, 0, c)
            ob.append(b)
        ob.append(ball(p, .026, m_rub or m, (.5, 1, 1), 20))
    for q, lines in inscription:                                     # 銘文
        c = q * math.pi / 2 + math.pi / 4
        for i, line in enumerate(lines):
            s = .205 / max(len(line), 5)
            a = c + ((len(lines) - 1) / 2 - i) * .062 / .34
            for k, ch in enumerate(line):
                h = .628 - s * (k + .5)
                t = text(ch, P(a, h, .0005), s * .92, m_rub or m, (90, 0, math.degrees(a) + 90), .0022)
                if font:
                    t.data.font = bpy.data.fonts.load(font, check_existing=True)
                t.data.bevel_depth = .0004
                ob.append(t)
    # 竜頭
    for s in (-1, 1):
        ob.append(tube([(s * .115, 0, 1.075), (s * .125, 0, 1.13), (s * .10, 0, 1.19), (s * .05, 0, 1.225), (0, 0, 1.235)], .026, m))
        ob += [ball((s * .118, 0, 1.12), .042, m, (1, .9, 1.25), 20), ball((s * .142, 0, 1.095), .024, m, (1.3, .8, .7), 16)]
        ob += [tube([(s * .09, t * .012, 1.18), (s * .125, t * .03, 1.215), (s * .118, t * .034, 1.25)], .007, m, 3) for t in (-1, 1)]
    ob += [ball((0, 0, 1.262), .034, m, (1, 1, 1.15), 20)]
    for o in ob:
        o.parent = root
    root.location = (x, y, z)
    return root


def _tan(p, a, u, v):
    """面の上の点 p から、横へ u・上へ v ずらした点。"""
    return (p[0] - math.sin(a) * u, p[1] + math.cos(a) * u, p[2] + v)


def _knob(p, a, m, k=1.0):
    d = lambda e: (p[0] + math.cos(a) * e, p[1] + math.sin(a) * e, p[2])
    o = [bead(d(.002), .0155 * k, m, (.45, 1, 1), 16), bead(d(.012), .0095 * k, m, (1.2, 1, 1), 16), bead(d(.023), .0135 * k, m, (.85, 1, 1), 16)]
    for b in o:
        b.rotation_euler = (0, 0, a)
    return o


def hemp(points, r, m, twist=95):
    """三つ撚りの麻縄。"""
    from mathutils import Vector as V
    ps = [V(p) for p in points]
    L = [0]
    for a, b in zip(ps, ps[1:]):
        L.append(L[-1] + (b - a).length)
    n = max(8, int(L[-1] / .006))
    for s in range(3):
        out = []
        for i in range(n + 1):
            t = L[-1] * i / n
            k = min(max(j for j in range(len(L)) if L[j] <= t + 1e-9), len(ps) - 2)
            q = ps[k].lerp(ps[k + 1], (t - L[k]) / (L[k + 1] - L[k]))
            d = (ps[k + 1] - ps[k]).normalized()
            u = d.cross(V((.3, 1, .2))).normalized()
            w = d.cross(u)
            a = t * twist * .012 / r + s * 2.0944
            out.append(q + (u * math.cos(a) + w * math.sin(a)) * r * .55)
        tube(out, r * .58, m, 2)


def striker(x, y, z, top, m, m_rope, m_iron, L=1.45, r=.075, back=.0):
    """撞木。x は先端、+x へ延びる。top は吊り元の高さ、back は引いた距離（縄が傾く）。"""
    x += back
    lathe([(0, 0), (r * .86, 0), (r, .018), (r * 1.03, L * .5), (r, L - .02), (r * .9, L), (0, L)], (x, y, z), m, 40, (0, 90, 0))
    for e in (.045, L - .05):
        tube([(x + e, y + (r + .004) * math.cos(a), z + (r + .004) * math.sin(a)) for a in [2 * math.pi * k / 30 for k in range(31)]], .009, m_iron, 3)
    for e in (.30, L - .30):
        for s in (-1, 1):
            hemp([(x + e, y + s * r * .9, z + .02), (x + e - back, y + s * .13, top)], .011, m_rope)
        for j in range(4):
            tube([(x + e - .024 + j * .016, y + (r + .008) * math.cos(a), z + (r + .008) * math.sin(a)) for a in [2 * math.pi * k / 24 for k in range(25)]], .009, m_rope, 3)
    e = L - .52                                                      # 引き縄
    pts = [(x + e, y, z - r), (x + e + .012, y - .01, z - .40), (x + e + .006, y - .012, z - .80)]
    hemp(pts, .014, m_rope)
    ball((pts[-1][0], pts[-1][1], pts[-1][2] - .01), .030, m_rope, (1, 1, 1.2), 16)
    for k in range(26):
        a = random.uniform(0, 6.28)
        tube([(pts[-1][0], pts[-1][1], pts[-1][2] - .02), (pts[-1][0] + .022 * math.cos(a), pts[-1][1] + .022 * math.sin(a), pts[-1][2] - random.uniform(.09, .13))], .0022, m_rope, 1)


def paper_lantern(x, y, z, top, body, font, m_black, R=.135, H=.36, turn=0, strength=2.6, watts=26):
    """吊り提灯（z は中心の高さ）。body は縦書きの字。紙は内側から光る。"""
    import tempfile

    from PIL import Image, ImageDraw, ImageFont
    W0, H0 = 1600, 720
    im = Image.new("RGB", (W0, H0), (255, 224, 172))
    d = ImageDraw.Draw(im)
    s = min(210, 620 // len(body))
    f = ImageFont.truetype(font, s)
    for cx in (W0 * .25, W0 * .75):
        for i, ch in enumerate(body):
            d.text((cx, H0 / 2 + (i - (len(body) - 1) / 2) * s), ch, font=f, fill=(24, 12, 8), anchor="mm")
    for k in range(24):
        yy = int(H0 * (k + .5) / 24)
        d.line([(0, yy), (W0, yy)], fill=(196, 140, 84), width=4)
    p = os.path.join(tempfile.gettempdir(), "ksr_lantern.png")
    im.save(p)
    N, M, vs, uv, fs = 72, 72, [], [], []
    for j in range(M + 1):
        v = j / M
        rr = R * (1 - .42 * abs(2 * v - 1) ** 2.6) * (1 + .012 * math.cos(v * 24 * 2 * math.pi))
        for i in range(N + 1):
            a = 2 * math.pi * i / N
            vs.append((rr * math.cos(a), rr * math.sin(a), (v - .5) * H))
            uv.append((i / N, v))
    fs = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(M) for i in range(N)]
    m = bpy.data.materials.new("lantern")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    t = n.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(p, check_existing=False)
    l.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .8
    mx = n.new("ShaderNodeMix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs[0].default_value = 1
    ramp, sep, co = n.new("ShaderNodeValToRGB"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeTexCoord")
    e = ramp.color_ramp.elements                                     # 蝋燭の高さがいちばん明るい
    e[0].position, e[0].color = 0, (.62, .22, .05, 1)
    e[1].position, e[1].color = 1, (.42, .13, .03, 1)
    k = e.new(.40)
    k.color = (1, .60, .26, 1)
    l.new(co.outputs["UV"], sep.inputs[0])
    l.new(sep.outputs[1], ramp.inputs[0])
    l.new(t.outputs["Color"], mx.inputs[6])
    l.new(ramp.outputs[0], mx.inputs[7])
    l.new(mx.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength
    o = mesh(vs, fs, m, smooth=True)
    lay = o.data.uv_layers.new(name="UVMap")
    lay.data.foreach_set("uv", [c for poly in o.data.polygons for vi in poly.vertices for c in uv[vi]])
    o.location, o.rotation_euler = (x, y, z), (0, 0, math.radians(turn))
    o.visible_shadow = False
    for s in (-1, 1):
        lathe([(0, -.014), (R * .60, -.014), (R * .62, 0), (R * .60, .014), (0, .014)], (x, y, z + s * H * .5), m_black, 40)
    tube([(x, y, z + H * .5), (x, y, top)], .005, m_black, 3)
    point((x, y, z - .02), watts, (1, .58, .27), .10)
    return o


# ---------- 元日（2027-01-01 で追加） ----------
def dawn_sky(az=0, glow=(1.0, .36, .08), low=(.060, .085, .150), high=(.004, .010, .034), strength=1.0, wide=.55, up=.10):
    """夜明け前の空。az 度（+y から右回り）の地平だけが明るい。wide=横の広がり、up=高さ。"""
    night_sky(low, high, strength)
    nt = bpy.context.scene.world.node_tree
    n, l = nt.nodes, nt.links
    bg = n["Background"]
    base = bg.inputs[0].links[0].from_socket
    sep = next(q for q in n if q.type == "SEPXYZ")

    def m(op, a, b):
        q = n.new("ShaderNodeMath")
        q.operation = op
        for s, v in zip(q.inputs, (a, b)):
            if isinstance(v, (int, float)):
                s.default_value = v
            else:
                l.new(v, s)
        return q.outputs[0]

    a = math.radians(az)
    x = m("SUBTRACT", m("MULTIPLY", sep.outputs[0], math.cos(a)), m("MULTIPLY", sep.outputs[1], math.sin(a)))
    front = m("GREATER_THAN", sep.outputs[1], 0)
    h = m("POWER", 2.718, m("MULTIPLY", m("ABSOLUTE", sep.outputs[2], 0), -1 / up))
    w = m("POWER", 2.718, m("MULTIPLY", m("POWER", m("DIVIDE", m("ABSOLUTE", x, 0), wide), 2), -1))
    k = m("MULTIPLY", m("MULTIPLY", h, w), front)
    r = n.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[1].position = 0, 1
    e[0].color, e[1].color = (0, 0, 0, 1), (*glow, 1)
    for p, c in ((.22, (.035, .030, .050)), (.50, (.26, .095, .055)), (.76, (.70, .23, .055))):
        q = e.new(p)
        q.color = (*c, 1)
    l.new(k, r.inputs[0])
    add = n.new("ShaderNodeVectorMath")
    l.new(base, add.inputs[0])
    l.new(r.outputs[0], add.inputs[1])
    l.new(add.outputs[0], bg.inputs[0])


def bamboo(x, y, z, L, r, m, m_cut, turn=0):
    """斜めに切った青竹。切り口は手前（-y）を向く。"""
    N, vs, fs, rows = 40, [], [], []
    node = .19
    zs = sorted({0, L} | {q + d for q in [node * k for k in range(1, int(L / node) + 1)] for d in (-.012, -.004, 0, .004, .012) if q + d < L - r * 3.2})
    for h in zs:
        d = min(abs(h - node * k) for k in range(1, 20))
        rr = r * (1.075 if d < .002 else 1.05 if d < .006 else 1)
        rows.append((h, rr))
    for i, (h, rr) in enumerate(rows):
        for k in range(N):
            a = 2 * math.pi * k / N
            top = (r * 1.75 * (1 + math.sin(a)) - r * 3.4) if i == len(rows) - 1 else 0
            vs.append((rr * math.cos(a), rr * math.sin(a), h + top))
    for i in range(len(rows) - 1):
        fs += [(i * N + k, i * N + (k + 1) % N, (i + 1) * N + (k + 1) % N, (i + 1) * N + k) for k in range(N)]
    o = mesh(vs, fs, m, smooth=True)
    top = vs[-N:]
    c = [(a * q, b * q, L + (h - L + r * 1.65) * q - r * 1.65 + e) for q, e in ((1.004, .001), (.80, 0), (.78, -.03)) for a, b, h in top]
    p = mesh(c, [(j * N + k, j * N + (k + 1) % N, (j + 1) * N + (k + 1) % N, (j + 1) * N + k) for j in range(2) for k in range(N)] + [tuple(range(2 * N, 3 * N))], m_cut)
    for q in (o, p):
        q.location, q.rotation_euler = (x, y, z), (0, 0, math.radians(turn))
    return o


def pine(x, y, z, m, m_twig, n=7, L=.30, up=.75, needle=.085, snow=None):
    """松の枝を束ねて挿したもの。針の一本ずつまで作り、見本の写しで増やす。"""
    tuft = []
    for _ in range(3):
        vs, fs = [], []
        for k in range(150):
            a, h = random.uniform(0, 6.28), random.uniform(0, .10)
            t = random.uniform(.35, 1.15)
            d = Vector((math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), math.cos(t))) * needle * random.uniform(.8, 1.15)
            s = d.cross(Vector((0, 0, 1))).normalized() * .0011
            b = len(vs)
            vs += [(s.x, s.y, h), (-s.x, -s.y, h), (d.x, d.y, h + d.z)]
            fs.append((b, b + 1, b + 2))
        o = mesh(vs, fs, m)
        o.hide_render = True
        tuft.append(o.data)
    for i in range(n):
        a = 2 * math.pi * i / n + random.uniform(-.3, .3)
        out = random.uniform(.25, .8)
        ln = L * random.uniform(.65, 1.1)
        d = Vector((math.cos(a) * out, math.sin(a) * out, up)).normalized()
        p0 = Vector((x, y, z))
        tube([p0, p0 + d * ln * .5, p0 + d * ln + Vector((0, 0, .02))], .005, m_twig, 2)
        for q in (.35, .55, .75, .97):
            for _ in range(2):
                o = bpy.data.objects.new("pine", random.choice(tuft))
                bpy.context.collection.objects.link(o)
                o.location = p0 + d * ln * q
                e = (d + Vector([random.gauss(0, .45) for _ in range(3)])).normalized()
                o.rotation_euler = e.to_track_quat("Z", "Y").to_euler()
        if snow and random.random() < .7:
            ball(p0 + d * ln * .85 + Vector((0, 0, .035)), random.uniform(.022, .036), snow, (1.5, 1.2, .55), 14)


def kadomatsu(x, y, z, bam, cut, pine_m, twig, straw, rope, snow, k=1.0, flip=1):
    """門松。竹三本・松・藁の胴に縄を三段。"""
    R = .150 * k
    for i in range(120):
        a = 2 * math.pi * i / 120
        q = R + random.uniform(-.004, .004)
        tube([(x + q * 1.05 * math.cos(a), y + q * 1.05 * math.sin(a), z - .05), (x + q * .97 * math.cos(a), y + q * .97 * math.sin(a), z + .2 * k), (x + q * 1.06 * math.cos(a), y + q * 1.06 * math.sin(a), z + (.40 + random.uniform(-.02, .012)) * k)], .0058 * k, straw, 2)
    lathe([(0, .34 * k), (R * .97, .34 * k)], (x, y, z), straw)
    for h, c in ((.09, 3), (.20, 3), (.31, 3)):
        for j in range(c):
            hemp([(x + (R * 1.05 + .008) * math.cos(a), y + (R * 1.05 + .008) * math.sin(a), z + h * k + j * .016 * k) for a in [2 * math.pi * q / 48 for q in range(49)]], .008 * k, rope)
    for dx, dy, L in ((-.056 * flip, .02, 1.02), (.050 * flip, .045, .86), (.004, -.052, .72)):
        bamboo(x + dx * k, y + dy * k, z + .1, L * k, .046 * k, bam, cut, turn=random.uniform(-6, 6))
    pine(x, y - .03, z + .33 * k, pine_m, twig, 11, .30 * k, .55, .085 * k, snow)


def shide(x, y, z, m, k=1.0):
    """注連縄に下げる紙垂。稲妻形に折った白い紙。"""
    w, h = .042 * k, .058 * k
    for i in range(4):
        u = x + (i % 2) * w * .55 + i * .006
        o = mesh([(u, y - .004 * i, z - i * h), (u + w, y - .004 * i - .003, z - i * h - .012 * k), (u + w, y - .004 * i - .006, z - (i + 1) * h - .012 * k), (u, y - .004 * i - .002, z - (i + 1) * h)], [(0, 1, 2, 3)], m, solid=.0008)


def yuzu(x, y, z, r, leaf=True):
    """柚子（橙の代わり）。葉つき。"""
    ym = bpy.data.materials.get("yuzu") or mat("yuzu", (.95, .55, .03), .38, vary=.25, vary_scale=14, bump=.7, bump_scale=60 * .05 / r)
    ball((x, y, z), r, ym, (1, 1, .87), 48)
    st = bpy.data.materials.get("stem") or mat("stem", (.05, .11, .025), .45, vary=.4, vary_scale=20, coat=.3)
    ball((x, y, z + r * .87), r * .14, st, (1, 1, 1.5), 12)
    if leaf:
        n, L, W = 14, r * 2.0, r * .52
        vs = []
        for i in range(n + 1):
            t = i / n
            w = W * math.sin(math.pi * t ** .8)
            for s in (-1, 0, 1):
                vs.append((x + L * t, y - r * .3 * t + s * w, z + r * .93 + r * .55 * math.sin(t * 2.4) - (0 if s else .06 * r) - .25 * r * t))
        mesh(vs, [(3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j) for i in range(n) for j in range(2)], st, True, .0006)


# ---------- 夢（水の張ったホーム） ----------
def pillow(x, y, z, m, L=.52, D=.34, H=.15, turn=0, tip=(0, 0), dent=.45):
    """枕。中央に頭の跡のくぼみと、そこへ寄るしわ。z は底の高さ。"""
    from mathutils import noise
    n, k = 90, 60
    vs, fs = [], []
    for side in (1, -1):
        b = len(vs)
        for j in range(k + 1):
            for i in range(n + 1):
                u, v = i / n * 2 - 1, j / k * 2 - 1
                e = max(0, (1 - u ** 4) * (1 - v ** 4)) ** .55      # ふくらみ
                px = u * L / 2 * (1 - .07 * (1 - v * v) * 0 - .06 * (1 - abs(v)) * abs(u) ** 6)
                py = v * D / 2 * (1 - .10 * (1 - abs(u)) * abs(v) ** 6)
                h = H / 2 * e
                if side > 0:
                    q = (u * 1.5) ** 2 + (v * 1.35) ** 2
                    h *= 1 - dent * math.exp(-q * 1.6)
                    a = math.atan2(v, u)
                    h += .006 * math.sin(a * 9 + 3 * noise.noise((u * 2, v * 2, 1))) * math.exp(-((math.sqrt(q) - 1.0) / .45) ** 2) * e
                h += .010 * noise.noise((u * 3.5, v * 2.6, side * 3)) * e + .003 * noise.noise((u * 12, v * 8, side)) * e
                vs.append((px, py, H / 2 + side * h))
        w = n + 1
        for j in range(k):
            for i in range(n):
                f = (b + j * w + i, b + j * w + i + 1, b + (j + 1) * w + i + 1, b + (j + 1) * w + i)
                fs.append(f if side > 0 else f[::-1])
    o = mesh(vs, fs, m, True)
    o.location, o.rotation_euler = (x, y, z), (math.radians(tip[0]), math.radians(tip[1]), math.radians(turn))
    return o


def snow_lip(x0, x1, y, z, m, out=.07, drop=.10, step=.05, seed=0):
    """縁からせり出して丸く垂れた雪（手前 -y 側）。z はホームの雪の上面。"""
    from mathutils import noise
    n, k, vs = int((x1 - x0) / step), 9, []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        w = 1 + .8 * noise.noise((x * .9, seed, 0)) + .45 * noise.noise((x * 3.7, seed, 5))
        for j in range(k + 1):
            a = math.pi * .95 * j / k
            vs.append((x, y + .16 - (.16 + out * max(.15, w)) * math.sin(min(a, math.pi / 2)) + (.05 * (a - math.pi / 2) if a > math.pi / 2 else 0),
                       z - drop * max(.3, w) * (1 - math.cos(a)) / 2))
    return mesh(vs, [(i * (k + 1) + j, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j + 1, (i + 1) * (k + 1) + j) for i in range(n) for j in range(k)], m, True)


def light_only(light, objs, name="real"):
    """その灯りが照らす物と影を落とす物を objs だけに限る（映り込みだけの列車が、本物の壁に影を落とさないように）。"""
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    for o in objs:
        if o.name not in c.objects:
            c.objects.link(o)
    light.light_linking.receiver_collection = light.light_linking.blocker_collection = c


def lake(name="lake", ripples=(), tint=(.006, .012, .022), mirror=.62, calm=1.0):
    """屋外の静かな水面の材質。ripples=[(x, y, 広がり, 強さ), ...] に輪の波紋。calm を下げると波立つ。"""
    m = water(name, tint, mirror)
    n, l = m.node_tree.nodes, m.node_tree.links

    def op(kind, a, b=None):
        q = n.new("ShaderNodeMath")
        q.operation = kind
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            elif v is not None:
                l.new(v, q.inputs[i])
        return q.outputs[0]
    tc, mp, t, b = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump")
    mp.inputs["Scale"].default_value = (.55, 1.5, 1)
    t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = 1.1, 2
    l.new(tc.outputs["Object"], mp.inputs[0])
    l.new(mp.outputs[0], t.inputs["Vector"])
    h = op("MULTIPLY", t.outputs[0], .5 / calm)
    for x, y, wide, amp in ripples:
        d = n.new("ShaderNodeVectorMath")
        d.operation = "DISTANCE"
        d.inputs[1].default_value = (x, y, 0)
        flat = n.new("ShaderNodeVectorMath")
        flat.operation = "MULTIPLY"
        flat.inputs[1].default_value = (1, 1, 0)
        l.new(tc.outputs["Object"], flat.inputs[0])
        l.new(flat.outputs[0], d.inputs[0])
        r = d.outputs["Value"]
        h = op("ADD", h, op("MULTIPLY", op("SINE", op("MULTIPLY", r, 2 * math.pi / .17)), op("MULTIPLY", op("EXPONENT", op("DIVIDE", r, -wide)), amp)))
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = 1, .010
    l.new(h, b.inputs["Height"])
    for q in n:
        if q.type == "BSDF_GLOSSY":
            l.new(b.outputs[0], q.inputs["Normal"])
    return m


# ---------- 旅の荷物（2027-01-03 で追加） ----------
def group(make, *a, **k):
    """make() が作った物をひとまとめにして、親の空オブジェクトを返す（正面 -y、床が z=0、中心が原点）。"""
    had = set(bpy.data.objects)
    make(*a, **k)
    r = bpy.data.objects.new("grp", None)
    bpy.context.collection.objects.link(r)
    for o in set(bpy.data.objects) - had - {r}:
        if o.parent is None:
            o.parent = r
    return r


def place(r, x, y, z=0.0, turn=0.0, k=1.0, lean=0.0):
    r.location, r.rotation_euler, r.scale = (x, y, z), (math.radians(lean), 0, math.radians(turn)), (k, k, k)
    return r


def copy_group(r):
    """group() の写し。形は共有するので、何十個並べても軽い。"""
    q = r.copy()
    bpy.context.collection.objects.link(q)
    for c in r.children:
        d = c.copy()
        bpy.context.collection.objects.link(d)
        d.parent = q
    return q


def shadow_only(objs):
    """影だけを落とす物にする（姿も映り込みも写らない）。"""
    for o in objs:
        o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
        o.visible_shadow = True


def soft(L, D, H, m, e=.35, f=.35, n=96, k=64, shape=None, seed=0, puff=.006):
    """布の袋の胴。e=上下の丸み、f=平面の丸み（小さいほど角ばる）。shape(u 角度, t 高さ0-1, x, y, z) で形を足す。"""
    from mathutils import noise
    pw = lambda c, q: math.copysign(abs(c) ** q, c)
    vs = []
    for j in range(k + 1):
        b = -math.pi / 2 + math.pi * j / k
        for i in range(n):
            a = 2 * math.pi * i / n
            x, y, z = L / 2 * pw(math.cos(b), e) * pw(math.cos(a), f), D / 2 * pw(math.cos(b), e) * pw(math.sin(a), f), H / 2 * (1 + pw(math.sin(b), e))
            q = puff * (noise.noise((x * 9 + seed, y * 9, z * 9)) + .5 * noise.noise((x * 22, y * 22 + seed, z * 15)))
            x, y = x + q * math.cos(a), y + q * math.sin(a) * 1.4
            if shape:
                x, y, z = shape(a, z / H, x, y, z)
            vs.append((x, y, z))
    return mesh(vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)], m, True)


def arch(x0, x1, y, z, h, r, m, sag=0.0):
    """持ち手（x0〜x1 を結ぶ弓なり）。sag で手前へ倒れる。"""
    return tube([((x0 + x1) / 2 - (x1 - x0) / 2 * math.cos(t), y - sag * math.sin(t), z + h * math.sin(t) ** .7) for t in [math.pi * i / 24 for i in range(25)]], r, m, 4)


def trunk(m, m_edge, m_brass, L=.64, H=.42, D=.19):
    """革の旅行鞄。角当て・二本の帯・真鍮の留め金。"""
    box(-L / 2, L / 2, -D / 2, D / 2, .006, H, m, .022, 5)
    for y in (-D * .17, D * .17):                                   # 蓋の合わせ目の縁
        box(-L / 2 - .002, L / 2 + .002, y - .005, y + .005, .004, H + .002, m_edge, .004)
    for sx in (-1, 1):
        for sz in (0, 1):
            for sy in (-1, 1):
                x, z = sx * (L / 2 - .030), .006 + .030 if not sz else H - .030
                box(x - .034, x + .034, sy * (D / 2 - .030) - .034, sy * (D / 2 - .030) + .034, z - .034, z + .034, m_edge, .020, 4)
                for u, v in ((.014, -.014), (-.016, .012)):
                    bead((x + sx * u, sy * (D / 2 + .004), z + (1 if sz else -1) * v), .0036, m_brass, (1, .6, 1))
        x = sx * L * .27                                          # 帯
        box(x - .016, x + .016, -D / 2 - .0045, D / 2 + .0045, .001, H + .0045, m_edge, .003)
        z = H * .70
        for a, b, c, d in ((-.023, .023, .017, .022), (-.023, .023, -.022, -.017), (-.023, -.018, -.022, .022), (.018, .023, -.022, .022)):
            box(x + a, x + b, -D / 2 - .010, -D / 2 - .004, z + c, z + d, m_brass, .0015)
        x = sx * L * .15                                          # 留め金
        box(x - .020, x + .020, -D * .17 - .020, -D * .17 + .035, H, H + .006, m_brass, .002)
        box(x - .012, x + .012, -D * .17 - .012, -D * .17 + .020, H + .004, H + .012, m_brass, .003)
    arch(-.075, .075, 0, H + .006, .042, .0095, m_edge)
    for s in (-1, 1):
        ball((s * .075, 0, H + .008), .013, m_brass, (1, .7, .8), 16)


def boston(m, m_trim, m_brass, L=.54, H=.29, D=.27):
    """布の手提げ鞄（ボストンバッグ）。"""
    def sh(a, t, x, y, z):
        y *= 1 - .50 * max(0, t - .35) ** 1.3 / .57
        z -= .022 * max(0, t - .5) * 2 * math.cos(x / L * math.pi) ** 2
        return x, y, z
    soft(L, D, H, m, .30, .42, shape=sh, puff=.010, seed=4)
    tube([(x, 0, H - .018 * math.cos(x / L * math.pi) ** 2 + .001) for x in [-L * .40 + L * .8 * i / 30 for i in range(31)]], .0045, m_brass, 3)
    for sy in (-1, 1):
        for s in (-1, 1):
            x = s * .105
            pts = []
            for t in [i / 12 for i in range(13)]:
                yy = D / 2 * (1 - .50 * max(0, t * .82 - .35) ** 1.3 / .57) * max(.2, math.cos((t * .82 * 2 - 1) * 1.15)) ** .30 + .004
                pts.append((x, sy * yy, .015 + t * .82 * H))
            for p, q in zip(pts, pts[1:]):
                mesh([(p[0] - .014, p[1], p[2]), (p[0] + .014, p[1], p[2]), (q[0] + .014, q[1], q[2]), (q[0] - .014, q[1], q[2])], [(0, 1, 2, 3)], m_trim, solid=.004)
        arch(-.105, .105, sy * .075, H * .80, .145 if sy < 0 else .165, .0085, m_trim, sag=.05)


def furoshiki(m, S=.36, H=.27):
    """四角い物を包んだ風呂敷。上で結び、両の耳が立つ。"""
    from mathutils import noise
    def sh(a, t, x, y, z):
        r = math.hypot(x, y) / (S / 2)
        k = max(0, t - .55) / .45
        q = .012 * k * (math.sin(a * 11 + 2 * noise.noise((a, 1, 0))) + .6 * math.sin(a * 19 + 1)) + .005 * (1 - k) * math.sin(a * 4 + t * 6)
        x, y = x + q * math.cos(a), y + q * math.sin(a)
        return x, y, z + .050 * k * max(0, 1 - r) ** 1.5 + q * .5 * k
    soft(S, S * .92, H, m, .42, .36, 160, 72, shape=sh, puff=.008, seed=9)
    z = H + .045
    ball((0, -.004, z), .034, m, (1.25, 1, .85), 24)
    ball((.012, -.022, z + .006), .024, m, (.8, .8, 1.25), 20)
    for s in (-1, 1):                                              # 耳
        vs, n, k = [], 18, 14
        for j in range(k + 1):
            t = j / k
            w = .018 + .062 * math.sin(min(1, t * 1.25) * 1.9) * (1 - t) ** .55 + .002
            for i in range(n + 1):
                u = i / n * 2 - 1
                vs.append((s * (.022 + .135 * t - .03 * t * t) + .012 * u * t * s, u * w * .8 + .010 * math.sin(u * 5 + t * 4) * (1 - t * .4), z + .075 * math.sin(t * 2.3) + .012 * math.cos(u * 7) * (1 - t) - .02 * abs(u) * t))
        o = mesh(vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)], m, True, solid=.004)


def paper_bag(m, m_string, m_print, label="", L=.33, H=.40, D=.13, font=None):
    """手提げの紙袋。口は開いていて、紐の持ち手が付く。"""
    from mathutils import noise
    n, k, ring = 24, 18, []
    per = [(-L / 2 + L * i / n, -D / 2) for i in range(n)] + [(L / 2, -D / 2 + D * i / 10) for i in range(10)] + [(L / 2 - L * i / n, D / 2) for i in range(n)] + [(-L / 2, D / 2 - D * i / 10) for i in range(10)]
    vs = []
    for j in range(k + 1):
        t = j / k
        for i, (x, y) in enumerate(per):
            side = abs(abs(x) - L / 2) < 1e-6
            x2 = x - math.copysign(.020 * t * (1 - abs(y) / (D / 2)), x) if side else x    # 脇の折り目は内へ入る
            y2 = y * (1 - .25 * t) + .006 * t * noise.noise((x * 12, t * 4, y * 9 + 3))
            vs.append((x2 * (1 + .01 * t), y2, .002 + H * t + .003 * noise.noise((x * 7, y * 7, 5)) * t))
    w = len(per)
    o = mesh(vs, [(j * w + i, j * w + (i + 1) % w, (j + 1) * w + (i + 1) % w, (j + 1) * w + i) for j in range(k) for i in range(w)], m, False, solid=.0012)
    mesh([(-L / 2, -D / 2, .003), (L / 2, -D / 2, .003), (L / 2, D / 2, .003), (-L / 2, D / 2, .003)], [(0, 1, 2, 3)], m)
    for s in (-1, 1):
        arch(-.065, .065, s * D * .36, H - .012, .095 if s < 0 else .110, .0032, m_string, sag=.012 * -s)
    y = -D / 2 - .0005
    f = lambda z: y * (1 - .25 * z / H) - .0035
    for z in (.060, .074):
        box(-L / 2 + .012, L / 2 - .012, f(z), f(z) + .001, z, z + (.009 if z < .07 else .003), m_print)
    if label:
        text(label, (0, f(H * .56) - .001, H * .56), .070, m_print, rot=(90 - 3, 0, 0), depth=.0002)


def wicker(name="wicker", c1=(.44, .29, .13), c2=(.17, .095, .04)):
    """柳行李の編み目。"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Roughness"].default_value = .55
    tc, sp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sp.inputs[0])
    def op(k, a, b=None):
        q = n.new("ShaderNodeMath")
        q.operation = k
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                l.new(v, q.inputs[i])
        return q.outputs[0]
    h = op("ADD", sp.outputs[0], sp.outputs[1])
    row = op("MULTIPLY", sp.outputs[2], 95)
    odd = op("MULTIPLY", op("MODULO", op("FLOOR", op("ADD", row, 100)), 2), math.pi)
    a = op("ABSOLUTE", op("SINE", op("ADD", op("MULTIPLY", h, 150), odd)))
    b = op("SINE", op("MULTIPLY", op("FRACT", op("ADD", row, 100)), math.pi))
    v = op("MULTIPLY", op("POWER", b, .6), op("ADD", op("MULTIPLY", a, .6), .4))
    r = n.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*c2, 1), (*c1, 1)
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .1, .75
    l.new(v, r.inputs[0])
    t = n.new("ShaderNodeTexNoise")
    t.inputs["Scale"].default_value = 9
    l.new(tc.outputs["Object"], t.inputs["Vector"])
    mx = n.new("ShaderNodeMixRGB")
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = .8
    l.new(r.outputs[0], mx.inputs[1])
    l.new(t.outputs[0], mx.inputs[2])
    g = n.new("ShaderNodeGamma")
    g.inputs[1].default_value = .75
    l.new(mx.outputs[0], g.inputs[0])
    l.new(g.outputs[0], p.inputs["Base Color"])
    bp = n.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .9, .004
    l.new(v, bp.inputs["Height"])
    l.new(bp.outputs[0], p.inputs["Normal"])
    return m


def kori(m, m_edge, m_rope, L=.56, H=.30, D=.34):
    """麻縄で括った柳行李。"""
    box(-L / 2 + .012, L / 2 - .012, -D / 2 + .012, D / 2 - .012, .004, H * .6, m, .022, 4)
    box(-L / 2, L / 2, -D / 2, D / 2, H * .30, H, m, .026, 4)
    for s in (-1, 1):
        for z in (H * .31,):
            box(-L / 2 - .003, L / 2 + .003, s * D / 2 - .004, s * D / 2 + .004, z - .008, z + .008, m_edge, .003)
            box(s * L / 2 - .004, s * L / 2 + .004, -D / 2, D / 2, z - .008, z + .008, m_edge, .003)
        for t in (-1, 1):                                         # 角の革
            box(s * (L / 2 - .028) - .031, s * (L / 2 - .028) + .031, t * (D / 2 - .028) - .031, t * (D / 2 - .028) + .031, H - .055, H + .003, m_edge, .018, 4)
    e, y, r = .010, D / 2 + .007, .0075
    for x in (-L * .24, L * .24):
        hemp([(x, -y + .02, .004), (x, -y, .02), (x, -y, H - .02), (x, -y + .022, H + e), (x, y - .022, H + e), (x, y, H - .02), (x, y, .02)], r, m_rope)
    X = L / 2 + .007
    hemp([(-X, 0, .02), (-X, 0, H - .02), (-X + .022, 0, H + e), (X - .022, 0, H + e), (X, 0, H - .02), (X, 0, .02)], r, m_rope)
    for s in (-1, 1):
        ball((s * L * .24, 0, H + e + .006), .017, m_rope, (1.1, 1, .8), 16)
    arch(-.075, .075, 0, H + e + .006, .055, .009, m_rope)


def carton(m, m_tape, m_string, m_print, label="みかん", L=.40, H=.27, D=.30):
    """紐を掛けた段ボール箱。"""
    box(-L / 2, L / 2, -D / 2, D / 2, .002, H, m, .004, 2)
    box(-L / 2 - .001, L / 2 + .001, -.026, .026, H - .05, H + .0012, m_tape, .001)
    text(label, (-L * .02, -D / 2 - .0008, H * .52), .088, m_print, depth=.0002)
    for z in (H * .18, H * .84):
        box(-L / 2 + .02, L / 2 - .02, -D / 2 - .0008, -D / 2, z, z + .005, m_print)
    for x in (-L * .36, L * .36):
        tube([(x, -D / 2 - .002, .004), (x, -D / 2 - .003, H - .004), (x, -D / 2 + .004, H + .003), (x, D / 2 - .004, H + .003), (x, D / 2 + .003, H - .004), (x, D / 2 + .003, .004)], .0026, m_string, 2)
    tube([(-L / 2 - .003, 0, .004), (-L / 2 - .003, 0, H), (-L / 2 + .004, 0, H + .006), (L / 2 - .004, 0, H + .006), (L / 2 + .003, 0, H), (L / 2 + .003, 0, .004)], .0026, m_string, 2)
    arch(-.07, .07, 0, H + .006, .050, .0032, m_string)


def rucksack(m, m_trim, m_brass, L=.34, H=.45, D=.20):
    """帆布の背負い袋（リュックサック）。"""
    sh = lambda a, t, x, y, z: (x * (1.06 - .22 * t), y * (1.1 - .30 * t) - .010 * t, z)
    soft(L, D, H * .93, m, .34, .48, shape=sh, puff=.011, seed=17)
    soft(L * .62, .085, H * .36, m, .28, .45, 64, 40, puff=.005, seed=2).location = (0, -D / 2 - .020, H * .08)
    def flap(a, t, x, y, z):
        return x, y - .045 * max(0, .5 - t) * 2, z - .03 * (x / (L / 2)) ** 2
    soft(L * .88, D * 1.02, H * .36, m, .26, .46, 80, 44, shape=flap, puff=.006, seed=31).location = (0, -.022, H * .64)
    for s in (-1, 1):
        x = s * L * .20
        y = -D / 2 - .050
        box(x - .011, x + .011, y - .003, y + .003, H * .40, H * .76, m_trim, .002, rot=(6, 0, 0))
        for a, b, c, d in ((-.017, .017, .012, .016), (-.017, .017, -.016, -.012), (-.017, -.013, -.016, .016), (.013, .017, -.016, .016)):
            box(x + a, x + b, y - .010, y - .005, H * .50 + c, H * .50 + d, m_brass, .001)
        tube([(s * .05, D / 2 - .03, H * .90), (s * .11, D / 2 + .05, H * .80), (s * .15, D / 2 + .07, H * .45), (s * .14, D / 2 + .01, .05)], .012, m_trim, 3)
    arch(-.035, .035, .03, H * .965, .045, .008, m_trim)


def luggage_tag(x, y, z, m, m_ink, m_string, body="", top=None, turn=0, w=.040, h=.078, font=None):
    """荷札（正面 -y）。top から紐で下がる。z は札の上端。"""
    a = math.radians(turn)
    q = lambda u, v, f=0: (x + u * math.cos(a) + f * math.sin(a), y + u * math.sin(a) - f * math.cos(a), z + v)
    mesh([q(-w / 2, -h), q(w / 2, -h), q(w / 2, -.012), q(w * .28, 0), q(-w * .28, 0), q(-w / 2, -.012)], [(0, 1, 2, 3, 4, 5)], m, solid=.0008)
    ball(q(0, -.009, .0008), .0035, m_ink, (1, .3, 1), 12)
    if top:
        tube([top, tuple((p + r) / 2 + e for p, r, e in zip(top, q(0, -.009, .002), (.002, -.004, 0))), q(0, -.009, .002)], .0012, m_string, 2)
    if body:
        text(body, q(0, -h * .56, .0012), w * .72, m_ink, rot=(90, 0, turn), depth=.0001)


def xray(name, color, edge=1.0, face=.06, power=1.6):
    """透視写真の材質。重なるほど明るくなる。edge=輪郭、face=正面の面の濃さ。"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    lw, pw, mu, ad = n.new("ShaderNodeLayerWeight"), n.new("ShaderNodeMath"), n.new("ShaderNodeMath"), n.new("ShaderNodeMath")
    lw.inputs[0].default_value = .5
    pw.operation, mu.operation = "POWER", "MULTIPLY"
    pw.inputs[1].default_value, mu.inputs[1].default_value, ad.inputs[1].default_value = power, edge, face
    e, t, s = n.new("ShaderNodeEmission"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeAddShader")
    e.inputs[0].default_value = (*color, 1)
    l.new(lw.outputs["Facing"], pw.inputs[0])
    l.new(pw.outputs[0], mu.inputs[0])
    l.new(mu.outputs[0], ad.inputs[0])
    l.new(ad.outputs[0], e.inputs[1])
    l.new(e.outputs[0], s.inputs[0])
    l.new(t.outputs[0], s.inputs[1])
    l.new(s.outputs[0], n["Material Output"].inputs[0])
    return m


def luggage_mats():
    """荷物の材質一式。"""
    L = lambda n, c, d, **k: mat(n, c, k.pop("rough", .42), vary=.6, vary_scale=k.pop("vs", 9), bump=.35, bump_scale=130, color2=d, coat=.18, **k)
    F = lambda n, c, **k: mat(n, c, .92, vary=.28, vary_scale=14, bump=.35, bump_scale=420, sheen=.25, **k)
    return dict(
        brown=L("lea1", (.23, .095, .038), (.085, .032, .014)), black=L("lea2", (.050, .040, .036), (.016, .013, .012)), tan=L("lea3", (.40, .22, .10), (.19, .085, .032)),
        edge=L("edge", (.11, .042, .018), (.045, .018, .009)), brass=mat("lbrass", (.62, .43, .17), .32, 1, vary=.5, vary_scale=60, color2=(.22, .14, .06)),
        navy=F("can1", (.030, .050, .105)), olive=F("can2", (.115, .115, .055)), wine=F("can3", (.20, .030, .038)), grey=F("can4", (.16, .16, .155)),
        purple=F("fu1", (.15, .050, .20)), green=F("fu2", (.030, .135, .075)), red=F("fu3", (.36, .035, .028)),
        paper=mat("bagp", (.66, .60, .47), .75, vary=.12, vary_scale=5, bump=.15, bump_scale=30), white=mat("bagw", (.74, .73, .69), .6, vary=.08, bump=.1, bump_scale=24),
        card=mat("card", (.42, .27, .14), .85, vary=.22, vary_scale=6, bump=.12, bump_scale=60), tape=mat("tape", (.50, .36, .20), .4),
        string=mat("lstr", (.55, .42, .25), .9), rope=mat("lrope", (.44, .32, .17), .92, vary=.35, vary_scale=60, bump=.4, bump_scale=300),
        print=mat("lpr", (.50, .10, .035), .7), ink=mat("link", (.02, .02, .025), .6), tag=mat("ltag", (.74, .66, .48), .85, vary=.2, vary_scale=16), wicker=wicker())


def cutout(kind, m):
    """影絵の人（x-z の平らな板。月に正面を向けて立てる）。kind: coat / hat / skirt / child / cane。
    立体の person() は影にすると肩と首がつぶれるので、影だけを見せたいときはこちら。child は親の scale を .66 にする。"""
    def disc(x, z, rx, rz):
        mesh([(x + rx * math.cos(a), 0, z + rz * math.sin(a)) for a in [2 * math.pi * i / 40 for i in range(40)]], [tuple(range(40))], m)
    def poly(*p):
        mesh([(x, 0, z) for x, z in p], [tuple(range(len(p)))], m)
    half = {"coat": [(.055, 1.50), (.13, 1.45), (.225, 1.40), (.245, 1.30), (.205, 1.0), (.235, .60)], "skirt": [(.050, 1.47), (.11, 1.43), (.19, 1.37), (.205, 1.26), (.15, 1.02), (.27, .42)]}
    b = half["skirt" if kind == "skirt" else "coat"]
    poly(*([(x, z) for x, z in b] + [(-x, z) for x, z in reversed(b)]))
    for s in (-1, 1):
        lo = .44 if kind == "skirt" else .62
        poly((s * .035, lo), (s * .15, lo), (s * .125, .05), (s * .15, 0), (s * .035, 0), (s * .05, .05))
        poly((s * .20, 1.39), (s * .245, 1.36), (s * .315, 1.02), (s * .30, .74), (s * .245, .74), (s * .255, 1.02))
        disc(s * .272, .72, .036, .050)
    poly((-.050, 1.46), (.050, 1.46), (.046, 1.60), (-.046, 1.60))
    disc(0, 1.685, .100, .128)
    if kind == "hat":
        poly((-.20, 1.735), (.20, 1.735), (.19, 1.765), (-.19, 1.765))
        poly((-.115, 1.75), (.115, 1.75), (.10, 1.885), (.02, 1.865), (-.10, 1.885))
    elif kind == "skirt":
        disc(.045, 1.835, .060, .055)
    elif kind == "child":
        disc(0, 1.80, .125, .095)
        disc(0, 1.915, .042, .042)
    elif kind == "cane":
        poly((.285, .74), (.305, .74), (.40, 0), (.375, 0))
