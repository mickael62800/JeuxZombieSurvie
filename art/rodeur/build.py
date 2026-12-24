"""Construit le Rôdeur dans la scène « Rodeur ». Unité : pixel de la planche (X = colonne de face - 210, Y = profondeur, Z = 579 - ligne).
Chaque pièce est rigide : p(nom, os, objet, triangles visés en jeu, groupe de cuisson)."""
import sys, importlib
HERE = 'E:/JeuxZombieSurvie/art/rodeur'; OUTILS = 'E:/JeuxZombieSurvie/art/tireuse'
if OUTILS not in sys.path: sys.path.insert(0, OUTILS)
import kit; importlib.reload(kit)
from kit import *
HERE = 'E:/JeuxZombieSurvie/art/rodeur'
kit.PL.update(dir=HERE + '/textures', face=210.0, dos=880.0, profil=542.0, sol=579.0)
random.seed(5); sc = bpy.data.scenes.get('Rodeur') or bpy.data.scenes.new('Rodeur')
old = bpy.data.collections.get('Rodeur_modele')
if old:
    for o in list(old.objects): bpy.data.objects.remove(o)
    bpy.data.collections.remove(old)
C = bpy.data.collections.new('Rodeur_modele'); sc.collection.children.link(C); kit.COLL = C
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
def crane():
    """Crâne : gros plan de face devant, gros plan de profil sur les côtés, planche derrière."""
    m = kit.material('crane', (209, 180, 151), 'creme', .8, .6, wear=.5, weartint=(236, 214, 186), grain=.02, ombre=.8); nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    cible = next(n for n in nt.nodes if n.type == 'MIX' and n.inputs[7].is_linked and n.inputs[7].links[0].from_node.type == 'MIX' and n.blend_type == 'MIX' and not n.inputs[0].is_linked and abs(n.inputs[0].default_value - .8) < 1e-6)
    tc = N('ShaderNodeTexCoord').outputs['Object']; sep = N('ShaderNodeSeparateXYZ'); L(tc, sep.inputs[0]); X, Y, Z = sep.outputs; g = N('ShaderNodeNewGeometry'); sn = N('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'], sn.inputs[0]); nx, ny, nz = sn.outputs
    def mth(op, *a):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate(a): n.inputs[i].default_value = v if isinstance(v, (int, float)) else 0; None if isinstance(v, (int, float)) else L(v, n.inputs[i])
        return n.outputs[0]
    def tap(img, u, cu, ox):
        k = 2.93; c = N('ShaderNodeCombineXYZ'); L(mth('DIVIDE', mth('ADD', mth('MULTIPLY', u, k), cu - ox), 370.0), c.inputs[0]); L(mth('SUBTRACT', 1.0, mth('DIVIDE', mth('ADD', mth('MULTIPLY', mth('SUBTRACT', 485.5, Z), k), 859 - 600), 414.0)), c.inputs[1])
        t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{HERE}/textures/{img}.png', check_existing=True); t.interpolation = 'Cubic'; t.extension = 'EXTEND'; L(c.outputs[0], t.inputs[0]); return t.outputs[0]
    fr, si = tap('tete_face', X, 351.0, 180), tap('tete_profil', Y, 645 + 61 * 2.93, 630)
    def mix(a, b, f): n = N('ShaderNodeMix'); n.data_type = 'RGBA'; L(f, n.inputs[0]); L(a, n.inputs[6]); L(b, n.inputs[7]); return n.outputs[2]
    r = N('ShaderNodeMapRange'); L(mth('SUBTRACT', mth('ABSOLUTE', nx), mth('MULTIPLY', ny, -1.0)), r.inputs[0]); r.inputs[1].default_value = -.10; r.inputs[2].default_value = .10
    avant = mix(fr, si, r.outputs[0]); b = N('ShaderNodeMapRange'); L(ny, b.inputs[0]); b.inputs[1].default_value = .55; b.inputs[2].default_value = .75
    L(mix(avant, cible.inputs[7].links[0].from_socket, b.outputs[0]), cible.inputs[7]); return m
K_ = kit.material
M = dict(crane=ecailles(crane(), .72, .10), creme=ecailles(K_('creme', (201, 170, 137), 'creme', .75, .65, wear=.55, weartint=(232, 208, 178), grain=.035), .655, .11),
    graphite=K_('graphite', (72, 64, 57), None, 1, .55, wear=.55, weartint=(122, 104, 88), grain=.06, scale=.12, metal=.15), sombre=K_('sombre', (46, 40, 36), None, 1, .7, wear=.3, weartint=(84, 72, 62), grain=.06),
    taupe=ecailles(K_('taupe', (112, 94, 79), None, 1, .6, wear=.7, weartint=(166, 134, 106), grain=.08, scale=.15), .66, .06, (134, 92, 62), (76, 60, 50)), acier=K_('acier', (142, 128, 114), None, 1, .4, wear=.6, weartint=(188, 170, 150), grain=.05, scale=.1, metal=.35),
    pied=ecailles(K_('pied', (146, 114, 88), 'pieds', .55, .8, wear=.6, weartint=(168, 130, 98), grain=.08, scale=.14), .60, .06, (158, 112, 78), (92, 68, 52)), semelle=ecailles(K_('semelle', (98, 78, 62), None, 1, .9, wear=.7, weartint=(146, 114, 88), grain=.09, scale=.12), .62, .05, (128, 90, 62), (70, 55, 45)),
    cable=K_('cable', (166, 84, 54), None, 1, .6, wear=.5, weartint=(206, 122, 84), grain=.08, scale=.2), sarcelle=ecailles(K_('sarcelle', (112, 142, 132), None, 1, .7, grain=.07, scale=.3), .66, .05, (196, 166, 134), (150, 140, 118)), trait=K_('trait', (74, 52, 38), None, 1, .9, grain=.03), verre=K_('verre', (58, 24, 14), None, 1, .25, grain=.02), bague=K_('bague', (96, 52, 36), None, 1, .5, wear=.7, weartint=(150, 92, 62), grain=.05))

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

