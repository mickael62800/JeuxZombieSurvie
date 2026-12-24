"""Construit la Tireuse dans la scène « Tireuse » (les autres scènes ne sont pas touchées)."""
import sys, importlib
HERE = 'E:/JeuxZombieSurvie/art/tireuse'
if HERE not in sys.path: sys.path.insert(0, HERE)
import kit; importlib.reload(kit)
from kit import *
random.seed(4)
sc = bpy.data.scenes.get('Tireuse') or bpy.data.scenes.new('Tireuse')
old = bpy.data.collections.get('Tireuse_modele')
if old:
    for o in list(old.objects): bpy.data.objects.remove(o)
    bpy.data.collections.remove(old)
C = bpy.data.collections.new('Tireuse_modele'); sc.collection.children.link(C); kit.COLL = C
if bpy.context.window: bpy.context.window.scene = sc

M = dict(
    skin=material('peau', (194, 124, 83), 'face', 1, .55, grain=.02), limb=material('peau_membres', (196, 126, 84), None, 1, .55, grain=.03),
    ongle=material('ongle', (212, 146, 108), None, 1, .4, grain=.01),
    hair=material('cheveux', (66, 43, 33), None, 1, .62, wear=.6, weartint=(112, 74, 55), grain=.12, scale=.12), cap=material('cheveux_fond', (44, 28, 22), None, 1, .7),
    jacket=material('veste', (92, 80, 56), 'jacket', .8, .85, wear=.45, weartint=(132, 118, 84), grain=.05), shirt=material('chemise', (150, 124, 100), None, 1, .85, wear=.3, weartint=(186, 160, 134)),
    cuff=material('revers', (160, 131, 104), None, 1, .9, wear=.35, weartint=(192, 164, 136), grain=.05), scarf=material('echarpe', (112, 46, 48), 'scarf', .55, .95, wear=.35, weartint=(146, 70, 70), grain=.07, scale=.6),
    trousers=material('pantalon', (68, 53, 45), 'trousers', .85, .9, wear=.35, weartint=(100, 80, 66), grain=.06), boots=material('bottes', (100, 72, 53), 'boots', .22, .7, wear=.7, weartint=(150, 106, 72)),
    sole=material('semelle', (56, 44, 37), None, 1, .9, wear=.6, weartint=(100, 78, 60)), lace=material('lacets', (150, 108, 70), None, 1, .8),
    leather=material('cuir', (76, 51, 40), None, 1, .6, wear=.5, grain=.12, scale=.1), pack=material('sac', (78, 53, 41), 'leather', .85, .65, wear=.45, grain=.06), strap=material('sangle', (82, 54, 41), None, 1, .6, wear=.6, weartint=(156, 102, 62), grain=.1, scale=.12),
    blanket=material('couverture', (138, 113, 91), 'blanket', .5, .95, wear=.3, weartint=(168, 142, 116), grain=.09, scale=.3), glove=material('mitaine', (66, 55, 52), None, 1, .85, wear=.5, weartint=(104, 90, 84)),
    brass=material('laiton', (196, 146, 84), None, 1, .35, wear=.5, weartint=(238, 200, 140), metal=.55, grain=.03), steel=material('acier', (74, 72, 74), None, 1, .38, wear=.8, weartint=(140, 138, 138), metal=.6), wood=material('bois', (134, 78, 44), None, 1, .45, wear=.5, weartint=(178, 112, 66), grain=.16, scale=.07))

# ================================================================= TETE
def face_bump(x, z):
    g = lambda c, s: math.exp(-(c / s) ** 2)
    a = np.interp(z, [508, 510.5, 512.5, 516, 520, 524, 531, 537], [0, 2.2, 7.6, 8.4, 6.2, 4.4, 1.8, 0]); s = np.interp(z, [510, 513, 517, 524, 531], [5.2, 4.9, 4.0, 3.2, 3.0])
    d = a * g(x, s) + 2.6 * (g(x - 5.0, 2.3) + g(x + 5.0, 2.3)) * g(z - 513.6, 2.3)
    for q in (-1, 1): d += -3.4 * g(x - q * 13, 7.5) * g(z - 531, 4.6) + 2.3 * g(x - q * 13.2, 6) * g(z - 530.4, 3.4) + 1.3 * g(x - q * 13, 9) * g(z - 538, 2.6) + 1.6 * g(x - q * 17, 7) * g(z - 518, 7)
    lip = g(x, 8.2); d += 2.0 * lip * g(z - 507.0, 1.7) + 2.5 * g(x, 7) * g(z - 502.4, 2.0) - 1.6 * g(x, 9.5) * g(z - 504.7, .8) - .8 * g(x, 1.4) * g(z - 509.5, 1.5) + 1.6 * g(x, 6.5) * g(z - 493.8, 3.4) - .8 * g(x, 9) * g(z - 498.8, 1.6)
    return d
zz = [488.6, 490, 493, 496, 500, 505, 511, 517, 523, 531, 540, 550, 560, 569, 575, 578.5]
fr = [-40, -43.5, -46, -47, -47.3, -48.4, -48.4, -48, -48, -48.6, -49.8, -49, -45, -36, -24, -4]
bk = [-34, -26, -18, -11, -2, 6, 16, 26, 32, 36, 38, 37, 32, 22, 10, 0]
wd = [2.5, 8.5, 13, 16.3, 19.6, 22.8, 25.2, 27, 28, 28.8, 29.3, 28.8, 25.5, 18.5, 11, 1.5]
R = smooth(list(zip(zz, fr, bk, wd)), 130); P = []
for z, f, b, w in R:
    c = min(-6, (f + b) / 2) if z < 520 else (f + b) / 2; c = c if z < 520 else (f + b) / 2; ring = []
    for t in np.linspace(0, 2 * math.pi, 176, endpoint=False):
        s, k = math.sin(t), math.cos(t); e = 2.25
        x = math.copysign(abs(s) ** (2 / e), s) * w; y = c - math.copysign(abs(k) ** (2 / e), k) * ((c - f) if k > 0 else (b - c))
        if k > 0: y -= face_bump(x, z) * min(1, k * 2.2)
        ring.append((x, y, z))
    P.append(ring)
