"""Construit le Combattant de mêlée dans la scène « Combattant ». Mêmes outils et mêmes unités que la Tireuse (Z = 616 - ligne)."""
import sys, importlib
HERE = 'E:/JeuxZombieSurvie/art/combattant'; OUTILS = 'E:/JeuxZombieSurvie/art/tireuse'
if OUTILS not in sys.path: sys.path.insert(0, OUTILS)
import kit; importlib.reload(kit)
from kit import *
kit.PL.update(dir='E:/JeuxZombieSurvie/art/combattant/textures', face=190.0, dos=838.0, profil=506.0, sol=616.0, visage=(2.9, 537.3, 853.3, 530, 352, 610))
random.seed(7)
sc = bpy.data.scenes.get('Combattant') or bpy.data.scenes.new('Combattant')
old = bpy.data.collections.get('Combattant_modele')
if old:
    for o in list(old.objects): bpy.data.objects.remove(o)
    bpy.data.collections.remove(old)
C = bpy.data.collections.new('Combattant_modele'); sc.collection.children.link(C); kit.COLL = C
if bpy.context.window: bpy.context.window.scene = sc

M = dict(
    skin=material('peau', (188, 132, 92), 'face', 1, .55, grain=.02, ombre=.35, strie=(142, 105, 76)), limb=material('peau_membres', (186, 128, 90), None, 1, .55, grain=.03, ombre=.8), ongle=material('ongle', (204, 152, 116), None, 1, .4, grain=.01),
    hair=material('cheveux', (62, 43, 34), None, 1, .62, wear=.3, weartint=(116, 84, 66), grain=.07, scale=.12, strie=(98, 70, 55)), cap=material('cheveux_fond', (46, 33, 27), None, 1, .7), sourcil=material('sourcil', (34, 27, 25), None, 1, .8, grain=.1, scale=.6),
    gilet=material('gilet', (186, 130, 58), 'gilet', .8, .8, wear=.45, weartint=(214, 164, 92), grain=.05), laine=material('laine', (216, 192, 164), None, 1, .97, wear=.5, weartint=(238, 220, 196), grain=.05, scale=.2),
    shirt=material('chemise', (198, 176, 154), 'chemise', .75, .92, wear=.25, weartint=(222, 204, 182), grain=.04), yoke=material('empiecement', (92, 68, 54), None, 1, .85, wear=.4, weartint=(128, 98, 78), grain=.08),
    trousers=material('pantalon', (80, 69, 63), 'pantalon', .85, .9, wear=.4, weartint=(116, 98, 86), grain=.06), boots=material('bottes', (98, 76, 62), 'bottes', .3, .7, wear=.7, weartint=(148, 108, 80), grain=.08), sole=material('semelle', (86, 74, 66), None, 1, .9, wear=.5, weartint=(124, 106, 92)),
    lace=material('lacets', (164, 122, 82), None, 1, .8), strap=material('sangle', (88, 64, 51), None, 1, .6, wear=.6, weartint=(140, 100, 76), grain=.09, scale=.12), leather=material('cuir', (106, 78, 62), None, 1, .6, wear=.6, weartint=(156, 112, 82), grain=.1, scale=.1), piqure=material('piqure', (150, 110, 80), None, 1, .8),
    bande=material('bande', (208, 184, 158), None, 1, .95, wear=.35, weartint=(232, 214, 190), grain=.06, scale=.12), metal=material('metal', (150, 140, 130), None, 1, .4, wear=.5, weartint=(200, 188, 176), metal=.35), bois=material('bois', (158, 106, 70), None, 1, .5, wear=.5, weartint=(200, 146, 98), grain=.10, scale=.06), fente=material('fente', (74, 46, 32), None, 1, .8))
u_ = random.uniform; g_ = lambda c, s: math.exp(-(c / s) ** 2)

# ================================================================= TETE
def face_bump(x, z):
    a = np.interp(z, [550.6, 552.4, 554, 556.5, 561, 566, 572], [0, 5.0, 9.2, 9.8, 6.8, 4.2, 1.4]); s = np.interp(z, [551, 554, 557, 564, 571], [4.6, 4.5, 3.7, 3.0, 3.2]); d = a * g_(x, s * 1.1) + 2.4 * (g_(x - 4.5, 2.1) + g_(x + 4.5, 2.1)) * g_(z - 553.8, 2.0)
    for q in (-1, 1): d += -3.0 * g_(x - q * 10.4, 6.2) * g_(z - 567.4, 3.4) + 2.1 * g_(x - q * 10.5, 4.6) * g_(z - 566.9, 2.6) + 2.7 * g_(x - q * 10, 8.5) * g_(z - 572.6, 2.6) + 1.6 * g_(x - q * 15, 5.5) * g_(z - 558, 5)
    d += 1.3 * g_(x, 7.5) * g_(z - 549.0, 1.3) + 2.0 * g_(x, 7) * g_(z - 544.6, 1.7) - 1.3 * g_(x, 9.5) * g_(z - 547.1, .75) - 1.0 * g_(x, 7) * g_(z - 541, 1.6) + 2.3 * g_(x, 7) * g_(z - 534.6, 3.6); return d
HK = [(528.6, -35, -24, 5), (529.6, -39, -18, 10.5), (531.5, -41.5, -13, 14.2), (535, -42.2, -6, 17.4), (540, -41.4, 1, 19.8), (546, -40.6, 9, 21.4), (553, -39.8, 18, 22), (561, -39.2, 26, 22.3), (569, -39, 30, 22.8), (577, -38.4, 30, 23), (584, -36, 26, 21.5), (590, -31, 19, 18), (595, -22, 11, 12.5), (598, -10, 5, 6), (599, -3, 1, 1)]
P = []
for z, f, b, w in smooth(HK, 150):
    c = (f + b) / 2 if z > 556 else min(-6, (f + b) / 2); e = np.interp(z, [529, 540, 552, 572], [2.3, 2.7, 2.6, 2.25]); ring = []
    for t in np.linspace(0, 2 * math.pi, 192, endpoint=False):
        s, k = math.sin(t), math.cos(t); x = math.copysign(abs(s) ** (2 / e), s) * w; y = c - math.copysign(abs(k) ** (2 / e), k) * ((c - f) if k > 0 else (b - c)); ring.append((x, y - (face_bump(x, z) * min(1, k * 2.2) if k > 0 else 0), z))
    P.append(ring)
