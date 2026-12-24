"""Construit le Titan dans la scène « Titan ». Unité : pixel de la planche (X = colonne de face - 235, Y = colonne de profil - 575, Z = 528 - ligne).
Chaque pièce est rigide : p(nom, os, objet, triangles visés en jeu, groupe de cuisson). Pince à droite du robot (X < 0), poing à gauche (X > 0)."""
import sys, importlib
OUTILS = 'E:/JeuxZombieSurvie/art/tireuse'
if OUTILS not in sys.path: sys.path.insert(0, OUTILS)
import kit; importlib.reload(kit)
from kit import *
HERE = 'E:/JeuxZombieSurvie/art/titan'
kit.PL.update(dir=HERE + '/textures', face=235.0, dos=890.0, profil=575.0, sol=528.0)
random.seed(5); sc = bpy.data.scenes.get('Titan') or bpy.data.scenes.new('Titan')
old = bpy.data.collections.get('Titan_modele')
if old:
    for o in list(old.objects): bpy.data.objects.remove(o)
    bpy.data.collections.remove(old)
C = bpy.data.collections.new('Titan_modele'); sc.collection.children.link(C); kit.COLL = C
if bpy.context.window: bpy.context.window.scene = sc

# ================================================================= MATIÈRES
def outils_noeuds(m):
    nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    def mth(op, *a):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate(a):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    def mix(a, b, f):
        n = N('ShaderNodeMix'); n.data_type = 'RGBA'; L(f, n.inputs[0])
        for i, x in ((6, a), (7, b)):
            if isinstance(x, tuple): n.inputs[i].default_value = x
            else: L(x, n.inputs[i])
        return n.outputs[2]
    return nt, N, L, mth, mix
def aretes(m, a=.503, b=.545):
    """Usure des arêtes plus franche que celle du kit."""
    for n in m.node_tree.nodes:
        if n.type == 'MAP_RANGE' and abs(n.inputs[1].default_value - .515) < 1e-4: n.inputs[1].default_value = a; n.inputs[2].default_value = b
    return m