head = grid('Tete', P, M['skin'])
loft('Cou', [(440, 0, 19, 0, 18), (462, 0, 17, -1, 17), (480, 0, 16.6, -3, 16.5), (494, 0, 17, -5, 17), (504, 0, 15, -9, 14)], M['limb'], 24, 40)
for q in (-1, 1):                                                   # oreilles
    M3 = Matrix.Translation((q * 29.0, -1, 522.5)) @ Matrix.Rotation(q * .38, 4, 'Z') @ Matrix.Rotation(-.16, 4, 'X')
    out = [M3 @ Vector((q * a, b, c)) for a, b, c in [(0, -4, -10), (1.5, 0, -11.5), (2.6, 4, -7), (4, 7.5, 1), (4.6, 7, 8), (4, 2, 11.5), (2.6, -4, 9), (1.4, -5.5, 3), (.8, -3.5, -2)]]
    tube(f'Oreille_bord{q}', [(*p, r) for p, r in zip(out, (2, 2.8, 2.4, 2.2, 2.3, 2.3, 2.1, 1.7, 1.2))], M['limb'], 40, 10)
    box(f'Oreille{q}', M3 @ Vector((q * .6, 1, 0)), (4, 13, 19), M['limb'], M3.to_3x3().to_4x4(), 2, 4)

# ================================================================= CHEVEUX
def hairline(a):                                                    # a : angle depuis la face, en degrés
    return np.interp(abs(a), [0, 10, 30, 48, 62, 76, 90, 108, 130, 180], [547, 549, 552, 547, 536, 524, 532, 517, 503, 498])
CX = np.array([0, 0, 541.0]); RAD = (35, 45, 41)
def skull(a, h, lift=0):
    """Point sur la coiffe : a en degrés, h de 0 (ligne d'implantation) à 1 (sommet)."""
    ra = math.radians(a); z0 = hairline(a); el0 = math.asin(max(-.97, min(.97, (z0 - 541) / 41))); el = el0 + (math.pi / 2 - el0) * h
    d = np.array([math.sin(ra) * math.cos(el), -math.cos(ra) * math.cos(el), math.sin(el)]); return CX + d * (np.array(RAD) + lift)
A = np.linspace(-180, 180, 120, endpoint=False)
P = [[skull(a, h, -5 if i == 0 else .4) for a in A] for i, h in enumerate(np.concatenate([[0, .012], np.linspace(.04, .985, 30)]))]
grid('Coiffe', P, M['cap'])
BUN = np.array([0, 45, 567.0]); base = np.array([0, 24, 573.0])
def onskull(p, lift):
    d = (np.array(p) - CX) / np.array(RAD); return CX + d / max(np.linalg.norm(d), .2) * (np.array(RAD) + lift)
def lock(name, ctrl, r, lift):
    """Mèche plaquée sur le crâne, passant par des points (angle, hauteur), jusqu'au chignon."""
    c = [skull(a, h) for a, h in ctrl] + [base + np.array([0, 2, 0])]; S = smooth([tuple(p) for p in c], 11); pts = []
    for i, p in enumerate(S):
        t = i / 10; q = onskull(p, lift * min(1, t * 5) * (1 + .5 * math.sin(math.pi * t)) - 2.4 * (1 - min(1, t * 6))); pts.append((*q, r * np.interp(t, [0, .1, .35, .7, 1], [.22, .7, 1.12, 1.0, .5])))
    tube(name, pts, M['hair'], 44, 22, up=tuple(np.array(pts[1][:3]) - CX), flat=.55, ripple=.07)
u_ = random.uniform; n = 0
for q in (-1, 1):
    for i in range(9):                                              # devant : raie au milieu, balayé vers les tempes puis l'arrière
        f = i / 8; lock(f'Meche_av{q}{i}', [(q * (2 + 4 * f), .01 + .62 * f), (q * (20 + 6 * f + u_(-2, 2)), .015 + .55 * f), (q * (46 + 10 * f), .06 + .52 * f + u_(-.02, .02)), (q * (84 + 8 * f + u_(-5, 5)), .20 + .46 * f)], u_(5.6, 7), u_(.6, 2.6))
    for i in range(11):                                             # tempes et côtés
        a = 40 + i * 9 + u_(-2, 2); lock(f'Meche_co{q}{i}', [(q * a, 0), (q * (a + 14 + u_(-3, 3)), .12), (q * (a + 30 + u_(-6, 6)) if a < 120 else q * (a + 12), .38)], u_(5.4, 7.2), u_(.2, 2))
    for i in range(7):                                              # mèches fines par-dessus
        a = u_(8, 120); lock(f'Meche_fi{q}{i}', [(q * a, u_(.1, .3)), (q * (a + u_(14, 30)), u_(.2, .42)), (q * (a + u_(30, 50)), u_(.4, .6))], u_(2.4, 3.6), u_(2.6, 4))
