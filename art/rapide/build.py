"""Construit le Rapide dans la scène « Rapide ». Unité : pixel de la planche (X = colonne de face - 213, Y = colonne de profil - 545, Z = 575 - ligne).
Chaque pièce est rigide : p(nom, os, objet, triangles visés en jeu, groupe de cuisson)."""
import sys, importlib
HERE = 'E:/JeuxZombieSurvie/art/rapide'; OUTILS = 'E:/JeuxZombieSurvie/art/tireuse'
if OUTILS not in sys.path: sys.path.insert(0, OUTILS)
import kit; importlib.reload(kit)
from kit import *
HERE = 'E:/JeuxZombieSurvie/art/rapide'
kit.PL.update(dir=HERE + '/textures', face=213.0, dos=886.0, profil=545.0, sol=575.0)
random.seed(5); sc = bpy.data.scenes.get('Rapide') or bpy.data.scenes.new('Rapide')
old = bpy.data.collections.get('Rapide_modele')
if old:
    for o in list(old.objects): bpy.data.objects.remove(o)
    bpy.data.collections.remove(old)
C = bpy.data.collections.new('Rapide_modele'); sc.collection.children.link(C); kit.COLL = C
if bpy.context.window: bpy.context.window.scene = sc

# ================================================================= MATIÈRES
def ecailles(m, seuil=.63, bord=.10, teinte=(142, 104, 74), sombre=(88, 66, 50), petit=True):
    """Peinture écaillée : éclats bruns cernés de sombre, plus nombreux sur les arêtes et vers le bas."""
    nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; bs = nt.nodes['Principled BSDF'] if 'Principled BSDF' in nt.nodes else next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); s = bs.inputs['Base Color'].links[0].from_socket
    tc = N('ShaderNodeTexCoord').outputs['Object']; geo = N('ShaderNodeNewGeometry')
    def mth(op, *a):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate(a): n.inputs[i].default_value = v if isinstance(v, (int, float)) else 0; None if isinstance(v, (int, float)) else L(v, n.inputs[i])
        return n.outputs[0]
    def bruit(sc_, det, ro, dec=0):
        mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = (dec, dec * 1.7, -dec); L(tc, mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc_; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = ro; L(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    arete = mth('MULTIPLY', mth('MAXIMUM', mth('SUBTRACT', geo.outputs['Pointiness'], .505), 0.0), bord * 14)
    v = mth('ADD', bruit(.075, 7, .62), arete)
    if petit: v = mth('MAXIMUM', v, mth('ADD', mth('SUBTRACT', bruit(.30, 4, .55, 31), .055), arete))
    def seuille(t, w): r = N('ShaderNodeMapRange'); L(v, r.inputs[0]); r.inputs[1].default_value = t; r.inputs[2].default_value = t + w; return r.outputs[0]
    def mix(a, b, f):
        n = N('ShaderNodeMix'); n.data_type = 'RGBA'; L(f, n.inputs[0])
        for i, x in ((6, a), (7, b)):
            if isinstance(x, tuple): n.inputs[i].default_value = x
            else: L(x, n.inputs[i])
        return n.outputs[2]
    fond = mix(lin(teinte), lin(tuple(x * 1.22 for x in teinte)), bruit(.35, 3, .5, 9)); c = mix(mix(s, lin(sombre), seuille(seuil - .012, .008)), fond, seuille(seuil + .006, .012)); L(c, bs.inputs['Base Color']); return m
K_ = kit.material; ECL = (134, 112, 86); BRD = (104, 72, 34)
M = dict(jaune=ecailles(K_('jaune', (217, 157, 54), 'jaune', .45, .6, wear=.45, weartint=(244, 196, 104), grain=.035), .655, .085, ECL, BRD),
    graphite=K_('graphite', (72, 62, 54), None, 1, .55, wear=.55, weartint=(128, 112, 98), grain=.06, scale=.12, metal=.15), sombre=K_('sombre', (54, 46, 41), None, 1, .7, wear=.3, weartint=(90, 78, 68), grain=.06),
    acier=K_('acier', (142, 134, 128), None, 1, .35, wear=.5, weartint=(196, 188, 180), grain=.05, scale=.1, metal=.35), lame=ecailles(K_('lame', (100, 87, 77), None, 1, .5, wear=.8, weartint=(166, 148, 132), grain=.09, scale=.12, metal=.2), .63, .04, (134, 90, 62), (90, 70, 58)),
    griffe=ecailles(K_('griffe', (84, 71, 62), None, 1, .5, wear=.9, weartint=(158, 138, 122), grain=.08, scale=.15, metal=.2), .66, .04, (128, 84, 58), (84, 66, 55)), cable=K_('cable', (122, 48, 36), None, 1, .6, wear=.8, weartint=(176, 88, 66), grain=.07, scale=.2),
    trait=K_('trait', (92, 60, 24), None, 1, .9, grain=.03), verre=K_('verre', (70, 14, 10), None, 1, .3, grain=.02), nervure=K_('nervure', (52, 26, 20), None, 1, .8, grain=.03))

# ================================================================= OUTILS DE PIÈCES
PIECES = {}                                                         # nom -> (os, triangles, groupe)
def p(nom, os, o, tris, grp): o.name = nom; PIECES[nom] = (os, tris, grp); return o
def prisme(axe, poly, a, b, n=None):
    """Volume extrudé : poly = [(u, z)], axe 'x' (u = Y) ou 'y' (u = X), de a à b."""
    m = len(poly); f = (lambda t, u, z: (t, u, z)) if axe == 'x' else (lambda t, u, z: (u, t, z))
    return obj('c', [f(a, *q) for q in poly] + [f(b, *q) for q in poly], [tuple(range(m)), tuple(range(m, 2 * m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], None)
def boule(c, r, rot=None): x = [grid('c', [[(r[0] * math.cos(t) * math.cos(g), r[1] * math.cos(t) * math.sin(g), r[2] * math.sin(t)) for g in np.linspace(0, 2 * math.pi, 40, endpoint=False)] for t in np.linspace(-math.pi / 2 + .02, math.pi / 2 - .02, 24)], None)][0]; x.data.transform(Matrix.Translation(c) @ (rotm(rot) if rot else Matrix())); return x
def cyl(a, b, r, mat=None, prof=None, m=32, r2=None, ch=1.2, sec=None, up=None):
    """Cylindre chanfreiné de a vers b ; prof = [(t, facteur)] pour un profil tourné ; sec = (largeur, exposant) pour une section aplatie."""
    a, b = Vector(a), Vector(b); L_ = (b - a).length; r2 = r if r2 is None else r2; d = (b - a) / L_; u = Vector(up) if up else Vector((0, 1, 0))
    if abs(u.dot(d)) > .95: u = Vector((1, 0, 0))
    u = (u - d * u.dot(d)).normalized(); w = d.cross(u); prof = prof or [(0, 1 - ch / r), (ch / L_, 1), (1 - ch / L_, 1), (1, 1 - ch / r2)]; k, e = sec or (1, 2); x, y = section(m, 1, 1, e)
    return grid('c', [[tuple(a + d * L_ * t + (w * cx * k + u * cy) * (r + (r2 - r) * t) * f) for cx, cy in zip(x, y)] for t, f in prof], mat)
def coupe(o, *cs):
    for c in cs: m = o.modifiers.new('b', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = c
    apply(o)
    for c in cs: bpy.data.objects.remove(c)
    return o
def plaque(o, mat, voxel=.8, it=5, fac=.5): return fuse('t', [o] if not isinstance(o, list) else o, mat, voxel, it, fac)
def bloc(c, d, mat, rot=(0, 0, 0), bevel=2): return box('t', c, d, mat, rot, bevel, 3)
def axe(d, up=(0, -1, 0)):                                         # repère : Z local = -d (la pièce pend le long de d), -Y local vers up
    z = -Vector(d).normalized(); y = -Vector(up); y = (y - z * y.dot(z)).normalized(); return Matrix((y.cross(z), y, z)).transposed().to_4x4()
cote = ((1, 'G'), (-1, 'D'))
def fuseau(A, B, keys, n=60, m=56, e=2.3):
    """Volume le long de A->B : clés (t, décalage X, demi-largeur X, décalage avant, demi-profondeur) ; + = vers l'avant."""
    A, B = V(*A), V(*B); d = (B - A).normalized(); w = (V(1, 0, 0) - d * d.x).normalized(); f = d.cross(w); P = []
    for t, ox, a, of, b in smooth(keys, n): x, y = section(m, max(a, .3), max(b, .3), e); c = A + (B - A) * t; P.append([tuple(c + w * (ox + i) + f * (of + j)) for i, j in zip(x, y)])
    return grid('c', P, None)
RAYON = {'y-': (1, 400, -1), 'y+': (1, 400, 1), 'x+': (0, 400, 1), 'x-': (0, 400, -1), 'z+': (2, 800, 1)}
def tracer(nom, os, cible, pts, r=.55, axe_='y-', mat='trait', grp=None, off=-.15):
    """Trait gravé posé sur une pièce ; pts = coordonnées des deux autres axes."""
    tr = bvh(bpy.data.objects[cible]); i, L_, s = RAYON[axe_]; P = []
    for a, b in smooth(pts, max(10, len(pts) * 5)):
        o = [a, b]; o.insert(i, s * L_); d = [0, 0, 0]; d[i] = -s; q, n, _, _ = tr.ray_cast(V(*o), V(*d))
        if q: P.append((*(q + n * off), r))
    PIECES['Det_' + nom] = (os, 0, grp or PIECES[cible][2]); return tube('Det_' + nom, P, M[mat], len(P) * 2, 6)
def extr(poly, k, axe_='x'): return prisme(axe_, poly, -k, k)

# ================================================================= TÊTE (sections le long de Y : demi-largeur, bas, milieu, haut)
TETE = [(-113, 1, 472, 476, 480), (-111.5, 7, 464, 476, 487), (-108, 13, 459, 477, 492), (-101, 18, 456, 479, 500), (-90, 22.2, 459.5, 483, 512), (-75, 25.8, 465, 488, 524.5), (-55, 28.6, 473, 494, 533), (-36, 30, 480, 500, 537.5), (-18, 30, 485, 504, 537.5), (-4, 27.5, 493, 508, 534), (5, 21, 502, 512, 527), (10.5, 13, 510, 515, 521), (12, 3, 515, 517, 518.5)]
def crane(k=0., n=90, m=72):
    P = []; t = np.linspace(0, 2 * math.pi, m, endpoint=False); c, s = np.cos(t), np.sin(t)
    for y, w, zb, zm, zh in smooth(TETE, n):
        w, h, b = max(w - k, .2), max(zh - zm - k, .2), max(zm - zb - k, .2); eu, eb = 2 / 2.15, 2 / 1.5
        x = np.sign(c) * np.where(s > 0, np.abs(c) ** eu, np.abs(c) ** eb) * w; z = np.where(s > 0, np.abs(s) ** eu * h, -np.abs(s) ** eb * b); P.append(np.stack([x, np.full(m, y + (k if y < -60 else -k)), zm + z], -1))
    return grid('c', P, None)
_c = crane(); plein = bvh(_c); bpy.data.objects.remove(_c)
FENTE = [(-135, 468.4), (-59, 496), (-56.5, 500), (-59, 503.8), (-135, 479.4)]
dessous = [(-130, 440), (-96, 452), (-88, 460), (-74, 472), (-60, 486), (-48, 494), (-38, 498), (-34, 514), (-8, 514), (8, 516), (30, 517), (30, 440)]
p('Crane', 'tete', plaque(coupe(crane(), extr(dessous, 60), extr(FENTE, 60), cyl((-60, -20, 503), (60, -20, 503), 17.6, None, [(0, 1), (1, 1)], 48)), M['jaune'], .52, 9), 900, 'crane')
def bandeau(h0, h1, nu, nv, creux):                                 # fond de la fente : rayons partis de l'axe de la tête
    P = []
    for v in np.linspace(h0, h1, nv):
        l = []
        for a in np.linspace(math.radians(3), math.radians(177), nu):
            d = V(math.cos(a), -math.sin(a), 0); o = V(0, -58, 0); r = 40.
            for _ in range(6): y = o.y + d.y * r; z = 482.6 + (y + 108) * .345 + v; q = plein.ray_cast(V(0, -58, z), d)[0]; r = (q - V(0, -58, z)).length
            l.append(tuple(V(0, -58, z) + d * (r - creux(v))))
        P.append(l)
    return P
p('Fond_visiere', 'tete', plaque(crane(3.6, 60, 48), M['verre'], 1.1, 2), 300, 'crane2')
nq = coupe(crane(1.6, 70, 56), prisme('x', [(-140, 430), (-86, 452), (-62, 482), (-50, 496), (-50, 560), (-140, 560)], -60, 60)); p('Tete_coeur', 'tete', plaque(nq, M['graphite'], .9, 3), 300, 'tete_n')
p('Nuque', 'tete', bloc((0, -1, 505), (24, 12, 11), M['graphite'], (.5, 0, 0), 3), 60, 'crane2')
for q, n in cote:
    p(f'Oreille{n}', 'tete', cyl((q * 22, -20, 503), (q * 32.6, -20, 503), 16.6, M['graphite'], [(0, 1), (.62, 1), (.82, .96), (.93, .87), (1, .72)], 40), 130, 'oreille')
    p(f'Disque{n}', 'tete', cyl((q * 30, -20, 503), (q * 34.2, -20, 503), 9.4, M['graphite'], [(0, 1.12), (.55, 1.12), (.56, .98), (.80, .96), (1, .82)], 32), 90, 'disque')
    a0, a1, a2 = V(q * 22.5, -7, 529), V(q * 25.5, 18, 541.5), V(q * 29, 52, 558); p(f'Antenne_base{n}', 'tete', cyl(a0, a1, 3.7, M['graphite'], [(0, 1.1), (.75, .95), (.92, .9), (1, .5)], 16), 44, 'oreille'); p(f'Antenne{n}', 'tete', cyl(a0.lerp(a1, .85), a2, 1.75, M['graphite'], [(0, 1), (.95, .9), (1, .5)], 10), 24, 'disque')
    p(f'Verin_cou{n}', 'cou', cyl((q * 16, -32, 486), (q * 13, -39, 449), 4.2, M['acier'], [(0, .8), (.62, .8), (.64, 1.15), (1, 1.2)], 18), 64, 'cou')
p('Cou', 'cou', cyl((0, -22, 494), (0, -27, 442), 14.5, M['graphite'], [(0, 1), (.30, 1), (.33, .84), (.42, .84), (.45, 1.02), (.66, 1.02), (.69, .86), (.78, .86), (.81, 1.1), (1, 1.1)], 28), 130, 'cou_n')
def gaine(nom, pts, r, os, tris, tours, grp='cable'):               # gaine annelée : bourrelets bordeaux, creux sombres
    S = smooth(pts, tours * 8); return p(nom, os, tube('t', [(*c, r * (1 + .12 * math.cos(i / 8 * 2 * math.pi))) for i, c in enumerate(S)], M['cable'], tours * 8, 18), tris, grp)
gaine('Gaine_cou', [(0, -17, 494), (0, -7, 489), (0, 1, 481), (0, 4, 470)], 4.9, 'cou', 90, 6)
for i, x in enumerate((-13, 13)): tracer(f'tete{i}', 'tete', 'Crane', [(x * .75, 537), (x, 530), (x * 1.05, 518), (x * .92, 506)])
for q, n in cote: tracer(f'tetec{n}', 'tete', 'Crane', [(-52, 531), (-46, 522), (-44, 512), (-52, 507)], .5, 'x+' if q > 0 else 'x-'); tracer(f'tetea{n}', 'tete', 'Crane', [(-12, 534), (-17, 527), (-18, 521)], .5, 'x+' if q > 0 else 'x-')

# ================================================================= TORSE
s = loft('c', [(487, 0, 18, 6, 5), (484, 0, 28, 5, 14), (477, 0, 40, 3, 27), (466, 0, 47.5, 2, 39), (450, 0, 50, 2.5, 47), (434, 0, 50.5, 4, 53), (420, 0, 49, 7, 52), (410, 0, 45, 8, 46), (402, 0, 38, 6, 38), (394, 0, 27, 1, 25), (388, 0, 18, -3, 16), (385.5, 0, 10, -5, 10)], None, 80, 80, 2.4)
bas_ar = [(-80, 370), (-80, 404), (-44, 404), (-34, 411), (-24, 419), (24, 419), (34, 411), (44, 404), (80, 404), (80, 370)]
encoche = [(-13.5, 470), (-13, 448), (-9, 436.5), (9, 436.5), (13, 448), (13.5, 470)]
soc = [cyl((q * 34, -5, 442), (q * 90, -5, 442), 28.5, None, [(0, .95), (.05, 1), (1, 1.04)], 48) for q in (1, -1)]
p('Torse', 'torse', plaque(coupe(s, cyl((0, -23, 447), (0, -9, 520), 29, None, [(0, .62), (.04, .82), (.10, .95), (.18, 1), (1, 1.2)], 56), prisme('y', encoche, -80, -20), prisme('y', bas_ar, -9, 90), *soc), M['jaune'], .66, 9), 1250, 'torse')
p('Encolure', 'torse', cyl((0, -21, 438), (0, -17, 461), 27.5, M['sombre'], [(0, .8), (.5, .96), (.75, .9), (.8, .5), (1, .4)], 32), 100, 'torse2')
p('Buste_coeur', 'torse', plaque([loft('c', [(446, 0, 26, 2, 30), (428, 0, 38, 10, 38), (414, 0, 38, 14, 36), (402, 0, 33, 16, 31), (391, 0, 26, 19, 24), (382, 0, 21, 22, 18), (379, 0, 17, 23, 14)], None, 44, 48, 3)], M['graphite'], 1.1, 3), 240, 'torse2')
for q, n in cote:
    p(f'Douille{n}', 'torse', cyl((q * 28, -5, 442), (q * 52, -5, 442), 25, M['graphite'], [(0, 1), (.55, 1), (.6, .94), (.68, .94), (.72, 1), (.92, .95), (1, .84)], 36), 140, 'torse3')
    tt = bvh(bpy.data.objects['Torse']); h_, nn, _, _ = tt.ray_cast(V(q * 37, -7, 600), V(0, 0, -1)); p(f'Event{n}', 'torse', cyl(h_ - nn * 2, h_ + nn * .25, 5.4, M['sombre'], [(0, 1), (1, .96)], 20, sec=(1.5, 3)), 0, 'torse')
AILERONS = [[(8, 474), (13, 486), (46, 486.5), (59, 477), (56, 474), (34, 471)], [(30, 465), (37, 470.5), (67, 470), (72, 460), (69, 457.5), (50, 455)], [(43, 448), (51, 452.5), (76, 451.5), (79, 443), (76, 440.5), (56, 438.5)], [(49, 432), (58, 435.5), (76, 434.5), (78, 424), (75, 422), (56, 421.5)]]
for i, a in enumerate(AILERONS):
    c = np.mean(a, 0); dedans = [tuple(c + (np.array(k) - c) * (.80, .62) + (1.5, 0)) for k in a]; fond = [tuple(c + (np.array(k) - c) * (.93, .62) + (.4, 0)) for k in a]; y1 = max(k[0] for k in a); zs = [k[1] for k in a if k[0] > y1 - 16]; k_ = (18.5, 17.5, 16.5, 15)[i]
    p(f'Aileron{i}', 'torse', plaque(coupe(extr(a, k_), prisme('x', dedans, k_ - 3.5, k_ + 9), prisme('x', dedans, -k_ - 9, 3.5 - k_), box('c', (0, y1 + 3, (min(zs) + max(zs)) / 2 - .3), (2 * k_ - 7, 17, max(zs) - min(zs) - 3.6), M['jaune'], (0, 0, 0), .5, 1)), M['jaune'], .6, 5), 110, 'aileron' + 'ab'[i % 2]); p(f'Aileron_fond{i}', 'torse', extr(fond, k_ - 2.4), 0, 'aileron' + 'ab'[i % 2]); bpy.data.objects[f'Aileron_fond{i}'].data.materials.append(M['sombre'])
p('Ailerons_socle', 'torse', plaque([extr([(5, 470), (24, 480), (44, 468), (57, 452), (64, 436), (65, 423), (45, 421)], 13.5)], M['sombre'], 1.1, 2), 90, 'torse3')
tracer('axe1', 'torse', 'Torse', [(0, 432), (0, 427)], .7); tracer('axe2', 'torse', 'Torse', [(0, 411), (0, 405)], .8)
for q, n in cote:
    tracer(f'pan{n}', 'torse', 'Torse', [(q * 33, 446), (q * 26, 434), (q * 18.5, 422), (q * 16, 408), (q * 15, 393)]); tracer(f'pli{n}', 'torse', 'Torse', [(0, 404.5), (q * 10, 404), (q * 17, 403)], .4); tracer(f'pand{n}', 'torse', 'Torse', [(q * 27, 474), (q * 31, 450), (q * 30, 425)], .5, 'y+')

# ================================================================= TAILLE
for nom, os_, c, d, r, g in (('Taille1', 'torse', (0, 25, 380), (42, 36, 16), .30, 'taille'), ('Taille2', 'dos', (0, 31, 367), (34, 32, 13), .30, 'taille2'), ('Taille3', 'bassin', (0, 38, 352), (39, 34, 20), .2, 'taille')): p(nom, os_, bloc(c, d, M['graphite'], (r, 0, 0), 3.2), 60, g)
for i, (os_, y, z) in enumerate((('torse', 8.5, 383), ('dos', 13.5, 368.5), ('bassin', 19.5, 352))): p(f'Abdo{i}', os_, bloc((0, y, z), (22, 7, 14), M['graphite'], (.34, 0, 0), 2.6), 50, 'taille2' if i != 1 else 'taille')
gaine('Gaine_dos', [(0, 40, 416), (0, 52, 407), (0, 62, 394), (0, 65, 380), (0, 61, 367), (0, 51, 356), (0, 44, 352)], 6.7, 'torse', 260, 13)
SOUPLE = dict(Gaine_dos=('torse', 'bassin', 408, 362), Gaine_cou=('tete', 'torse', 490, 472))

# ================================================================= BASSIN
s = loft('c', [(363, 0, 25, 47, 14), (359, 0, 29, 47, 20), (351, 0, 33, 47, 24), (343, 0, 34, 47, 26), (336, 0, 28, 47, 26.5), (328, 0, 20.5, 47, 26), (315, 0, 16.5, 46, 24), (302, 0, 13.5, 45, 20), (294, 0, 11, 44, 15), (291.5, 0, 7, 44, 10)], None, 60, 64, 2.5)
p('Bassin', 'bassin', plaque(coupe(s, prisme('y', [(-30, 385), (-24.5, 362), (-20, 351), (-13, 338.5), (13, 338.5), (20, 351), (24.5, 362), (30, 385)], 0, 100)), M['jaune'], .8, 4), 460, 'bassin')
p('Bassin_coeur', 'bassin', bloc((0, 46, 335), (30, 40, 20), M['graphite'], (0, 0, 0), 4), 44, 'hanche')
tracer('bassin1', 'bassin', 'Bassin', [(-17, 334), (0, 323), (17, 334)], .45); tracer('bassin2', 'bassin', 'Bassin', [(0, 336), (0, 330)], .7)
# ================================================================= JAMBES
HA, GE, JA, PO = (34, 52, 322), (67, -13, 224), (82, 62, 170), (109, -45, 0)
K3 = lambda v, q: V(v[0] * q, v[1], v[2])
for q, n in cote:
    ha, ge, ja = K3(HA, q), K3(GE, q), K3(JA, q); fx = 'x+' if q > 0 else 'x-'
    p(f'Hanche{n}', 'bassin', cyl((q * 10, 50, 317), (q * 45, 52, 319), 20.5, M['graphite'], [(0, .9), (.30, 1), (.36, .92), (.46, .92), (.52, 1), (.74, 1), (.80, .92), (1, .9)], 32), 110, 'hanche')
    A_, B_ = V(q * 56, 57, 331), V(q * 64, -14, 258)                # cuisse : œuf allongé, bas taillé en pointe
    s = fuseau(A_, B_, [(-.255, 0, 4, 0, 6), (-.23, 0, 10, 0, 14), (-.16, 0, 16, 0, 20.5), (0, 0, 20.5, 0, 25), (.2, 0, 23, 0, 26), (.42, q * -.5, 23, 0, 24.2), (.65, q * -1, 20.5, 0, 20.5), (.85, 0, 17.3, 0, 17), (1.0, 0, 15.5, 0, 15), (1.05, 0, 13, 0, 13)], 70, 60, 2.35)
    taille = prisme('x', [(-70, 200), (-70, 272), (-26, 264.5), (-17, 254.5), (3, 252.5), (24, 262), (62, 291), (90, 300), (80, 200)], -120, 120)
    p(f'Cuisse{n}', f'cuisse{n}', plaque(coupe(s, taille, boule((q * 14, 50, 318), (32, 40, 34))), M['jaune'], .68, 7), 460, 'cuisse')
    p(f'Cuisse_coeur{n}', f'cuisse{n}', plaque([fuseau(A_, B_, [(-.1, q * -4, 9, -4, 12), (.1, q * -4, 17, -6, 20), (.4, q * -3, 16, -8, 18.5), (.7, q * -2, 13, -7, 14), (1, 0, 10.5, -5, 11), (1.12, 0, 7, -3, 8)], 40, 40, 2.8)], M['graphite'], 1.1, 3), 170, 'cuisse_n')
    tracer(f'cuisse{n}', f'cuisse{n}', f'Cuisse{n}', [(62, 341), (40, 333), (24, 316), (23, 302), (32, 297), (52, 308), (66, 322)], .5, fx); tracer(f'cuisseb{n}', f'cuisse{n}', f'Cuisse{n}', [(23, 303), (8, 285), (-8, 268)], .5, fx); tracer(f'cuissef{n}', f'cuisse{n}', f'Cuisse{n}', [(q * 62, 334), (q * 71, 312), (q * 69, 290)], .5)
    # genou : bielle d'acier devant, disque sur le côté
    bi = fuseau(V(q * 65.5, -13, 262), V(q * 67.5, -27, 206), [(0, 0, 9.5, 1, 8), (.35, 0, 8.6, 4, 8), (.65, 0, 8.6, 6.5, 8), (.88, 0, 8.4, 4, 8.5), (.98, 0, 7.4, 0, 6), (1.0, 0, 5, 0, 3)], 30, 32, 3.4)
    p(f'Bielle{n}', f'cuisse{n}', plaque([bi], M['acier'], .9, 3), 110, 'acier'); p(f'Bielle_dos{n}', f'cuisse{n}', bloc((q * 66, 0, 242), (12, 14, 30), M['graphite'], (.62, 0, 0), 2.5), 44, 'jambe_n')
    p(f'Genou{n}', f'tibia{n}', cyl(ge - V(q * 13.5, 0, 0), ge + V(q * 13.5, 0, 0), 14.8, M['graphite'], [(0, .82), (.05, 1), (.95, 1), (1, .82)], 32), 110, 'jambe_n2')
    p(f'Genou_disque{n}', f'tibia{n}', cyl(ge - V(q * 15.5, 0, 0), ge + V(q * 15.5, 0, 0), 11, M['graphite'], [(0, .1), (.004, .52), (.03, .60), (.032, .92), (.06, 1), (.94, 1), (.968, .92), (.97, .60), (.996, .52), (1, .1)], 28), 120, 'disque')
    # tibia : châssis qui part vers l'arrière, plaque jaune dessous
    ch = fuseau(ge, ja, [(-.05, 0, 9, 0, 9), (.05, 0, 10.5, 0, 11.5), (.35, 0, 10, 3, 14), (.6, 0, 10, 2, 13.5), (.9, 0, 9.5, 1, 13.5), (1.02, 0, 9, 1, 12), (1.08, 0, 6, 1, 8)], 40, 36, 3.6); p(f'Tibia_chassis{n}', f'tibia{n}', plaque([ch], M['graphite'], 1.0, 3), 170, 'jambe_n')
    s = fuseau(ge, ja, [(-.12, 0, 11, 9, 10), (-.02, 0, 14.5, 8, 15), (.2, 0, 15.5, 7, 16), (.42, 0, 15, 7, 15), (.52, 0, 13.5, 7, 13)], 50, 48, 3.2)
    pl = prisme('x', [(-60, 209), (-29, 206), (-16, 210), (-2, 219), (30, 222), (60, 260), (-60, 260)], -130, 130); fin = prisme('x', [(23.5, 230), (26.5, 186), (18, 172), (40, 150), (90, 150), (90, 230)], -130, 130)
    p(f'Tibia{n}', f'tibia{n}', plaque(coupe(s, pl, fin), M['jaune'], .64, 7), 300, 'tibia')
    # jarret : plaque rivetée et lame de ressort (un seul os)
    kx = q * 83.5; J_ = [(71, 188.5), (75, 189), (84.5, 178), (81, 141.5), (67, 136.5), (50, 116.5), (39.5, 115), (36.5, 143), (52, 158)]
    jr = plaque(coupe(prisme('x', J_, kx - 15.5, kx + 15.5), prisme('x', [(40, 200), (66, 200), (74, 176), (70, 160), (58, 150), (44, 140), (30, 146)], kx - 11.5, kx + 11.5)), M['jaune'], .62, 6)
    for v in jr.data.vertices: t = min(1, max(0, (v.co.y - 66 - (v.co.z - 140) * .05) / 17)); v.co.x = kx + (v.co.x - kx) * float(np.interp(v.co.z, [115, 135, 160, 178, 189], [.74, .82, 1, .98, .78])) * (1 - .34 * t ** 1.4)
    p(f'Jarret{n}', f'pied{n}', jr, 280, 'jarret'); p(f'Jarret_axe{n}', f'pied{n}', cyl((kx - 12, 64, 169), (kx + 12, 64, 169), 9, M['sombre'], [(0, .8), (.05, 1), (.95, 1), (1, .8)], 24), 70, 'hanche')
    for k in (1, -1): p(f'Rivet{n}{k}', f'pied{n}', cyl((kx + k * 11, 43.5, 134.5), (kx + k * 13.6, 43.5, 134.5), 2.7, M['graphite'], [(0, 1), (.6, 1), (1, .6)], 14), 0, 'jarret')
    p(f'Verin{n}', f'verin{n}', cyl((q * 80, 39.5, 203), (q * 83, 40.5, 143), 4.7, M['acier'], [(0, .7), (.03, 1), (.10, 1), (.12, .92), (1, .92)], 20), 60, 'acier')
    LM = [(q * 85.5, 61, 143, 8), (q * 88, 53, 124, 8.6), (q * 93, 41, 105, 8.8), (q * 98.5, 28, 83, 9), (q * 103, 16, 61, 9.6), (q * 106, 5, 41, 10.8), (q * 108, -8, 23.5, 13), (q * 109, -26, 11.5, 16), (q * 109, -45, 7.4, 18), (q * 109, -57, 9, 18), (q * 109, -63.5, 12.4, 16.5)]
    def lame(nom, k0, k1, dec, ep, tris, grp, larg=1.):             # feuille de ressort décalée de part et d'autre de la ligne moyenne
        S = smooth(LM, 70)[k0:k1]; T_ = np.gradient(S[:, :3], axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); W_ = np.array((1., 0, 0)); N_ = np.cross(T_, W_); N_ /= np.linalg.norm(N_, axis=1, keepdims=True); m_ = len(S); f_ = np.minimum(1, np.minimum(np.arange(m_) + 2, m_ - np.arange(m_) + 1) / 5); a, b = section(28, 1, 1, 5)
        P = S[:, None, :3] + (S[:, 3] * larg)[:, None, None] * a[None, :, None] * W_ + ((dec + ep * f_[:, None] * b[None])[..., None]) * N_[:, None]; return p(nom, f'pied{n}', grid('t', P, M['lame']), tris, grp)
    lame(f'Lame{n}', 0, 70, 2.6, 3.5, 240, 'lame'); lame(f'Lame_bis{n}', 0, 58, -3.6, 3.0, 170, 'lame2', .97)

# ================================================================= BRAS
EP, CO, PG = (57, -3, 443), (97, 33, 368), (144, -33, 301); GRIFFES = {}
for q, n in cote:
    ep, co, pg = K3(EP, q), K3(CO, q), K3(PG, q); d1, d2 = (co - ep).normalized(), (pg - co).normalized()
    s = boule((q * 60, -3, 437), (28.5, 24.5, 30.5)); z0 = [(q * 110, 380), (q * 110, 416), (q * 88, 416), (q * 76, 419), (q * 66, 427), (q * 56, 436), (q * 53.5, 480), (q * 10, 480), (q * 10, 380)]; cz = prisme('x', [(-60, 380), (-60, 448), (-27, 441), (-19, 434), (-6, 422), (3, 415), (14, 415), (18, 422), (20, 436), (60, 444), (60, 380)], -130, 130)
    p(f'Epaule{n}', f'bras{n}', plaque(coupe(s, prisme('y', z0, -60, 60), cz), M['jaune'], .62, 7), 230, 'epaule'); p(f'Epaule_boule{n}', f'bras{n}', plaque([boule((q * 60, -3, 441), (18, 19, 21)), fuseau(ep, co, [(.05, 0, 13, 0, 13), (.3, 0, 11.5, 0, 12), (.42, 0, 9, 0, 9)], 20, 28, 2.6)], M['graphite'], 1.0, 3), 150, 'bras_n')
    tracer(f'epaule{n}', f'bras{n}', f'Epaule{n}', [(-19, 452), (-16, 443), (-4, 431), (5, 420)], .45, 'x+' if q > 0 else 'x-')
    p(f'Bras{n}', f'bras{n}', plaque(coupe(fuseau(ep, co, [(.30, q * 1.5, 8, 1, 8), (.36, q * 1.5, 9.6, 1, 9.4), (.6, q * 1.5, 9.2, 1, 9), (.80, q * 1.5, 8.6, 1, 8.4), (.85, q * 1.5, 7, 1, 7)], 30, 36, 3.6), box('c', ep.lerp(co, .6) - V(q * 9.5, -5, 4), (9, 9, 70), M['jaune'], axe(d1), 1, 2)), M['jaune'], .7, 3), 150, 'epaule')
    p(f'Bras_os{n}', f'bras{n}', cyl(ep.lerp(co, .25), ep.lerp(co, .97), 7.6, M['graphite'], None, 20, sec=(1, 3.2)), 56, 'bras_n2')
    p(f'Coude{n}', f'avantbras{n}', cyl(co - V(q * 11, 0, 0), co + V(q * 11, 0, 0), 11, M['graphite'], [(0, .1), (.005, .55), (.03, .58), (.032, .84), (.07, 1), (.93, 1), (.968, .84), (.97, .58), (.995, .55), (1, .1)], 28), 130, 'bras_n')
    s = fuseau(co, pg, [(-.06, 0, 6, 1, 6), (.0, 0, 10.5, 1, 11), (.10, 0, 13, 1, 13.2), (.24, 0, 13.4, 1, 13.4), (.42, 0, 11.8, .5, 12), (.62, 0, 10, 0, 10.2), (.82, 0, 8.8, 0, 9.2), (.95, 0, 8.6, 0, 9), (.97, 0, 7.6, 0, 8)], 56, 48, 2.7)
    fente = [box('c', co.lerp(pg, .62) + V(-q * 9.4, 0, -3.5), (5, 5, 30), M['jaune'], axe(d2), 1, 2)]
    p(f'Avantbras{n}', f'avantbras{n}', plaque(coupe(s, cyl(co - V(40, 0, 0), co + V(40, 0, 0), 12.6, None, [(0, 1), (1, 1)], 40), cyl(co, co + (V(0, .6, .9)).normalized() * 40, 12.4, None, [(0, 1), (1, 1)], 32, sec=(1, 4)), *fente), M['jaune'], .7, 4), 330, 'epaule2'); p(f'Avantbras_os{n}', f'avantbras{n}', cyl(co, pg, 7, M['sombre'], None, 18), 44, 'bras_n2')
    p(f'Poignet{n}', f'main{n}', cyl(pg - d2 * 7, pg + d2 * 9, 7.4, M['graphite'], [(0, .8), (.3, 1), (.55, 1), (.6, .85), (1, .95)], 20), 56, 'mains_n')
    s = loft('c', [(300, q * 145.5, 5, -35, 6), (295, q * 146, 8.5, -38, 9.5), (285, q * 147.5, 10.5, -45, 12.5), (274, q * 148.5, 11.5, -51, 13), (266, q * 149, 9, -54, 11), (262, q * 149, 5, -55, 7)], None, 30, 36, 3); p(f'Paume{n}', f'main{n}', plaque([s], M['graphite'], .8, 3), 130, 'mains_n2')
    pl = coupe(loft('c', [(298, q * 151, 6, -39, 8), (294, q * 153, 8.5, -42, 10.5), (284, q * 156, 9.5, -48, 11.5), (276, q * 158, 8.5, -53, 10), (273, q * 158.5, 6, -54.5, 7.5)], None, 30, 40, 3), prisme('y', [(q * 120, 310), (q * 149, 310), (q * 152, 290), (q * 153, 260), (q * 120, 260)], -90, 10)); p(f'Main_plaque{n}', f'main{n}', plaque(pl, M['jaune'], .65, 3), 90, 'epaule2')
    CL = dict(griffeA=[(157, -62, 270, 5.2), (164.5, -69, 260, 6), (173, -79, 245, 5.8), (176.5, -84.5, 229, 5), (173.5, -85, 211, 3.4), (163, -80, 192, .5)], griffeB=[(154.5, -46, 266, 5.2), (162, -52, 256, 6), (171, -61, 241, 5.8), (174.5, -66.5, 225, 5), (171.5, -67.5, 207, 3.4), (161, -63, 188, .5)], pouce=[(141, -50, 274, 4.8), (133.5, -51, 265, 5.2), (128.5, -53, 254, 4.6), (129, -55, 243, 3.2), (134.5, -56, 230, .5)])
    GRIFFES[n] = {}
    for k, pts in CL.items():
        P_ = [(q * a, b, c, r) for a, b, c, r in pts]; GRIFFES[n][k] = (V(*P_[0][:3]), V(*P_[-1][:3])); p(f'{k}{n}', f'{k}{n}', tube('t', P_, M['griffe'], 36, 14, (0, 1, 0), .72, 2.6), 110 if k != 'pouce' else 84, 'griffe' + k[-1]); a = V(*P_[0][:3])
        p(f'{k}_axe{n}', f'main{n}', cyl(a - V(0, 6.6, 0), a + V(0, 6.6, 0), 5.8, M['graphite'], [(0, .8), (.1, 1), (.9, 1), (1, .8)], 18), 48, 'mains_n')

# ================================================================= VISIÈRE (matériau à part, os à part : l'échelle 0 l'éteint)
LUM = {}
def lumiere(nom, os, P, uv):
    o = grid(nom, P, M['cable'], False); l = o.data.uv_layers.new(name='UV'); m_ = len(P[0])
    if o.data.polygons[len(o.data.polygons) // 2].normal.y > 0: o.data.flip_normals()
    for poly in o.data.polygons:
        for li in poly.loop_indices: v = o.data.loops[li].vertex_index; l.data[li].uv = uv(v // m_, v % m_)
    LUM[nom] = os
HV = np.linspace(-5.6, 5.6, 5); lumiere('Lum_visiere', 'lum_visiere', bandeau(-5.6, 5.6, 25, 5, lambda v: 1.7 + .9 * (v / 5.6) ** 2), lambda i, j: (.02 + .96 * j / 24, .03 + .94 * i / 4))
OS = dict(racine=((0, 0, 0), (0, -40, 0), None), bassin=((0, 47, 322), (0, 44, 352), 'racine'), dos=((0, 38, 356), (0, 28, 376), 'bassin'), torse=((0, 27, 378), (0, -5, 450), 'dos'), cou=((0, -26, 448), (0, -22, 486), 'torse'), tete=((0, -20, 490), (0, -60, 500), 'cou'), lum_visiere=((0, -62, 497), (0, -100, 484), 'tete'))
for q, n in cote:
    t3 = lambda v: tuple(K3(v, q))
    OS.update({f'bras{n}': (t3(EP), t3(CO), 'torse'), f'avantbras{n}': (t3(CO), t3(PG), f'bras{n}'), f'main{n}': (t3(PG), t3((149, -52, 272)), f'avantbras{n}'), f'cuisse{n}': (t3(HA), t3(GE), 'bassin'), f'tibia{n}': (t3(GE), t3(JA), f'cuisse{n}'), f'pied{n}': (t3(JA), t3(PO), f'tibia{n}'), f'verin{n}': (t3((80, 39.5, 203)), t3((83, 40.5, 143)), f'tibia{n}')})
    for k, (a, b) in GRIFFES[n].items(): OS[f'{k}{n}'] = (tuple(a), tuple(b), f'main{n}')
manque = [o.name for o in C.objects if o.name not in PIECES and o.name not in LUM]; print('pièces', len(PIECES), 'triangles visés', sum(t for _, t, _ in PIECES.values()), 'non classées', manque)