head = grid('Tete', P, M['skin'])
me = head.data; at = me.color_attributes.new('strie', 'FLOAT_COLOR', 'POINT')   # barbe naissante sur les joues, dans le prolongement du visage peint
CN = [(v.co.copy(), v.normal.copy()) for v in me.vertices]; barbe = []
for (x, y, z), n in CN:
    front = min(1, max(0, (-n.y - .38) * 3.5)); haut = np.interp(y, [-40, -10, 4], [548, 556, 561]); k = max(0, min(1, (haut - z) / 5)) * np.interp(y, [-6, 4], [1, 0]) * (1 - front) * (.55 + .25 * noise.noise(Vector((x * .9, y * .9, z * .35)))); barbe += [k, k, k, 1]
at.data.foreach_set('color', barbe)
for q in (-1, 1):                                                   # oreilles
    M3 = Matrix.Translation((q * 23.4, 1.5, 558)) @ Matrix.Rotation(q * .42, 4, 'Z') @ Matrix.Rotation(-.14, 4, 'X') @ Matrix.Scale(.80, 4)
    out = [M3 @ Vector((q * a, b, c)) for a, b, c in [(0, -4, -10), (1.5, 0, -11.5), (2.6, 4, -7), (4, 7.5, 1), (4.6, 7, 8), (4, 2, 11.5), (2.6, -4, 9), (1.4, -5.5, 3), (.8, -3.5, -2)]]
    tube(f'Oreille_bord{q}', [(*p, r * .82) for p, r in zip(out, (2, 2.8, 2.4, 2.2, 2.3, 2.3, 2.1, 1.7, 1.2))], M['limb'], 40, 10); box(f'Oreille{q}', M3 @ Vector((q * .6, 1, 0)), (3.4, 10.4, 15), M['limb'], M3.to_3x3().normalized().to_4x4(), 1.6, 4)
hb = bvh(head)
for q in (-1, 1):                                                   # sourcils épais, froncés
    for i, (dz, r) in enumerate(((0, 1.35), (1.1, 1.1), (-1.0, 1.0))): K = [(q * x, z + dz) for x, z in ((2.8, 570.8), (6, 571.6), (10, 573.2), (14, 574.4), (17.8, 572.2 - .3 * i))]; tube(f'Sourcil{q}{i}', [(*(hit(hb, x, z)[0] + hit(hb, x, z)[1] * .1), r * k) for (x, z), k in zip(K, (.55, 1.1, 1.15, .95, .3))], M['sourcil'], 34, 10, ripple=.08)
loft('Cou', [(468, 0, 54, 6, 50), (482, 0, 53, 8, 47), (494, 0, 47, 9, 42), (504, 0, 37, 8, 35), (514, 0, 30.5, 6, 30), (526, 0, 26.6, 4, 26.6), (538, 0, 24.6, 4, 25.2), (548, 0, 22, 4, 22), (556, 0, 18, 4, 18)], M['limb'], 44, 72, 2.2, lambda p: 1.6 * g_(abs(p[0]) - 9 - (p[2] - 498) * .22, 4) * g_(p[2] - 514, 16) * (p[1] < 0) - 1.2 * g_(p[0], 5) * g_(p[2] - 499, 6) * (p[1] < 0))

# ================================================================= CHEVEUX
def hairline(a): return np.interp(abs(a), [0, 12, 30, 46, 58, 68, 78, 88, 100, 125, 150, 180], [586, 586, 585, 581, 572, 556, 551, 562, 566, 552, 543, 541])
CX = np.array([0, -3, 566.0]); RAD = (24.6, 36.2, 33.4)
def skull(a, h, lift=0):
    ra = math.radians(a); z0 = hairline(a); el0 = math.asin(max(-.97, min(.97, (z0 - CX[2]) / RAD[2]))); el = el0 + (math.pi / 2 - el0) * h; d = np.array([math.sin(ra) * math.cos(el), -math.cos(ra) * math.cos(el), math.sin(el)]); return CX + d * (np.array(RAD) + lift)
grid('Coiffe', [[skull(a, h, -4 if i == 0 else 1.6) for a in np.linspace(-180, 180, 120, endpoint=False)] for i, h in enumerate(np.concatenate([[0, .012], np.linspace(.04, .985, 30)]))], M['cap'])
NM = [0]
def meche(a0, h0, da, dh, r, l0=2, l1=6, curl=0, dy=0, dz=0, flat=.5):
    """Mèche courte et épaisse : part de la racine (azimut, hauteur), file sur le crâne puis décolle en pointe."""
    pts = []; up0 = skull(a0 + da * .4, h0 - dh * .4, 10) - skull(a0 + da * .4, h0 - dh * .4, 0)
    for t in np.linspace(0, 1, 11):
        p = skull(a0 + da * t + curl * math.sin(math.pi * t), h0 - dh * t, l0 * min(1, t * 5) - 2.5 * (1 - min(1, t * 5)) + 2.0 * math.sin(math.pi * min(1, t * 1.25)) + l1 * t ** 2.6); pts.append((p[0], p[1] + dy * t ** 2, p[2] + dz * t ** 2, r * np.interp(t, [0, .12, .35, .55, .78, .93, 1], [.4, .85, 1.12, 1.02, .62, .24, .04])))
    tube(f'Meche_{NM[0]}', pts, M['hair'], 40, 20, up=tuple(up0), flat=flat, ripple=.07); NM[0] += 1
def bas_(a): a = abs(a); return .06 if 64 < a < 116 else -.16 if a >= 116 else .45      # rien sur l'oreille ni sur le front
for k, (h, n, r, dh, l1) in enumerate(((.10, 21, 5.6, .24, 4.5), (.27, 18, 6.6, .32, 6), (.46, 15, 7.2, .36, 7), (.65, 11, 7.6, .38, 8), (.83, 7, 8.0, .42, 8))):   # étages de mèches, de la nuque au sommet
    for i in range(n):
        a = -180 + 360 * (i + .5 * (k % 2)) / n + u_(-5, 5); s = 1 if a > 0 else -1; av = abs(a) < 60
        if av and h < .6 or 54 < abs(a) < 112 and h < .4: continue
        tempe = 56 < abs(a) < 104; fin = a + s * (u_(12, 30) if not tempe else u_(20, 28)) if not av else a * 1.5; b = max(h - dh * u_(.85, 1.2), bas_(fin)); meche(a, h + u_(-.03, .03), fin - a, h - b, r * u_(.80, 1.06) * min(1, .35 + (h - b) / .32) * (.8 if tempe else 1), u_(1.2, 2.6), l1 * u_(.6, 1.3) * (.3 if tempe else 1), 0 if tempe else s * u_(3, 11), 0, u_(-1, 2.5), .5)