for i in range(5): a = (i - 2) * 5; lock(f'Meche_ra{i}', [(a, 0), (a * 1.5, .2), (a * 2.2, .5)], 5.2, u_(-.6, .2))
for i, a in enumerate(np.linspace(128, 232, 10)): lock(f'Meche_nu{i}', [(a + u_(-2, 2) - (360 if a > 180 else 0), 0), (a + u_(-5, 5) - (360 if a > 180 else 0), .25), (a + u_(-5, 5) - (360 if a > 180 else 0), .5)], u_(5.6, 7.4), u_(.2, 2))
ball = [(BUN[2] + 24 * math.sin(t), 0, max(1, 25 * math.cos(t)), BUN[1], max(1, 23 * math.cos(t))) for t in np.linspace(-1.5, 1.5, 14)]
loft('Chignon', ball, M['cap'], 26, 36, 2)
for i in range(26):                                                 # torsades du chignon
    ax = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized(); u = ax.orthogonal().normalized(); u.rotate(Matrix.Rotation(random.uniform(0, 6.28), 3, ax)); v = ax.cross(u); pts = []
    span = random.uniform(1.9, 3.4); rr = random.uniform(22, 26.5); tw = random.uniform(-.5, .5); th = random.uniform(5.4, 8.6)
    for t in np.linspace(0, 1, 9):
        g = span * t; d = (u * math.cos(g) + v * math.sin(g) + ax * (tw * math.sin(math.pi * t) + .25)).normalized()
        pts.append((*(BUN + np.array(d) * rr * np.array([1.08, 1, 1.02])), th * np.interp(t, [0, .2, .5, .8, 1], [.35, .9, 1.1, .9, .3])))
    tube(f'Torsade{i}', pts, M['hair'], 36, 20, up=tuple(Vector(pts[0][:3]) - Vector(BUN)), flat=.7, ripple=.07)
def curl(name, keys, r, wave=0, turns=2.5, ph=0):
    S = smooth(keys, 44); T, N, B = frames(S); pts = []
    for i, p in enumerate(S):
        t = i / 43; k = wave * min(1, t * 2.5); g = ph + turns * 2 * math.pi * t; pts.append((*(p + N[i] * k * math.sin(g) + B[i] * k * math.cos(g)), r * np.interp(t, [0, .15, .6, 1], [.25, 1, .8, .12])))
    tube(name, pts, M['hair'], 88, 8)
fx = lambda c: (c - 375) / 4.84; fz = lambda c: 489.25 + (553 - c) / 4.84     # gros plan de face -> modèle
for i, (pts, r, w) in enumerate([
    ([(372, 226, -50), (330, 222, -51), (300, 250, -51), (285, 290, -50), (262, 315, -47)], 2.6, .8), ([(300, 215, -48), (262, 290, -47), (228, 350, -42), (240, 420, -42), (212, 480, -39), (250, 540, -38), (232, 575, -36)], 2.7, .6),
    ([(236, 290, -22), (196, 385, -29), (150, 420, -30), (185, 480, -31), (160, 545, -30)], 2.0, 1), ([(388, 226, -50), (440, 222, -50), (470, 260, -49), (480, 300, -46), (505, 330, -43)], 2.6, .8),
    ([(455, 215, -47), (500, 290, -45), (527, 350, -41), (508, 420, -42), (545, 500, -38), (520, 560, -36)], 2.6, .6), ([(514, 290, -22), (576, 385, -28), (555, 465, -30)], 1.9, 1),
    ([(225, 245, -6), (150, 270, -14), (112, 310, -14), (128, 362, -12)], 1.9, 1), ([(232, 180, 8), (150, 190, 2), (128, 250, 0)], 1.7, 1), ([(522, 235, -6), (575, 280, -12), (560, 310, -12)], 1.7, 1),
    ([(262, 92, 44), (205, 78, 40), (170, 100, 36), (155, 138, 34)], 1.6, 1), ([(465, 90, 44), (492, 72, 40), (510, 100, 38), (490, 135, 36)], 1.6, 1)]):
    curl(f'Boucle{i}', [(fx(a), y, fz(b)) for a, b, y in pts], r, w, 1.6, i)
for i, k in enumerate([[(4, 44, 540), (8, 53, 530), (2, 50, 518), (6, 58, 508)], [(-6, 42, 535), (-10, 50, 524), (-4, 47, 512)], [(20, 60, 582), (30, 66, 576), (30, 62, 562)], [(-20, 62, 585), (-28, 70, 574), (-24, 68, 560)], [(0, 66, 588), (4, 76, 578), (0, 74, 560)], [(-8, 30, 592), (-14, 36, 600), (0, 44, 598)], [(12, 62, 546), (16, 72, 540), (8, 74, 548)]]):
    curl(f'Frisottis{i}', k, 1.5, 1.4, 1.5, i)

# ================================================================= VETEMENTS
def cloth(p): return 1.5 * fbm(p, 26, 26, 13, 3) + 1.0 * fbm(p, 12, 12, 9, 8)
TK = [(474, 0, 34, 0, 26), (470, 0, 42, 0, 28), (458, 0, 55, 1, 32), (446, 0, 60, 1, 35), (428, 0, 58, 1, 37), (405, 0, 55, 0, 38), (375, 0, 52, -3, 40), (347, 0, 50, -5, 40), (335, 0, 52, -5, 41), (318, 0, 57, -5, 44), (300, 0, 63, -5, 47), (284, 0, 69, -5, 50), (270, 0, 74, -5, 53)]
def cut_front(o, inside):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < 0 and inside(*f.calc_center_median().to_tuple())], context='FACES'); bm.to_mesh(o.data); bm.free()
def fold_torso(p): return cloth(p) * (1.0 if p[2] < 440 else .4) + (1.6 * math.sin(math.atan2(p[0], -p[1]) * 9 + p[2] * .03) * np.interp(p[2], [270, 335], [1, 0]) if p[2] < 335 else 0)
jacket = loft('Veste', TK, M['jacket'], 150, 200, 2.3, fold_torso, (False, False)); torso = bvh(jacket)
bpy.data.objects.remove(jacket)                                      # la veste portée est ouverte devant, avec des bords nets
rows = []
for z, cx, a_, cy, b_ in smooth(TK, 170):
    x, y = section(1600, a_, b_, 2.3); x = np.roll(cx + x, -1200); y = np.roll(cy + y, -1200)   # départ : milieu du devant, puis côté gauche
    h = float(np.interp(z, [270, 338, 341, 448, 456], [33, 1.5, 7.5, 7.5, .3])); mid = float(np.interp(z, [338, 341], [1, 5])); hf = len(x) // 4
    i0 = int(np.argmin(np.abs(x[:hf] - (mid + h)))); i1 = 1600 - hf + int(np.argmin(np.abs(x[-hf:] - (mid - h)))); ii = np.linspace(i0, i1, 200).astype(int); ring = []
    for i in ii:
        p = np.array((x[i], y[i], z)); d = p - (cx, cy, z); ring.append(p + d / np.linalg.norm(d) * fold_torso(p))
    rows.append(ring)
