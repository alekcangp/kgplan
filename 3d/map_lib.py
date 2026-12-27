"""Helpers for the 3D territory map (procedural geometry + materials)."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

MATS = {}
ICO1 = None
ICO2 = None

# ---------------------------------------------------------------- coordinates
def X(u):
    return -7.0 + 14.0 * u

def Y(v):
    return 5.0 - 10.0 * v

def R(u0, v0, u1, v1):
    """rect in uv -> (cx, cy, sx, sy) in metres"""
    return (X((u0 + u1) / 2), Y((v0 + v1) / 2), abs(X(u1) - X(u0)), abs(Y(v1) - Y(v0)))

def rect_xy(u0, v0, u1, v1):
    x0, x1 = X(u0), X(u1)
    y0, y1 = Y(v0), Y(v1)  # y0 > y1
    return (x0, y1, x1, y0)

# ---------------------------------------------------------------- materials
def mat_simple(name, col, rough=0.6, metal=0.0, spec=0.5, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (col[0], col[1], col[2], 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = spec
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
    MATS[name] = m
    return m

def mat_noise(name, c1, c2, scale=4.0, detail=6.0, rough=0.8, metal=0.0,
              bump=0.0, bump_scale=20.0, ramp=(0.35, 0.65), coord='Object', spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new('ShaderNodeTexCoord')
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    nt.links.new(tc.outputs[coord], n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = ramp[0]
    cr.color_ramp.elements[0].color = (c1[0], c1[1], c1[2], 1)
    cr.color_ramp.elements[1].position = ramp[1]
    cr.color_ramp.elements[1].color = (c2[0], c2[1], c2[2], 1)
    nt.links.new(n.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = spec
    if bump > 0.0:
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        bp.inputs['Distance'].default_value = 0.01
        bp.invert = True
        nt.links.new(n.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    MATS[name] = m
    return m

def mat_ribbed(name, col, metal=0.8, rough=0.35, period=0.02, strength=0.45, axis='X'):
    """corrugated / ribbed metal roof. axis='X' -> corrugation varies along X (ribs run along Y)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    if axis == 'Y':
        mp.inputs['Rotation'].default_value = (0.0, 0.0, math.radians(90))
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    w = nt.nodes.new('ShaderNodeTexWave')
    w.wave_type = 'BANDS'
    w.bands_direction = 'X'
    w.wave_profile = 'SIN'
    w.inputs['Scale'].default_value = 2 * math.pi / period
    w.inputs['Distortion'].default_value = 0.0
    nt.links.new(mp.outputs['Vector'], w.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = strength
    bp.inputs['Distance'].default_value = 0.012
    bp.invert = True
    nt.links.new(w.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.25
    cr.color_ramp.elements[0].color = (col[0] * 0.72, col[1] * 0.72, col[2] * 0.72, 1)
    cr.color_ramp.elements[1].position = 0.75
    cr.color_ramp.elements[1].color = (col[0], col[1], col[2], 1)
    nt.links.new(w.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    MATS[name] = m
    return m

def mat_planks(name, c1, c2, period=0.045, rough=0.7, axis='X', bump=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    if axis == 'Y':
        mp.inputs['Rotation'].default_value = (0.0, 0.0, math.radians(90))
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    w = nt.nodes.new('ShaderNodeTexWave')
    w.wave_type = 'BANDS'
    w.bands_direction = 'X'
    w.wave_profile = 'SAW'
    w.inputs['Scale'].default_value = 2 * math.pi / period
    w.inputs['Distortion'].default_value = 0.4
    nt.links.new(mp.outputs['Vector'], w.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.05
    cr.color_ramp.elements[0].color = (c1[0], c1[1], c1[2], 1)
    cr.color_ramp.elements[1].position = 0.45
    cr.color_ramp.elements[1].color = (c2[0], c2[1], c2[2], 1)
    nt.links.new(w.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = bump
    bp.inputs['Distance'].default_value = 0.01
    bp.invert = True
    nt.links.new(w.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = rough
    MATS[name] = m
    return m

# ---------------------------------------------------------------- mesh builder
class MB:
    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []
        self.fm = []
        self.mats = []
        self.smooth = []

    def mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def add(self, verts, faces, mat, smooth=False):
        b = len(self.verts)
        mi = self.mi(mat)
        for v in verts:
            self.verts.append((float(v[0]), float(v[1]), float(v[2])))
        for f in faces:
            self.faces.append(tuple(b + i for i in f))
            self.fm.append(mi)
            self.smooth.append(smooth)

    def box(self, cx, cy, z0, sx, sy, sz, mat, rotz=0.0):
        hx, hy = sx / 2.0, sy / 2.0
        z1 = z0 + sz
        c, s = math.cos(rotz), math.sin(rotz)
        pts = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
        vs = [(cx + x * c - y * s, cy + x * s + y * c, z) for z in (z0, z1) for x, y in pts]
        self.add(vs, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)

    def wbox(self, u0, v0, u1, v1, z0, h, mat, inset=0.0, inset_u=None, inset_v=None):
        cx, cy, sx, sy = R(u0, v0, u1, v1)
        iu = inset if inset_u is None else inset_u
        iv = inset if inset_v is None else inset_v
        self.box(cx, cy, z0, max(sx - 2 * iu, 1e-4), max(sy - 2 * iv, 1e-4), h, mat)


def realize(mb, collection, loc=None, rotz=0.0):
    me = bpy.data.meshes.new(mb.name)
    me.from_pydata(mb.verts, [], mb.faces)
    for mname in mb.mats:
        me.materials.append(MATS[mname])
    if len(me.polygons) == len(mb.fm):
        me.polygons.foreach_set('material_index', mb.fm)
        me.polygons.foreach_set('use_smooth', [1 if s else 0 for s in mb.smooth])
    me.update()
    ob = bpy.data.objects.new(mb.name, me)
    collection.objects.link(ob)
    if loc is not None:
        ob.location = loc
    if rotz:
        ob.rotation_euler = (0.0, 0.0, rotz)
    return ob

# ---------------------------------------------------------------- flat helpers
def flat_poly(mb, pts, z, mat):
    """horizontal polygon from (x,y) points, auto oriented to +Z"""
    area = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        area += x1 * y2 - x2 * y1
    if area < 0:
        pts = list(reversed(pts))
    mb.add([(p[0], p[1], z) for p in pts], [tuple(range(n))], mat)

def flat_rect(mb, u0, v0, u1, v1, z, mat):
    x0, y0, x1, y1 = rect_xy(u0, v0, u1, v1)
    flat_poly(mb, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, mat)

def flat_rect_rot(mb, cx, cy, sx, sy, z, mat, rotz=0.0):
    c, s = math.cos(rotz), math.sin(rotz)
    hx, hy = sx / 2, sy / 2
    pts = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))]
    flat_poly(mb, pts, z, mat)

def strip(mb, pts_uv, width_m, z, mat, caps=True):
    """flat ribbon along uv polyline"""
    pts = [(X(u), Y(v)) for u, v in pts_uv]
    n = len(pts)
    L = []
    Rr = []
    for i in range(n):
        if i == 0:
            tx, ty = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
        elif i == n - 1:
            tx, ty = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
        else:
            tx, ty = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        l = math.hypot(tx, ty) or 1.0
        tx, ty = tx / l, ty / l
        nx, ny = -ty, tx  # left
        hw = width_m / 2.0
        L.append((pts[i][0] + nx * hw, pts[i][1] + ny * hw))
        Rr.append((pts[i][0] - nx * hw, pts[i][1] - ny * hw))
    for i in range(n - 1):
        flat_poly(mb, [Rr[i], Rr[i + 1], L[i + 1], L[i]], z, mat)
    if caps:
        hw = width_m / 2.0
        for end in (0, n - 1):
            if end == 0:
                ox, oy = pts[0][0] - pts[1][0], pts[0][1] - pts[1][1]
            else:
                ox, oy = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
            l = math.hypot(ox, oy) or 1.0
            ox, oy = ox / l, oy / l
            nx, ny = -oy, ox
            cx0, cy0 = pts[end]
            arc = []
            for k in range(9):
                a = -math.pi / 2 + math.pi * k / 8.0
                dx = math.cos(a) * nx + math.sin(a) * ox
                dy = math.cos(a) * ny + math.sin(a) * oy
                arc.append((cx0 + dx * hw, cy0 + dy * hw))
            arc.append((cx0, cy0))
            flat_poly(mb, arc, z, mat)


def strip_prism(mb, pts_uv, width_m, z0, z1, mat):
    """raised strip (curb, low wall) with top and sides"""
    pts = [(X(u), Y(v)) for u, v in pts_uv]
    n = len(pts)
    L, Rr = [], []
    for i in range(n):
        if i == 0:
            tx, ty = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
        elif i == n - 1:
            tx, ty = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
        else:
            tx, ty = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        l = math.hypot(tx, ty) or 1.0
        tx, ty = tx / l, ty / l
        nx, ny = -ty, tx
        hw = width_m / 2.0
        L.append((pts[i][0] + nx * hw, pts[i][1] + ny * hw))
        Rr.append((pts[i][0] - nx * hw, pts[i][1] - ny * hw))
    for i in range(n - 1):
        flat_poly(mb, [Rr[i], Rr[i + 1], L[i + 1], L[i]], z1, mat)
        # left side
        mb.add([(L[i][0], L[i][1], z0), (L[i + 1][0], L[i + 1][1], z0),
                (L[i + 1][0], L[i + 1][1], z1), (L[i][0], L[i][1], z1)], [(0, 1, 2, 3)], mat)
        # right side
        mb.add([(Rr[i + 1][0], Rr[i + 1][1], z0), (Rr[i][0], Rr[i][1], z0),
                (Rr[i][0], Rr[i][1], z1), (Rr[i + 1][0], Rr[i + 1][1], z1)], [(0, 1, 2, 3)], mat)
    # end caps
    for i, s in ((0, -1), (n - 1, 1)):
        mb.add([(L[i][0], L[i][1], z0), (Rr[i][0], Rr[i][1], z0),
                (Rr[i][0], Rr[i][1], z1), (L[i][0], L[i][1], z1)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], mat)

# ---------------------------------------------------------------- revolved shapes
def rot_from_z(d):
    d = Vector(d)
    if d.length < 1e-9:
        return Matrix.Identity(3)
    d = d.normalized()
    if d.z > 0.99999:
        return Matrix.Identity(3)
    if d.z < -0.99999:
        return Matrix.Rotation(math.pi, 3, 'X')
    axis = Vector((0, 0, 1)).cross(d).normalized()
    ang = math.acos(max(-1.0, min(1.0, d.z)))
    return Matrix.Rotation(ang, 3, axis)

def lathe(mb, profile, seg, loc=(0, 0, 0), rot=None, cap_start=False, cap_end=False, smooth=True):
    """profile: list of (r, z) or (r, z, mat_for_segment_to_next). Revolve around local Z (CCW)."""
    rings = []
    for i, p in enumerate(profile):
        r, z = p[0], p[1]
        m = p[2] if len(p) > 2 else profile[min(i, len(profile) - 2)][2]
        rings.append((r, z, m))
    lv = []  # local verts
    ridx = []  # per ring: list of indices or single index for pole
    for (r, z, m) in rings:
        if r <= 1e-7:
            ridx.append([len(lv)])
            lv.append(Vector((0, 0, z)))
        else:
            ids = []
            for j in range(seg):
                a = 2 * math.pi * j / seg
                ids.append(len(lv))
                lv.append(Vector((r * math.cos(a), r * math.sin(a), z)))
            ridx.append(ids)
    faces = []  # (indices, mat)
    for i in range(len(rings) - 1):
        A, B = ridx[i], ridx[i + 1]
        mat = rings[i][2]
        if len(A) == 1 and len(B) == 1:
            continue
        if len(A) == 1:
            for j in range(seg):
                j2 = (j + 1) % seg
                faces.append(((A[0], B[j2], B[j]), mat))
        elif len(B) == 1:
            for j in range(seg):
                j2 = (j + 1) % seg
                faces.append(((A[j], A[j2], B[0]), mat))
        else:
            for j in range(seg):
                j2 = (j + 1) % seg
                faces.append(((A[j], A[j2], B[j2], B[j]), mat))
    if cap_start and len(ridx[0]) > 1:
        faces.append((tuple(reversed(ridx[0])), rings[0][2]))
    if cap_end and len(ridx[-1]) > 1:
        faces.append((tuple(ridx[-1]), rings[-1][2]))
    # transform & add
    if rot is None:
        rot = Matrix.Identity(3)
    lxv, lyv, lzv = loc
    wv = []
    for v in lv:
        w = rot @ v
        wv.append((w.x + lxv, w.y + lyv, w.z + lzv))
    base = len(mb.verts)
    by_mat = {}
    for f, m in faces:
        by_mat.setdefault(m, []).append(tuple(base + k for k in f))
    for m, fl in by_mat.items():
        mi = mb.mi(m)
        mb.verts.extend((float(v[0]), float(v[1]), float(v[2])) for v in wv)
        mb.faces.extend(fl)
        mb.fm.extend([mi] * len(fl))
        mb.smooth.extend([smooth] * len(fl))

def tube(mb, p0, p1, r0, r1, mat, seg=10, smooth=True, caps=True):
    p0 = Vector(p0)
    p1 = Vector(p1)
    d = p1 - p0
    L = d.length
    if L < 1e-9:
        return
    prof = [(max(r0, 1e-5), 0.0, mat), (max(r1, 1e-5), L, mat)]
    lathe(mb, prof, seg, loc=tuple(p0), rot=rot_from_z(d), cap_start=caps, cap_end=caps, smooth=smooth)

def cyl(mb, cx, cy, z0, r, h, mat, seg=20, r_top=None, smooth=True, rotz=0.0, caps=True):
    prof = [(max(r, 1e-5), 0.0, mat), (max(r if r_top is None else r_top, 1e-5), h, mat)]
    lathe(mb, prof, seg, loc=(cx, cy, z0), rot=Matrix.Rotation(rotz, 3, 'Z'), cap_start=caps, cap_end=caps, smooth=smooth)

def torus(mb, cx, cy, cz, R, r, mat, seg=24, rseg=8, smooth=True):
    prof = []
    n = rseg
    for k in range(n + 1):
        a = 2 * math.pi * k / n
        prof.append((R + r * math.cos(a), r * math.sin(a), mat))
    lathe(mb, prof, seg, loc=(cx, cy, cz), smooth=smooth)

def ellipse_disc(mb, cx, cy, a, b, z, mat, seg=64):
    pts = [(cx + a * math.cos(2 * math.pi * i / seg), cy + b * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    flat_poly(mb, pts, z, mat)

def ellipse_ring(mb, cx, cy, a, b, width, z, mat, seg=72):
    for i in range(seg):
        t0 = 2 * math.pi * i / seg
        t1 = 2 * math.pi * (i + 1) / seg
        o0 = (cx + a * math.cos(t0), cy + b * math.sin(t0))
        o1 = (cx + a * math.cos(t1), cy + b * math.sin(t1))
        i0 = (cx + (a - width) * math.cos(t0), cy + (b - width) * math.sin(t0))
        i1 = (cx + (a - width) * math.cos(t1), cy + (b - width) * math.sin(t1))
        mb.add([(o0[0], o0[1], z), (o1[0], o1[1], z), (i1[0], i1[1], z), (i0[0], i0[1], z)], [(0, 1, 2, 3)], mat)

def ring_flat(mb, cx, cy, z, r_out, r_in, mat, seg=32):
    for j in range(seg):
        j2 = (j + 1) % seg
        a0 = 2 * math.pi * j / seg
        a1 = 2 * math.pi * j2 / seg
        o0 = (cx + r_out * math.cos(a0), cy + r_out * math.sin(a0))
        o1 = (cx + r_out * math.cos(a1), cy + r_out * math.sin(a1))
        i0 = (cx + r_in * math.cos(a0), cy + r_in * math.sin(a0))
        i1 = (cx + r_in * math.cos(a1), cy + r_in * math.sin(a1))
        mb.add([(o0[0], o0[1], z), (o1[0], o1[1], z), (i1[0], i1[1], z), (i0[0], i0[1], z)], [(0, 1, 2, 3)], mat)

# ---------------------------------------------------------------- roofs
def _xform(verts, cx, cy, rotz):
    c, s = math.cos(rotz), math.sin(rotz)
    return [(cx + x * c - y * s, cy + x * s + y * c, z) for x, y, z in verts]

def hip_roof(mb, cx, cy, z0, sx, sy, h, mat, axis='x', inset=None, rotz=0.0, bottom=True):
    """hipped roof; ridge along `axis` ('x' or 'y'); inset = hip inset of each end (default = half of the short side)"""
    if axis == 'y':
        sx, sy = sy, sx
    if inset is None:
        inset = sy / 2.0
    inset = min(inset, sx / 2.0)
    hx, hy = sx / 2.0, sy / 2.0
    A = (-hx, -hy, z0)
    B = (hx, -hy, z0)
    C = (hx, hy, z0)
    D = (-hx, hy, z0)
    R1 = (-hx + inset, 0.0, z0 + h)
    R2 = (hx - inset, 0.0, z0 + h)
    vs = [A, B, C, D, R1, R2]
    fs = [(0, 1, 5, 4), (2, 3, 4, 5)]
    if inset > 1e-5:
        fs.append((3, 0, 4))
        fs.append((1, 2, 5))
    if bottom:
        fs.append((0, 3, 2, 1))
    if axis == 'y':
        vs = [(-x, y, z) for (x, y, z) in vs]
    mb.add(_xform(vs, cx, cy, rotz), fs, mat)

def gable_roof(mb, cx, cy, z0, sx, sy, h, mat, mat_gable=None, axis='x', rotz=0.0, overhang_gable=0.0):
    """gable roof; ridge along `axis`; gable triangles (at ridge ends) use mat_gable (default = mat)"""
    if axis == 'y':
        sx, sy = sy, sx
    hx, hy = sx / 2.0, sy / 2.0
    A = (-hx, -hy, z0)
    B = (hx, -hy, z0)
    C = (hx, hy, z0)
    D = (-hx, hy, z0)
    R1 = (-hx, 0.0, z0 + h)
    R2 = (hx, 0.0, z0 + h)
    vs = [A, B, C, D, R1, R2]
    if axis == 'y':
        vs = [(-x, y, z) for (x, y, z) in vs]
    wv = _xform(vs, cx, cy, rotz)
    mb.add(wv, [(0, 1, 5, 4), (2, 3, 4, 5)], mat)
    gm = mat_gable or mat
    mb.add(wv, [(3, 0, 4), (1, 2, 5)], gm)
    mb.add(wv, [(0, 3, 2, 1)], gm)

def gable_house(mb, u0, v0, u1, v1, z0, wall_h, roof_h, wall_mat, roof_mat, axis='x', inset=None, hip=False, rib_axis=None, roof_overhang=0.0, inset_walls=None):
    """walls box + roof (gable or hip) on top. Rects are ROOF outer rect in uv; walls inset by r_off."""
    cx, cy, sx, sy = R(u0, v0, u1, v1)
    iw = inset_walls if inset_walls is not None else 0.0
    mb.box(cx, cy, z0, sx - 2 * iw, sy - 2 * iw, wall_h + (roof_h if hip is False and False else 0.0), wall_mat)
    zr = z0 + wall_h
    if hip:
        hip_roof(mb, cx, cy, zr, sx, sy, roof_h, roof_mat, axis=axis, inset=inset, bottom=False)
    else:
        gable_roof(mb, cx, cy, zr, sx, sy, roof_h, roof_mat, mat_gable=wall_mat, axis=axis)
    return cx, cy, sx, sy, zr

# ---------------------------------------------------------------- blobs / trees
def _ico(subdiv):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    vs = [tuple(v.co) for v in bm.verts]
    fs = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    return vs, fs

def get_ico(subdiv):
    global ICO1, ICO2
    if subdiv == 1:
        if ICO1 is None:
            ICO1 = _ico(1)
        return ICO1
    if ICO2 is None:
        ICO2 = _ico(2)
    return ICO2

def blob(mb, c, radii, mat, rnd=None, jitter=0.16, subdiv=2, rotz=0.0):
    vs, fs = get_ico(subdiv)
    rx, ry, rz = radii if isinstance(radii, (tuple, list)) else (radii, radii, radii)
    out = []
    cs, sn = math.cos(rotz), math.sin(rotz)
    for (x, y, z) in vs:
        k = 1.0 + (rnd.uniform(-jitter, jitter) if rnd else 0.0)
        lx, ly, lz = x * rx * k, y * ry * k, z * rz * k
        out.append((c[0] + lx * cs - ly * sn, c[1] + lx * sn + ly * cs, c[2] + lz))
    mb.add(out, fs, mat, smooth=True)

def make_tree(collection, name, u, v, s, seed, foliage=('fol_dark', 'fol_mid', 'fol_light'), kind='broad', z0=0.015):
    rnd = random.Random(seed)
    x, y = X(u), Y(v)
    mb = MB(name)
    # trunk
    th = 0.30 * s
    r_base = 0.026 * s
    lean = (rnd.uniform(-0.04, 0.04) * s, rnd.uniform(-0.04, 0.04) * s)
    top = (x + lean[0], y + lean[1], z0 + th)
    tube(mb, (x, y, z0), top, r_base, r_base * 0.62, 'trunk', seg=7, caps=False)
    # branches
    nb = rnd.randint(3, 5)
    tips = []
    for i in range(nb):
        a = 2 * math.pi * (i / nb) + rnd.uniform(-0.4, 0.4)
        ln = rnd.uniform(0.20, 0.34) * s
        rise = rnd.uniform(0.55, 0.95) * ln
        r_h = ln * 0.72
        p1 = (top[0] + math.cos(a) * r_h, top[1] + math.sin(a) * r_h, top[2] + rise)
        p0 = (x + lean[0] * 0.5 + rnd.uniform(-0.01, 0.01), y + lean[1] * 0.5 + rnd.uniform(-0.01, 0.01), z0 + th * rnd.uniform(0.62, 0.95))
        tube(mb, p0, p1, r_base * 0.5, r_base * 0.18, 'trunk', seg=6, caps=False)
        tips.append(p1)
    # crown = clusters of foliage blobs around branch tips + top
    cc = (x + lean[0], y + lean[1], z0 + th + 0.20 * s)
    blobs = []
    blobs.append((cc, 0.21 * s))
    for p in tips:
        b = (p[0] * 0.55 + cc[0] * 0.45 + lean[0], p[1] * 0.55 + cc[1] * 0.45 + lean[1], p[2] - 0.03 * s)
        blobs.append((b, rnd.uniform(0.15, 0.20) * s))
    for i in range(rnd.randint(3, 5)):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(0.08, 0.20) * s
        b = (cc[0] + math.cos(a) * rr, cc[1] + math.sin(a) * rr, cc[2] + rnd.uniform(-0.02, 0.13) * s)
        blobs.append((b, rnd.uniform(0.12, 0.17) * s))
    for i, (b, br) in enumerate(blobs):
        rx = br * rnd.uniform(0.92, 1.18)
        ry = br * rnd.uniform(0.92, 1.18)
        rz = br * rnd.uniform(0.68, 0.86)
        mat = foliage[rnd.randrange(len(foliage))]
        blob(mb, b, (rx, ry, rz), mat, rnd=rnd, jitter=0.17, subdiv=2, rotz=rnd.uniform(0, 3.14))
    return realize(mb, collection)

def make_conifer(collection, name, u, v, s, seed, z0=0.015):
    rnd = random.Random(seed)
    x, y = X(u), Y(v)
    mb = MB(name)
    h = 0.16 * s
    tube(mb, (x, y, z0), (x, y, z0 + 0.03 * s), 0.012 * s, 0.010 * s, 'trunk', seg=6, caps=False)
    for i, (zz, rr, hh) in enumerate(((0.02, 0.045, 0.085), (0.065, 0.036, 0.075), (0.105, 0.024, 0.06))):
        lathe(mb, [(rr * s, z0 + zz * s, 'fol_conifer'), (0.001, z0 + (zz + hh) * s, 'fol_conifer')], 9, loc=(x, y, 0), cap_start=True, smooth=True)
    return realize(mb, collection)

def make_bush(collection, name, u, v, s, seed, z0=0.015, mats=('fol_mid', 'fol_light')):
    rnd = random.Random(seed)
    x, y = X(u), Y(v)
    mb = MB(name)
    for i in range(rnd.randint(3, 4)):
        b = (x + rnd.uniform(-0.04, 0.04) * s, y + rnd.uniform(-0.04, 0.04) * s, z0 + 0.05 * s + rnd.uniform(-0.01, 0.02))
        r = rnd.uniform(0.050, 0.068) * s
        blob(mb, b, (r, r, r * 0.8), mats[rnd.randrange(len(mats))], rnd=rnd, jitter=0.18, subdiv=1, rotz=rnd.uniform(0, 3))
    return realize(mb, collection)