for q in (-1, 1):                                                   # pattes, plaquées devant l'oreille
    for a, r_ in ((66, 3.0), (72, 3.6), (78, 3.0)): pts = [(*skull(q * a, h, .6), r_ * k) for h, k in ((.34, .7), (.2, 1.1), (.08, 1.1), (0, .9), (-.05, .15))]; tube(f'Meche_p{q}{a}', pts, M['hair'], 26, 14, up=tuple(skull(q * a, .1, 9) - skull(q * a, .1)), flat=.42, ripple=.06)
for a, h, da, dh, r, l0, l1, c in ((-4, .70, -10, .92, 5.0, 3, 3, -12), (-14, .74, -14, .90, 5.4, 4, 2, -9), (-26, .70, -12, .84, 5.0, 3, 3, -8), (6, .72, -12, .94, 5.2, 4, 4, -14), (16, .74, 6, .88, 5.2, 3, 3, 9), (27, .70, 10, .86, 5.0, 3, 3, 9), (-38, .66, -10, .72, 4.8, 2.5, 3, -6), (38, .66, 12, .72, 4.8, 2.5, 3, 6), (-50, .58, -8, .56, 4.4, 2, 3, -4), (50, .58, 8, .56, 4.4, 2, 3, 4),
                                   (-8, .86, -30, .74, 6.0, 6, 5, -14), (10, .88, -34, .72, 6.0, 7, 6, -16), (22, .86, 22, .72, 6.0, 6, 5, 12), (-30, .84, -24, .66, 5.8, 5, 6, -10), (38, .84, 24, .62, 5.8, 5, 6, 10),
                                   (0, .96, -46, .52, 6.4, 8, 9, -20), (30, .95, 40, .50, 6.4, 8, 9, 18), (-50, .92, -34, .46, 6.0, 6, 9, -12), (60, .92, 30, .46, 6.0, 6, 9, 12)): meche(a, h, da, dh, r, l0, l1, c, -1, 0)     # frange balayée, retombant sur le front
for i in range(10): a = -180 + 36 * i + u_(-10, 10); meche(a, .97, u_(14, 44), u_(.28, .42), 6.0, 5, u_(8, 14), u_(6, 16), 0, u_(1, 5))   # épis du sommet

# ================================================================= BUSTE
def cloth(p): return 1.3 * fbm(p, 26, 26, 15, 3) + .8 * fbm(p, 12, 12, 9, 8)
def laine(p, s=4.7, amp=2.3):                                       # boucles de mouton
    d = noise.voronoi(Vector((p[0] / s, p[1] / s, p[2] / s)))[0]; return amp * (1 - min(1, d[0] * 1.25) ** 2) + .8 * fbm(p, 11, 11, 11, 4)
TK = [(530, 0, 34, 14, 24), (526, 0, 46, 15, 30), (520, 0, 60, 15, 36), (512, 0, 73, 15, 44), (500, 0, 77, 14, 51), (486, 0, 76, 11, 57), (468, 0, 74, 7, 62), (446, 0, 72, 3, 65), (420, 0, 71, -2, 64), (396, 0, 70.5, -6, 62), (376, 0, 71, -8, 60.5), (361, 0, 71.5, -8, 61)]
plis = lambda p: .8 * cloth(p) + 1.2 * math.sin(math.atan2(p[0], -(p[1] - 2)) * 6 + 1) * np.interp(p[2], [361, 400, 470], [1, .5, 0])
t_ = loft('t', TK, None, 170, 200, 2.5, plis, (False, False)); torso = bvh(t_); bpy.data.objects.remove(t_)
def ell(z_, a, cy, b, f, e=2.5): s, c = math.sin(f), math.cos(f); return np.array((a * math.copysign(abs(s) ** (2 / e), s), cy - b * math.copysign(abs(c) ** (2 / e), c), z_))
EDGE = {-1: ([361, 400, 440, 480, 500, 515, 530], [27, 25, 22, 20.5, 24, 30, 30]), 1: ([361, 400, 440, 480, 500, 515, 530], [45, 40, 33, 29.5, 28, 30, 30])}
for q in (-1, 1):                                                   # deux moitiés, cousues dans le dos
    rows = []
    ourlet = lambda f: 361 + 23 * max(0, 1 - abs(f - math.pi) / 1.25)
    for z, _, a, cy, b in smooth(TK, 150):
        f0 = math.asin(min(.98, (np.interp(z, *EDGE[q]) / a) ** (2.5 / 2))); ring = []
        for f in np.linspace(f0, math.pi, 120): p = ell(z, a, cy, b, f); p[0] *= q; d = p - (0, cy, z); p[2] = max(z, ourlet(f)); ring.append(p + d / np.linalg.norm(d) * (plis(p) - 1.1 * g_(math.pi - f, .02)))
        rows.append(ring)
    o = grid(f'Gilet{q}', rows, M['gilet'], False); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = 4.5; s.offset = -1; b_ = o.modifiers.new('b', 'BEVEL'); b_.width = 1.3; b_.segments = 2; b_.limit_method = 'ANGLE'; b_.angle_limit = 1.0; apply(o)
def on_front(x, z, off=0, side=-1):
    k = x
    while hit(torso, k, z, side)[0] is None: k *= .97
    q, n = hit(torso, k, z, side); return q + n * off, n
def surf(g, z, off=0): d = Vector((math.sin(g), -math.cos(g), 0)); q, n, _, _ = torso.ray_cast(Vector((0, 0, z)) + d * 220, -d); return q + d * off, d
def seam(name, pts, mat, r=.9, off=.4, side=-1): q = [on_front(x, z, off, side)[0] for x, z in pts]; tube(name, [(*p, r) for p in q], mat, len(pts) * 8, 6)
def sweep(name, keys, normals, mat, n=80, m=28, fold=None, closed=False, e=2.2):
    """Boudin ovale : clés (x, y, z, demi-largeur, demi-épaisseur), aplati suivant la normale."""
    S = smooth(keys, n, closed); N = smooth(normals, n, closed); p = S[:, :3]; T = (np.roll(p, -1, 0) - np.roll(p, 1, 0)) if closed else np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N -= T * (N * T).sum(1, keepdims=True); N /= np.linalg.norm(N, axis=1, keepdims=True); B = np.cross(T, N); x, y = section(m, 1, 1, e)
    P = p[:, None] + (S[:, 3:4] * x[None])[..., None] * B[:, None] + (S[:, 4:5] * y[None])[..., None] * N[:, None]
    if fold: P = push(P, fold)
    if closed: P = np.concatenate([P, P[:1]])
    return grid(name, P, mat, True, (not closed, not closed))