# ================================================================= TÊTE
s = loft('c', [(572, 0, 1, -12, 2), (570.5, 0, 9, -12, 14), (567, 0, 16, -12, 24), (560, 0, 23, -12, 33.5), (550, 0, 28.8, -12, 41.5), (538, 0, 32.2, -12, 47), (526, 0, 32.8, -12, 49), (514, 0, 31, -12, 47.5), (504, 0, 27.8, -13, 43), (496, 0, 23.4, -15, 36.8), (490, 0, 17.8, -17, 31), (486, 0, 11.5, -18.5, 26.5), (484.3, 0, 6, -19.5, 22), (484, 0, 1, -20, 18)], None, 70, 72, 2.05)
profil = [(-60, 470), (-43, 482), (-36, 486), (-27, 491), (-23.5, 501), (-22, 519), (-19.5, 534), (-14, 545), (-4, 551.5), (8, 552.5), (17, 549), (23, 541), (26, 530), (27, 470)]
bas = [(-60, 470), (-43, 482), (-36, 486), (-27, 491), (-23.5, 501), (-22, 515), (0, 521), (60, 521), (60, 470)]
def coin(q): c = prisme('x', profil, q * 21, q * 60); return c
q_, n_ = hit(bvh(s), 17.6, 526); DO = (n_ * .55 + V(0, -1, 0) * .45).normalized(); OE = q_; B_oeil = lambda a: OE + DO * a   # œil : logement tourné vers l'avant et légèrement vers l'extérieur
crane_ = coupe(s, prisme('x', bas, -60, 60), coin(1), coin(-1), cyl(B_oeil(-9), B_oeil(20), 11, None, [(0, 1), (1, 1)], 40)); p('Crane', 'tete', plaque(crane_, M['crane'], .75, 5), 1000, 'crane')
p('Tete_coeur', 'tete', plaque([loft('c', [(556, 0, 12, 2, 18), (546, 0, 24, 0, 27), (530, 0, 28, 0, 31), (512, 0, 27, -1, 29), (503, 0, 24, -4, 24), (498, 0, 20, -6, 18)], None, 30, 40, 2.6)], M['graphite'], 1.1, 4), 260, 'tete_n')
p('Machoire', 'tete', plaque([loft('c', [(512, 0, 24, -22, 16), (500, 0, 20, -25, 15), (491, 0, 13, -28, 12), (488.5, 0, 8, -30, 9)], None, 20, 36, 2.4)], M['sombre'], 1.1, 4), 90, 'crane2')
for q, n in cote:
    p(f'Oreille{n}', 'tete', cyl((q * 24, 4, 529), (q * 34.5, 4, 529), 21.5, M['graphite'], [(0, 1), (.35, 1), (.72, .97), (.93, .86), (1, .74)], 40), 150, 'oreille')
    p(f'Disque{n}', 'tete', cyl((q * 32, 4, 529), (q * 38.5, 4, 529), 15, M['taupe'], [(0, 1), (.62, 1), (.86, .95), (.90, .86), (.84, .80), (.86, .1)], 36), 110, 'disque')
    p(f'Verin_cou{n}', 'cou', cyl((q * 13, 11, 512), (q * 15, -5, 476), 4.6, M['graphite'], [(0, 1), (.42, 1), (.45, .72), (.72, .72), (.75, 1.05), (1, 1.05)], 18), 72, 'cou')
p('Nuque', 'tete', bloc((0, 27, 512), (34, 13, 15), M['graphite'], (.15, 0, 0), 3), 60, 'crane2')
p('Cou', 'cou', cyl((0, 10, 508), (0, 8, 470), 10, M['graphite'], [(0, 1), (.30, 1), (.33, .82), (.40, .82), (.43, 1.05), (.70, 1.05), (.73, .85), (.80, .85), (.83, 1.1), (1, 1.1)], 28), 130, 'crane2')
p('Vertebre1', 'cou', bloc((0, 23, 498), (19, 11, 9), M['graphite'], (.1, 0, 0), 2.2), 44, 'cou'); p('Vertebre2', 'cou', bloc((0, 24, 485), (22, 12, 10), M['graphite'], (-.1, 0, 0), 2.2), 44, 'cou')
p('Oeil_bague', 'tete', cyl(B_oeil(-7), B_oeil(2.0), 12.4, M['bague'], [(0, 1), (.74, 1), (.90, .97), (1, .88), (.97, .76), (.80, .70), (.62, .66), (.60, .05)], 40), 190, 'disque')
p('Oeil_verre', 'tete', cyl(B_oeil(-3), B_oeil(.5), 8.6, M['verre'], [(0, 1), (.35, .92), (.7, .66), (.92, .34), (1, .05)], 28), 70, 'crane2')