jacket = grid('Veste', rows, M['jacket'], False)
s = jacket.modifiers.new('e', 'SOLIDIFY'); s.thickness = 4.5; s.offset = -1; b = jacket.modifiers.new('b', 'BEVEL'); b.width = 1.2; b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = 1.0; apply(jacket)
loft('Chemise', [(z, cx, a - 5, cy, b - 5) for z, cx, a, cy, b in TK if z > 296], M['shirt'], 70, 80, 2.3, lambda p: .7 * cloth(p))
def on_front(x, z, off=0):
    k = x                                                           # au-delà du bord : on revient vers l'axe
    while hit(torso, k, z)[0] is None: k *= .97
    q, n = hit(torso, k, z); return q + n * off, n
def seam(name, pts, mat, r=.9, off=.4):                             # piqûre / ourlet en relief
    q = [on_front(x, z, off)[0] for x, z in pts]; tube(name, [(*p, r) for p in q], mat, len(pts) * 8, 6)
seam('Ourlet_v1', [(-32.5, 274), (-22, 294), (-11, 316), (-2, 335)], M['jacket'], 2.4); seam('Ourlet_v2', [(34.5, 274), (24, 294), (13, 316), (4, 335)], M['jacket'], 2.4)
for x in (-4, 14): seam(f'Ourlet_h{x}', [(x, 344), (x, 370), (x, 400), (x, 430)], M['jacket'], 1.8)
t = np.linspace(0, 2 * math.pi, 100)
def girdle(name, z, w, th, mat, off=1, slope=0, a0=0, a1=2 * math.pi, n=120):
    pts = []
    for g in np.linspace(a0, a1, 72, endpoint=abs(a1 - a0 - 2 * math.pi) > .01):
        d = Vector((math.sin(g), -math.cos(g), 0)); zz_ = z + slope * d.x * 55; q, nn, _, _ = torso.ray_cast(Vector((0, -4, zz_)) + d * 200, -d); pts.append((q + d * off, d))
    return ribbon(name, [tuple(p) for p, _ in pts], [tuple(d) for _, d in pts], w, th, mat, abs(a1 - a0 - 2 * math.pi) < .01, n)
girdle('Ourlet_bas', 273, 5, 2.2, M['jacket'], 0, 0, .55, 2 * math.pi - .55)
girdle('Ceinture', 346, 11, 3, M['leather'], .8); girdle('Cartouchiere', 321, 11, 3.2, M['strap'], 1.4, .10)
q, n = on_front(6, 346, 4.8); buckle('Boucle_ceinture', q, 13, 14, M['brass'], basis(n), 1.5)
q, n = on_front(-32, 343, 5); box('Passant', q, (9, 3.4, 20), M['strap'], basis(n), 1.4)
for i in range(6):                                                  # cartouches
    x = -62 + i * 8.0; q, nn = on_front(max(x, -60), 314 + i * 1.2, 6.5); R = basis(nn); box(f'Loge{i}', q, (7.6, 9, 17), M['strap'], R, 2.2, 4)
    tube(f'Cartouche{i}', [(*(q + Vector((0, 0, a))), r) for a, r in ((2, 2.7), (12.4, 2.7), (12.6, 3.1), (14, 3.1))], M['brass'], 14, 14)
def pouch(name, c, d, nrm, mat, rz=0, clasp=True):
    R = basis(nrm); cv = Vector(c); box(name, cv, d, mat, R, 3.2, 4); up = R @ Vector((0, 0, 1)); f = R @ Vector((0, -1, 0))
    box(name + '_rabat', cv + up * d[2] * .24 + f * 1.4, (d[0] + 2.4, d[1] + 1.6, d[2] * .55), mat, R, 3, 4)
    if clasp: box(name + '_bouton', cv + up * d[2] * .06 + f * (d[1] / 2 + 2.6), (4, 2, 4.4), M['brass'], R, .9, 3)
pouch('Poche_c1', (63, -8, 325), (21, 12, 30), (1, -.12, 0), M['leather']); pouch('Poche_c2', (52, 33, 312), (17, 13, 36), (.85, .6, 0), M['leather']); pouch('Poche_c3', (-55, 33, 314), (18, 13, 32), (-.85, .6, 0), M['leather'])
P_, N_ = cling(torso, [(43, -60, 340), (45, -62, 325), (49, -62, 312), (52, -62, 300)], 3.5); ribbon('Langue', P_, N_, 11, 3, M['strap'], n=26, taper=([0, .8, 1], [1, 1, .3]))
# croix de sangles
def strap_front(name, xz, w, mat, off=1.5, th=2.6):
    q = [on_front(x, z, off) for x, z in xz]; ribbon(name, [tuple(a) for a, _ in q], [tuple(n) for _, n in q], w, th, mat, n=50)