seam('Det_dos', [(.01, z) for z in np.linspace(388, 524, 20)], M['gilet'], 1.0, .1, 1)
for q in (-1, 1):
    seam(f'Det_cote{q}', [(q * (np.interp(z, *EDGE[q]) + 9), z) for z in np.linspace(368, 486, 14)], M['gilet'], .8, .1)
    vs = [surf(q * 1.62, z, .1)[0] for z in np.linspace(366, 440, 10)]; tube(f'Det_flanc{q}', [(*p, .8) for p in vs], M['gilet'], 60, 6)
    ed = [on_front(q * np.interp(z, *EDGE[q]), z, .6) for z in np.linspace(361, 500, 16)]; sweep(f'Laine_bord{q}', [(*p, 5.0, 4.0) for p, _ in ed], [tuple(n) for _, n in ed], M['laine'], 170, 34, laine)
    L_ = [surf(q * f, ourlet(f) + .5, .4) for f in np.linspace(math.atan2(np.interp(361, *EDGE[q]), 66), math.pi, 26)]; sweep(f'Laine_bas{q}', [(*p, 5.4, 4.6) for p, _ in L_], [tuple(d) for _, d in L_], M['laine'], 260, 34, laine)
    AX = [Vector((q * 78, y, z)) for y, z in ((-24, 440), (-39, 456), (-41, 478), (-30, 498), (-8, 512), (18, 517), (42, 508), (57, 488), (59, 464), (48, 444), (16, 434))]; a_, n_ = cling(torso, AX, .5); sweep(f'Laine_bras{q}', [(*p, 5.4, 5.2) for p in a_], [tuple((Vector(n) + Vector((q * .4, 0, 0))).normalized()) for n in n_], M['laine'], 260, 32, laine, True)
# col châle en mouton
KC = [(27, -52, 474, 5, 4), (33, -53, 484, 12, 6), (40, -50.5, 495, 18, 7.5), (45, -40, 508, 20, 9), (47, -20, 520, 18, 10), (43, 4, 529, 16, 10.5), (28, 27, 535, 15, 11), (0, 37, 536, 15, 11)]; NC = [(.05, -1, .1), (.1, -1, .15), (.25, -1, .4), (.55, -.75, .65), (.8, -.3, .7), (.85, .15, .6), (.5, .75, .5), (0, .95, .45)]
KC = [(-x, *r) for x, *r in KC] + KC[-2::-1]; NC = [(-x, *r) for x, *r in NC] + NC[-2::-1]; sweep('Col', KC, NC, M['laine'], 330, 96, lambda p: laine(p, 5.1, 2.7), False, 2.4)
# pattes de fermeture
def rivet(name, p, n, r, mat): R = basis(n); tube(name, [(*(Vector(p) + R @ Vector((0, -y, 0))), k) for y, k in ((-1, r * .9), (.7, r), (1.5, r * .8), (1.9, r * .4), (2.0, .1))], mat, 12, 14)
for i, (x0, x1, z, q) in enumerate(((-47, -5, 468, -1), (-50, -8, 416, -1), (20, 53, 438, 1), (27, 58, 391, 1))):
    L_ = [on_front(x, z, 4.2 + 3.2 * g_(x - q * np.interp(z, *EDGE[q]), 9)) for x in np.linspace(x0, x1, 9)]; ribbon(f'Patte{i}', [tuple(p) for p, _ in L_], [tuple(n) for _, n in L_], 15, 3.4, M['strap'], n=40); c = (x0 + x1) / 2 + 1
    p, n = on_front(c, z, 8.6); box(f'Patte_passant{i}', p, (6.4, 4, 18), M['strap'], basis(n), 1.4)
    for j, x in enumerate((x0 + 6, x1 - 6)): p, n = on_front(x, z, 7.6 + (2.4 if abs(x - q * np.interp(z, *EDGE[q])) < 10 else 0)); rivet(f'Patte_rivet{i}{j}', p, n, 2.6, M['metal'])

# maillot
sh = loft('Chemise', [(z, cx, a - 6, cy, b - 6.5) for z, cx, a, cy, b in TK[2:]] + [(350, 0, 60, -8, 49)], M['shirt'], 150, 200, 2.4, lambda p: 1.0 * cloth(p) + 1.4 * g_(p[2] - 366 - .2 * p[0], 5) + 1.0 * g_(p[2] - 392 + .3 * p[0], 6), (False, False)); sbv = bvh(sh); bm = bmesh.new(); bm.from_mesh(sh.data)
cou_ = lambda x: 490 + .011 * x * x + 1.1 * math.sin(x * .33 + 1) + .5 * math.sin(x * .9)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > (cou_(f.calc_center_median().x) - 2.6 if f.calc_center_median().y < 0 else 512)], context='FACES'); bm.to_mesh(sh.data); bm.free(); s = sh.modifiers.new('e', 'SOLIDIFY'); s.thickness = 2.6; apply(sh)
tube('Chemise_col', [(*(hit(sbv, x, cou_(x) - 2.4)[0] + Vector((0, -.4, 0))), 2.1) for x in np.linspace(-36, 36, 34)], M['shirt'], 120, 8)