def fin(m, k=.16):
    """Grain fin et rayures claires : le métal et la peinture ne paraissent pas flous de près."""
    nt, N, L, mth, mix = outils_noeuds(m); bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); s = bs.inputs['Base Color'].links[0].from_socket; tc = N('ShaderNodeTexCoord').outputs['Object']
    def b(sc_, det, ro, ang, et): mp = N('ShaderNodeMapping'); mp.vector_type = 'TEXTURE'; mp.inputs['Rotation'].default_value = ang; mp.inputs['Scale'].default_value = et; L(tc, mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc_; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = ro; L(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    g = mth('ADD', 1 - k, mth('MULTIPLY', mth('ADD', b(.55, 6, .7, (0, 0, 0), (1, 1, 1)), b(.5, 3, .6, (.4, .5, 0), (.5, .5, 3))), k)); c = N('ShaderNodeCombineColor'); [L(g, c.inputs[i]) for i in range(3)]
    n = N('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = 'MULTIPLY'; n.inputs[0].default_value = 1; L(s, n.inputs[6]); L(c.outputs[0], n.inputs[7]); L(n.outputs[2], bs.inputs['Base Color']); return m
def ecailles(m, seuil=.63, bord=.10, teinte=(108, 88, 74), sombre=(66, 50, 40), petit=True, ech=.075, griffes=.672):
    """Peinture écaillée : éclats de métal cernés de sombre, plus nombreux sur les arêtes."""
    nt, N, L, mth, mix = outils_noeuds(m); bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); s = bs.inputs['Base Color'].links[0].from_socket
    tc = N('ShaderNodeTexCoord').outputs['Object']; geo = N('ShaderNodeNewGeometry')
    def bruit(sc_, det, ro, dec=0, rot=None, etire=(1, 1, 1)):
        mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = (dec, dec * 1.7, -dec); mp.vector_type = 'TEXTURE' if rot else 'POINT'; mp.inputs['Scale'].default_value = etire; mp.inputs['Rotation'].default_value = rot or (0, 0, 0); L(tc, mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc_; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = ro; L(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    arete = mth('MULTIPLY', mth('MAXIMUM', mth('SUBTRACT', geo.outputs['Pointiness'], .505), 0.0), bord * 14)
    v = mth('ADD', bruit(ech, 7, .62), arete)
    if petit: v = mth('MAXIMUM', v, mth('ADD', mth('SUBTRACT', bruit(ech * 4, 4, .55, 31), .055), arete))
    if griffes:                                                     # coups de griffe obliques, courts et fins
        for k, (ry, dc) in enumerate(((.85, 3), (.35, 57))): v = mth('MAXIMUM', v, mth('ADD', mth('SUBTRACT', bruit(.21, 4, .55, dc, (.3, ry, 0), (.62, .62, 2.6)), griffes - seuil), arete))
    def seuille(t, w): r = N('ShaderNodeMapRange'); L(v, r.inputs[0]); r.inputs[1].default_value = t; r.inputs[2].default_value = t + w; return r.outputs[0]
    fond = mix(lin(teinte), lin(tuple(min(255, x * 1.25) for x in teinte)), bruit(.35, 3, .5, 9)); L(mix(mix(s, lin(sombre), seuille(seuil - .012, .008)), fond, seuille(seuil + .006, .012)), bs.inputs['Base Color']); return m
def danger(nom, phase, pas=34.0):
    """Bandes de danger : diagonales jaunes et brunes suivant X - Z."""
    m = kit.material(nom, (208, 150, 44), None, 1, .7, grain=.09, scale=.16, ombre=.5); nt, N, L, mth, mix = outils_noeuds(m); bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); l = bs.inputs['Base Color'].links[0]
    src = next(n for n in nt.nodes if n.type == 'MIX' and n.blend_type == 'MULTIPLY' and not n.inputs[6].is_linked); tc = N('ShaderNodeTexCoord').outputs['Object']; sep = N('ShaderNodeSeparateXYZ'); L(tc, sep.inputs[0])
    t = mth('FRACT', mth('ADD', mth('DIVIDE', mth('SUBTRACT', sep.outputs[0], mth('MULTIPLY', sep.outputs[2], .92)), pas), 40.0 + phase)); c = mix(lin((208, 150, 44)), lin((82, 68, 56)), mth('GREATER_THAN', t, .5)); L(c, src.inputs[6]); return m
K_ = lambda *a, **k: aretes(kit.material(*a, **k))
M = dict(orange=ecailles(K_('orange', (196, 102, 44), 'orange', .72, .62, wear=.95, weartint=(238, 188, 146), grain=.05, scale=.12, ombre=1.0), .640, .07, (100, 80, 68), (58, 42, 34), ech=.062),
    orange_use=ecailles(K_('orange_use', (184, 96, 44), 'orange', .72, .62, wear=.95, weartint=(226, 176, 138), grain=.05, scale=.12, ombre=1.0), .600, .09, (104, 84, 70), (58, 42, 34), ech=.066),
    gris=ecailles(K_('gris', (116, 96, 82), 'gris', .65, .55, wear=.9, weartint=(178, 152, 130), grain=.09, scale=.15, metal=.15), .70, .035, (128, 82, 56), (84, 62, 48), griffes=.695),
    graphite=K_('graphite', (74, 62, 54), None, 1, .6, wear=.7, weartint=(128, 106, 90), grain=.09, scale=.12, metal=.15), sombre=K_('sombre', (46, 39, 35), None, 1, .7, wear=.45, weartint=(88, 74, 64), grain=.07),
    acier=K_('acier', (142, 125, 112), None, 1, .35, wear=.6, weartint=(206, 188, 172), grain=.12, scale=.10, metal=.4), bague=ecailles(K_('bague', (92, 74, 62), None, 1, .55, wear=.9, weartint=(150, 118, 96), grain=.09, scale=.2, metal=.1), .67, .04, (142, 84, 50), (70, 50, 38)),
    barreau=K_('barreau', (92, 54, 38), None, 1, .6, wear=.6, weartint=(150, 98, 70), grain=.1, scale=.3), trait=K_('trait', (70, 44, 28), None, 1, .9, grain=.03), noir=K_('noir', (20, 16, 14), None, 1, .9, grain=.02), verre=K_('verre', (52, 16, 8), None, 1, .25, grain=.02),
    danger=ecailles(danger('danger', .10), .655, .03), danger_t=ecailles(danger('danger_t', .25), .655, .03))

def stries(m):
    """Reflets étirés le long des tiges chromées des bras (axe incliné d'environ 21° dans le plan de face)."""
    nt, N, L, mth, mix = outils_noeuds(m); bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); s = bs.inputs['Base Color'].links[0].from_socket; sep = N('ShaderNodeSeparateXYZ'); L(N('ShaderNodeTexCoord').outputs['Object'], sep.inputs[0])
    c = N('ShaderNodeCombineXYZ'); L(mth('ADD', mth('MULTIPLY', mth('ABSOLUTE', sep.outputs[0]), .93), mth('MULTIPLY', sep.outputs[2], .37)), c.inputs[0]); L(sep.outputs[1], c.inputs[1]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .16; n.inputs['Detail'].default_value = 3; L(c.outputs[0], n.inputs['Vector'])
    r = N('ShaderNodeMapRange'); L(n.outputs[0], r.inputs[0]); r.inputs[1].default_value = .36; r.inputs[2].default_value = .64; r.inputs[3].default_value = .58; r.inputs[4].default_value = 1.35; g = N('ShaderNodeCombineColor'); [L(r.outputs[0], g.inputs[i]) for i in range(3)]
    n = N('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = 'MULTIPLY'; n.inputs[0].default_value = 1; L(s, n.inputs[6]); L(g.outputs[0], n.inputs[7]); L(n.outputs[2], bs.inputs['Base Color'])
stries(M['acier'])
for n_ in ('orange', 'orange_use'): fin(M[n_], .14)
for n_ in ('gris', 'graphite', 'acier', 'bague', 'danger', 'danger_t'): fin(M[n_], .42 if n_ == 'acier' else .26)

# ================================================================= OUTILS DE PIÈCES
PIECES = {}                                                         # nom -> (os, triangles, groupe)
BASSE = {}                                                          # maillage simple gardé pour la version jeu quand la pièce est affinée
def p(nom, os, o, tris, grp):
    if 200 < len(o.data.vertices) < 2600 and grp not in ('barreaux',) and o.data.materials and o.data.materials[0].name in ('TR_gris', 'TR_graphite', 'TR_bague', 'TR_acier', 'TR_barreau'):
        BASSE[nom] = o.data.copy(); o = fuse('t', [o], o.data.materials[0], .6, 4)      # maillage dense : usure des arêtes nette
    o.name = nom; PIECES[nom] = (os, tris, grp); return o
def prisme(axe, poly, a, b, mat=None):
    """Volume extrudé : poly = [(u, z)], axe 'x' (u = Y) ou 'y' (u = X), de a à b."""
    m = len(poly); f = (lambda t, u, z: (t, u, z)) if axe == 'x' else (lambda t, u, z: (u, t, z))
    return obj('c', [f(a, *q) for q in poly] + [f(b, *q) for q in poly], [tuple(range(m)), tuple(range(m, 2 * m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], mat)
def boule(c, r, rot=None): x = grid('c', [[(r[0] * math.cos(t) * math.cos(g), r[1] * math.cos(t) * math.sin(g), r[2] * math.sin(t)) for g in np.linspace(0, 2 * math.pi, 48, endpoint=False)] for t in np.linspace(-math.pi / 2 + .02, math.pi / 2 - .02, 28)], None); x.data.transform(Matrix.Translation(c) @ (rotm(rot) if rot else Matrix())); return x
def cyl(a, b, r, mat=None, prof=None, m=32, r2=None, ch=1.2, sec=None, up=None):
    """Cylindre chanfreiné de a vers b ; prof = [(t, facteur)] pour un profil tourné ; sec = (largeur, exposant) pour une section aplatie."""
    a, b = Vector(a), Vector(b); L_ = (b - a).length; r2 = r if r2 is None else r2; d = (b - a) / L_; u = Vector(up) if up else Vector((0, 1, 0))
    if abs(u.dot(d)) > .95: u = Vector((1, 0, 0))
    u = (u - d * u.dot(d)).normalized(); w = d.cross(u); prof = prof or [(0, 1 - ch / r), (ch / L_, 1), (1 - ch / L_, 1), (1, 1 - ch / r2)]; k, e = sec or (1, 2); x, y = section(m, 1, 1, e)
    return grid('c', [[tuple(a + d * L_ * t + (w * cx * k + u * cy) * (r + (r2 - r) * t) * f) for cx, cy in zip(x, y)] for t, f in prof], mat)
def booleen(o, op, cs):
    """Opérations booléennes ; le solveur « Manifold » d'abord, « Exact » si le résultat est vide."""
    def essai(solveur):
        for c in cs: m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.solver = solveur; m.object = c
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); return me
    me = essai('MANIFOLD')
    if len(me.vertices) < 8: me = essai('EXACT')
    if len(me.vertices) < 8: print('BOOLÉEN VIDE', op, len(cs))
    o.data = me; me.shade_smooth()
    for c in cs: bpy.data.objects.remove(c)
    return o
def coupe(o, *cs): return booleen(o, 'DIFFERENCE', cs)
def garde(o, *cs): return booleen(o, 'INTERSECT', cs)
def plaque(o, mat, voxel=.60, it=8, fac=.5): return fuse('t', o if isinstance(o, list) else [o], mat, voxel, it, fac)
def bloc(c, d, mat, rot=(0, 0, 0), bevel=2): o = box('t', c, d, mat, rot, bevel, 3); return o if min(d) < 6 else plaque(o, mat, .7, 5)
def deforme(o, f):
    for v in o.data.vertices: v.co = Vector(f(*v.co))
    return o
def bouge(o, G): o.data.transform(G); return o
def axe(d, up=(0, -1, 0)):                                         # repère : Z local = -d (la pièce pend le long de d), -Y local vers up
    z = -Vector(d).normalized(); y = -Vector(up); y = (y - z * y.dot(z)).normalized(); return Matrix((y.cross(z), y, z)).transposed().to_4x4()
def tapis(nom, os, grp, P, mat):
    """Surface peinte posée sur une pièce : cuite seulement, pas de triangles en jeu."""
    PIECES['Det_' + nom] = (os, 0, grp); return grid('Det_' + nom, P, mat, False)
def tracer(nom, os, grp, tr, pts, r=.8, mat='trait', d=(0, 1, 0), off=-.1):   # trait gravé : rayon lancé depuis pts dans la direction d
    P = []
    for c in smooth(pts, len(pts) * 5):
        q, n, _, _ = tr.ray_cast(Vector(c) - Vector(d) * 200, Vector(d))
        if q: P.append((*(q + n * off), r))
    if len(P) > 2: PIECES['Det_' + nom] = (os, 0, grp); return tube('Det_' + nom, P, M[mat], len(P) * 2, 6)
def boulon(nom, os, grp, tr, c, r=3.2, d=(0, 1, 0), mat='bague'):
    """Boulon à collerette posé sur la surface touchée par un rayon."""
    q, n, _, _ = tr.ray_cast(Vector(c) - Vector(d) * 200, Vector(d))
    if q: PIECES['Det_' + nom] = (os, 0, grp); o = cyl(q - n * 1.5, q + n * 1.7, r, M[mat], [(0, 1.25), (.55, 1.25), (.62, 1.0), (.63, .8), (.9, .74), (1, .55)], 18); o = fuse('t', [o], M[mat], .35, 2); o.name = 'Det_' + nom; return o
def decal(nom, os, grp, tr, coin, mat, d=(0, 1, 0), off=.35, n=34):
    """Bande peinte : coin(u, v) -> point de départ du rayon."""
    P = []; av = None
    for u in np.linspace(0, 1, n):
        l = []
        for v in np.linspace(0, 1, n):
            q, nn, _, _ = tr.ray_cast(Vector(coin(u, v)) - Vector(d) * 200, Vector(d)); av = q + nn * off if q else av; l.append(tuple(av))
        P.append(l)
    o = tapis(nom, os, grp, P, M[mat]); s = sum(f.normal.dot(Vector(d)) for f in o.data.polygons)
    if s > 0: o.data.flip_normals()
    return o
_fuse = kit.fuse; TOUR = Matrix.Rotation(.47, 4, 'X') @ Matrix.Rotation(.61, 4, 'Y') @ Matrix.Rotation(.37, 4, 'Z')
def fuse(nom, objs, mat, voxel, it=6, fac=.5):
    """Soudure par voxels dans un repère tourné : une arête presque alignée sur la grille ne ressort plus en dents de scie."""
    for o in objs: o.data.transform(TOUR)
    o = _fuse(nom, objs, mat, voxel, it, fac); o.data.transform(TOUR.inverted()); return o
cote = ((1, 'G'), (-1, 'D'))
sx = lambda q, pts: [(q * x, z) for x, z in pts]                    # contour de face recopié d'un côté

# ================================================================= TÊTE : dôme bas, visière en arche, trois yeux
HC = V(0, -33, 428)
dome = boule(HC, (39.5, 45, 32.5))
visiere = [(-60, 380), (-60, 428), (-37, 430), (-31, 437), (-25, 442), (-22, 446), (-15, 448), (-11, 452), (-5, 454.5), (5, 454.5), (11, 452), (15, 448), (22, 446), (25, 442), (31, 437), (37, 430), (60, 428), (60, 380)]
p('Dome', 'tete', plaque(coupe(dome, prisme('y', visiere, -120, -47), box('c', (0, 0, 408), (120, 160, 54), M['orange'], (0, 0, 0), .5, 1), *[cyl((q * 24, -17, 436), (q * 60, -17, 436), 17.5, None, [(0, 1), (1, 1)], 40) for q in (1, -1)]), M['orange'], .5, 12), 660, 'tete')
p('Tete_coeur', 'tete', plaque([boule(HC + V(0, 2, -1), (33, 41, 24)), cyl((0, -34, 424), (0, -34, 398), 33, None, m=40)], M['sombre'], 1.0, 3), 260, 'tete_n')
OEIL = dict(C=(V(0, -72, 437), V(0, -1, -.06).normalized(), 9.6), G=(V(18, -66, 435), V(.30, -1, -.06).normalized(), 6.6), D=(V(-18, -66, 435), V(-.30, -1, -.06).normalized(), 6.6))
for n, (c, d, r) in OEIL.items():
    p(f'Oeil_bague{n}', 'tete', cyl(c - d * 14, c + d * (8 if n == 'C' else 6), r, M['barreau'], [(0, 1.05), (.55, 1.05), (.60, 1), (.93, 1), (1, .92), (.97, .80), (.86, .76), (.85, .05)], 32), 130 if n == 'C' else 100, 'yeux')
for q, n in cote:
    p(f'Tempe{n}', 'tete', cyl((q * 26, -17, 436), (q * 41.5, -17, 436), 13.5, M['gris'], [(0, 1), (.80, 1), (.93, .93), (.95, .66), (.86, .62), (.85, .46), (.95, .44), (1, .36)], 32), 120, 'yeux')

# ================================================================= TORSE
Zs = [(442, 60, 40), (436, 68, 47), (428, 75, 55), (418, 79, 66), (404, 81.5, 75), (388, 81, 83.5), (370, 80, 89), (352, 78.5, 87.5), (338, 76, 82), (330, 73, 76)]
def coque(off, cy=-15, keys=Zs, n=70, e=2.35): return loft('c', [(z - (off if i == 0 else 0), 0, a - off, cy, b - off) for i, (z, a, b) in enumerate(keys)], None, n, 88, e)
RC, RN = V(0, -93, 336.5), V(0, -math.cos(.30), -math.sin(.30)); RT = lambda a: RC + RN * a       # réacteur : centre et direction
COLN = V(0, -.36, 1).normalized(); COLC = V(0, -36, 431)               # collerette inclinée vers l'avant
puits = lambda r: cyl(COLC - COLN * 34, COLC + COLN * 60, r, None, [(0, 1), (1, 1)], 56)
T_ = p('Plastron', 'torse', plaque(coupe(coque(0), box('c', (0, 95, 380), (300, 210, 300), None or M['orange'], (0, 0, 0), .5, 1), puits(51.5), cyl(RT(-60), RT(60), 43.5, None, [(0, 1), (1, 1)], 64), prisme('y', [(-120, 300), (-120, 356), (-77, 356), (-68, 338), (68, 338), (77, 356), (120, 356), (120, 300)], -200, 100),
    *[cyl((q * 95, -200, 384), (q * 95, 40, 384), 42, None, [(0, 1), (1, 1)], 56) for q in (1, -1)]), M['orange']), 1150, 'torse')
CO = p('Torse_coeur', 'torse', plaque(coupe(loft('c', [(436, 0, 50, -10, 38), (430, 0, 66, -13, 48), (418, 0, 69, -15, 57), (404, 0, 71.5, -15, 65), (388, 0, 71, -15, 73.5), (370, 0, 70, -15, 79), (352, 0, 68.5, -15, 76), (336, 0, 65, -14, 67), (320, 0, 59, -13, 60), (304, 0, 52, -13, 53), (290, 0, 46, -12, 45), (284, 0, 42, -12, 41)], None, 60, 72, 2.5), puits(44)), M['graphite'], 1.2, 3), 380, 'torse2')
th, col_ = np.linspace(0, 2 * math.pi, 72, endpoint=False), [(43.5, -4), (43.5, 3), (45, 4.5), (49, 4.5), (50.5, 3), (50.5, -4), (49, -5.5), (45, -5.5)]
cx_, cy_ = V(1, 0, 0), COLN.cross(V(1, 0, 0)); P = [[tuple(COLC + (cx_ * math.cos(t) + cy_ * math.sin(t) * .96) * r + COLN * h) for r, h in col_] for t in th]; P.append(P[0])
p('Collerette', 'torse', plaque(grid('c', P, None, True, (False, False)), M['gris'], .9, 2), 330, 'torse3')
p('Puits', 'torse', cyl(COLC - COLN * 16, COLC - COLN * 10, 45, M['sombre'], None, 40), 80, 'tete_n')
tr = bvh(T_); trc = bvh(CO)
for q, n in cote:
    tracer(f'couture_haut{n}', 'torse', 'torse', tr, [(q * 60, 0, 431), (q * 46, 0, 418), (q * 34, 0, 407), (q * 27, 0, 402), (q * 30, 0, 394)], 1.5); tracer(f'couture_bas{n}', 'torse', 'torse', tr, [(q * 30, 0, 394), (q * 40, 0, 389), (q * 51, 0, 381), (q * 57, 0, 370)], 1.5)
    tracer(f'couture_flanc{n}', 'torse', 'torse', tr, [(q * 56, 0, 372), (q * 53, 0, 362), (q * 44, 0, 356), (q * 38, 0, 349)], 1.2)
    boulon(f'b_plastron{n}', 'torse', 'torse', tr, (q * 52, 0, 364), 3.4, mat='gris'); boulon(f'b_coin{n}', 'torse', 'torse', tr, (q * 25, 0, 395), 1.8)
    # plaques latérales basses, moyeu d'épaule, trapèzes
    fl = [(354, 0, 82, -3, 66), (346, 0, 88, -3, 71), (334, 0, 88.5, -3, 71), (320, 0, 80, -3, 62), (307, 0, 71, -3, 53)]
    fo = coupe(loft('c', fl, None, 30, 72, 2.5), loft('c', [(z + (6 if i == 0 else -6 if i == 4 else 0), x, a - 7, y, b - 7) for i, (z, x, a, y, b) in enumerate(fl)], None, 30, 72, 2.5), prisme('y', sx(q, [(-120, 290), (-120, 370), (61, 370), (61, 341), (64, 326), (69, 290)]), -120, 120))
    p(f'Flanc{n}', 'torse', plaque(fo, M['orange']), 260, 'flanc')
    p(f'Moyeu{n}', 'torse', cyl((q * 62, 9, 386), (q * 98, 9, 386), 33, M['sombre'], [(0, 1), (.45, 1), (.5, .92), (.62, .92), (.66, .98), (.9, .95), (1, .8)], 36), 130, 'torse3')
    p(f'Trapeze{n}', 'torse', plaque(coupe(boule((q * 62, 8, 417), (22, 42, 24)), box('c', (q * 60, 6, 386), (90, 120, 40), M['gris'], (0, 0, 0), .5, 1)), M['gris'], .9, 3), 150, 'torse3')
    tz = coupe(boule((q * 62, 8, 417), (24.5, 44, 27)), boule((q * 62, 8, 417), (21, 40, 23)), box('c', (q * 60, 40, 420), (90, 84, 90), M['gris'], (0, 0, 0), .5, 1), box('c', (q * 60, -40, 405), (90, 100, 50), M['gris'], (0, 0, 0), .5, 1)); p(f'Trapeze_plaque{n}', 'torse', plaque(tz, M['orange_use'], .9, 2), 110, 'flanc')
    p(f'Panneau{n}', 'torse', plaque(garde(coupe(coque(3.8), coque(9)), cyl((q * 95, -120, 384), (q * 95, -8, 384), 44.5, None, [(0, 1), (1, 1)], 56)), M['gris'], .8, 4), 90, 'dorsal'); boulon(f'b_flanc{n}', 'torse', 'dorsal', bvh(bpy.data.objects[f'Panneau{n}']), (q * 63, 0, 388), 4.4, mat='gris')
# réacteur : bague boulonnée, fond, barreaux
B_ = RN.cross(V(1, 0, 0)).normalized(); B_ = B_ if B_.z > 0 else -B_
p('Reacteur_bague', 'torse', cyl(RT(-34), RT(9), 40.5, M['bague'], [(0, .92), (.62, 1.0), (.90, 1.0), (.97, .97), (1, .92), (1, .80), (.96, .76), (.70, .745), (.56, .72), (.55, .05)], 56), 470, 'reacteur')
for i in range(10): t = 2 * math.pi * (i + .5) / 10; c = RT(8.4) + (V(1, 0, 0) * math.cos(t) + B_ * math.sin(t)) * 35; PIECES[f'Det_b_reac{i}'] = ('torse', 0, 'reacteur'); cyl(c, c + RN * 1.6, 2.1, M['gris'], None, 12, ch=.5).name = f'Det_b_reac{i}'
bar = []
for k in (-11.5, 11.5): bar.append(tube('b', [(*(RT(a) + V(k, 0, 0) + B_ * s), 2.15) for s, a in ((-35, 7), (-33, 11.5), (-16, 14.5), (0, 15.5), (16, 14.5), (33, 11.5), (35, 7))], M['barreau'], 22, 8))
for k in (-7, 9): bar.append(tube('b', [(*(RT(a) + V(s, 0, 0) + B_ * k), 2.15) for s, a in ((-35, 7), (-33, 12), (-16, 15.5), (0, 17), (16, 15.5), (33, 12), (35, 7))], M['barreau'], 22, 8))
for i, o in enumerate(bar): p(f'Barreau{i}', 'torse', o, 72, 'barreaux')
# ventre
for q, n in cote:
    p(f'Ventre{n}', 'torse', bloc((q * 50, -52, 312), (22, 30, 26), M['graphite'], (0, q * .35, q * .45), 4), 60, 'ventre'); p(f'Ventre_bas{n}', 'torse', bloc((q * 41, -36, 292), (18, 34, 20), M['graphite'], (0, q * .2, q * .3), 4), 56, 'ventre')
p('Ventre_centre', 'torse', plaque(prisme('y', [(-29, 300), (29, 300), (20, 284), (-20, 284)], -66, -20), M['graphite'], .9, 3), 60, 'ventre')
for i, z in enumerate((311, 295)): p(f'Lombaire{i}', 'torse', bloc((0, 36, z), (34, 20, 14), M['graphite'], (0, 0, 0), 3), 50, 'ventre')
# bloc dorsal
dors = coupe(prisme('x', [(30, 436), (58, 436), (70, 420), (84, 411), (85, 346), (78, 321), (30, 321)], -26, 26), box('c', (0, 84, 375.5), (37, 14, 25), M['gris'], (0, 0, 0), 2, 2))
DO = p('Dorsal', 'torse', plaque(dors, M['gris'], .8, 3), 300, 'dorsal')
p('Dorsal_fond', 'torse', bloc((0, 78.5, 375.5), (36, 2, 24), M['noir'], (0, 0, 0), .4), 12, 'dorsal2')
for i, z in enumerate((382, 375.5, 369)): p(f'Ouie{i}', 'torse', bloc((0, 81, z), (36, 5, 2.6), M['gris'], (-.5, 0, 0), .6), 12, 'dorsal2')
trd = bvh(DO); ar = (0, -1, 0)
tracer('dorsal_a', 'torse', 'dorsal', trd, [(-24, 0, 412), (0, 0, 412), (24, 0, 412)], .8, d=ar)
for q, n in cote:
    boulon(f'b_dos_h{n}', 'torse', 'dorsal', trd, (q * 18, 0, 402), 2.6, ar); boulon(f'b_dos_b{n}', 'torse', 'dorsal', trd, (q * 17, 0, 333), 2.6, ar); boulon(f'b_dos_m{n}', 'torse', 'dorsal', trd, (q * 21, 0, 358), 1.8, ar)
    ob = deforme(prisme('x', [(30, 409), (68, 409), (79, 399), (80, 364), (74, 353), (30, 353)], q * 27, q * 78), lambda x, y, z: (x, y - 10 * max(0, (abs(x) - 60) / 18), z)); DR = p(f'Dorsal_orange{n}', 'torse', plaque(ob, M['orange_use']), 130, 'flanc')
    trr = bvh(DR); tracer(f'dorsal_v{n}', 'torse', 'flanc', trr, [(q * 64, 0, 406), (q * 64, 0, 380), (q * 64, 0, 357)], 1.2, d=ar); boulon(f'b_dor{n}', 'torse', 'flanc', trr, (q * 71, 0, 362), 2, ar)
    p(f'Dorsal_haut{n}', 'torse', plaque(prisme('x', [(10, 432), (50, 431), (64, 420), (70, 405), (10, 405)], q * 25, q * 77), M['graphite'], 1.0, 4), 110, 'dorsal2')
    # pots d'échappement creux
    PB, PH = V(q * 40, 48, 408), V(q * 61.5, 62, 479); pd = (PH - PB).normalized(); LP = (PH - PB).length
    pot = cyl(PB, PH, 14.2, None, [(0, 1.18), (.17, 1.18), (.19, 1), (.70, 1), (.705, .93), (.725, .93), (.73, 1.16), (.98, 1.16), (1, 1.10)], 44)
    PO = p(f'Pot{n}', 'torse', plaque(coupe(pot, cyl(PH - pd * 30, PH + pd * 10, 12.2, None, [(0, 1), (1, 1)], 36)), M['gris'], .6, 4), 430, 'pots')
    p(f'Pot_fond{n}', 'torse', cyl(PH - pd * 30, PH - pd * 25, 12.6, M['noir'], None, 20), 30, 'dorsal2')
    lat = pd.cross(V(0, 1, 0)).normalized(); arr = lat.cross(pd).normalized(); arr = arr if arr.y > 0 else -arr
    for i, (u, t) in enumerate(((-.55, .40), (-.55, .54), (.5, .36), (.5, .50))):       # fentes sombres
        w = (arr + lat * u).normalized(); c = PB + pd * LP * t + w * 13.4; PIECES[f'Det_fente{n}{i}'] = ('torse', 0, 'pots'); cyl(c - pd * 3.6, c + pd * 3.6, 1.7, M['noir'], [(0, .4), (.15, 1), (.85, 1), (1, .4)], 10).name = f'Det_fente{n}{i}'
p('Taille', 'dos', cyl((0, 2, 304), (0, 4, 258), 35, M['sombre'], [(0, 1.15), (.3, 1.15), (.34, 1), (.6, 1), (.64, 1.1), (1, 1.05)], 32, sec=(1.2, 2.6)), 130, 'ventre')

# ================================================================= BASSIN
p('Bassin_coeur', 'bassin', plaque([boule((0, 6, 256), (42, 34, 30)), cyl((-50, 8, 242), (50, 8, 242), 20, None, m=32)], M['sombre'], 1.1, 3), 180, 'bassin_n')
cei = [(-62, 287), (-45, 287), (-22, 271), (22, 271), (45, 287), (62, 287), (62, 262), (41, 257), (30, 248), (-30, 248), (-41, 257), (-62, 262)]
ce = garde(coupe(loft('c', [(292, 0, 57, 6, 42), (270, 0, 60, 6, 47), (246, 0, 56, 4, 43)], None, 24, 72, 2.7), loft('c', [(296, 0, 49, 6, 34), (270, 0, 52, 6, 39), (240, 0, 48, 6, 37)], None, 24, 72, 2.7)), prisme('y', cei, -80, 90)); p('Ceinture', 'bassin', plaque(ce, M['gris'], .9, 5), 420, 'bassin')
p('Boucle', 'bassin', plaque(deforme(prisme('x', [(-44, 279), (-20, 279), (-20, 264), (-47, 264)], -17, 17), lambda x, y, z: (x * (1 if z > 270 else 1.02), y, z)), M['gris'], .8, 3), 50, 'bassin')
eff = lambda x, y, z: (x * float(np.interp(z, [203, 225, 262, 281], [.56, .74, 1, 1])), y, z)
CA = p('Cache_av', 'bassin', plaque(deforme(prisme('x', [(-20, 263), (-46, 263), (-54, 247), (-51, 222), (-38, 203), (-14, 203), (-8, 240)], -22.5, 22.5), eff), M['gris'], .8, 3), 130, 'bassin')
CB = p('Cache_ar', 'bassin', plaque(deforme(prisme('x', [(24, 281), (44, 281), (51, 268), (50, 228), (38, 205), (18, 205), (10, 250)], -22.5, 22.5), eff), M['gris'], .8, 3), 140, 'bassin')
tracer('cache_a', 'bassin', 'bassin', bvh(CB), [(-13, 0, 270), (0, 0, 270), (13, 0, 270)], 1.6, 'noir', ar)

# ================================================================= JAMBES
for q, n in cote:
    c_, t_, f_ = f'cuisse{n}', f'tibia{n}', f'pied{n}'
    p(f'Hanche{n}', c_, plaque([boule((q * 50, 8, 242), (24, 28, 27)), cyl((q * 47, 10, 236), (q * 47, 41, 236), 12, None, [(0, 1), (.9, 1), (1, .85)], 28)], M['graphite'], 1.0, 3), 170, 'hanche')
    p(f'Cuisse_coeur{n}', c_, plaque([loft('c', [(262, q * 53, 13, 0, 20), (246, q * 55, 15, 2, 24), (225, q * 59, 20, 5, 26), (200, q * 64, 23, 7, 25), (180, q * 67, 20, 9, 21), (168, q * 68, 14, 10, 15)], None, 30, 40, 2.8)], M['graphite'], 1.0, 3), 170, 'hanche')
    p(f'Cuisse_bloc{n}', c_, bloc((q * 53, 27, 203), (33, 18, 38), M['gris'], (-.12, 0, 0), 4), 60, 'jambe_g')
    s = [(248, q * 66, 17, 2, 24), (242, q * 65.5, 22, 2, 29), (228, q * 66, 27.5, 1, 34), (208, q * 66.5, 32, 1, 37), (190, q * 66, 34, 2, 37), (174, q * 65.5, 33, 3, 35), (162, q * 65, 29, 4, 30), (160, q * 65, 27, 4, 28)]; si = [(z + (5 if i == 0 else -5 if i == 7 else 0), x, a - 6.5, y, b - 6.5) for i, (z, x, a, y, b) in enumerate(s)]
    cu = coupe(loft('c', s, None, 50, 60, 3.0), loft('c', si, None, 50, 60, 3.0), box('c', (q * 40, 52, 200), (84, 100, 140), M['orange'], (0, 0, 0), .5, 1), box('c', (q * 60, 82, 200), (140, 100, 140), M['orange'], (0, 0, 0), .5, 1), prisme('y', sx(q, [(87, 140), (87, 163), (80, 179), (54, 180), (45, 165), (43, 140)]), -80, 10), prisme('y', sx(q, [(44, 270), (44, 239), (74, 243), (77, 252), (90, 270)]), -80, -5))
    CUI = p(f'Cuisse{n}', c_, plaque(cu, M['orange']), 420, 'cuisse'); trq = bvh(CUI); boulon(f'b_cuisse{n}', c_, 'cuisse', trq, (q * 39, 0, 178), 3.0); boulon(f'b_cuisse2{n}', c_, 'cuisse', trq, (q * 40, 14, 180), 2.6, (-q, 0, 0))
    p(f'Hanche_plaque{n}', c_, plaque(box('t', (q * 71, 4, 263), (15, 48, 37), M['orange'], (0, q * -.12, 0), 6, 4, shape=lambda v: (v.x, v.y * (1 if v.z < 0 else .74), v.z)), M['orange'], .85, 4), 130, 'cuisse')
    p(f'Rotule{n}', c_, plaque(prisme('x', [(-16, 184), (8, 184), (14, 160), (8, 136), (-12, 136), (-18, 150)], q * 54, q * 83), M['gris'], .85, 4), 90, 'jambe_g')
    p(f'Genou{n}', t_, cyl((q * 41, 12, 155), (q * 96, 12, 155), 18.5, M['graphite'], [(0, .45), (.005, .62), (.03, .64), (.035, .80), (.05, 1), (.22, 1), (.24, .86), (.76, .86), (.78, 1), (.95, 1), (.965, .80), (.97, .64), (.995, .62), (1, .45)], 32), 210, 'jambe_g')
    p(f'Genou_arriere{n}', t_, boule((q * 69, 26, 137), (22, 18, 25)), 90, 'hanche').data.materials.append(M['graphite'])
    s = [(151, q * 73, 33, 0, 38), (143, q * 73, 37, 0, 44), (130, q * 71, 41, -1, 48.5), (110, q * 71, 46, -1, 51.5), (90, q * 72.5, 47.5, -1, 51), (70, q * 76, 46, -1, 48), (53, q * 79.5, 44.5, -1, 44), (49.5, q * 80, 42.5, -1, 42)]; si = [(z + (5 if i == 0 else -5 if i == 7 else 0), x, a - 7, y, b - 7) for i, (z, x, a, y, b) in enumerate(s)]
    ti = coupe(loft('c', s, None, 60, 64, 2.7), loft('c', si, None, 60, 64, 2.7), prisme('x', [(-90, 138), (-46, 142), (-34, 149), (-23, 149), (-14, 139), (2, 130), (22, 127), (90, 126), (90, 190), (-90, 190)], -140, 140), prisme('x', [(-90, 65), (-45, 65), (-30, 63), (-12, 50), (-12, 20), (-90, 20)], -140, 140), prisme('x', [(18, 20), (20, 50), (26, 68), (36, 87), (90, 90), (90, 20)], -140, 140), prisme('y', sx(q, [(99, 170), (97, 147), (89, 135), (60, 135), (52, 147), (50, 170)]), -90, -6))
    TI = p(f'Tibia{n}', t_, plaque(ti, M['orange']), 620, 'tibia'); trt = bvh(TI)
    def coin(u, v, q=q): x = -.5 + u; k = 1 - .13 * abs(2 * x) ** 4; return (q * 81 + x * 61, 0, 84.5 + (v - .5) * 33 * k)
    decal(f'danger_tibia{n}', t_, 'tibia', trt, coin, 'danger_t')
    cad = [(q * 81 + a * 32, 0, 84.5 + b * 17.5) for a, b in ((-1, -.8), (-1, .6), (-.85, .95), (0, 1.05), (.85, .95), (1, .6), (1, -.8), (.85, -1), (0, -1), (-.85, -1), (-1, -.8))]; tracer(f'cadre{n}', t_, 'tibia', trt, cad, .9)
    tracer(f'tib_v{n}', t_, 'tibia', trt, [(0, 4, 126), (0, 4, 100), (0, 4, 78)], 1.2, d=(-q, 0, 0)); boulon(f'b_tibia{n}', t_, 'tibia', trt, (0, 5, 67), 5.2, (-q, 0, 0), 'gris')
    p(f'Jambe{n}', t_, cyl((q * 69, 10, 150), (q * 78, 6, 48), 24, M['sombre'], [(0, .8), (.2, 1), (.8, 1), (1, .85)], 26), 80, 'bassin_n')
    # cheville et pied : repère local tourné vers l'extérieur
    G = Matrix.Translation((q * 80, 5, 0)) @ Matrix.Rotation(math.radians(q * 9), 4, 'Z'); st = lambda o: bouge(o, G)
    p(f'Cheville{n}', f_, st(cyl((-25, 0, 43), (25, 0, 43), 19, M['graphite'], [(0, .45), (.01, .62), (.04, .64), (.05, .82), (.08, 1), (.92, 1), (.95, .82), (.96, .64), (.99, .62), (1, .45)], 30)), 130, 'pied_n')
    p(f'Cou_pied{n}', f_, st(plaque(prisme('x', [(-62, 40), (-40, 64), (-20, 68), (0, 52), (0, 24), (-62, 24)], -24, 24), M['sombre'], 1.0, 4)), 80, 'pied_n')
    p(f'Achille{n}', f_, st(bloc((0, 27, 47), (27, 17, 42), M['gris'], (.12, 0, 0), 4)), 60, 'pied')
    for k, x in (('a', -28), ('b', 28)): p(f'Malleole{k}{n}', f_, st(bloc((x, 25, 38), (17, 26, 26), M['graphite'], (0, 0, 0), 5)), 50, 'pied_n')
    p(f'Semelle_coeur{n}', f_, st(bloc((0, -26, 13), (80, 114, 20), M['sombre'], (0, 0, 0), 2)), 30, 'pied_n')
    def orteil(x0, x1, poly, k=.86): xm = (x0 + x1) / 2; return st(plaque(deforme(prisme('x', poly, x0, x1), lambda x, y, z: (xm + (x - xm) * (1 if z < 10 else k), y, z)), M['gris'], .85, 4))
    sem = lambda y0, y1, y2, y3: [(y0, .5), (y0 + 11 if False else y1, 28.5), (y2, 28.5), (y3, .5)]
    p(f'Orteil_ext{n}', f_, orteil(q * 25, q * 50, sem(-96, -84, -28, -22)), 60, 'pied'); p(f'Orteil_mil{n}', f_, orteil(q * -11, q * 27, sem(-110, -96, -28, -22), .9), 70, 'pied'); p(f'Orteil_int{n}', f_, orteil(q * -45, q * -9, sem(-103, -90, -28, -22), .84), 70, 'pied')
    p(f'Talon{n}', f_, orteil(q * -47, q * 47, sem(-16, -12, 41, 51), .94), 90, 'pied')
    p(f'Capot{n}', f_, orteil(q * -8, q * 26, [(-94, 26), (-76, 50), (-54, 50), (-40, 26)], .92), 70, 'pied'); p(f'Capot2{n}', f_, orteil(q * -40, q * 46, [(-78, 26), (-66, 41), (-32, 41), (-24, 26)], .82), 80, 'pied')

# ================================================================= BRAS
EP, CO_, PO_ = {}, {}, {}
for q, n in cote:
    b_, a_ = f'bras{n}', f'avantbras{n}'; E, K, W = V(q * 106, 9, 386), V(q * 143, 5, 294), V(q * 168, -40, 212); EP[n], CO_[n], PO_[n] = E, K, W; d1 = (K - E).normalized(); d2 = (W - K).normalized()
    # épaulière : calotte épaisse, tranchée côté tête, ouverte dessous
    ce = V(q * 88, 11, 372); ext = boule(ce, (97, 64.5, 77)); itr = boule(ce + V(q * -4, 0, -3), (88, 55.5, 68))
    joue = grid('c', [[(q * x, 11 + 64.5 * k * math.cos(t), 372 + 77 * k * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 64, endpoint=False)] for x, k in ((20, 1.6), (98, 1.6), (93, 1.02), (84, .87), (84, .02))], None)
    bord = [(40, 388), (94, 388.5), (108, 387), (128, 381), (150, 368), (168, 352), (174, 348), (230, 346), (230, 250), (40, 250)]; bas_ = grid('c', [[(q * x, y, z + (dz if z > 300 else 0)) for x, z in bord] for y, dz in ((-120, 0), (-53.5, 0), (-42, -9), (0, -9), (64, -9), (75.5, 0), (120, 0))], None); arche = bouge(cyl((0, 0, 0), (q * 200, 0, 0), 44, None, [(0, 1), (1, 1)], 48), Matrix.Translation((q * 100, 22, 342)) @ Matrix.Diagonal((1, .98, 1.18, 1)))
    EPA = p(f'Epauliere{n}', f'epaule{n}', plaque(coupe(ext, itr, joue, bas_, arche), M['orange']), 1000, 'epaule'); tre = bvh(EPA)
    def coin(u, v, q=q): x = 92 + 73 * u; h = float(np.interp(x, [92, 108, 130, 150, 165, 174], [425, 423, 414, 401, 386, 375])); l = float(np.interp(x, [92, 108, 130, 150, 165, 174], [393, 392, 386, 374, 360, 356])); return (q * x, 0, l + (h - l) * v)
    decal(f'danger_ep{n}', f'epaule{n}', 'epaule', tre, coin, 'danger', off=.4)
    tracer(f'ep_couture{n}', f'epaule{n}', 'epaule', tre, [(q * 140, y, z) for y, z in ((-52, 385), (-44, 403), (-28, 419), (-6, 429), (11, 431), (28, 429), (50, 419), (66, 403), (74, 385))], .9, d=(-q, 0, 0)) if False else tracer(f'ep_couture{n}', f'epaule{n}', 'epaule', tre, [(q * 118, y, 300) for y in (-22, -8, 11, 36, 56, 68)], 1.1, d=(0, 0, -1))
    boulon(f'b_ep{n}', f'epaule{n}', 'epaule', tre, (q * 100, 0, 398), 3); boulon(f'b_ep2{n}', f'epaule{n}', 'epaule', tre, (q * 112, 0, 407), 3, ar)
    # bras : boîtier, os, deux vérins chromés
    p(f'Bras_boitier{n}', b_, cyl(E + d1 * -8, E + d1 * 48, 29, M['graphite'], [(0, .55), (.12, .85), (.3, 1), (.62, 1), (.64, .93), (.68, .93), (.70, 1.04), (.96, 1.04), (1, .97)], 36), 170, 'bras_n')
    p(f'Bras_os{n}', b_, plaque(cyl(E + d1 * 40, K, 15, None, [(0, 1), (1, 1)], 24, sec=(1, 5)), M['gris'], 1.0, 4), 60, 'bras_g')
    for k, y0, y1, r in (('av', -31, -23, 1.0), ('ar', 43, 23, .9)):
        a0, a1 = V(q * 105, y0, 384), V(q * 145, y1, 287); L_ = a1 - a0
        p(f'Verin_{k}{n}', b_, cyl(a0, a0 + L_ * .26, 16 * r, M['graphite'], [(0, .8), (.2, 1), (.72, 1), (.75, .9), (.82, .9), (.85, 1), (1, .95)], 26), 90, 'bras_n'); p(f'Tige_{k}{n}', b_, cyl(a0 + L_ * .24, a0 + L_ * .64, 12.6 * r, M['acier'], [(0, 1), (.93, 1), (.94, .93), (1, .93)], 28), 80, 'acier')
        p(f'Collier_{k}{n}', b_, cyl(a0 + L_ * .62, a0 + L_ * .82, 16.6 * r, M['gris'], [(0, .9), (.07, 1), (.9, 1), (1, .9)], 28), 90, 'bras_g'); p(f'Piston_{k}{n}', b_, cyl(a0 + L_ * .80, a0 + L_ * .96, 10.5 * r, M['graphite'], None, 20), 50, 'bras_n')
    p(f'Coude{n}', a_, cyl(K + V(-29, 0, 0), K + V(29, 0, 0), 17, M['graphite'], [(0, .4), (.005, .6), (.03, .62), (.04, .8), (.07, 1), (.3, 1), (.33, .85), (.67, .85), (.7, 1), (.93, 1), (.96, .8), (.97, .62), (.995, .6), (1, .4)], 28), 140, 'bras_n')
    # avant-bras : manchon orange ouvert et plaques rapportées. Repère local : Z le long du bras (vers le haut), -Y vers l'avant
    R_ = axe(d2, (0, -1, 0)); A = Matrix.Translation(K) @ R_; LB = (W - K).length; H0, H1 = -LB + 4, 12
    man = lambda r, z0, z1, e=2.5: loft('c', [(z1, 0, r * .90, 0, r * .92), (z1 - 6, 0, r * .95, 0, r * .97), (-34, 0, r, 0, r), (z0 + 8, 0, r * .97, 0, r * .99), (z0, 0, r * .93, 0, r * .95)], None, 30, 64, e)
    haut = prisme('y', sx(q, [(-80, -21), (-36, -21), (4, -16), (24, -4), (80, 0), (80, 60), (-80, 60)]), -90, 90)
    dedans = lambda: man(35.5, H0 - 12, H1 + 30)
    AB = p(f'Avantbras{n}', a_, bouge(plaque(coupe(man(42.5, H0 + 3, H1 + 6), dedans(), haut), M['orange_use']), A), 420, 'avantbras')
    haut = prisme('y', sx(q, [(-80, -19), (-36, -19), (4, -14), (24, -2), (80, 2), (80, 60), (-80, 60)]), -90, 90)
    av = coupe(man(47.5, H0 - 3, H1 + 9), man(41, H0 - 14, H1 + 30), haut, prisme('y', sx(q, [(-90, -140), (-90, 60), (-33, 60), (-33, -140)]), -90, 90), bouge(box('c', (0, 53, -40), (200, 100, 200), M['orange'], (0, 0, 0), .5, 1), Matrix.Rotation(-.10, 4, 'X')))
    AV = p(f'Avantbras_av{n}', a_, bouge(plaque(av, M['orange']), A), 520, 'avantbras')
    haut = prisme('y', sx(q, [(-80, -19), (-36, -19), (4, -14), (24, -2), (80, 2), (80, 60), (-80, 60)]), -90, 90)
    ba = coupe(man(47.5, -36, H1 + 9), man(41, -60, H1 + 30), haut, box('c', (0, -42, -40), (200, 100, 200), M['orange'], (0, 0, 0), .5, 1), prisme('x', [(-60, -80), (-60, -14), (10, -20), (60, -40), (60, -80)], -90, 90), prisme('y', sx(q, [(-90, -140), (-90, 60), (-24, 60), (-24, -140)]), -90, 90)); BA = p(f'Avantbras_bande{n}', a_, bouge(plaque(ba, M['orange']), A), 300, 'avantbras')
    tb = bvh(AB); tv = bvh(AV); loc = lambda x, y, z: A @ V(x, y, z)
    for i, (x, y, z) in enumerate(((0, 20, -68), (0, 34, -56))): boulon(f'b_ab{i}{n}', a_, 'avantbras', tb, tuple(loc(x, y, z)), 3.4, tuple(R_.to_3x3() @ V(-q, 0, 0)), 'gris')
    boulon(f'b_av{n}', a_, 'avantbras', tv, tuple(loc(q * -20, 0, -70)), 2.6, tuple(R_.to_3x3() @ V(0, 1, 0)))
    p(f'Poignet{n}', a_, cyl(W - d2 * 16, W + d2 * 7, 34, M['sombre'], [(0, .9), (.4, 1), (.6, .98), (.8, .85), (1, .7)], 32), 90, 'mains_n')

# ================================================================= PINCE (droite du robot)
MAINS = {}; HF = dict(D=V(0, -.06, -1).normalized(), G=V(.05, -.24, -.97).normalized())
def crochet(pts, mat, voxel=.6):
    """Griffe facettée : anneaux (x, y, z, demi-largeur, demi-profondeur) le long d'une ligne brisée, arête sur la face avant."""
    pts_ = [V(*k[:3]) for k in pts]; P = []
    for i, k in enumerate(pts):
        t = (pts_[min(i + 1, len(pts) - 1)] - pts_[max(i - 1, 0)]).normalized(); w = t.cross(V(0, 1, 0)).normalized(); y = w.cross(t).normalized(); y = y if y.y > 0 else -y; a, b = k[3], k[4]
        P.append([tuple(pts_[i] + w * u * a + y * v * b) for u, v in ((-1, -.30), (-.18, -1), (1, -.38), (1, .6), (.6, 1), (-.6, 1), (-1, .6))])
    return plaque(grid('c', P, None), mat, voxel, 3)
W = PO_['D']; os_ = {}; YC = -44                                      # crochets décrits dans le plan de face
p('Pince_coeur', 'mainD', plaque([boule((-164, YC + 2, 198), (26, 17, 26)), cyl((-164, YC + 2, 222), (-164, YC + 2, 174), 19, None, [(0, .9), (.2, 1), (.8, .95), (1, .7)], 32)], M['sombre'], 1.0, 3), 170, 'mains_n')
p('Pince_moyeu', 'mainD', cyl((-165, YC + 22, 205), (-165, YC - 22, 205), 23.5, M['graphite'], [(0, .9), (.1, 1), (.62, 1), (.64, .93), (.68, .93), (.70, 1), (.93, 1), (1, .9)], 34), 130, 'mains_n')
p('Pince_plaque', 'crochetA1', plaque(coupe(deforme(prisme('y', [(-181, 229), (-198, 226), (-221, 199), (-227, 185), (-207, 188), (-197, 177), (-177, 192), (-176, 210)], YC - 28, YC + 20), lambda x, y, z: (x, y + (5 if x < -205 else 0) * (1 if y < YC else -1), z)), prisme('y', [(-300, 0), (-301, 0), (-300, 1)], 0, 1)), M['orange_use'], .7, 6), 150, 'avantbras')
boulon('b_pince', 'crochetA1', 'avantbras', bvh(bpy.data.objects['Pince_plaque']), (-193, 0, 188), 3.2, mat='gris')
p('CrochetA1', 'crochetA1', crochet([(-186, YC, 206, 14, 13), (-205, YC, 192, 16, 14.5), (-212, YC, 176, 17, 15), (-211.5, YC, 157, 16.6, 14.5)], M['gris']), 90, 'pince')
p('CrochetA2', 'crochetA2', crochet([(-211.5, YC, 160, 16.6, 14.5), (-208, YC, 141, 14, 12.5), (-201, YC, 120, 10.5, 10), (-195, YC, 107, 7.5, 7)], M['gris']), 90, 'pince')
p('Pivot_B', 'crochetB1', cyl((-148, YC + 14, 210), (-148, YC - 31, 210), 15.5, M['gris'], [(0, .9), (.1, 1), (.93, 1), (.97, .92), (.975, .62), (.93, .58), (.925, .42), (.97, .40), (1, .32)], 32), 150, 'pince')
p('CrochetB1', 'crochetB1', crochet([(-150, YC, 211, 12, 13), (-139, YC, 205, 15, 14), (-128, YC, 190, 17, 15), (-127.5, YC, 174, 16.5, 15), (-129.5, YC, 157, 16, 14.5)], M['gris']), 100, 'pince')
p('CrochetB2', 'crochetB2', crochet([(-129.2, YC, 160, 16, 14.5), (-133, YC, 142, 14, 12.5), (-142, YC, 123, 11, 10), (-149, YC, 109.5, 8, 7)], M['gris']), 90, 'pince')
p('Pivot_C', 'crochetC1', cyl((-192, YC + 26, 186), (-170, YC + 26, 186), 12, M['sombre'], None, 24), 60, 'mains_n')
p('CrochetC1', 'crochetC1', crochet([(-181, YC + 18, 190, 11, 10), (-184, YC + 36, 180, 11.5, 11), (-186, YC + 45, 162, 11.5, 11), (-186, YC + 45, 150, 11, 10.5)], M['graphite']), 80, 'pince')
p('CrochetC2', 'crochetC2', crochet([(-186, YC + 45, 153, 11, 10.4), (-186, YC + 43, 140, 10.5, 10), (-184, YC + 34, 118, 8.5, 8.5), (-184, YC + 28, 102, 6, 6)], M['graphite']), 80, 'pince')
MAINS['D'] = dict(crochetA=(V(-182, YC, 208), V(-215, YC, 159), V(-196, YC, 108)), crochetB=(V(-148, YC, 210), V(-124, YC, 159), V(-149, YC, 109)), crochetC=(V(-181, YC + 24, 188), V(-186, YC + 45, 153), V(-184, YC + 28, 101)))
# ================================================================= POING (gauche du robot) : dos en trois plaques, trois doigts, pouce
W = PO_['G']; f = HF['G']; R_ = axe(f, (0, -1, 0)); FM = Matrix.Translation(W + V(-4, -8, 2)) @ R_; L_ = lambda x, y, z: FM @ V(x, y, z)   # x : dehors, y : arrière, z : haut
def piece(c, d, mat, rot=(0, 0, 0), bevel=3.2, shape=None): return bouge(plaque(box('t', c, d, mat, rot, bevel, 3, shape), mat, .7, 5), FM)
p('Paume', 'mainG', bouge(plaque([loft('c', [(6, 0, 27, 0, 30), (-6, 2, 32, 0, 37), (-24, 3, 33, 0, 41), (-44, 1, 29, 0, 40), (-64, 0, 25, 0, 38), (-76, 0, 18, 0, 34)], None, 24, 48, 3.4)], M['graphite'], 1.0, 3), FM), 170, 'mains_n')
MAINS['G'] = {}
for i, (k, y0, dz) in enumerate((('A', -29, 0), ('B', 0, -3), ('C', 29, -1))):
    pl = coupe(bouge(prisme('y', [(-6, 9), (18, 9), (31, 3), (39, -9), (38.5, -41 + dz), (30, -45 + dz), (12, -40), (-6, -20)], y0 - 13.6, y0 + 13.6), Matrix.Identity(4)), prisme('y', [(-40, 0), (-41, 0), (-40, 1)], 200, 201)); PLQ = p(f'Dos_main{k}', 'mainG', bouge(plaque(pl, M['gris'], .8, 3), FM), 100, 'poing')
    boulon(f'b_main{k}', 'mainG', 'poing', bvh(PLQ), tuple(L_(30, y0 + 2, -33 + dz)), 3, tuple(FM.to_3x3() @ V(-1, 0, 0)), 'gris')
    a, b, c = V(26, y0, -43 + dz), V(21, y0, -76 + dz), V(-14, y0, -78 + dz)                      # articulation, pli, bout ramené vers la paume
    p(f'Joint{k}', 'mainG', bouge(cyl(a - V(0, 11, 0), a + V(0, 11, 0), 8.5, M['sombre'], None, 20), FM), 40, 'mains_n')
    p(f'Phal1{k}', f'doigt{k}1G', piece((23, y0, -65 + dz), (27, 26.5, 42), M['gris'], (0, math.radians(4), 0)), 70, 'poing')
    p(f'Phal2{k}', f'doigt{k}2G', piece((1, y0, -69 + dz), (27, 25.5, 36), M['gris'], (0, math.radians(14), 0)), 64, 'poing'); p(f'Phal3{k}', f'doigt{k}2G', piece((-19.5, y0, -56 + dz), (20, 24.5, 38), M['gris'], (0, math.radians(14), 0)), 64, 'poing')
    MAINS['G'][f'doigt{k}'] = (FM @ a, FM @ b, FM @ c)
a, b, c = V(-22, -26, -8), V(-35, -36, -34), V(-31, -38, -64)
p('Pouce_joint', 'pouce1G', bouge(boule(a, (13, 13, 14)), FM), 70, 'mains_n').data.materials.append(M['graphite'])
p('Pouce1', 'pouce1G', piece(a.lerp(b, .62), (24, 26, 27), M['gris'], (.2, .35, 0)), 64, 'poing'); p('Pouce2', 'pouce2G', piece(b.lerp(c, .5), (22, 25, 33), M['gris'], (0, -.12, 0)), 64, 'poing'); MAINS['G']['pouce'] = (FM @ a, FM @ b, FM @ c)

# ================================================================= LUMIÈRES (matériau à part, os à part : l'échelle 0 les éteint)
LUM = {}
def lumiere(nom, os, c, d, r, bombe, uc, ur):
    """Calotte bombée ; uv = disque (centre uc, rayon ur) dans l'image des lumières."""
    d = d.normalized(); u = V(1, 0, 0); u = (u - d * u.dot(d)).normalized(); w = u.cross(d); w = w if w.z > 0 else -w; rr = [(.002, 1), (.4, .86), (.75, .5), (1, 0)]; m_ = 21 if r > 20 else 13
    P = [[tuple(c + d * h * bombe + (u * math.cos(g) + w * math.sin(g)) * r * k) for g in np.linspace(0, 2 * math.pi, m_)] for k, h in rr]; o = grid(nom, P, M['barreau'], False); l = o.data.uv_layers.new(name='UV')
    if sum(fc.normal.dot(d) for fc in o.data.polygons) < 0: o.data.flip_normals()
    for poly in o.data.polygons:
        for li in poly.loop_indices: v = o.data.loops[li].vertex_index; k, g = rr[v // m_][0], v % m_ / (m_ - 1) * 2 * math.pi; l.data[li].uv = (uc[0] + ur[0] * k * math.cos(g), uc[1] + ur[1] * k * math.sin(g))
    LUM[nom] = os; return o
H_ = lambda v: tuple(v)
for n, (c, d, r) in OEIL.items(): t = 8 if n == 'C' else 6; lumiere(f'Lum_oeil{n}', f'lum_oeil{n}', c + d * (t - 4.2), d, r * .80, 2.6, (.25, .5), (.235, .47)); p(f'Oeil_fond{n}', 'tete', cyl(c + d * (t - 6), c + d * (t - 4.8), r * .78, M['verre'], None, 20, ch=.3), 24, 'yeux')
lumiere('Lum_reacteur', 'lum_reacteur', RT(-6), RN, 30.2, 15, (.75, .5), (.235, .47)); p('Reacteur_fond', 'torse', cyl(RT(-12), RT(-8), 30.2, M['verre'], None, 36), 60, 'barreaux')

OS = dict(racine=((0, 0, 0), (0, -40, 0), None), bassin=((0, 8, 246), (0, 8, 286), 'racine'), dos=((0, 4, 272), (0, 4, 296), 'bassin'), torse=((0, 4, 298), (0, 0, 400), 'dos'), tete=((0, -20, 414), (0, -20, 460), 'torse'), lum_reacteur=(H_(RT(-6)), H_(RT(14)), 'torse'))
for n, (c, d, r) in OEIL.items(): OS[f'lum_oeil{n}'] = (H_(c + d * 1.5), H_(c + d * 12), 'tete')
for q, n in cote:
    OS.update({f'epaule{n}': ((q * 80, 9, 392), (q * 130, 9, 410), 'torse'), f'bras{n}': (H_(EP[n]), H_(CO_[n]), 'torse'), f'avantbras{n}': (H_(CO_[n]), H_(PO_[n]), f'bras{n}'), f'main{n}': (H_(PO_[n]), H_(PO_[n] + HF[n] * 40), f'avantbras{n}'),
        f'cuisse{n}': ((q * 52, 8, 242), (q * 68, 12, 155), 'bassin'), f'tibia{n}': ((q * 68, 12, 155), (q * 79, 5, 43), f'cuisse{n}'), f'pied{n}': ((q * 79, 5, 43), (q * 88, -50, 12), f'tibia{n}')})
    for k, (a, b, c) in MAINS[n].items(): OS[f'{k}1{n}' if n == 'G' else f'{k}1'] = (H_(a), H_(b), f'main{n}'); OS[f'{k}2{n}' if n == 'G' else f'{k}2'] = (H_(b), H_(c), f'{k}1{n}' if n == 'G' else f'{k}1')
manque = [o.name for o in C.objects if o.name not in PIECES and o.name not in LUM]; print('pièces', len(PIECES), 'triangles visés', sum(t for _, t, _ in PIECES.values()), 'non classées', manque, 'os inconnus', {o for o, _, _ in PIECES.values()} - set(OS))
