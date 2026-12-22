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