# ================================================================= BRAS
import mains; importlib.reload(mains)
MAIN = mains.paire('combattant')
SL = [(58, 15, 494, 22), (70, 17, 488, 33), (83, 19, 475, 37.5), (93, 20, 460, 38.5), (101, 21, 444, 38), (105, 21, 435, 37.4)]
BR = [(72, 18, 484, 25), (92, 20, 456, 33), (100, 20.5, 438, 34.5), (108, 21, 418, 34.5), (114, 21, 402, 31.5), (120, 20.5, 390, 31), (127, 19.5, 377, 32.5), (133, 18, 364, 31), (141, 15.5, 346, 26), (150, 12.5, 327, 20.4), (155.5, 10.6, 315, 18), (157, 10, 309, 17)]
SB = smooth(BR, 300)
def arm(q):
    s = lambda pts: [(q * x, y, z, r) for x, y, z, r in pts]; ax = Vector((q * .42, .03, -.9)).normalized(); H = MAIN[q]
    def fs(p):
        k = 1.5 * fbm(p, 22, 22, 12, 5 + q)
        for c, w, a in (((q * 86, 0, 470), 4, 1.8), ((q * 94, 0, 456), 4, 2.4), ((q * 100, 0, 444), 3.4, 1.8)): k += ridge((p[0], 0, p[2] + .3 * p[1]), c, tuple(ax), w, a)
        return k
    P = tube('t', s(SL), None, 80, 110, up=(1, 0, 0), flat=.80, fold=fs, raw=True); rag = np.array([6.5 * noise.noise(Vector((j * .13, q * 3, 0))) + 6 * abs(noise.noise(Vector((j * .37, q * 5, 2)))) + 2 * noise.noise(Vector((j * .9, q, 7))) for j in range(110)]); rag[-8:] = rag[-8:] * np.linspace(1, 0, 8) + rag[0] * np.linspace(0, 1, 8)   # bas effiloché
    for i in range(80): P[i] += np.outer(rag * max(0, (i - 60) / 19) ** 1.5, np.array(ax)) * 1.2
    o = grid(f'Manche{q}', P, M['shirt'], True, (False, False)); m = o.modifiers.new('e', 'SOLIDIFY'); m.thickness = 2.4; m.offset = -1; apply(o)
    y_ = tube('t', s([(60, 15, 494, 24), (70, 17, 488, 34.6), (78, 18.4, 481, 38.0), (81, 18.8, 478, 38.4)]), None, 26, 90, up=(1, 0, 0), flat=.82, fold=fs, raw=True)
    for i in range(26): y_[i] += np.outer(np.array([9 * noise.noise(Vector((j * .16, q * 2, 4))) + 4 * noise.noise(Vector((j * .5, q, 9))) for j in range(90)]) * max(0, (i - 16) / 9), np.array(ax))
    grid(f'Empiecement{q}', y_, M['yoke'], True, (False, True))
    def muscle(p):                                                  # biceps, triceps, avant-bras
        x, y, z = p[0] * q, p[1], p[2]; return 3.2 * g_(z - 424, 16) * g_(y - 2, 14) + 2.6 * g_(z - 432, 18) * g_(y - 44, 14) - 2.6 * g_(z - 398, 7) * g_(y + 6, 16) + 3.0 * g_(z - 380, 14) * g_(y - 2, 14) + 2.0 * g_(z - 376, 14) * g_(x - 152, 9) - 1.8 * g_(z - 402 + .3 * (y - 20), 6) * g_(x - 138, 14)
    tube(f'Bras{q}', s(BR), M['limb'], 110, 64, up=(1, 0, 0), flat=.84, fold=muscle)
    # bandages : tours qui se chevauchent, de l'avant-bras à la paume
    def tours(p):
        d = (Vector(p) - Vector((q * 130, 18, 372))); t = d.dot(Vector((q * .36, -.12, -.92)).normalized()) + 5 * math.sin(math.atan2(p[1] - 15, (p[0] - q * 145)) * q + .6); k = (t / 9.4) % 1; return 1.9 * (1 - k) ** .8 + .5 * fbm(p, 9, 9, 9, 3)
    i0 = int(np.argmin(np.abs(SB[:, 2] - 372))); K = [tuple(SB[i0] + np.array((0, 0, 1.5, -3)))] + [(*SB[i][:3], SB[i][3] + 1.6) for i in np.linspace(i0, 299, 9).astype(int)]; tube(f'Bandage{q}', s(K), M['bande'], 190, 96, up=(1, 0, 0), flat=.85, fold=tours)
    o = fuse(f'Mitaine{q}', H.paume(1.9, -17) + [H.doigt(d, -.10, .10, 1.7) for d in mains.DOIGTS] + [H.pouce(1.0, 1.6)], M['bande'], .8, 6)
    o.data.vertices.foreach_set('co', [k for p, nn in [(v.co.copy(), v.normal.copy()) for v in o.data.vertices] for k in p + nn * (tours(p) - .6)])
    fuse(f'Doigts{q}', [H.doigt(d, .02) for d in mains.DOIGTS] + [H.pouce(3, 0, .85)], M['limb'], .62, 3); H.ongles(M['ongle'])
for q in (-1, 1): arm(q)

# ================================================================= CEINTURE, PANTALON
loft('Pantalon_h', [(372, 0, 65, -8, 53), (366, 0, 66, -8, 54), (345, 0, 67.5, -8, 53), (322, 0, 71, -8, 53), (300, 0, 74, -8, 53), (286, 0, 72, -8, 50), (277, 0, 54, -8, 42), (270, 0, 28, -8, 28), (267, 0, 6, -8, 8)], M['trousers'], 60, 110, 2.4, lambda p: .8 * cloth(p)); ph = bvh(C.objects['Pantalon_h'])
def tour(g, z, off): d = Vector((math.sin(g), -math.cos(g), 0)); q = next(h for e in (.013, .17, -.21, .6) for h in [ph.ray_cast(Vector((e, -8 + e, z + e)) + d * 220, -d)[0]] if h); return q + d * off, d
def girdle(name, z, w, th, mat, off): pts = [tour(g, z, off) for g in np.linspace(0, 2 * math.pi, 80, endpoint=False)]; return ribbon(name, [tuple(p) for p, _ in pts], [tuple(d) for _, d in pts], w, th, mat, True, 160)
girdle('Pantalon_taille', 364, 11, 2.4, M['trousers'], .3); girdle('Ceinture', 343, 19, 3.4, M['strap'], .8)
for i, w in enumerate((-7.6, 7.6)): girdle(f'Det_ceinture{i}', 343 + w, 1.1, .9, M['piqure'], 3.8)
p, n = tour(math.atan2(8, 60), 343, 6.4); Rb = basis(n); K = []
for i, (x, z) in enumerate(((-15, -12), (0, -13.4), (15, -12), (16, 0), (15, 12), (0, 13.4), (-15, 12), (-16, 0))): K.append((*(p + Rb @ Vector((x, 0, z))), 2.7))
tube('Boucle_ceinture', K, M['metal'], 90, 12, closed=True); tube('Boucle_ardillon', [(*(p + Rb @ Vector(v)), 1.5) for v in ((-14, -2, 0), (0, -3, 0), (15, -2.4, 0))], M['metal'], 12, 8)
for i, g in enumerate((-.42, .62, 2.75, -2.75, 3.14)): p, n = tour(g, 345, 4.6); box(f'Passant{i}', p, (8, 3.4, 27), M['trousers'], basis(n), 1.3)
def pochette(name, c, n, w, h, d, roll=0):
    R = basis(n) @ Matrix.Rotation(roll, 4, 'Y'); at = lambda x, y, z: Vector(c) + R @ Vector((x, y, z)); box(name, c, (w, d, h), M['leather'], R, 5, 4, lambda v: (v.x * (1 - .05 * (v.z + .5)), v.y * (1 - .18 * (v.z + .5)), v.z))
    pr = [((0, d * .45, h * .42), (0, .6, .8)), ((0, 0, h * .52), (0, 0, 1)), ((0, -d * .42, h * .47), (0, -.7, .7)), ((0, -d * .56, h * .30), (0, -1, .1)), ((0, -d * .62, h * .08), (0, -1, 0)), ((0, -d * .63, h * -.02), (0, -1, 0))]
    ribbon(name + '_rabat', [tuple(at(*p)) for p, _ in pr], [tuple(R @ Vector(v)) for _, v in pr], w * 1.05, 3, M['leather'], n=44, taper=([0, .85, 1], [1, 1, .84])); box(name + '_patte', at(0, -d * .66, -h * .10), (w * .17, 3.2, h * .30), M['strap'], R, 1.2); rivet(name + '_rivet', at(0, -d * .5 - 5.0, h * .10), R @ Vector((0, -1, 0)), 3.2, M['metal'])
    tube('Det_' + name, [(*at(x * w, -d * .50 - .8, z * h), .8) for x, z in ((-.42, .1), (-.42, -.30), (-.36, -.42), (0, -.43), (.36, -.42), (.42, -.30), (.42, .1))], M['piqure'], 90, 6); tube('Det_' + name + 'r', [(*at(x * w, -d * .56 - 2.6, z * h), .7) for x, z in ((-.46, .30), (-.46, .06), (-.38, .01), (.38, .01), (.46, .06), (.46, .30))], M['piqure'], 90, 6)