# ================================================================= TORSE
s = loft('c', [(494, 0, 14, 37, 7), (491, 0, 24, 33, 15), (484, 0, 34, 22, 28), (476, 0, 42, 13, 38), (466, 0, 45.8, 7, 44), (454, 0, 46, 3, 47.8), (442, 0, 46, -1.5, 51.5), (430, 0, 46, -4, 52), (418, 0, 45, -7, 50), (406, 0, 40, -6, 42), (396, 0, 34, -4, 34), (388, 0, 29, 0, 28), (384, 0, 26, 2, 25)], None, 80, 80, 2.35)
arc = [(-60, 370), (-29.5, 384.5), (-24, 390), (-17, 401), (-12, 412), (-8, 416.5), (8, 416.5), (12, 412), (17, 401), (24, 390), (29.5, 384.5), (60, 370)]
arcd = [(-60, 370), (-28, 385), (-20, 392), (-17, 400), (-16.5, 416), (-13, 423), (-8, 425), (8, 425), (13, 423), (16.5, 416), (17, 400), (20, 392), (28, 385), (60, 370)]
col = cyl((0, -8, 461), (0, 10, 520), 25, None, [(0, .55), (.10, .86), (.22, 1), (1, 1.25)], 48)
socl = [cyl((q * 31, 8, 443), (q * 80, 8, 443), 28.5, None, [(0, .93), (.06, 1), (1, 1.06)], 48) for q in (1, -1)]
T_ = p('Torse', 'torse', plaque(coupe(s, prisme('y', arc, -90, 5), prisme('y', arcd, 5, 90), col, *socl), M['creme'], .85, 5), 1350, 'torse')
p('Col', 'torse', plaque([cyl((0, -7.5, 463), (0, 6, 494), 25, None, [(0, .3), (.06, .75), (.16, .93), (.42, .97)], 40)], M['taupe'], 1.0, 3), 150, 'torse2') if False else None
p('Encolure', 'torse', cyl((0, -5, 458), (0, 4, 474), 24.5, M['graphite'], [(0, .8), (.55, .9), (.75, .82), (.82, .5), (1, .45)], 32), 110, 'torse2')
for q, n in cote:
    p(f'Douille{n}', 'torse', cyl((q * 28, 8, 443), (q * 53, 8, 443), 24, M['graphite'], [(0, 1), (.62, 1), (.66, .93), (.72, .93), (.76, .99), (.95, .96), (1, .88)], 36), 150, 'torse3')
p('Buste_coeur', 'torse', plaque([loft('c', [(426, 0, 24, -2, 36), (416, 0, 24, -3, 37.5), (404, 0, 24.5, -3, 36), (395, 0, 25, -2, 32), (388, 0, 25, -1, 29), (380, 0, 21, -1, 25), (376, 0, 19, -1, 23)], None, 40, 44, 3.2)], M['graphite'], 1.0, 3), 240, 'torse2')
# fente lumineuse dans son cadre
FZ, FY = 400, None; arbre2 = bvh(bpy.data.objects['Buste_coeur']); h1, _ = hit(arbre2, 0, 410); h2, _ = hit(arbre2, 0, 390); pente = math.atan2(h2.y - h1.y, 20); FY = (h1.y + h2.y) / 2; RF = (pente, 0, 0)
cadre = coupe(bloc((0, FY - 1.2, FZ), (13.5, 7, 32), None if False else M['graphite'], RF, 1.6), box('c', (0, FY - 4.4, FZ), (8.6, 4.6, 26), M['graphite'], RF, .6, 2)); p('Fente_cadre', 'torse', cadre, 120, 'torse3')
p('Fente_fond', 'torse', bloc((0, FY - 1.9, FZ), (9, 1.4, 26.5), M['verre'], RF, .3), 12, 'torse2')
tr = bvh(T_)
def tracer(nom, pts, r, mat='trait', side=-1, off=-.15):            # trait gravé, posé sur la plaque
    P = []
    for x, z in pts: q, n = hit(tr, x, z, side); P.append((*(q + n * off), r)) if q else None
    return tube('Det_' + nom, P, M[mat], len(P) * 6, 6)
