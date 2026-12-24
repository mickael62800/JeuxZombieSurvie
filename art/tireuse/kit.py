"""Outils de modélisation. Unité de travail : le pixel de la planche (X = droite de l'image de face, Y = profondeur, Z = 605 - ligne)."""
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else 'E:/JeuxZombieSurvie/art/tireuse'
SCALE = 1 / 350
COLL = None
# Repères de la planche : dossier des textures, colonnes des axes (face, dos, profil), ligne du sol, gros plan du visage (échelle, colonne, ligne et hauteur du menton, origine)
PL = dict(dir=HERE + '/textures', face=202.0, dos=850.0, profil=535.0, sol=605.0, visage=(2.42, 537.5, 886.5, 489.25, 350, 610))

def lin(c): return tuple(((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in c) + (1,)
def V(*a): return Vector(a)
def smooth(keys, n, closed=False):
    """Spline Catmull-Rom sur une liste de tuples."""
    k = np.array(keys, float); m = len(k); out = []
    segs = m if closed else m - 1
    for t in np.linspace(0, segs, n, endpoint=not closed):
        i = min(int(t), segs - 1); u = t - i
        p = [k[(i + j) % m] if closed else k[min(max(i + j, 0), m - 1)] for j in (-1, 0, 1, 2)]
        out.append(.5 * (2 * p[1] + (p[2] - p[0]) * u + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * u * u + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * u ** 3))
    return np.array(out)

def obj(name, verts, faces, mat, shade=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in verts], [], faces)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if shade: me.shade_smooth()
    o = bpy.data.objects.new(name, me); o.scale = (SCALE,) * 3; COLL.objects.link(o)
    if mat: me.materials.append(mat)
    return o

def grid(name, P, mat, closed=True, caps=(True, True)):
    """P[i][j] : i le long de la pièce, j autour."""
    P = np.asarray(P, float); n, m, _ = P.shape; f = []
    for i in range(n - 1):
        for j in range(m if closed else m - 1):
            a, b = i * m + j, i * m + (j + 1) % m; f.append((a, b, b + m, a + m))
    if closed:
        if caps[0]: f.append(tuple(range(m)))
        if caps[1]: f.append(tuple((n - 1) * m + j for j in range(m)))
    return obj(name, P.reshape(-1, 3), f, mat)

def section(m, a, b, e=2.0):
    t = np.linspace(0, 2 * math.pi, m, endpoint=False); c, s = np.cos(t), np.sin(t)
    return np.sign(c) * np.abs(c) ** (2 / e) * a, np.sign(s) * np.abs(s) ** (2 / e) * b

def loft(name, keys, mat, n=60, m=64, e=2.2, fold=None, caps=(True, True)):
    """Anneaux horizontaux : (z, cx, demi-largeur, cy, demi-profondeur)."""
    P = []
    for z, cx, a, cy, b in smooth(keys, n):
        x, y = section(m, a, b, e); P.append(np.stack([cx + x, cy + y, np.full(m, z)], -1))
    P = np.array(P)
    if fold: P = push(P, fold)
    return grid(name, P, mat, True, caps)

def push(P, fold):
    """Déplace chaque point le long de sa normale approchée."""
    c = P.mean(1, keepdims=True); d = P - c; L = np.linalg.norm(d, axis=-1, keepdims=True); d = d / np.maximum(L, 1e-6)
    k = np.array([[fold(p) for p in ring] for ring in P])[..., None]
    return P + d * k

def frames(pts, up=None):
    T = np.gradient(pts, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    N = []; n = np.array(up if up is not None else (0, 1, 0), float)
    if abs(np.dot(n, T[0])) > .95: n = np.array((1., 0, 0))
    for t in T:
        n = n - t * np.dot(n, t); n /= max(np.linalg.norm(n), 1e-9); N.append(n.copy())
    N = np.array(N); return T, N, np.cross(T, N)

def tube(name, keys, mat, n=40, m=12, up=None, flat=1.0, e=2.0, fold=None, closed=False, raw=False, ripple=0):
    """Points clés (x, y, z, rayon) ; flat < 1 écrase le tube suivant la direction `up`."""
    S = smooth(keys, n, closed); p, r = S[:, :3], S[:, 3]
    T, N, B = frames(p, up); x, y = section(m, 1, 1, e)
    if ripple:                                                     # stries de cheveux
        g = np.linspace(0, 2 * math.pi, m, endpoint=False); q = 1 + ripple * np.cos(g * 7 + 1) + ripple * .6 * np.cos(g * 4); x, y = x * q, y * q
    P = p[:, None] + (r[:, None] * x[None])[..., None] * B[:, None] + (r[:, None] * y[None] * flat)[..., None] * N[:, None]
    if fold: P = push(P, fold)
    if closed: P = np.concatenate([P, P[:1]])
    if raw: return P
    o = grid(name, P, mat, True, (not closed, not closed))
    if ripple:                                                     # mèches claires et sombres dans le sens du cheveu
        nn, mm = P.shape[:2]; g = np.linspace(0, 2 * math.pi, m, endpoint=False); ph = random.random() * 6; tt = np.linspace(0, 1, nn)[:, None]
        s = np.clip(.42 + .34 * np.cos(g * 7 + 1 + .8 * np.sin(tt * 5 + ph)) + .26 * np.sin(g * 11 + ph + 1.5 * tt) + .16 * np.sin(tt * 7 + ph), 0, 1); a = o.data.color_attributes.new('strie', 'FLOAT_COLOR', 'POINT')
        a.data.foreach_set('color', np.stack([s, s, s, np.ones_like(s)], -1).astype('f').ravel())
    return o

def ribbon(name, pts, normals, w, t, mat, closed=False, n=60, taper=None):
    """Sangle : section rectangulaire arrondie, posée suivant les normales fournies."""
    p = smooth(pts, n, closed); N = smooth(normals, n, closed); T = np.gradient(p, axis=0)
    if closed: T = (np.roll(p, -1, 0) - np.roll(p, 1, 0))
    T /= np.linalg.norm(T, axis=1, keepdims=True); N -= T * (N * T).sum(1, keepdims=True); N /= np.linalg.norm(N, axis=1, keepdims=True)
    B = np.cross(T, N); a, b = section(16, 1, 1, 7); W = np.full(n, w / 2.) if taper is None else np.interp(np.linspace(0, 1, n), *taper) * w / 2
    P = p[:, None] + (W[:, None] * a[None])[..., None] * B[:, None] + (t / 2 * b)[None, :, None] * N[:, None] + (N * t / 2)[:, None]
    if closed: P = np.concatenate([P, P[:1]])
    return grid(name, P, mat, True, (not closed, not closed))

def box(name, c, d, mat, rot=(0, 0, 0), bevel=3, seg=3, shape=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    if shape:
        for v in bm.verts: v.co = Vector(shape(v.co))
    for v in bm.verts: v.co = Vector((v.co.x * d[0], v.co.y * d[1], v.co.z * d[2]))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=seg, profile=.5, affect='EDGES')
    e = [e for e in bm.edges if e.calc_length() > max(5, min(d) * .45)]
    if e: bmesh.ops.subdivide_edges(bm, edges=e, cuts=4, use_grid_fill=True)
    R = Matrix.Translation(c) @ rotm(rot); bm.transform(R)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth()
    o = bpy.data.objects.new(name, me); o.scale = (SCALE,) * 3; COLL.objects.link(o); me.materials.append(mat); return o

def rotm(r): return (r if isinstance(r, Matrix) else Matrix.Rotation(r[2], 4, 'Z') @ Matrix.Rotation(r[1], 4, 'Y') @ Matrix.Rotation(r[0], 4, 'X'))
def basis(n, up=(0, 0, 1)):
    """Matrice dont l'axe -Y local regarde dans la direction n."""
    y = -Vector(n).normalized(); z = Vector(up); z = (z - y * z.dot(y)).normalized(); x = y.cross(z)
    return Matrix((x, y, z)).transposed().to_4x4()

def buckle(name, c, w, h, mat, rot, r=1.3, pin=True):
    M = Matrix.Translation(c) @ rotm(rot); k = [(-w, -h), (0, -h), (w, -h), (w, 0), (w, h), (0, h), (-w, h), (-w, 0)]
    q = []
    for x, z in k: s = .5 if x and z else .5; q.append(M @ Vector((x * s, 0, z * s)))
    pts = []
    for i in range(8):
        a, b = q[i], q[(i + 1) % 8]
        for t in (0.0, .33, .66): pts.append((*a.lerp(b, t), r))
    tube(name, pts, mat, 72, 8, closed=True)
    if pin: tube(name + '_ardillon', [(*(M @ Vector((-w * .5, -.6, 0))), r * .75), (*(M @ Vector((w * .45, -.8, 0))), r * .6)], mat, 6, 6)

def bvh(*objs):
    vs, fs = [], []
    for o in objs:
        k = len(vs); vs += [v.co.copy() for v in o.data.vertices]; fs += [tuple(i + k for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(vs, fs)
def cling(tree, pts, off=0):
    """Plaque des points sur une surface ; renvoie positions et normales."""
    P, N = [], []
    for p in pts:
        q, n, _, _ = tree.find_nearest(Vector(p))
        if n.dot(Vector(p) - q) < 0 and (Vector(p) - q).length > .5: n = -n if n.dot(q - Vector((0, 0, q.z))) < 0 else n
        P.append(tuple(q + n * off)); N.append(tuple(n))
    return P, N
def hit(tree, x, z, side=-1):
    q, n, _, _ = tree.ray_cast(Vector((x, side * 400, z)), Vector((0, -side, 0))); return q, n

def apply(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); old = o.data; o.modifiers.clear(); o.data = me; bpy.data.meshes.remove(old); me.shade_smooth(); return o
def fuse(name, objs, mat, voxel, smooth_it=6, fac=.5):
    """Soude plusieurs volumes en une seule surface lisse."""
    vs, fs = [], []
    for o in objs:
        k = len(vs); vs += [tuple(v.co) for v in o.data.vertices]; fs += [tuple(i + k for i in p.vertices) for p in o.data.polygons]
        bpy.data.objects.remove(o)
    o = obj(name, vs, fs, mat); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    s = o.modifiers.new('s', 'SMOOTH'); s.iterations = smooth_it; s.factor = fac
    apply(o); o.data.materials.clear(); o.data.materials.append(mat); return o
def fbm(p, sx, sy, sz, seed=0): return noise.noise(Vector((p[0] / sx + seed, p[1] / sy + seed * 1.7, p[2] / sz - seed)))
def ridge(p, c, d, w, amp):
    """Pli : bosse le long d'une ligne passant par c, perpendiculaire à d."""
    t = sum((p[i] - c[i]) * d[i] for i in range(3)); return amp * math.exp(-(t / w) ** 2)

# ---------------------------------------------------------------- matières
def material(name, rgb, image=None, k=1.0, rough=.75, wear=0.0, weartint=(176, 112, 62), grain=.06, scale=.25, metal=0.0, gain=1.0, ombre=1.0, strie=None):
    m = bpy.data.materials.get('TR_' + name) or bpy.data.materials.new('TR_' + name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    out = N('ShaderNodeOutputMaterial'); bs = N('ShaderNodeBsdfPrincipled'); L(bs.outputs[0], out.inputs[0])
    bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = metal; bs.inputs['Specular IOR Level'].default_value = .25
    def mix(a, b, f, mode='MIX'):
        n = N('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode; n.inputs[0].default_value = f if isinstance(f, (int, float)) else 0
        if not isinstance(f, (int, float)): L(f, n.inputs[0])
        for s, v in ((6, a), (7, b)):
            if isinstance(v, tuple): n.inputs[s].default_value = v
            else: L(v, n.inputs[s])
        return n.outputs[2]
    def math_(op, a, b=0.0):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    tc = N('ShaderNodeTexCoord').outputs['Object']; geo = N('ShaderNodeNewGeometry'); sep = N('ShaderNodeSeparateXYZ'); L(tc, sep.inputs[0]); X, Y, Z = sep.outputs
    col = lin(rgb)
    if image:
        img = bpy.data.images.load(f"{PL['dir']}/{image}.png", check_existing=True); sn = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sn.inputs[0]); nx, ny, nz = sn.outputs
        def tap(u, v):
            c = N('ShaderNodeCombineXYZ'); L(u, c.inputs[0]); L(v, c.inputs[1]); t = N('ShaderNodeTexImage'); t.image = img; t.interpolation = 'Cubic'; t.extension = 'EXTEND'; L(c.outputs[0], t.inputs[0]); return t.outputs[0]
        if image == 'face':
            k_, cx, l0, z0, ox, oy = PL['visage']; u = math_('DIVIDE', math_('ADD', math_('MULTIPLY', X, k_), cx - ox), 370); v = math_('SUBTRACT', 1.0, math_('DIVIDE', math_('ADD', math_('MULTIPLY', math_('SUBTRACT', z0, Z), k_), l0 - oy), 414))
            f = math_('MULTIPLY', math_('SUBTRACT', math_('MULTIPLY', ny, -1.0), .12), 3.5); f = math_('MINIMUM', math_('MAXIMUM', f, 0.0), 1.0); proj = mix(col, tap(u, v), f)
        else:
            v = math_('DIVIDE', math_('ADD', Z, 1024 - PL['sol']), 1024)
            fr = tap(math_('DIVIDE', math_('ADD', X, PL['face']), 1536), v); ba = tap(math_('DIVIDE', math_('SUBTRACT', PL['dos'], X), 1536), v); si = tap(math_('DIVIDE', math_('ADD', Y, PL['profil']), 1536), v)
            wf = math_('POWER', math_('MAXIMUM', math_('MULTIPLY', ny, -1.0), 0.0), 3); wb = math_('POWER', math_('MAXIMUM', ny, 0.0), 3); ws = math_('POWER', math_('ABSOLUTE', nx), 3)
            fb = mix(fr, ba, math_('GREATER_THAN', ny, 0.0)); proj = mix(fb, si, math_('DIVIDE', ws, math_('ADD', math_('ADD', math_('ADD', wf, wb), ws), .0001)))
        col = mix(col, proj, k)
    if grain:
        no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = scale; no.inputs['Detail'].default_value = 5; L(tc, no.inputs['Vector'])
        r = N('ShaderNodeMapRange'); L(no.outputs[0], r.inputs[0]); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7; r.inputs[3].default_value = 1 - grain * 2.2; r.inputs[4].default_value = 1 + grain * 2.2
        c = N('ShaderNodeCombineColor'); [L(r.outputs[0], c.inputs[i]) for i in range(3)]; col = mix(col, c.outputs[0], 1.0, 'MULTIPLY')
    if gain != 1: col = mix(col, (gain, gain, gain, 1), 1.0, 'MULTIPLY')
    if strie:
        at = N('ShaderNodeAttribute'); at.attribute_name = 'strie'; col = mix(col, lin(strie), at.outputs['Fac'])
    if wear:
        po = geo.outputs['Pointiness']; r = N('ShaderNodeMapRange'); L(po, r.inputs[0]); r.inputs[1].default_value = .515; r.inputs[2].default_value = .60; r.inputs[3].default_value = 0; r.inputs[4].default_value = wear
        col = mix(col, lin(weartint), r.outputs[0])
    ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .045; ao.samples = 8
    r = N('ShaderNodeMapRange'); L(ao.outputs['AO'], r.inputs[0]); r.inputs[1].default_value = .15; r.inputs[2].default_value = .95; r.inputs[3].default_value = 1 - .58 * ombre; r.inputs[4].default_value = 1
    c = N('ShaderNodeCombineColor'); [L(r.outputs[0], c.inputs[i]) for i in range(3)]; col = mix(col, c.outputs[0], 1.0, 'MULTIPLY')
    if isinstance(col, tuple): bs.inputs['Base Color'].default_value = col
    else: L(col, bs.inputs['Base Color'])
    m.diffuse_color = lin(rgb); return m