p, n = tour(-.82, 317, 11); pochette('Pochette_d', p, n, 54, 66, 22, -.05); p, n = tour(1.30, 320, 9); pochette('Pochette_g', p, n, 42, 50, 19, .04); p, n = tour(-2.25, 318, 9); pochette('Pochette_a', p, n, 44, 52, 19, .04)
LEG = [(320, 34, 37, -8, 49), (292, 37, 40, -8.5, 50), (262, 42, 38, -10, 48), (240, 46, 36.5, -10, 47), (220, 48.5, 35.5, -9, 46), (200, 50, 35.5, -6, 46), (184, 51.5, 35, -1, 46.5), (166, 58.5, 38.5, 3.5, 46), (150, 61, 43, 8, 47), (138, 61.5, 41.5, 9, 46.5), (126, 61.5, 35, 8, 44.5), (113, 62.5, 34.5, 9, 43), (104, 63.5, 31, 9, 39), (98, 64, 27, 8, 33)]
def leg(q):
    def fl(p):
        amp = np.interp(p[2], [98, 125, 190, 240, 310], [1.6, 2.6, 2.2, 1.1, .5]); k = amp * (1.2 * fbm(p, 44, 44, 20, 11 + q) + .4 * fbm(p, 20, 20, 12, 4 + q))
        for z, s_, a in ((188, .3, 2.4), (170, -.32, 3.0), (154, .25, 2.6), (134, -.3, 3.4), (118, .28, 2.8), (108, -.1, 2.4)): k += a * math.exp(-((p[2] - z - s_ * (p[0] * q - 58) - .12 * p[1]) / 5.6) ** 2) * (.5 + .5 * math.sin(p[0] * .08 + z))
        return k
    loft(f'Pantalon{q}', [(z, q * x, a, y, b) for z, x, a, y, b in LEG], M['trousers'], 160, 110, 2.3, fl); lb = bvh(C.objects[f'Pantalon{q}']); tube(f'Couture{q}', [(*(lb.ray_cast(Vector((q * 200, y + 4, z)), Vector((-q, 0, 0)))[0]), 1.0) for z in np.linspace(262, 118, 30) for y in [np.interp(-z, [-k[0] for k in LEG], [k[3] for k in LEG])]], M['trousers'], 90, 6)
    n = (q * .95, -.30, .05); c = Vector((q * 82, -14, 240)); R = basis(n); w = 58; f = R @ Vector((0, -1, 0)); box(f'Poche_j{q}', c, (w, 12, 70), M['trousers'], R, 4.5, 4); box(f'Poche_j_rabat{q}', c + Vector((0, 0, 25)) + f * 2.6, (w + 4, 14.5, 23), M['trousers'], R, 3.8, 4)
    box(f'Poche_j_pli{q}', c + Vector((0, 0, -11)) + f * 4.6, (12, 7.6, 44), M['trousers'], R, 1.8, 3); tube(f'Det_poche{q}', [(*(c + R @ Vector((x, -5.9, z))), .8) for x, z in ((-23, 8), (-23, -28), (23, -28), (23, 8))], M['trousers'], 80, 6); tube(f'Det_rabat{q}', [(*(c + R @ Vector((x, -9.6, z))), .8) for x, z in ((-26, 32), (-26, 18), (26, 18), (26, 32))], M['trousers'], 80, 6)
for q in (-1, 1): leg(q)
for i, L_ in enumerate((((4, 354), (4, 330), (4, 300), (3, 282)), ((15, 332), (15, 306), (11, 294), (4, 287)))): tube(f'Det_braguette{i}', [(*(hit(ph, x, z)[0] + Vector((0, -.3, 0))), .8) for x, z in L_], M['trousers'], 40, 6)