L1 = [(-46 + 7.6 * i, 352 + 9.3 * i) for i in range(11)]; L2 = [(-34 + 7 * i, 446 - 7.6 * i) for i in range(16)]
strap_front('Baudrier_a', L1, 11, M['strap'], 1.4); strap_front('Baudrier_b', L2, 12, M['strap'], 3.6)
q, n = on_front(-9.5, 399, 6); buckle('Boucle_baudrier', q, 15, 16, M['brass'], basis(n) @ Matrix.Rotation(-.88, 4, 'Y'), 1.5)

# manches, avant-bras, mains
import mains; importlib.reload(mains)
MAIN = mains.paire('tireuse')
def arm(q):
    s = lambda pts: [(q * x, y, z, r) for x, y, z, r in pts]
    ax = Vector((q * .55, 0, -.83))
    def fs(p):
        k = 1.4 * fbm(p, 20, 20, 9, 5 + q); 
        for c, w, a in (((q * 78, 0, 402), 3.4, 1.8), ((q * 86, 0, 388), 3.6, 2.6), ((q * 93, 0, 376), 3, 2.2)): k += ridge((p[0], 0, p[2] + .35 * p[1]), c, tuple(ax), w, a)
        return k
    tube(f'Manche{q}', s([(44, 3, 452, 16), (55, 5, 444, 24), (66, 8, 424, 25), (78, 11, 402, 23.5), (90, 14, 382, 23.5), (99, 16, 368, 23)]), M['jacket'], 90, 56, up=(0, 1, 0), fold=fs)
    for i, (d, r) in enumerate(((0, 24.4), (6, 25.2), (12, 24.2))):    # revers roulé
        c = Vector((q * 97, 16, 370)) + ax * d; u = Vector((0, 1, 0)); v = ax.cross(u); K = [(*(c + u * math.cos(g) * r * .98 + v * math.sin(g) * r), 4.6 + .5 * math.sin(g * 3 + i)) for g in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
        tube(f'Revers{q}{i}', K, M['cuff'], 60, 12, closed=True)
    c = Vector((q * 97, 16, 370)); tube(f'Revers{q}', [(*(c + ax * d), r) for d, r in ((-5, 23), (0, 27.5), (7, 28), (13, 27.2), (17, 24), (16, 15))], M['cuff'], 30, 48, up=(0, 1, 0), fold=lambda p: 1.0 * fbm(p, 14, 14, 10, 2))
    tube(f'Avant_bras{q}', s([(96, 16, 372, 15), (108, 16, 352, 15), (118, 15, 337, 14), (128, 14, 322, 11.4), (133.5, 13.4, 313, 9.6)]), M['limb'], 40, 32, up=(0, 1, 0))
    H = MAIN[q]; J = H.J['pouce']                                    # mitaine : paume et première phalange gantées, bout des doigts nu
    gant = H.paume(1.0, -7) + [H.doigt(d, -.10, .40, 1.0) for d in mains.DOIGTS] + [H.pouce(1.55, 1.0)]
    for d in mains.DOIGTS: a, c = H.J[d][0], H.J[d][3]; x = (c - a).normalized(); y = x.orthogonal().normalized(); z = x.cross(y); gant.append(tube('t', [(*(a.lerp(c, .385) + (y * math.cos(g) + z * math.sin(g)) * (H.R[d] * .95 + .9)), .75) for g in np.linspace(0, 2 * math.pi, 14, endpoint=False)], None, 30, 8, closed=True))
    fuse(f'Mitaine{q}', gant, M['glove'], .62, 6)
    c = Vector((q * 135.6, 13, 310)); d = Vector((q * .5, 0, -.86)); tube(f'Poignet{q}', [(*(c + d * a), r) for a, r in ((-5, 11.4), (-4, 13), (4, 13.2), (5.4, 11.6))], M['glove'], 20, 32, up=(1, 0, 0), flat=.88, e=2.2)
    fuse(f'Doigts{q}', [H.doigt(d, .34) for d in mains.DOIGTS] + [H.pouce(3, 0, 1.36)], M['limb'], .55, 3); H.ongles(M['ongle'])
for q in (-1, 1): arm(q)

# pantalon
LEG = [(312, 24, 24, -5, 30), (290, 27, 28, -6, 34), (268, 34, 35, -7, 37.5), (250, 39, 36, -7, 36), (235, 43, 33.5, -7, 34.5), (215, 46.5, 31.5, -6, 33), (195, 47.5, 28.5, -3, 32), (175, 51, 28.5, 3, 32.5), (158, 54, 30.5, 8, 34), (140, 58, 31.5, 11, 32), (118, 62, 32, 11, 34), (104, 63, 29, 11, 31), (94, 64, 25, 10, 28), (88, 66, 26, 10, 28), (80, 67.5, 22, 9, 25), (70, 68, 17, 8, 21)]
def leg(q):
    def fl(p):
        amp = np.interp(p[2], [80, 110, 190, 230, 300], [1.6, 2.2, 2.2, 1.0, .5]); k = amp * (1.1 * fbm(p, 40, 40, 18, 11 + q) + .4 * fbm(p, 18, 18, 11, 4 + q))
        for z, s_, a in ((186, .35, 2.6), (170, -.3, 2.4), (150, .25, 2.2), (128, -.35, 2.2), (103, .3, 2.0), (92, -.12, 2.2)): k += a * math.exp(-((p[2] - z - s_ * (p[0] * q - 55) - .12 * p[1]) / 5.0) ** 2) * (.5 + .5 * math.sin(p[0] * .09 + z))
        return k
    loft(f'Pantalon{q}', [(z, q * x, a, y, b) for z, x, a, y, b in LEG], M['trousers'], 150, 96, 2.25, fl)
    tube(f'Couture{q}', [(q * (x + a * 1.0), y + 4, z, 1.1) for z, x, a, y, b in LEG[4:13]], M['trousers'], 60, 6)
    n = (q * .93, -.36, .06); c = Vector((q * 74, -13, 231)); R = basis(n); w = 40; box(f'Poche_j{q}', c, (w, 9, 56), M['trousers'], R, 4, 4); f = R @ Vector((0, -1, 0)); box(f'Poche_j_rabat{q}', c + Vector((0, 0, 20)) + f * 2, (w + 3, 11.5, 19), M['trousers'], R, 3.4, 4)
    box(f'Poche_j_pli{q}', c + Vector((0, 0, -9)) + f * 3.6, (9, 6.4, 36), M['trousers'], R, 1.6, 3); box(f'Poche_j_bouton{q}', c + Vector((0, 0, 15)) + f * 8.0, (4.4, 2, 4.4), M['strap'], R, 1, 3)
for q in (-1, 1): leg(q)
K = [(45 + 33.4 * math.sin(g), -7 - 36 * math.cos(g), 227) for g in np.linspace(0, 2 * math.pi, 24, endpoint=False)]; NN = [(math.sin(g), -math.cos(g), 0) for g in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
ribbon('Sangle_cuisse', K, NN, 10, 3, M['strap'], True, 80); box('Sangle_cuisse_boucle', (52, -45, 227), (5, 5, 14), M['strap'], (0, 0, .2), 1.5)

# bottes
def boot(q):
    ang = q * .20; O = Matrix.Translation((q * 69, 9, 0)) @ Matrix.Rotation(ang, 4, 'Z'); T = lambda x, y, z: tuple(O @ Vector((x, y, z)))
    shaft = []; 
    for z, a, cy, b in ((84, 19, 0, 24), (72, 19, 0, 24.5), (60, 19.5, -1, 25), (46, 20.5, -4, 27), (30, 22, -8, 31), (14, 22, -10, 33)):
        x, y = section(48, a, b, 2.3); shaft.append([T(u, v + cy, z) for u, v in zip(x, y)])
    top = []
    for y, a, h in ((24, 14, 28), (18, 20, 36), (5, 21.5, 44), (-12, 22, 46), (-26, 22.5, 40), (-40, 23.6, 33), (-54, 24.4, 29), (-66, 22, 25), (-74, 15, 19), (-77, 6, 12)):
        x, z = section(40, a, h * .5, 2.6); top.append([T(u, y, 11 + h * .5 + v) for u, v in zip(x, z)])
    fuse(f'Botte{q}', [grid('t', smooth_rows(shaft, 26), None), grid('t', smooth_rows(top, 40), None)], M['boots'], 1.6, 8)
    out = []
    for g in np.linspace(0, 2 * math.pi, 120, endpoint=False):
        s_, c_ = math.sin(g), math.cos(g); y = -26 - 53 * c_; w = np.interp(y, [-79, -55, -30, 0, 27], [25, 26.8, 23.5, 21.5, 20.5]); out.append((math.copysign(abs(s_) ** .72, s_) * w, -26 - 53 * math.copysign(abs(c_) ** .86, c_)))
    rows = []
    for z, k in ((0, .93), (1, .97), (9, .985), (9.5, 1.0), (13, 1.03), (16, 1.02), (17, .97), (17, .8)): rows.append([T(x * k, -26 + (y + 26) * k, z) for x, y in out])
    so = grid(f'Semelle{q}', rows, M['sole'])
    for i in range(18):                                             # crampons répartis sur le contour
        j = int((i + .5) * 120 / 18); x, y = out[j]; x2, y2 = out[(j + 2) % 120]; box(f'Crampon{q}{i}', O @ Vector((x * .9, -26 + (y + 26) * .93, 5.2)), (9.5, 7, 10.6), M['sole'], (0, 0, ang + math.atan2(y2 - y, x2 - x)), 1.4, 2)
    tube(f'Trepointe{q}', [(*T(x * 1.0, -26 + (y + 26) * 1.0, 16.6), 1.5) for x, y in out[::6]], M['strap'], 90, 6, closed=True)
    x, y = section(40, 20, 25.2, 2.3); ribbon(f'Col_botte{q}', [T(u, v, 68) for u, v in zip(x, y)], [tuple(O.to_3x3() @ Vector((u / 20, v / 25, 0))) for u, v in zip(x, y)], 15, 4.4, M['boots'], True, 80)
    tr = bvh(C.objects[f'Botte{q}'])                                 # coutures de la botte
    for y, w_ in ((-50, 1.0), (14, 1.0)): 
        a, nn = cling(tr, [T(28 * math.sin(g), y + (6 if y < 0 else -4) * math.cos(g) , 16 + 34 * max(0, math.cos(g))) for g in np.linspace(-1.55, 1.55, 15)], .3); tube(f'Botte_couture{q}{y}', [(*p, 1.2) for p in a], M['strap'], 60, 6)
    box(f'Languette{q}', O @ Vector((0, -26, 81)), (25, 7, 26), M['boots'], (0.16, 0, ang), 4.5, 4); arch = lambda t: (np.interp(t, [0, 1], [-28, -47]), np.interp(t, [0, 1], [70, 41]))
    for i in range(5):                                               # lacets
        y0, z0 = arch(i / 5 + .02); y1, z1 = arch((i + 1) / 5 + .02)
        for e in (-1, 1): tube(f'Lacet{q}{i}{e}', [(*T(-e * 10, y0 + 2, z0), 1.4), (*T(-e * 3, y0 - 3.6, (z0 * 2 + z1) / 3), 1.6), (*T(e * 3, y1 - 3.4, (z0 + 2 * z1) / 3), 1.6), (*T(e * 10, y1 + 2, z1), 1.4)], M['lace'], 16, 8); box(f'Oeillet{q}{i}{e}', O @ Vector((e * 11, y0 + 2.5, z0)), (3.4, 3, 3.4), M['brass'], (.5, 0, ang), 1)
    for e in (-1, 1):
        tube(f'Noeud{q}{e}', [(*T(0, -33, 70), 1.5), (*T(e * 9, -35, 75), 1.6), (*T(e * 17, -33, 71), 1.6), (*T(e * 13, -36, 65), 1.6), (*T(0, -34, 69), 1.4)], M['lace'], 28, 8); tube(f'Bout{q}{e}', [(*T(0, -34, 70), 1.4), (*T(e * 7, -38, 63), 1.5), (*T(e * 11, -40, 54), 1.4)], M['lace'], 14, 8)
def smooth_rows(rows, n):
    R = np.array(rows); a, b, _ = R.shape; return smooth(R.reshape(a, -1), n).reshape(n, b, 3)
for q in (-1, 1): boot(q)

# ================================================================= ECHARPE
def wrap(name, c, rx, ry, tilt, r, flat, seed, wav=2.0, n=150):
    K = []
    for g in np.linspace(0, 2 * math.pi, 28, endpoint=False): x, y = math.sin(g) * rx, -math.cos(g) * ry; K.append((c[0] + x, c[1] + y, c[2] + tilt * y / ry + wav * math.sin(2 * g + seed), r * (1 + .10 * math.sin(3 * g + seed))))
    def f(p): g = math.atan2(p[0] - c[0], -(p[1] - c[1])); el = p[2] - c[2] - tilt * (p[1] - c[1]) / ry; return 1.5 * math.sin(el * .42 + 1.5 * math.sin(g * 2 + seed) + seed) + 1.6 * fbm(p, 20, 20, 9, seed)
    return tube(name, K, M['scarf'], n, 40, up=(0, 0, 1), flat=flat, fold=f, closed=True)
wrap('Echarpe_a', (0, -4, 482), 27, 30, 8, 11.5, 1.05, 1); wrap('Echarpe_b', (1, -4, 468), 34, 37, 9, 14, .95, 3); wrap('Echarpe_c', (-1, -7, 453), 35, 36, 17, 14, .9, 5, 3)
def tail(name, x0, x1, z0, z1, yk, wid0, seed, fr=True):
    n, m = 60, 60; P = []; 
    for i in range(n):
        t = i / (n - 1); z = z0 + (z1 - z0) * t; cx = x0 + (x1 - x0) * t; w = np.interp(t, [0, .15, 1], [wid0 * .5, wid0 * .95, wid0 * 1.22]); y = np.interp(t, *yk); row = []
        for j in range(m):
            g = 2 * math.pi * j / m; u = math.cos(g); th = 3.6 * math.sin(g) * (1 - abs(u) ** 6 * .5); row.append((cx + u * w / 2, y - th + 3.0 * math.sin(u * 7.5 + seed + t * 1.2) * np.interp(t, [0, .3, 1], [.5, 1, .9]) + .8 * noise.noise((u * 3, t * 7, seed)), z + 1.5 * math.sin(u * 3)))
        P.append(row)
    grid(name, P, M['scarf'])
    for k in range(17):
        u = -1 + 2 * k / 16; w = wid0 * 1.22; x = x1 + u * w / 2 * .97; y = yk[1][-1] + 3 * math.sin(u * 7.5 + seed + 1.2); L = random.uniform(9, 15); dx = random.uniform(-2, 2)
        tube(f'{name}_frange{k}', [(x, y, z1 + 3 + 1.5 * math.sin(u * 3), 1.5), (x + dx * .4, y - 1, z1 - L * .5, 1.25), (x + dx, y, z1 - L, .3)], M['scarf'], 10, 6)
tail('Pan_b', 36, 43, 420, 350, ([0, .5, 1], [-46, -55, -54]), 21, 2.0); tail('Pan_a', 28, 38, 458, 382, ([0, .2, .6, 1], [-36, -55, -61, -66]), 34, .4)

# ================================================================= SAC
box('Sac', (0, 62, 372), (106, 54, 104), M['pack'], bevel=13, seg=6, shape=lambda v: (v.x * (1 - .07 * (v.z + .5)), v.y * (1 - .18 * (v.z + .5)) , v.z)); 
sac = bvh(C.objects['Sac'])
box('Sac_poche', (0, 88, 348), (92, 15, 46), M['pack'], bevel=5, seg=4); box('Sac_rabat', (0, 85, 397), (100, 16, 50), M['pack'], (.10, 0, 0), 6, 5); box('Sac_dessus', (0, 66, 421), (98, 44, 13), M['pack'], (.02, 0, 0), 6, 5)
for q in (-1, 1):
    pouch(f'Sac_cote{q}', (q * 58, 65, 366), (42, 17, 56), (q, .05, 0), M['pack']); x = q * 29
    ribbon(f'Sac_sangle{q}', [(x, 91, 420), (x, 95, 406), (x, 97, 390), (x, 98, 372), (x, 98, 350), (x, 97, 326)], [(0, 1, .3), (0, 1, .1), (0, 1, 0), (0, 1, 0), (0, 1, 0), (0, 1, 0)], 11, 3, M['strap'], n=40, taper=([0, .9, 1], [1, 1, .35]))
    buckle(f'Sac_boucle{q}', (x, 102, 370), 15, 16, M['brass'], (0, 0, math.pi), 1.5); box(f'Sac_passant{q}', (x, 100, 357), (14, 5, 4.5), M['strap'], bevel=1.4)
    K = [(x + 0.0, 77 + 27.8 * math.cos(g), 445 + 27.8 * math.sin(g)) for g in np.linspace(-1.35, 4.2, 18)]; ribbon(f'Rouleau_sangle{q}', K, [(0, math.cos(g), math.sin(g)) for g in np.linspace(-1.35, 4.2, 18)], 13, 2.8, M['strap'], n=60)
    buckle(f'Rouleau_boucle{q}', (x, 108.4, 436), 15, 14, M['brass'], (0.3, 0, math.pi), 1.4)
def rf(p): return 1.0 * fbm(p, 20, 16, 16, 6)
tube('Couverture', [(-70, 77, 445, 25), (-69, 77, 445, 27.5), (-40, 77, 445, 28), (0, 77, 445, 28), (40, 77, 445, 28), (69, 77, 445, 27.5), (70, 77, 445, 25)], M['blanket'], 90, 64, up=(0, 0, 1), fold=rf)
for q in (-1, 1):                                                   # spirale des extrémités
    K = [(q * 70.5, 77 + (4 + 22.4 * k) * math.cos(k * 17 + 1), 445 + (4 + 22.0 * k) * math.sin(k * 17 + 1), 3.9 * min(1, (1.001 - k) * 14)) for k in np.linspace(0, 1, 60)]; tube(f'Spirale{q}', K, M['blanket'], 190, 10, up=(1, 0, 0))
    x = q; P_, N_ = [], []
    for p in [(40, 40, 440), (41, 24, 462), (42, 6, 468), (44, -14, 460), (47, -40, 440), (49, -48, 415), (52, -45, 388), (57, -30, 368), (60, -5, 360), (60, 22, 362)]:
        a, nn = cling(torso, [(q * p[0], p[1], p[2])], 1.6); P_ += a; N_ += nn
    ribbon(f'Bretelle{q}', P_, N_, 12.5, 4.2, M['strap'], n=80); a, nn = cling(torso, [(q * 48.5, -46, 428)], 7); box(f'Bretelle_patte{q}', a[0], (15, 4, 24), M['strap'], basis(nn[0]), 1.6)

# ================================================================= FUSIL (à côté du personnage)
def rifle(o, k):
    p = lambda x, y, z: (o[0] + x * k, o[1] + y * k, o[2] + z * k); T = lambda n_, ks, mt, **a: tube(n_, [(*p(x, y, z), r * k) for x, y, z, r in ks], mt, **a)
    T('Fusil_canon', [(0, 0, 330, 5), (0, 0, 460, 4.6), (0, 0, 548, 4.4)], M['steel'], n=30, m=16); T('Fusil_guidon', [(0, 0, 545, 7), (0, 0, 556, 7)], M['steel'], n=6, m=16); box('Fusil_mire', p(-7, 0, 551), (9 * k, 3 * k, 11 * k), M['steel'], bevel=.8)
    rows = []
    for z, cx, a, b in ((0, 14, 33, 12), (6, 14, 33.5, 13), (60, 11, 29, 12.5), (110, 7, 22, 11.5), (138, 3, 14.5, 10.5), (160, 2, 13, 10.5), (178, 5, 17, 12), (215, 4, 17, 12.5), (290, 1, 14, 12), (380, 0, 12, 11), (455, 0, 10, 9.5), (462, 0, 8, 8)):
        x, y = section(32, a, b, 2.4); rows.append([p(cx + u, v, z) for u, v in zip(x, y)])
    grid('Fusil_bois', smooth_rows(rows, 70), M['wood']); box('Fusil_plaque', p(14, 0, -2), (68 * k, 25 * k, 7 * k), M['steel'], bevel=1.4); box('Fusil_culasse', p(-9, 0, 245), (15 * k, 17 * k, 98 * k), M['steel'], bevel=2.4)
    T('Fusil_verrou', [(-12, 0, 215, 6), (-12, 0, 262, 6)], M['steel'], n=8, m=14); T('Fusil_levier', [(-12, 0, 218, 3), (-20, -8, 206, 3), (-26, -12, 192, 3.2)], M['steel'], n=14, m=10); box('Fusil_pommeau', p(-27, -13, 188), (11 * k, 11 * k, 11 * k), M['steel'], bevel=3.4, seg=4)
    T('Fusil_pontet', [(16, 0, 212, 2.4), (30, 0, 204, 2.4), (33, 0, 190, 2.4), (27, 0, 176, 2.4), (14, 0, 174, 2.4)], M['steel'], n=26, m=8); T('Fusil_detente', [(18, 0, 200, 2), (22, 0, 192, 1.8), (20, 0, 184, 1.4)], M['steel'], n=10, m=8)
    for z, a in ((372, 13.2), (456, 11)): box(f'Fusil_bague{z}', p(0, 0, z), (a * 2.1 * k, a * 1.95 * k, 9 * k), M['steel'], bevel=2.6, seg=4)
    box('Fusil_hausse', p(-13, 0, 318), (7 * k, 9 * k, 26 * k), M['steel'], bevel=1.4); pts = [(14, 0, 376), (26, 0, 350), (40, 0, 290), (60, 0, 200), (76, 0, 110), (74, 0, 70), (56, 0, 42), (44, 0, 38)]
    ribbon('Fusil_bretelle', [p(*a) for a in pts], [(.95, 0, .3)] * len(pts), 12 * k, 3 * k, M['strap'], n=70)
rifle((235, 0, 6), .66)
kit.COLL = C
print('objets', len(C.objects), 'triangles', sum(len(p.vertices) - 2 for o in C.objects for p in o.data.polygons))