PIECES['Det_couture'] = ('torse', 0, 'torse'); tracer('couture', [(0, z) for z in np.linspace(458, 418, 14)], .55)
def bande(nom, coins, mat, side=-1, off=.12, n=26):
    (a, b, c, d) = [np.array(k, float) for k in coins]; P = []
    for u in np.linspace(0, 1, n):
        l = []
        for v in np.linspace(0, 1, 12): x, z = (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v; q, nn = hit(tr, x, z, side); q, nn = (q, nn) if q else tr.find_nearest(V(x, -22, z))[:2]; l.append(tuple(q + nn * off))
        P.append(l)
    PIECES['Det_' + nom] = ('torse', 0, 'torse'); o = grid('Det_' + nom, P, M[mat], False)
    if sum(f.normal.y for f in o.data.polygons) * side < 0: o.data.flip_normals()             # la face visible regarde vers l'extérieur
    return o
bande('sarcelle', [(1.2, 423.5), (42.8, 445), (42.8, 459), (1.2, 437)], 'sarcelle')
for i, (pts, sd) in enumerate((([(-34, 449), (-32, 455), (-26.5, 458)], -1), ([(-22, 438), (-19.5, 432), (-18, 428)], 1), ([(23, 438), (21, 432), (19.5, 429)], 1))): PIECES[f'Det_eraflure{i}'] = ('torse', 0, 'torse'); tracer(f'eraflure{i}', pts, 1.1, side=sd)
# taille
p('Taille', 'dos', cyl((0, -3, 384), (0, -3, 344), 11.8, M['graphite'], [(0, 1.1), (.24, 1.1), (.27, .93), (.42, .93), (.45, 1.04), (.66, 1.04), (.69, .92), (1, .92)], 28, sec=(1, 3.2)), 130, 'taille')
p('Taille_aile1', 'torse', bloc((0, -3, 374), (43, 32, 15), M['graphite'], (0, 0, 0), 3), 60, 'taille2'); p('Taille_aile2', 'bassin', bloc((0, -3, 351), (40, 28, 14), M['graphite'], (0, 0, 0), 3), 60, 'taille2')

# ================================================================= BASSIN
s = loft('c', [(353, 0, 33, 2, 23), (350, 0, 39, 2, 29), (344, 0, 44.5, 2, 35), (336, 0, 47.4, 2, 39), (326, 0, 46.5, 2, 41), (314, 0, 40, 2, 41), (302, 0, 29, 2, 40), (292, 0, 19.5, 2, 37), (285, 0, 14, 2, 32), (282, 0, 8, 2, 25)], None, 60, 72, 2.3)
enc = [(-70, 380), (-27, 352), (-22, 344), (-14, 328), (-9, 324.5), (9, 324.5), (14, 328), (22, 344), (27, 352), (70, 380)]
encd = [(-70, 380), (-30, 352), (-22, 344), (-12, 341), (12, 341), (22, 344), (30, 352), (70, 380)]
p('Bassin', 'bassin', plaque(coupe(s, prisme('y', enc, -90, 0), prisme('y', encd, 0, 90), boule((52, 0, 291), (39.5, 34, 40)), boule((-52, 0, 291), (39.5, 34, 40)), cyl((40, 0, 296), (90, 0, 296), 30, None, m=40), cyl((-40, 0, 296), (-90, 0, 296), 30, None, m=40)), M['creme'], .8, 5), 800, 'bassin')
p('Bassin_coeur', 'bassin', plaque([loft('c', [(350, 0, 22, -2, 22), (343, 0, 24, -2, 27), (334, 0, 22, -2, 31), (324, 0, 18, -2, 32), (312, 0, 15, 0, 28)], None, 24, 36, 3)], M['graphite'], 1.0, 3), 150, 'taille2')
for q, n in cote:
    p(f'Hanche{n}', 'bassin', cyl((q * 12, 0, 308), (q * 45, 0, 312), 21, M['sombre'], [(0, .9), (.5, 1), (.75, 1), (.95, .9), (1, .7)], 32), 100, 'hanche')
    # ---------------------------------------------------------------- cuisse
    s = loft('c', [(318, q * 49, 5, 2, 8), (314.5, q * 48, 9.5, 2, 15), (306, q * 46.5, 15.5, 1, 23), (294, q * 46, 20, 0, 28), (280, q * 46.3, 22, -1, 29.5), (262, q * 47, 22.3, -2, 28.5), (246, q * 48, 21, -2.5, 26), (230, q * 49.2, 18, -3, 23), (218, q * 49.5, 15.2, -3, 21), (209, q * 46, 11, -3, 18), (205, q * 43, 6, -3, 13)], None, 60, 56, 2.3)
    coup = [(q * 70, 200), (q * 70, 217), (q * 65, 219.5), (q * 63, 226), (q * 58.5, 230.5), (q * 48.5, 230.5), (q * 44.5, 226), (q * 43.2, 214), (q * 42, 205), (q * 41, 195), (q * 70, 195)]
    inte = boule((q * 14, 0, 316), (31, 60, 43), None)
    p(f'Cuisse{n}', f'cuisse{n}', plaque(coupe(s, prisme('y', coup, -60, 60), inte), M['creme'], .75, 5), 440, f'cuisse')
    p(f'Cuisse_coeur{n}', f'cuisse{n}', plaque([loft('c', [(326, q * 40, 9, 0, 14), (316, q * 40, 14, 0, 20), (304, q * 38, 16, 0, 22.5), (290, q * 36.5, 16.5, 0, 22), (276, q * 38, 13.5, -1, 18), (262, q * 42, 9, -1, 12)], None, 30, 36, 2.6)], M['graphite'], 1.0, 3), 170, 'cuisse_n')
    p(f'Femur{n}', f'cuisse{n}', cyl((q * 52.5, -2, 244), (q * 55.5, -2, 188), 10.6, M['graphite'], [(0, 1), (.45, 1), (.48, .92), (.80, .92), (1, .8)], 24, sec=(1, 3.4)), 90, 'jambe_n')
    p(f'Rotule{n}', f'cuisse{n}', bloc((q * 56, -19, 185), (18.5, 13, 34), M['taupe'], (.10, 0, 0), 3.5), 76, 'taupes')
    p(f'Genou{n}', f'tibia{n}', cyl((q * 42, -1, 186), (q * 70, -1, 186), 14.5, M['graphite'], [(0, .8), (.06, 1), (.94, 1), (1, .8)], 28), 100, 'jambe_n2')
    p(f'Genou_disque{n}', f'tibia{n}', cyl((q * 40, -1, 186), (q * 72, -1, 186), 9.5, M['taupe'], [(0, .1), (.012, .72), (.015, .95), (.05, 1), (.95, 1), (.985, .95), (.988, .72), (1, .1)], 24), 110, 'taupes')
    p(f'Genou_arriere{n}', f'tibia{n}', bloc((q * 56, 17, 180), (19, 13, 24), M['taupe'], (-.25, 0, 0), 3.5), 60, 'taupes')
    # ---------------------------------------------------------------- tibia
    s = loft('c', [(187, q * 58.5, 17.5, 3, 16), (180, q * 59, 18.8, 5, 21), (170, q * 61.5, 21, 9, 25.5), (156, q * 65, 23.2, 11, 29), (142, q * 66.7, 23.6, 11.5, 28), (130, q * 68, 21.3, 11, 25.5), (118, q * 70, 18.2, 9, 20.5), (106, q * 71.6, 15.8, 6.5, 14), (94, q * 73, 15.1, 6.5, 12.8), (82, q * 74.5, 15.8, 6.5, 13), (70, q * 75.5, 18, 8, 16), (58, q * 76.7, 21.5, 11, 19.5), (48, q * 78, 20.6, 14, 17), (44, q * 78, 16, 15, 13)], None, 70, 60, 2.25)
    haut = prisme('x', [(-40, 146), (-18, 154), (-8, 170), (0, 183), (5, 183.5), (13, 176), (25, 168), (38, 161), (60, 156), (60, 200), (-40, 200)], -110, 110)
    gen = cyl((q * 58, -50, 168), (q * 58, 60, 174), 12.2, None, [(0, 1), (1, 1)], 40); gen2 = prisme('y', [(q * 45.8, 168), (q * 70.2, 168), (q * 70.8, 200), (q * 45.2, 200)], -50, 60)
    pied_ = cyl((q * 76.5, -60, 46), (q * 76.5, 8, 48), 18.5, None, [(0, 1), (1, 1)], 40)
    dos_ = prisme('y', [(q * 57, 30), (q * 59.5, 62), (q * 62, 88), (q * 63, 100), (q * 66, 105), (q * 78, 105), (q * 82, 100), (q * 85, 88), (q * 90, 62), (q * 94, 30)], 7, 80)
    p(f'Tibia{n}', f'tibia{n}', plaque(coupe(s, haut, gen, gen2, pied_, dos_), M['creme'], .75, 5), 540, 'tibia')
    p(f'Jambe{n}', f'tibia{n}', cyl((q * 58, 3, 176), (q * 76, 11, 48), 12.5, M['graphite'], [(0, 1), (.2, 1), (.5, .9), (.8, .85), (1, 1.1)], 24), 100, 'jambe_n')
    p(f'Mollet{n}', f'tibia{n}', cyl((q * 71.5, 20, 120), (q * 75, 26, 60), 10, M['graphite'], [(0, .7), (.10, .9), (.5, 1), (.54, 1.18), (.92, 1.25), (1, 1.1)], 22, sec=(1.05, 3.2)), 90, 'jambe_n2')
    p(f'Mollet_bloc{n}', f'tibia{n}', bloc((q * 74.8, 32, 74), (21, 13, 26), M['taupe'], (.18, 0, 0), 2.5), 60, 'taupes')
    p(f'Cou_pied{n}', f'pied{n}', cyl((q * 74.5, 11, 70), (q * 78, 2, 40), 16, M['graphite'], [(0, .7), (.2, .92), (.5, 1), (1, 1.05)], 28), 70, 'jambe_n3')
    p(f'Cheville{n}', f'pied{n}', cyl((q * 60, 23, 47), (q * 92, 23, 47), 14, M['graphite'], [(0, .75), (.08, 1), (.92, 1), (1, .75)], 28), 90, 'jambe_n2')
    # ---------------------------------------------------------------- pied (repère local, tourné de 12° vers l'extérieur)
    G = Matrix.Translation((q * 76, 24, 0)) @ Matrix.Rotation(math.radians(q * 12), 4, 'Z'); st = lambda o: (o.data.transform(G), o)[1]
    def bout(z, x):                                                 # contour de la semelle avant
        return z
    sav = coupe(loft('c', [(0.6, 0, 26.5, -61, 36), (2, 0, 28, -61, 38), (14, 0, 28.3, -61, 38.3), (20, 0, 27.5, -61, 37.5), (22, 0, 25, -61, 35)], None, 26, 56, 3.6), *[box('c', (x, y, 0), d, M['semelle'], (0, 0, 0), 1, 2) for x, y, d in ((-9, -98, (6, 14, 14)), (11, -98, (6, 14, 14)), (28, -74, (12, 6, 14)), (28, -48, (12, 6, 14)), (-28, -74, (12, 6, 14)), (-28, -48, (12, 6, 14)))])
    p(f'Semelle_av{n}', f'pied{n}', st(plaque(sav, M['semelle'], .8, 3)), 250, 'semelle')
    sar = coupe(loft('c', [(.6, 0, 23.5, 7, 21), (2, 0, 25, 7, 22.5), (18, 0, 25, 7, 22.5), (22, 0, 23.5, 7, 21), (24, 0, 21, 7, 19)], None, 24, 44, 4), *[box('c', (x, y, 0), d, M['semelle'], (0, 0, 0), 1, 2) for x, y, d in ((-7, 30, (5, 12, 13)), (9, 30, (5, 12, 13)), (25, 10, (10, 5, 12)), (-25, 10, (10, 5, 12)))])
    p(f'Semelle_ar{n}', f'pied{n}', st(plaque(sar, M['semelle'], .8, 3)), 190, 'semelle')
    p(f'Pied_pont{n}', f'pied{n}', st(bloc((0, -18, 14), (38, 26, 15), M['sombre'], (0, 0, 0), 2)), 44, 'jambe_n')
    p(f'Pied_bout{n}', f'pied{n}', st(plaque([loft('c', [(18, 0, 25.6, -60, 34), (27, 0, 25, -59, 32.5), (34, 0, 22.8, -56, 28), (39.5, 0, 17, -52, 21), (42, 0, 8, -49, 11)], None, 26, 48, 2.5)], M['pied'], .8, 3)), 170, 'pied')
    def arche(o): return o
    p(f'Pied_sangle{n}', f'pied{n}', st(plaque(coupe(loft('c', [(17, 0, 28.2, -28, 21), (30, 0, 27.6, -24, 20), (41, 0, 24.5, -18, 18), (49, 0, 18.5, -13, 14), (52.5, 0, 11, -10, 9)], None, 30, 48, 2.8), boule((0, 6, 62), (16, 20, 16))), M['taupe'], .8, 3)), 190, 'pied2')
    p(f'Talon{n}', f'pied{n}', st(plaque([loft('c', [(20, 0, 21, 8, 19), (30, 0, 20.5, 12, 14.5), (38, 0, 17, 17, 9), (43, 0, 12, 20, 5)], None, 24, 40, 3)], M['pied'], .8, 3)), 100, 'pied')

# ================================================================= BRAS
for q, n in cote:
    s = boule((q * 57, 8, 433), (35.5, 25.5, 33.5)); z0 = [(q * 95, 380), (q * 95, 419), (q * 80, 419.5), (q * 64, 424), (q * 56, 428), (q * 55.5, 480), (q * 10, 480), (q * 10, 380)]
    p(f'Epaule{n}', f'bras{n}', plaque(coupe(s, prisme('y', z0, -60, 60)), M['creme'], .75, 4), 230, 'epaule')
    p(f'Epaule_boule{n}', f'bras{n}', boule((q * 60, 8, 436), (17, 18, 20)), 90, 'bras_n'); bpy.data.objects[f'Epaule_boule{n}'].data.materials.append(M['graphite'])
# bras droit blindé
EPD, COD, POD = V(-60, 8, 436), V(-97, 14, 361), V(-143, 20, 281); d1 = (COD - V(-72, 9, 421)).normalized(); d2 = (POD - COD).normalized()
o = cyl(V(-68, 8.5, 432), V(-94, 13, 375), 12.6, None, [(0, .95), (.05, 1), (.97, .84), (1, .78)], 36, sec=(1, 2.3)); p('Bras_plaque', 'brasD', plaque(coupe(o, boule(COD, (13.5, 15, 14))), M['creme'], .75, 3), 130, 'epaule')
p('Bras_axe', 'brasD', cyl(V(-88, 12, 388), COD, 8.5, M['graphite'], None, 20), 48, 'bras_n')
p('CoudeD', 'avantbrasD', cyl(COD + V(0, -13, 0), COD + V(0, 13, 0), 13.6, M['graphite'], [(0, .75), (.08, 1), (.92, 1), (1, .75)], 28), 90, 'bras_n2')
A_, B_ = COD - d2 * 17, POD - d2 * 1; o = cyl(A_, B_, 1, None, [(0, 17), (.05, 20), (.16, 23), (.32, 24.2), (.5, 23), (.7, 20), (.88, 18), (.98, 17.6), (1, 16.8)], 48, sec=(1, 2.25))
ent = boule(COD + V(5, 0, 4), (12.5, 40, 14.5)); biais = box('c', COD + V(14, 0, 24), (60, 90, 34), M['creme'], (0, math.radians(-14), 0), .5, 1)
p('Avantbras', 'avantbrasD', plaque(coupe(o, ent, biais, cyl(POD - d2 * 5, POD + d2 * 8, 14.6, None, [(0, 1), (1, 1)], 36)), M['creme'], .75, 5), 420, 'epaule2')
# bras gauche à nu : vérins, rotule, câble
EPG, COG, POG = V(60, 8, 436), V(94, 14, 350), V(138, 20, 281); e1 = (COG - V(68, 8, 424)).normalized(); e2 = (POG - COG).normalized(); T0 = V(70, 8, 426)
p('Verin_haut', 'brasG', cyl(T0, T0 + e1 * 33, 11, M['graphite'], [(0, .9), (.12, 1), (.9, 1), (1, .9)], 26), 70, 'bras_n'); L1 = (COG - T0).length
p('Verin_tige', 'brasG', cyl(T0 + e1 * 30, T0 + e1 * (L1 - 2), 9.4, M['acier'], [(0, .95), (.03, 1), (.66, 1), (.67, 1.12), (.80, 1.12), (.82, 1.16), (.97, 1.12), (1, .95)], 28), 130, 'acier')
p('Verin_fin', 'brasG', cyl(V(81, 19, 424), V(93, 22, 398), 5.2, M['graphite'], [(0, .8), (.1, 1), (.55, 1), (.6, .85), (.9, .85), (1, .7)], 18), 60, 'bras_n2')
p('Os_haut', 'brasG', cyl(V(68, 17, 420), V(91, 21, 352), 5, M['sombre'], None, 14), 40, 'bras_n2')
p('CoudeG', 'avantbrasG', cyl(COG + V(-6, -8, -1), COG + V(-6, 15, -1), 11, M['graphite'], [(0, .1), (.01, .6), (.03, .62), (.04, .8), (.08, 1), (.92, 1), (1, .8)], 28), 110, 'bras_n')
C0 = COG + e2 * 6 + V(4, 0, 2); p('Collier', 'avantbrasG', cyl(C0, C0 + e2 * 21, 9.4, M['acier'], [(0, .9), (.08, 1), (.5, 1), (.53, 1.08), (.93, 1.08), (1, .95)], 26), 90, 'acier')
p('Tige1', 'avantbrasG', cyl(C0 + e2 * 18, POG - e2 * 24, 4.6, M['graphite'], None, 16), 40, 'bras_n'); lat = V(-9, 5, -4); p('Tige2', 'avantbrasG', cyl(COG + V(-5, 5, -4), POG - e2 * 24 + lat, 5.4, M['sombre'], [(0, 1), (.45, 1), (.5, .8), (1, .8)], 16), 60, 'bras_n2')
p('Manchette', 'avantbrasG', cyl(POG - e2 * 33, POG - e2 * 6, 17, M['taupe'], [(0, .8), (.01, 1.02), (.06, 1.10), (.34, 1.10), (.39, 1.03), (.42, .95), (.9, .90), (1, .80)], 36, sec=(1, 2.6)), 170, 'taupes2')
p('Prise', 'avantbrasG', cyl(V(126.5, 33, 334), V(131, 30, 312), 5.6, M['taupe'], [(0, .8), (.1, 1), (.5, 1), (.55, 1.2), (1, 1.2)], 18), 56, 'taupes2')
CABLE = [(90, 20, 402, 3.4), (95, 22, 395, 3.9), (103, 28, 386, 3.9), (113, 35, 372, 3.9), (120.5, 39, 356, 3.9), (124.5, 38, 341, 3.9), (127, 34, 328, 3.6)]; SOUPLE = dict(Cable=('brasG', 'avantbrasG', 398, 336)); p('Cable', 'brasG', tube('t', CABLE, M['cable'], 34, 14), 230, 'cable')

# ================================================================= MAINS (deux doigts et un pouce)
MAINS = {}
for q, n in cote:
    W = POG if q > 0 else POD; f = V(q * .30, -.08, -.95).normalized(); R_ = axe(f, (0, -1, 0)); loc = lambda x, y, z, W=W, R_=R_: W + (R_.to_3x3() @ V(x, y, z))   # x : vers l'extérieur (q), y : arrière, z : vers le haut
    X_ = lambda x, y, z: loc(q * x, y, z); br = lambda c, d, m, rx=0, ry=0, rz=0, b=2, R_=R_: bloc(c, d, m, R_ @ rotm((math.radians(rx), math.radians(ry), math.radians(rz))), b)
    p(f'Poignet{n}', f'main{n}', cyl(W - f * 12, W + f * 12, 11.5, M['graphite'], [(0, .9), (.35, 1), (.38, .86), (.62, .86), (.65, 1), (1, .95)], 26), 100, 'mains_n')
    p(f'Paume{n}', f'main{n}', plaque([loft('c', [(-6, 0, 9, -3, 14), (-14, 1, 11, -3, 18), (-26, 1, 11, -3, 18), (-36, 1, 9.5, -3, 16.5), (-42, 1, 7, -3, 14)], None, 24, 36, 3.2)], M['graphite'], .8, 3), 120, 'mains_n2')
    o_ = bpy.data.objects[f'Paume{n}']; o_.data.transform(Matrix.Translation(W) @ R_)
    pl = coupe(loft('c', [(-1, q * 6, 9, -3, 15), (-4, q * 6.5, 12, -3, 19), (-18, q * 8, 12.4, -3, 21.5), (-32, q * 9, 10.4, -3, 20.5), (-38, q * 9.5, 7.6, -3, 17.5), (-39.5, q * 9.5, 5, -3, 14)], None, 34, 48, 2.7), prisme('y', [(q * -10, 10), (q * -3, 10), (q * 0, -10), (q * 4.5, -26), (q * 5, -50), (q * -10, -50)], -60, 60)); pl = plaque(pl, M['creme'], .7, 3); pl.data.transform(Matrix.Translation(W) @ R_); p(f'Main_plaque{n}', f'main{n}', pl, 190, 'epaule2')
    MAINS[n] = dict(W=W, R=R_, os={})
    for k, y0 in (('A', -13), ('B', 7)):                            # doigts : articulation, première phalange, bout
        a = X_(4, y0, -41); d = (R_.to_3x3() @ V(-q * .06, 0, -1)).normalized(); b = a + d * 24; dd = (R_.to_3x3() @ V(-q * .62, 0, -.8)).normalized(); c = b + dd * 27
        p(f'Doigt{k}0{n}', f'main{n}', cyl(a - V(0, 8, 0), a + V(0, 8, 0), 6.8, M['sombre'], None, 18), 44, 'mains_n'); MAINS[n]['os'][k] = (a, b, c)
        p(f'Doigt{k}1{n}', f'doigt{k}1{n}', bloc(a.lerp(b, .54), (13, 15.6, 20), M['taupe'], axe(d, (0, -1, 0)), 2.6), 60, 'doigts'); p(f'Doigt{k}1b{n}', f'doigt{k}1{n}', cyl(b - V(0, 7, 0), b + V(0, 7, 0), 6.2, M['sombre'], None, 16), 40, 'mains_n2')
        t_ = box('t', (0, 0, 0), (13.4, 16, 25), M['taupe'], (0, 0, 0), 2.8, 3, shape=lambda v: (v.x * (1.0 if v.z > 0 else .68), v.y * (1.0 if v.z > 0 else .74), v.z)); t_.data.transform(Matrix.Translation(b.lerp(c, .55)) @ axe(dd, (0, -1, 0))); p(f'Doigt{k}2{n}', f'doigt{k}2{n}', t_, 60, 'doigts2')
    a = X_(-7, -17, -16); d = (R_.to_3x3() @ V(-q * .62, -.45, -.62)).normalized(); b = a + d * 20; dd = (R_.to_3x3() @ V(-q * .16, -.22, -.95)).normalized(); c = b + dd * 21; MAINS[n]['os']['P'] = (a, b, c); up = (q * .5, -.8, 0)
    p(f'Pouce1{n}', f'pouce1{n}', plaque([boule(a + d * 1, (8.5, 9, 9)), boule(a + d * 9, (7.5, 8, 8))], M['graphite'], .7, 3), 90, 'mains_n'); p(f'Pouce1b{n}', f'pouce1{n}', bloc(a.lerp(b, .74), (11, 12.5, 11), M['taupe'], axe(d, up), 2.4), 60, 'doigts')
    t_ = box('t', (0, 0, 0), (11, 13, 18.5), M['taupe'], (0, 0, 0), 2.6, 3, shape=lambda v: (v.x * (1.0 if v.z > 0 else .72), v.y * (1.0 if v.z > 0 else .74), v.z)); t_.data.transform(Matrix.Translation(b.lerp(c, .56)) @ axe(dd, up)); p(f'Pouce2{n}', f'pouce2{n}', t_, 60, 'doigts2')

# ================================================================= LUMIÈRES (matériau à part, os à part : l'échelle 0 les éteint)
def lumiere(nom, os, P, uv):
    o = grid(nom, P, M['cable'], False); l = o.data.uv_layers.new(name='UV'); m_ = len(P[0])
    for poly in o.data.polygons:
        for li in poly.loop_indices: v = o.data.loops[li].vertex_index; l.data[li].uv = uv(v // m_, v % m_)
    LUM[nom] = os; return o
LUM = {}; u_ = DO.cross(V(0, 0, 1)).normalized(); w_ = u_.cross(DO); rr = [(0.02, 1.7), (.35, 1.5), (.7, .9), (1, -.2)]
if DO.dot((u_.cross(w_))) < 0: u_ = -u_
lumiere('Lum_oeil', 'lum_oeil', [[tuple(B_oeil(h) + (u_ * math.cos(g) + w_ * math.sin(g)) * r * 8.0) for g in np.linspace(0, 2 * math.pi, 17)] for r, h in rr], lambda i, j: (.25 + rr[i][0] * .235 * math.cos(j / 16 * 2 * math.pi), .5 + rr[i][0] * .47 * math.sin(j / 16 * 2 * math.pi)))
RM = Matrix.Translation((0, FY - 3.1, FZ)) @ rotm(RF); lumiere('Lum_fente', 'lum_fente', [[tuple(RM @ V(x * 3.7, -1.0 * (1 - x * x), z * 12)) for x in (-1, -.4, .4, 1)] for z in (-1, -.85, 0, .85, 1)], lambda i, j: (.75 + (-1, -.4, .4, 1)[j] * .23, .5 + (-1, -.85, 0, .85, 1)[i] * .47))
H_ = lambda v: tuple(v)
OS = dict(racine=((0, 0, 0), (0, -40, 0), None), bassin=((0, 0, 312), (0, 0, 344), 'racine'), dos=((0, -3, 346), (0, -3, 380), 'bassin'), torse=((0, -3, 384), (0, 0, 462), 'dos'), cou=((0, 6, 472), (0, 9, 505), 'torse'), tete=((0, 6, 508), (0, 6, 570), 'cou'),
    lum_oeil=(H_(B_oeil(-1)), H_(B_oeil(10)), 'tete'), lum_fente=((0, FY + 2, FZ), (0, FY - 10, FZ), 'torse'))
for q, n in cote:
    W = MAINS[n]['W']; co = COG if q > 0 else COD
    OS.update({f'bras{n}': ((q * 58, 8, 438), H_(co), 'torse'), f'avantbras{n}': (H_(co), H_(W), f'bras{n}'), f'main{n}': (H_(W), H_(W + MAINS[n]['R'].to_3x3() @ V(0, 0, -40)), f'avantbras{n}'), f'cuisse{n}': ((q * 45, 0, 308), (q * 56, -1, 186), 'bassin'), f'tibia{n}': ((q * 56, -1, 186), (q * 76, 23, 47), f'cuisse{n}'), f'pied{n}': ((q * 76, 23, 47), (q * 88, -40, 10), f'tibia{n}')})
    for k, (a, b, c) in MAINS[n]['os'].items(): t = 'pouce' if k == 'P' else 'doigt' + k; OS[f'{t}1{n}'] = (H_(a), H_(b), f'main{n}'); OS[f'{t}2{n}'] = (H_(b), H_(c), f'{t}1{n}')
manque = [o.name for o in C.objects if o.name not in PIECES and o.name not in LUM]; print('pièces', len(PIECES), 'triangles visés', sum(t for _, t, _ in PIECES.values()), 'non classées', manque)