# ================================================================= BOTTES
EB, EZ = 1.22, 1.13                                                 # cotes de la botte du Médecin, agrandies
def boot(q):
    ang = q * .20; O = Matrix.Translation((q * 73, 9, 0)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((EB, EB, EZ, 1)); Ov = lambda v: O @ Vector((v[0] - q * max(0, v[2] - 24) * .17, v[1], v[2])); T = lambda x, y, z: tuple(Ov((x, y, z)))
    shaft = []; 
    for z, a, cy, b in ((90, 16.5, 0, 20.5), (72, 17, 0, 21), (60, 17.6, -1, 22.5), (46, 19.4, -4, 25.5), (30, 21.6, -8, 30.5), (14, 22, -10, 33)):
        x, y = section(48, a, b, 2.3); shaft.append([T(u, v + cy, z) for u, v in zip(x, y)])
    top = []
    for y, a, h in ((24, 14, 28), (18, 20, 36), (5, 21.5, 44), (-12, 22, 46), (-26, 22.5, 40), (-40, 23.6, 33), (-54, 24.4, 29), (-66, 22, 25), (-74, 15, 19), (-77, 6, 12)):
        x, z = section(40, a, h * .5, 2.6); top.append([T(u, y, 16 + h * .5 + v) for u, v in zip(x, z)])
    fuse(f'Botte{q}', [grid('t', smooth_rows(shaft, 26), None), grid('t', smooth_rows(top, 40), None)], M['boots'], 1.6, 8)
    out = []
    for g in np.linspace(0, 2 * math.pi, 120, endpoint=False):
        s_, c_ = math.sin(g), math.cos(g); y = -26 - 53 * c_; w = np.interp(y, [-79, -55, -30, 0, 27], [25, 26.8, 23.5, 21.5, 20.5]); out.append((math.copysign(abs(s_) ** .72, s_) * w, -26 - 53 * math.copysign(abs(c_) ** .86, c_)))
    rows = []
    for z, k in ((0, .95), (1.2, .985), (8.6, 1.0), (9.2, 1.0), (10, 1.02), (16, 1.025), (18, 1.0), (18.6, .96), (19, .8)):
        cr = [.10 if z < 9 and (j % 12) < 3 else 0 for j in range(len(out))]; rows.append([T(x * (k - c_), -26 + (y + 26) * (k - c_ * .6), max(z, 6 * min(1, max(0, 1 - abs(-26 + (y + 26) * k + 9) / 9) * 6))) for (x, y), c_ in zip(out, cr)])
    so = grid(f'Semelle{q}', rows, M['sole'])
    tube(f'Trepointe{q}', [(*T(x * 1.0, -26 + (y + 26) * 1.0, 18.8), 1.3) for x, y in out[::6]], M['strap'], 90, 6, closed=True)
    tr = bvh(C.objects[f'Botte{q}'])                                 # coutures de la botte
    for y, w_ in ((-50, 1.0), (14, 1.0)): 
        a, nn = cling(tr, [T(28 * math.sin(g), y + (6 if y < 0 else -4) * math.cos(g) , 24 + 27 * max(0, math.cos(g))) for g in np.linspace(-1.55, 1.55, 15)], .3); tube(f'Botte_couture{q}{y}', [(*p, 1.2) for p in a], M['strap'], 60, 6)
    box(f'Languette{q}', Ov((0, -21.5, 80)), (19, 6, 24), M['boots'], (0.16, 0, ang), 4.5, 4); arch = lambda t: (np.interp(t, [0, 1], [-24.5, -47]), np.interp(t, [0, 1], [70, 41]))
    def KL(x, y, z, o=None): p = Ov((x, y, z)); s_, n_, _, _ = tr.find_nearest(p); n_ = n_ if n_.y < 0 else -n_; return tuple(s_ + n_ * (1.4 + max(0, .10 * (18 - abs(x))) if o is None else o))
    for i in range(5):                                               # lacets
        y0, z0 = arch(i / 5 + .02); y1, z1 = arch((i + 1) / 5 + .02)
        for e in (-1, 1): tube(f'Lacet{q}{i}{e}', [(*KL(-e * 10, y0 + 2, z0), 1.09), (*KL(-e * 3, y0 - 3.6, (z0 * 2 + z1) / 3), 1.25), (*KL(e * 3, y1 - 3.4, (z0 + 2 * z1) / 3), 1.25), (*KL(e * 10, y1 + 2, z1), 1.09)], M['lace'], 16, 8); box(f'Oeillet{q}{i}{e}', Vector(KL(e * 11, y0 + 2.5, z0, .8)), (3.4, 3, 3.4), M['metal'], (.5, 0, ang), 1)
    for e in (-1, 1):
        tube(f'Noeud{q}{e}', [(*KL(0, -28, 70), 1.17), (*KL(e * 9, -30, 75), 1.25), (*KL(e * 17, -28, 71), 1.25), (*KL(e * 13, -31, 65), 1.25), (*KL(0, -29, 69), 1.09)], M['lace'], 28, 8); tube(f'Bout{q}{e}', [(*KL(0, -29, 70), 1.09), (*KL(e * 7, -33, 63), 1.17), (*KL(e * 11, -37, 54), 1.09)], M['lace'], 14, 8)
def smooth_rows(rows, n):
    R = np.array(rows); a, b, _ = R.shape; return smooth(R.reshape(a, -1), n).reshape(n, b, 3)
for q in (-1, 1):                                                   # sangle haute de la botte
    boot(q); c0 = Vector((q * 71, 7, 0)); L_ = [(c0 + Vector((math.sin(g) * 25, -math.cos(g) * 30 + 2, 84)), Vector((math.sin(g), -math.cos(g), 0))) for g in np.linspace(.75, 2 * math.pi - .75, 40)]; tr = bvh(C.objects[f'Botte{q}']); K, N_ = [], []
    for p, d in L_: s_, n_, _, _ = tr.ray_cast(c0 + Vector((0, 2, 84)) + d * 90, -d); s_ = s_ or p; K.append(tuple(s_ + d * .4)); N_.append(tuple(d))
    ribbon(f'Botte_sangle{q}', K, N_, 17, 4.4, M['boots'], n=90); [tube(f'Det_sangle{q}{e}', [(k[0], k[1], k[2] + e * 6.4, .8) for k in (np.array(K) + np.array(N_) * 4.4)], M['piqure'], 120, 6) for e in (-1, 1)]

# ================================================================= BATTE (à côté du personnage)
def batte(o, k):
    pr = [(64, 9), (65, 14), (68, 22), (74, 27.5), (82, 30.5), (100, 31.5), (160, 31.3), (200, 30.6), (250, 28), (300, 24.6), (350, 20), (400, 15.8), (440, 14.4), (520, 14.2), (560, 14.6), (567, 16.8), (572, 20), (579, 25.6), (586, 26.4), (591, 24), (596, 16), (597, 4)]; Z = lambda r: o[2] + (597 - r) * k
    def f(p):
        a = math.atan2(p[1] - o[1], p[0] - o[0]); r = 597 - (p[2] - o[2]) / k; d = .35 * math.sin(a * 9 + 2.2 * noise.noise(Vector((a, r * .012, 0)))) * (r < 412)
        for r0, a0, L in ((150, -1.6, 34), (190, -1.2, 40), (300, -1.7, 26), (110, 1.2, 30), (240, 1.9, 36), (340, .4, 24)): e = (a - a0 + math.pi) % (2 * math.pi) - math.pi; t = (r - r0) / L; d -= 1.7 * g_((e * 24 + (r - r0) * .75) / 2.4, 1) * g_(t, .7)
        return d
    tube('Batte', [(o[0], o[1], Z(r), a * k) for r, a in pr], M['bois'], 330, 110, up=(0, 1, 0), fold=f)
    def bd(p): a = math.atan2(p[1] - o[1], p[0] - o[0]); t = (p[2] - o[2]) / k / 21 + .14 * math.sin(a + .8); return .95 * (1 - (t % 1)) + .3 * fbm(p, 7, 7, 7, 2)
    tube('Batte_bande', [(o[0], o[1], Z(r), a * k) for r, a in ((563, 14.4), (561, 16), (540, 16.3), (480, 16.2), (430, 16.6), (415, 16.8), (412, 14))], M['bande'], 150, 60, up=(0, 1, 0), fold=bd)
EBT = .56; batte((240, 0, 6), EBT)
kit.COLL = C

# ================================================================= SQUELETTE ET POIDS PROPRES AU PERSONNAGE
HB = 8; TETE_Z = 41; ARME = 'Batte'
OS = dict(bassin=((0, -6, 318), (0, -6, 356), 'racine'), dos=((0, -6, 356), (0, -2, 420), 'bassin'), torse=((0, -2, 420), (0, 6, 500), 'dos'), cou=((0, 6, 502), (0, 3, 532), 'torse'), tete=((0, 3, 533), (0, 0, 610), 'cou'), fusil=((240, 0, 6 + 95 * EBT), (240, 0, 6 + 195 * EBT), 'racine'))
for q, n in ((1, 'G'), (-1, 'D')):
    OS.update({f'bras{n}': ((q * 72, 17, 480), (q * 117, 20.5, 394), 'torse'), f'avantbras{n}': ((q * 117, 20.5, 394), (q * 156, 10, 314), f'bras{n}'), f'cuisse{n}': ((q * 38, -8, 300), (q * 52, -3, 184), 'bassin'), f'tibia{n}': ((q * 52, -3, 184), (q * 70, 9, 52), f'cuisse{n}'), f'pied{n}': ((q * 70, 9, 52), (q * 83, -52, 18), f'tibia{n}'), f'orteils{n}': ((q * 83, -52, 18), (q * 89, -86, 16), f'pied{n}')})
def buste(z, ss): a, b = ss(z, 340, 384), ss(z, 404, 452); return dict(bassin=1 - a, dos=a * (1 - b), torse=a * b)
def bras_(p, ss): x, y, z = p; n = 'G' if x > 0 else 'D'; d = (Vector((abs(x), z)) - Vector((117, 394))).dot(Vector((.43, -.9)).normalized()); b = ss(d, -16, 16); a = ss(abs(x), 58, 84); return {'torse': 1 - a, f'bras{n}': a * (1 - b), f'avantbras{n}': a * b}
def poids(name, p, ss, spine):
    x, y, z = p; n = 'G' if x > 0 else 'D'
    if name.startswith('Batte'): return dict(fusil=1)
    if name.startswith(('Doigts', 'Mitaine')): return MAIN[1 if x > 0 else -1].poids(n, p)
    if name.startswith('Empiecement'): a = .62 * ss(abs(x), 58, 92); return {'torse': 1 - a, f'bras{n}': a}
    if name.startswith(('Manche', 'Bras', 'Bandage')): return bras_(p, ss)
    if name.startswith('Sourcil'): return dict(tete=1)
    if name.startswith('Cou') and not name.startswith('Couture'): a, b = ss(z, 496, 516), ss(z, 522, 546); return dict(torse=1 - a, cou=a * (1 - b), tete=a * b)
    if name.startswith('Laine_bras'): a = .45 * ss(abs(x), 64, 86); return {'torse': 1 - a, f'bras{n}': a}
    if name.startswith('Gilet') and z > 430: a = .4 * ss(abs(x), 58, 80); return {'torse': 1 - a, f'bras{n}': a}
    if name.startswith(('Gilet', 'Laine', 'Col', 'Patte', 'Chemise')) and not name.startswith('Col_'): return buste(z, ss)
    if name.startswith(('Pantalon_h', 'Pantalon_t')): a = ss(z, 326, 288) * .85 * ss(abs(x), 0, 26); return {'bassin': 1 - a, f'cuisse{n}': a}
    if name.startswith(('Ceinture', 'Boucle_', 'Passant')): return dict(bassin=1)
    if name.startswith('Pochette'): k = .35 * ss(z, 330, 290); return {'bassin': 1 - k, f'cuisse{n}': k}
    if name.startswith(('Pantalon', 'Couture')): a, b, c = ss(z, 320, 290), ss(z, 210, 158), ss(z, 104, 84) * .3; return {'bassin': 1 - a, f'cuisse{n}': a * (1 - b), f'tibia{n}': a * b * (1 - c), f'pied{n}': a * b * c}
    if name.startswith('Poche_j'): return {f'cuisse{n}': 1}
    if name.startswith(('Botte', 'Semelle', 'Trepointe', 'Languette', 'Lacet', 'Oeillet', 'Noeud', 'Bout')): a, b = ss(z, 78, 44), ss(y, -42, -66); return {f'tibia{n}': 1 - a, f'pied{n}': a * (1 - b), f'orteils{n}': a * b}
DETAILS = dict(Det_ongle='mains', Det_poche='poches', Det_rabat='poches', Det_Pochette='pochettes', Det_ceinture='ceinture', Det_braguette='pantalon', Det_sangle='bottes')
TAUX = (('Tete', .07), ('Coiffe', .10), ('Meche', .085), ('Sourcil', .18), ('Oreille', .12), ('Cou', .10), ('Gilet', .035), ('Laine_bras', .085), ('Laine', .07), ('Col', .075), ('Chemise_col', .2), ('Chemise', .028), ('Manche', .055), ('Empiecement', .10), ('Bras', .085), ('Bandage', .045), ('Mitaine', .05), ('Doigts', .06), ('Det_ongle', .5), ('Patte_rivet', .3), ('Patte', .25), ('Pantalon_h', .06), ('Pantalon_taille', .10), ('Pantalon', .05), ('Pochette', .14), ('Ceinture', .10), ('Boucle_', .2), ('Botte_sangle', .16), ('Batte_bande', .10), ('Batte', .035))
FAMILLES = (('fusil', ('Batte',)), ('mains', ('Doigts', 'Bras', 'Cou')), ('bandages', ('Mitaine', 'Bandage')), ('sourcils', ('Sourcil',)), ('meches', ('Meche',)), ('laine', ('Laine',)), ('col', ('Col',)), ('chemise', ('Chemise', 'Manche')), ('empiecement', ('Empiecement',)), ('manteau', ('Gilet',)), ('pattes', ('Patte',)), ('poches', ('Poche_',)), ('pochettes', ('Pochette',)), ('ceinture', ('Ceinture', 'Boucle_', 'Passant')), ('pantalon', ('Pantalon', 'Couture')))
print('objets', len(C.objects), 'triangles', sum(len(p.vertices) - 2 for o in C.objects for p in o.data.polygons))
