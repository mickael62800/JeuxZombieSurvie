"""Construit la Médecin dans la scène « Medecin ». Mêmes outils et mêmes unités que la Tireuse (Z = 618 - ligne)."""
import sys, importlib
HERE = 'E:/JeuxZombieSurvie/art/medecin'; OUTILS = 'E:/JeuxZombieSurvie/art/tireuse'
if OUTILS not in sys.path: sys.path.insert(0, OUTILS)
import kit; importlib.reload(kit)
from kit import *
kit.PL.update(dir='E:/JeuxZombieSurvie/art/medecin/textures', face=201.0, dos=799.5, profil=506.5, sol=618.0, visage=(2.343, 518, 892, 498.5, 333, 610))
random.seed(11)
sc = bpy.data.scenes.get('Medecin') or bpy.data.scenes.new('Medecin')
old = bpy.data.collections.get('Medecin_modele')
if old:
    for o in list(old.objects): bpy.data.objects.remove(o)
    bpy.data.collections.remove(old)
C = bpy.data.collections.new('Medecin_modele'); sc.collection.children.link(C); kit.COLL = C
if bpy.context.window: bpy.context.window.scene = sc

M = dict(
    skin=material('peau', (176, 117, 80), 'face', 1, .55, grain=.02, ombre=.4), limb=material('peau_membres', (178, 118, 81), None, 1, .55, grain=.03),
    ongle=material('ongle', (198, 140, 106), None, 1, .4, grain=.01),
    hair=material('cheveux', (40, 29, 26), None, 1, .62, wear=.35, weartint=(112, 82, 69), grain=.08, scale=.12, strie=(92, 66, 56)), cap=material('cheveux_fond', (32, 25, 23), None, 1, .7),
    coat=material('manteau', (66, 84, 84), 'manteau', .5, .88, wear=.45, weartint=(104, 126, 124), grain=.05), shirt=material('chemise', (206, 182, 154), None, 1, .85, wear=.25, weartint=(228, 208, 184), grain=.04),
    cuff=material('revers', (186, 160, 132), None, 1, .9, wear=.35, weartint=(214, 190, 162), grain=.05), band=material('bandeau', (200, 144, 134), 'bandeau', .2, .9, wear=.3, weartint=(226, 176, 166), grain=.05, scale=.4),
    trousers=material('pantalon', (88, 72, 61), 'pantalon', .5, .9, wear=.35, weartint=(112, 97, 86), grain=.06), hem=material('ourlet', (116, 98, 85), None, 1, .9, wear=.35, weartint=(144, 124, 108), grain=.06),
    boots=material('bottes', (104, 74, 56), 'bottes', .25, .7, wear=.7, weartint=(152, 108, 78)), sole=material('semelle', (84, 70, 61), None, 1, .9, wear=.5, weartint=(118, 100, 86)), lace=material('lacets', (150, 106, 68), None, 1, .8),
    strap=material('sangle', (114, 80, 56), None, 1, .6, wear=.6, weartint=(168, 122, 84), grain=.09, scale=.12), leather=material('cuir', (100, 71, 51), None, 1, .6, wear=.5, weartint=(150, 108, 76), grain=.1, scale=.1),
    canvas=material('toile', (178, 150, 118), 'toile', .25, .95, wear=.35, weartint=(208, 182, 150), grain=.08, scale=.5), cross=material('croix', (164, 56, 45), None, 1, .85, grain=.05), arm=material('brassard', (222, 200, 176), None, 1, .9, grain=.04),
    gauze=material('rouleau', (212, 192, 168), None, 1, .95, wear=.3, weartint=(234, 218, 198), grain=.04), glove=material('gant', (208, 164, 98), None, 1, .85, wear=.4, weartint=(232, 194, 132), grain=.06),
    rubber=material('caoutchouc', (88, 82, 80), None, 1, .5, wear=.4, weartint=(130, 122, 118)), metal=material('metal', (196, 190, 184), None, 1, .3, wear=.4, weartint=(228, 224, 218), metal=.35), brass=material('laiton', (188, 140, 84), None, 1, .35, wear=.5, weartint=(232, 194, 134), metal=.5, grain=.03))
TETE_Z = 9.25                                                       # la tête est construite aux cotes de la Tireuse puis relevée

# ================================================================= TETE
def face_bump(x, z):
    g = lambda c, s: math.exp(-(c / s) ** 2)
    a = np.interp(z, [508, 510.5, 512.5, 516, 520, 524, 531, 537], [0, 2.2, 7.6, 8.4, 6.2, 4.4, 1.8, 0]); s = np.interp(z, [510, 513, 517, 524, 531], [5.2, 4.9, 4.0, 3.2, 3.0])
    d = a * g(x, s * 1.12) + 3.0 * (g(x - 5.4, 2.5) + g(x + 5.4, 2.5)) * g(z - 513.4, 2.4)
    for q in (-1, 1): d += -3.4 * g(x - q * 13, 7.5) * g(z - 531, 4.6) + 2.3 * g(x - q * 13.2, 6) * g(z - 530.4, 3.4) + 1.3 * g(x - q * 13, 9) * g(z - 538, 2.6) + 1.6 * g(x - q * 17, 7) * g(z - 518, 7)
    lip = g(x, 8.2); d += 2.6 * lip * g(z - 507.2, 1.9) + 3.1 * g(x, 7.4) * g(z - 502.2, 2.2) - 1.6 * g(x, 9.5) * g(z - 504.7, .8) - .8 * g(x, 1.4) * g(z - 509.5, 1.5) + 1.6 * g(x, 6.5) * g(z - 493.8, 3.4) - .8 * g(x, 9) * g(z - 498.8, 1.6)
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
for q in (-1, 1):                                                   # oreilles
    M3 = Matrix.Translation((q * 29.0, -1, 522.5)) @ Matrix.Rotation(q * .38, 4, 'Z') @ Matrix.Rotation(-.16, 4, 'X')
    out = [M3 @ Vector((q * a, b, c)) for a, b, c in [(0, -4, -10), (1.5, 0, -11.5), (2.6, 4, -7), (4, 7.5, 1), (4.6, 7, 8), (4, 2, 11.5), (2.6, -4, 9), (1.4, -5.5, 3), (.8, -3.5, -2)]]
    tube(f'Oreille_bord{q}', [(*p, r) for p, r in zip(out, (2, 2.8, 2.4, 2.2, 2.3, 2.3, 2.1, 1.7, 1.2))], M['limb'], 40, 10)
    box(f'Oreille{q}', M3 @ Vector((q * .6, 1, 0)), (4, 13, 19), M['limb'], M3.to_3x3().to_4x4(), 2, 4)


# ================================================================= CHEVEUX
def hairline(a): return np.interp(abs(a), [0, 10, 30, 48, 62, 76, 90, 108, 130, 180], [556, 555, 549, 540, 531, 525, 531, 517, 505, 500])
CX = np.array([0, 0, 541.0]); RAD = (34.5, 45, 41)
def skull(a, h, lift=0):
    ra = math.radians(a); z0 = hairline(a); el0 = math.asin(max(-.97, min(.97, (z0 - 541) / 41))); el = el0 + (math.pi / 2 - el0) * h
    d = np.array([math.sin(ra) * math.cos(el), -math.cos(ra) * math.cos(el), math.sin(el)]); return CX + d * (np.array(RAD) + lift)
A = np.linspace(-180, 180, 120, endpoint=False)
coiffe = grid('Coiffe', [[skull(a, h, -5 if i == 0 else .4) for a in A] for i, h in enumerate(np.concatenate([[0, .012], np.linspace(.04, .985, 30)]))], M['cap'])
base = np.array([0, 37, 556.0]); PUFF = np.array([0, 47, 556.0]); PR = np.array([39, 32, 38.0])
def onskull(p, lift):
    d = (np.array(p) - CX) / np.array(RAD); return CX + d / max(np.linalg.norm(d), .2) * (np.array(RAD) + lift)
def lock(name, ctrl, r, lift, end=True):
    c = [skull(a, h) for a, h in ctrl] + ([base] if end else []); S = smooth([tuple(p) for p in c], 11); pts = []
    for i, p in enumerate(S):
        t = i / 10; q = onskull(p, lift * min(1, t * 5) * (1 + .4 * math.sin(math.pi * t)) - 2.4 * (1 - min(1, t * 6))); pts.append((*q, r * np.interp(t, [0, .1, .35, .7, 1], [.22, .7, 1.12, 1.0, .6 if end else .3])))
    tube(name, pts, M['hair'], 44, 22, up=tuple(np.array(pts[1][:3]) - CX), flat=.55, ripple=.07)
u_ = random.uniform
for q in (-1, 1):
    for i in range(9): f = i / 8; lock(f'Meche_av{q}{i}', [(q * (2 + 5 * f), .01 + .62 * f), (q * (24 + 6 * f + u_(-2, 2)), .02 + .55 * f), (q * (52 + 10 * f), .06 + .5 * f), (q * (92 + 8 * f + u_(-4, 4)), .16 + .4 * f)], u_(5.4, 6.6), u_(.4, 1.6))
    for i in range(11): a = 40 + i * 9 + u_(-2, 2); lock(f'Meche_co{q}{i}', [(q * a, 0), (q * (a + 14 + u_(-3, 3)), .10), (q * (a + 30 + u_(-6, 6)) if a < 120 else q * (a + 12), .3)], u_(5.4, 6.8), u_(.2, 1.4))
    for i in range(6): a = u_(20, 120); lock(f'Meche_fi{q}{i}', [(q * a, u_(.2, .35)), (q * (a + u_(14, 30)), u_(.25, .42)), (q * (a + u_(30, 50)), u_(.3, .5))], u_(2.4, 3.4), u_(2, 3))
for i in range(11): a = (i - 5) * 11 + u_(-2, 2); lock(f'Meche_av_c{i}', [(a, .40), (a * 1.1, .62), (a * 1.6, .86)], u_(7, 8.4), u_(.6, 1.8))
for i in range(5): a = (i - 2) * 5; lock(f'Meche_ra{i}', [(a, -.02), (a * 1.5, .2), (a * 2.2, .5)], 7.2, .3 - .3 * abs(i - 2))
for i, a in enumerate(np.linspace(128, 232, 10)): lock(f'Meche_nu{i}', [(a + u_(-2, 2) - (360 if a > 180 else 0), 0), (a + u_(-4, 4) - (360 if a > 180 else 0), .2), (a + u_(-4, 4) - (360 if a > 180 else 0), .4)], u_(5.6, 7), u_(.2, 1.4))
loft('Chignon', [(PUFF[2] + PR[2] * .9 * math.sin(t), 0, max(1, PR[0] * .9 * math.cos(t)), PUFF[1], max(1, PR[1] * .9 * math.cos(t))) for t in np.linspace(-1.5, 1.5, 14)], M['cap'], 26, 36, 2)
def sphere_dirs(n, ph=0):                                           # points régulièrement répartis sur la boule
    return [Vector((math.cos(i * 2.39996 + ph) * math.sqrt(1 - z * z), math.sin(i * 2.39996 + ph) * math.sqrt(1 - z * z), z)) for i in range(n) for z in [1 - (2 * i + 1) / n]]
def puff(d, k): d = Vector(d).normalized(); return PUFF + np.array(d) * PR * k
def tang(d): u = d.orthogonal().normalized(); u.rotate(Matrix.Rotation(u_(0, 6.28), 3, d)); return u, d.cross(u)
def hors_face(d): return d.y > -.72                                 # rien ne pousse vers le crâne
n = 0
for d in sphere_dirs(40):                                           # boucles enroulées, serrées les unes contre les autres
    if not hors_face(d): continue
    u, v = tang(d); s = random.choice((-1, 1)); rho = u_(.40, .54); turn = u_(1.0, 1.35); ph = u_(0, 6.28); pts = []; th = u_(8.2, 10.4)
    for t in np.linspace(0, 1, 15): a = ph + s * turn * 2 * math.pi * t; r = rho * (1 - .72 * t); pts.append((*puff(d + (u * math.cos(a) + v * math.sin(a)) * r, .93 + .15 * t + .03 * math.sin(a * 2)), th * np.interp(t, [0, .12, .5, .85, 1], [.3, .9, 1.05, .8, .35])))
    tube(f'Boucle_e{n}', pts, M['hair'], 46, 16, up=tuple(d), flat=.78, ripple=.11); n += 1
n = 0
for d in sphere_dirs(30, 1.3):                                      # mèches ondulées par-dessus
    if not hors_face(d): continue
    u, v = tang(d); span = u_(.8, 1.3); w = u_(.14, .22); k0 = u_(1.03, 1.10); th = u_(5.2, 7.2); ph = u_(0, 6); pts = []
    for t in np.linspace(0, 1, 15): g = (t - .5) * span; pts.append((*puff(d * math.cos(g) + u * math.sin(g) + v * w * math.sin(ph + t * 9.5), k0 + .05 * math.sin(math.pi * t)), th * np.interp(t, [0, .2, .6, 1], [.3, 1, 1, .2])))
    tube(f'Boucle_s{n}', pts, M['hair'], 48, 14, up=tuple(d), flat=.8, ripple=.11); n += 1
n = 0
for d in sphere_dirs(40, 2.1):                                      # anneaux qui dépassent de la silhouette
    if d.y < -.45 or d.z < -.55: continue
    u, _ = tang(d); r = u_(6, 9); c0 = Vector(puff(d, 1.04)); th = u_(2.2, 3.3); s = u_(1.15, 1.6)
    tube(f'Anneau{n}', [(*(c0 + d * (r * 1.15 * math.sin(g) + 1.5) + u * r * (1 - math.cos(g)) + d.cross(u) * 2.5 * math.sin(g * .5)), th * np.interp(g, [0, 1.2, 3.2, 5.2], [1.2, 1.1, .85, .25])) for g in np.linspace(-.2, math.pi * s, 12)], M['hair'], 34, 10); n += 1
def curl(name, keys, r, wave=0, turns=2.5, ph=0, n=44, prof=((0, .15, .6, 1), (.3, 1, .8, .12))):
    S = smooth(keys, n); T, N, B = frames(S); pts = []
    for i, p in enumerate(S): t = i / (n - 1); k = wave * min(1, t * 2.5); g = ph + turns * 2 * math.pi * t; pts.append((*(p + N[i] * k * math.sin(g) + B[i] * k * math.cos(g)), r * np.interp(t, *prof)))
    tube(name, pts, M['hair'], n * 2, 12, ripple=.05)
fx = lambda c: (c - 518) / 2.343; fz = lambda c: 489.25 + (892 - c) / 2.343          # gros plan de face -> cotes de tête
P1 = ((0, .1, .35, .55, .8, 1), (.35, 1, 1.05, .72, .5, .12))
for i, (pts, r, w) in enumerate([
    ([(516, 722, -45), (497, 731, -48), (474, 748, -46), (455, 766, -42), (441, 784, -41), (447, 802, -44), (455, 820, -46), (444, 840, -47), (451, 857, -48), (435, 874, -48), (443, 887, -47), (438, 897, -46)], 4.3, 1.8),
    ([(520, 722, -45), (542, 731, -47), (565, 750, -42), (583, 770, -34), (594, 792, -29), (587, 812, -28), (597, 834, -27), (582, 862, -28), (592, 880, -28), (580, 893, -28), (586, 903, -28)], 4.3, 1.8),
    ([(512, 726, -46), (490, 742, -47), (470, 764, -44), (458, 782, -40), (452, 800, -37), (460, 815, -36)], 3.4, .4), ([(524, 726, -46), (548, 742, -45), (570, 764, -39), (584, 786, -33), (580, 806, -31)], 3.4, .4),
    ([(452, 795, -24), (440, 812, -22), (430, 828, -21), (434, 846, -22), (444, 852, -22)], 1.7, .5), ([(585, 795, -20), (600, 815, -17), (606, 836, -16), (596, 850, -16), (600, 866, -16), (592, 868, -15)], 1.7, .5)]):
    curl(f'Boucle{i}', [(fx(a), y, fz(b)) for a, b, y in pts], r, w, 2, i, 44, P1 if i < 2 else ((0, .15, .6, 1), (.3, 1, .8, .12)))
for i, (x, y, z, L) in enumerate([(-12, 34, 524, 20), (2, 40, 522, 26), (14, 36, 524, 18), (-22, 50, 524, 18), (24, 54, 526, 20), (4, 62, 524, 24), (-10, 68, 530, 20)]):   # boucles pendantes sous le chignon
    curl(f'Frisottis{i}', [(x, y, z + 6), (x * 1.05, y + 1, z - L * .3), (x * 1.1, y + 2, z - L * .65), (x * 1.1, y + 1, z - L)], 3.0, 3.0, 1.7, i, 30)

# ---------------------------------------------------------------- bandeau
crane = bvh(head, coiffe, *[o for o in C.objects if o.name.startswith('Meche')]); BN = Vector((0, .74, .67)).normalized(); BC = Vector((0, -3.5, 538.5)) + BN * 3.5; BE = BN.cross(Vector((1, 0, 0))).normalized()
if BE.z < 0: BE = -BE
rows = []
for g in np.linspace(0, 2 * math.pi, 150, endpoint=False):          # l'anneau suit la tête ; plis dans le sens de la longueur
    d = (BE * math.cos(g) + Vector((1, 0, 0)) * math.sin(g)).normalized(); front = max(0, math.cos(g)) ** 6; w = 11.4 * (1 - .45 * front) * (1 - .12 * max(0, -math.cos(g))); ring = []
    for s in np.linspace(-1, 1, 26):
        o = BC + BN * s * w; q, _, _, _ = crane.ray_cast(o + d * 120, -d); q = q if q is not None and (q - o).dot(d) > 18 else o + d * 34
        ring.append((q - o).length)
    rows.append((d, w, ring))
L_ = np.array([r for _, _, r in rows]); E_ = np.max([np.roll(L_, k, 0) for k in range(-6, 7)], 0); E_ = np.max([np.pad(E_, ((0, 0), (4, 4)), 'edge')[:, k:k + 26] for k in range(9)], 0)
E_ = sum(np.roll(E_, k, 0) for k in range(-6, 7)) / 13; E_ = np.mean([np.pad(E_, ((0, 0), (3, 3)), 'edge')[:, k:k + 26] for k in range(7)], 0); SV = np.linspace(-1, 1, 26); GV = np.linspace(0, 2 * math.pi, 150, endpoint=False)[:, None]
L_ = E_ + 1.4 + (.9 * np.sin(SV * 5.5 + .8 * np.sin(GV * 2) + 1) + .45 * np.sin(SV * 11 + 1.6 * np.sin(GV * 1.5))) * (1 - np.abs(SV) ** 6) - 1.8 * np.abs(SV) ** 10
P = [[BC + BN * s * w + d * L_[i][j] for j, s in enumerate(np.linspace(-1, 1, 26))] + [BC + BN * s * w * .96 + d * (L_[i][25 - j] - 7) for j, s in enumerate(np.linspace(1, -1, 26))] for i, (d, w, _) in enumerate(rows)]
P.append(P[0]); grid('Bandeau', P, M['band'], True, (False, False))
KN = BC + BE * (float(L_[0].mean()) - 1.0)
def noeud(p, sx, sy, sz, seed):
    for i in range(4): a = (i - 1.5) * .42; tube(f'Bandeau_noeud{seed}{i}', [(*(KN + Vector((math.sin(a) * sx * 1.0 + e * 1.4, 0, 0)) + BE * (sy * math.cos(e * 1.35)) + BN * (sz * math.sin(e * 1.35))), 3.4) for e in np.linspace(-1.3, 1.3, 9)], M['band'], 26, 14)
noeud(KN, 8, 4.5, 6.5, 0)
def feuille(name, a, b, w, up, seed, curlk=3):                      # bout de tissu noué, en forme de feuille
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); up = Vector(up); up = (up - d * up.dot(d)).normalized(); s = d.cross(up); P = []; L = (b - a).length
    for t in np.linspace(0, 1, 26):
        k = w * np.interp(t, [0, .15, .45, .75, .93, 1], [.28, .55, 1, .8, .3, .06]); row = []
        for j in range(36): g = 2 * math.pi * j / 36; u = math.cos(g); row.append(a + d * L * t + s * u * k + up * (2.0 * math.sin(g) * (1 - abs(u) ** 4 * .4) * np.interp(t, [0, .2, 1], [1.7, 1.1, .5]) + curlk * math.sin(math.pi * t) + 1.3 * math.cos(u * 5 + seed) * math.sin(math.pi * min(1, t * 1.3))))
        P.append(row)
    grid(name, P, M['band'])
feuille('Bandeau_bout1', KN + Vector((3, 1, 1)), (24, -14, 590), 8.0, (-.35, -.9, .1), 0); feuille('Bandeau_bout2', KN + Vector((-2, 1, 1)), (-19, -31, 574), 4.6, (0, -.8, .5), 2, 1.5)
for o in C.objects: o.data.transform(Matrix.Translation((0, 0, TETE_Z)))

# ================================================================= CORPS
loft('Cou', [(440, 0, 36, -13, 27), (456, 0, 33, -10.5, 25), (468, 0, 26, -8.5, 20), (477, 0, 19.5, -7, 16.5), (488, 0, 15.8, -6.5, 15), (502, 0, 15.6, -6.5, 15.5), (514, 0, 14, -9, 14)], M['limb'], 34, 48)
def cloth(p): return 1.3 * fbm(p, 26, 26, 15, 3) + .8 * fbm(p, 12, 12, 9, 8)
TK = [(486, 0, 33, -4, 21), (482, 0, 42, -4, 25), (471, 0, 55, -6, 31), (457, 0, 58, -9, 35), (440, 0, 55, -12, 37.5), (418, 0, 51, -14, 38), (395, 0, 50, -13.5, 37), (368, 0, 50, -14, 38), (356, 0, 52.5, -13, 40), (338, 0, 61, -11, 46), (298, 0, 73, -7, 52), (238, 0, 83, -6, 58), (176, 0, 92, -5, 66)]
def fold_coat(p):
    g = math.atan2(p[0], -(p[1] + 8)); return cloth(p) * np.interp(p[2], [176, 330, 440, 470], [.7, .8, 1, .4]) + 2.6 * math.sin(g * 7 + .7 * math.sin(p[2] * .02)) * np.interp(p[2], [176, 300, 356], [1, .55, 0]) + 1.1 * math.sin(g * 17 + 1.5 * math.sin(g * 3)) * math.exp(-((p[2] - 372) / 26) ** 2)
t_ = loft('t', TK, None, 170, 200, 2.3, fold_coat, (False, False)); torso = bvh(t_); bpy.data.objects.remove(t_)
def ell(z_, a, cy, b, f, e=2.3): s, c = math.sin(f), math.cos(f); return np.array((a * math.copysign(abs(s) ** (2 / e), s), cy - b * math.copysign(abs(c) ** (2 / e), c), z_))
EDGE = {-1: ([176, 218, 298, 353, 368, 418, 440, 456, 470, 486], [34, 31, 26, 21, 20, 12, 13, 17, 18, 17]), 1: ([176, 218, 298, 353, 368, 418, 440, 456, 470, 486], [38, 35, 30, 25, 24, 21, 20, 19, 18, 17])}
for q in (-1, 1):                                                   # deux moitiés : ouverture devant, couture et fente derrière
    rows = []
    for z, _, a, cy, b in smooth(TK, 170):
        h = np.interp(z, *EDGE[q]); v = np.interp(z, [176, 252, 256], [7, .8, 0]); f0 = math.asin(min(1, (h / a) ** (2.3 / 2))); f1 = math.pi - math.asin(min(1, (v / a) ** (2.3 / 2))); ring = []
        for f in np.linspace(f0, f1, 110): p = ell(z, a, cy, b, f); p[0] *= q; d = p - (0, cy, z); ring.append(p + d / np.linalg.norm(d) * fold_coat(p))
        rows.append(ring)
    o = grid(f'Manteau{q}', rows, M['coat'], False); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = 4.2; s.offset = -1; bm = bmesh.new(); bm.from_mesh(o.data)
    b_ = o.modifiers.new('b', 'BEVEL'); b_.width = 1.3; b_.segments = 2; b_.limit_method = 'ANGLE'; b_.angle_limit = 1.0; bm.free(); apply(o)
    n0 = sum((p.normal.dot(Vector((p.center.x, p.center.y + 8, 0))) for p in o.data.polygons[:4000]))
def on_front(x, z, off=0, side=-1):
    k = x
    while hit(torso, k, z, side)[0] is None: k *= .97
    q, n = hit(torso, k, z, side); return q + n * off, n
def surf(g, z, off=0): d = Vector((math.sin(g), -math.cos(g), 0)); q, n, _, _ = torso.ray_cast(Vector((0, -8, z)) + d * 220, -d); return q + d * off, d
def seam(name, pts, mat, r=.9, off=.4, side=-1): q = [on_front(x, z, off, side)[0] for x, z in pts]; tube(name, [(*p, r) for p in q], mat, len(pts) * 8, 6)
def girdle(name, z, w, th, mat, off=1, a0=0, a1=2 * math.pi, n=140, tilt=0):
    full = abs(a1 - a0 - 2 * math.pi) < .01; pts = [surf(g, z + tilt * math.sin(g), off) for g in np.linspace(a0, a1, 80, endpoint=not full)]; return ribbon(name, [tuple(p) for p, _ in pts], [tuple(d) for _, d in pts], w, th, mat, full, n)
def patch(name, g0, g1, z0, z1, off, th, mat, n=24, m=24, bev=1.4):   # pièce de tissu posée sur le manteau
    o = grid(name, [[surf(g, z, off)[0] for g in np.linspace(g0, g1, m)] for z in np.linspace(z0, z1, n)], mat, False); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = th; s.offset = 0; b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3; b.limit_method = 'ANGLE'; b.angle_limit = 1; return apply(o)
for q in (-1, 1):                                                   # ourlet, coutures et bords du manteau
    ed = [(q * (float(np.interp(z, *EDGE[q])) + 1.6), z) for z in np.linspace(180, 440, 14)]; seam(f'Bord{q}', ed, M['coat'], 2.0, -.2)
    seam(f'Det_bord{q}', [(x + q * 6, z) for x, z in ed], M['coat'], .8, .2)
    e0 = math.atan2(q * EDGE[q][1][0], 66); vs = [surf(g, 190, .4)[0] for g in np.linspace(e0 + q * .09, q * (math.pi - .16), 40)]; tube(f'Det_ourlet{q}', [(*p, .9) for p in vs], M['coat'], 120, 6)
    vs = [surf(q * 1.72, z, .3)[0] for z in np.linspace(182, 350, 16)]; tube(f'Det_cote{q}', [(*p, .8) for p in vs], M['coat'], 80, 6)
    ax = [Vector((q * 55, y, z)) for y, z in ((-34, 432), (-33, 450), (-22, 468), (-4, 476), (12, 468), (20, 450), (20, 432))]; a_, _ = cling(torso, ax, .6); tube(f'Emmanchure{q}', [(*p, 1.5) for p in a_], M['coat'], 60, 8)
tube('Det_dos', [(*on_front(0.01, z, .4, 1)[0], .9) for z in np.linspace(256, 474, 20)], M['coat'], 90, 6)

# chemise
sh = loft('Chemise', [(z, cx, a - 5.5, cy, b - 5.5) for z, cx, a, cy, b in [(473, 0, 47, -7, 30)] + [k for k in TK if 350 < k[0] < 470]], M['shirt'], 170, 240, 2.3, lambda p: .7 * cloth(p), (False, False)); sbv = bvh(sh)
bm = bmesh.new(); bm.from_mesh(sh.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < -10 and abs(f.calc_center_median().x - 1) < (f.calc_center_median().z - 446) * .34], context='FACES'); bm.to_mesh(sh.data); bm.free(); s = sh.modifiers.new('e', 'SOLIDIFY'); s.thickness = 2.4; apply(sh)
def on_shirt(x, z, off): q, n = hit(sbv, x, z); return q + n * off, n
for q in (-1, 1): tube(f'Chemise_v{q}', [(*on_shirt(1 + q * w, z, .2)[0], 1.5) for w, z in ((.4, 446), (3.2, 454), (6, 462), (8.6, 469))], M['shirt'], 30, 8); tube(f'Chemise_col{q}', [(*on_shirt(1 + q * w, z, .2)[0], 1.7) for w, z in ((8.6, 470), (14, 471), (20, 472))], M['shirt'], 24, 8)
for x in (-3.5, 5.5): tube(f'Det_chemise{x}', [(*on_shirt(x, z, .1)[0], .7) for z in np.linspace(374, 444, 9)], M['shirt'], 50, 6)
def bouton(name, p, n, r, mat): R = basis(n); tube(name, [(*(Vector(p) + R @ Vector((0, -y, 0))), k) for y, k in ((-1, r * .9), (.6, r), (1.6, r * .92), (1.7, r * .62), (1.1, r * .55), (1.1, .2))], mat, 14, 18)
for i, z in enumerate((437, 418, 399)): bouton(f'Chemise_bouton{i}', *on_shirt(1, z, .6), 2.1, M['cuff'])

# col et revers
def nappe(name, rows, mat, th=3.0, n=60, k=8):                      # surface lissée passant par des lignes de points
    R = np.array([smooth(r, n) for r in rows]); R = smooth(R.reshape(len(rows), -1), k * len(rows)).reshape(k * len(rows), n, 3); o = grid(name, R, mat, False); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = th; s.offset = 0; b = o.modifiers.new('b', 'BEVEL'); b.width = 1.1; b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = 1; return apply(o)
H1 = [(-19, -33, 465), (-20.5, -25, 477), (-20, -13, 488), (-15.5, 2, 495), (0, 10.5, 497)]; H2 = [(-24, -37.5, 465), (-28, -28, 478), (-28.5, -12, 488), (-22, 8, 492.5), (0, 18, 494)]; H3 = [(-37, -39, 462.5), (-40, -27, 472), (-42, -9, 479), (-32, 14, 480), (0, 25, 480)]; H0 = [(-18, -30, 460), (-22, -22, 470), (-24, -12, 478), (-18, 4, 483), (0, 10, 484)]
mir = lambda L: L + [(-x, y, z) for x, y, z in L[-2::-1]]
nappe('Col', [mir(H0), mir(H1), mir(H2), mir(H3)], M['coat'], 3.2, 90, 9)
for q in (-1, 1):                                                   # revers rabattus
    n0 = 14; rows = []
    for t in np.linspace(0, 1, 26):
        z = 463 - 41 * t; xi = float(np.interp(z, *EDGE[q])) - .5; xo = np.interp(t, [0, .10, .16, .55, 1], [35, 38, 35.5, 27, xi + 1.2]); xo = max(xo, xi + 1.2); rows.append([tuple(on_front(q * (xi + (xo - xi) * u), z, 3.4 + 1.4 * math.sin(math.pi * u) - 2.2 * u ** 6 - (2.4 if t > .9 else 0) * (t - .9) * 10)[0]) for u in np.linspace(0, 1, n0)])
    o = grid(f'Revers_col{q}', rows, M['coat'], False); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = 2.6; s.offset = 0; b = o.modifiers.new('b', 'BEVEL'); b.width = .9; b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = 1; apply(o)
for i, (x, z) in enumerate(((-27.5, 339), (-35.5, 287))): bouton(f'Bouton{i}', *on_front(x, z, .8), 4.4, M['leather'])
for i, z in enumerate((404, 339, 287)): seam(f'Det_boutonniere{i}', [(27 + (339 - z) * .05 + k, z) for k in (0, 3, 6)], M['cap'], .9)

# ceinture
girdle('Ceinture', 366, 19, 3.2, M['leather'], 1.2)
for i, w in enumerate((-7.4, 7.4)): girdle(f'Det_ceinture{i}', 366 + w, 1.2, .9, M['strap'], 3.9)
q, n = on_front(2.5, 364, 6); buckle('Boucle_ceinture', q, 20, 20, M['brass'], basis(n), 1.9)
for i, (x, sd) in enumerate(((42, -1), (-41, -1), (-34, 1), (36, 1))): q, n = on_front(x, 367, 4.8, sd); box(f'Passant{i}', q, (7.5, 3.2, 27), M['coat'], basis(n), 1.3)

# poches
for q in (-1, 1):
    c = q * 1.18; patch(f'Poche{q}', c - .37, c + .37, 236, 292, 2.2, 5, M['coat']); patch(f'Poche_haut{q}', c - .385, c + .385, 287, 299, 3.4, 6, M['coat'], 10, 24); b_ = [surf(g, z, 5.2)[0] for g, z in [(c - .33, 285), (c - .33, 262), (c - .32, 241), (c, 240), (c + .32, 241), (c + .33, 262), (c + .33, 285)]]; tube(f'Det_poche{q}', [(*p, .8) for p in b_], M['coat'], 90, 6)
# gants jaunes qui dépassent de la poche
p0 = surf(.90, 272, 9)[0]; d0 = Vector((.52, -.85, .10)).normalized(); R = basis(d0); T_ = lambda x, y, z: tuple(p0 + R @ Vector((x, -y, z)))
for g_, (ox, oy, k) in enumerate(((3.5, 0, 1), (-5, 4, .96))):
    parts = [tube('t', [(*T_(ox + x, oy, z), r) for x, z, r in ((0, 27, 7.5), (0, 24, 9.4), (0, 14, 9.8), (0, 5, 10.6), (0, -1, 9))], None, 26, 28, up=tuple(d0), flat=.42)]
    for x, L, r in ((-7.8, 19, 2.9), (-2.7, 25, 3.0), (2.6, 24, 3.0), (7.6, 17, 2.8)): parts.append(tube('t', [(*T_(ox + x * .95, oy, 4), r), (*T_(ox + x * 1.05, oy + .8, -6), r), (*T_(ox + x * 1.12, oy + .6, -L + 3), r), (*T_(ox + x * 1.13, oy, -L), r * .45)], None, 18, 14))
    parts.append(tube('t', [(*T_(ox + 8, oy, 15), 3), (*T_(ox + 12, oy + 1, 6), 3), (*T_(ox + 13, oy + 1, -3), 2.7), (*T_(ox + 13, oy + 1, -6), 1)], None, 16, 14)); fuse(f'Gant{g_}', parts, M['glove'], .9, 3)
    tube(f'Gant_bord{g_}', [(*T_(ox + 9 * math.sin(a), oy + 4.2 * math.cos(a), 26.5), 1.3) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], M['glove'], 44, 8, closed=True)
# rouleau de bande à la ceinture
q, n = on_front(41, 343, 0); y0 = q.y - 1; tube('Rouleau', [(41, y0, 343, 12), (41, y0 - 1, 343, 14), (41, y0 - 18, 343, 14.3), (41, y0 - 19, 343, 13)], M['gauze'], 22, 48, up=(1, 0, 0))
tube('Rouleau_spirale', [(41 + (1.5 + 11.6 * k) * math.cos(k * 25), y0 - 19.2 + .8 * k, 343 + (1.5 + 11.6 * k) * math.sin(k * 25), 1.5) for k in np.linspace(0, 1, 74)], M['gauze'], 240, 8)
for i in range(5): tube(f'Det_rouleau{i}', [(41 + 14.4 * math.cos(a), y0 - 3 - i * 3.4, 343 + 14.4 * math.sin(a), .8) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)], M['gauze'], 60, 6, closed=True)
box('Rouleau_attache', (41, y0 - 7, 359), (6, 9, 10), M['strap'], bevel=1.6)

# manches, avant-bras, mains
import mains; importlib.reload(mains)
MAIN = mains.paire('medecin')
SL = [(42, -5, 463, 15), (52, -5, 456, 20.5), (64, -3, 434, 21.5), (78, 0, 409, 20.5), (91, 2.5, 386, 20), (99, 4, 371, 19.5)]
def arm(q):
    s = lambda pts: [(q * x, y, z, r) for x, y, z, r in pts]; ax = Vector((q * .55, .03, -.83)).normalized()
    def fs(p):
        k = 1.3 * fbm(p, 20, 20, 9, 5 + q)
        for c, w, a in (((q * 78, 0, 410), 3.6, 1.3), ((q * 87, 0, 394), 3.6, 2.6), ((q * 94, 0, 381), 3, 2.3)): k += ridge((p[0], 0, p[2] + .35 * p[1]), c, tuple(ax), w, a)
        return k
    tube(f'Manche{q}', s(SL), M['coat'], 90, 56, up=(0, 1, 0), fold=fs)
    c = Vector((q * 97.5, 4, 373)); tube(f'Revers{q}', [(*(c + ax * d), r) for d, r in ((-4, 21), (0, 24.6), (3, 25.4), (16, 25.4), (20, 24.4), (22, 21), (19, 14))], M['cuff'], 34, 56, up=(0, 1, 0), fold=lambda p: 1.0 * fbm(p, 15, 15, 9, 2))
    for i, d in enumerate((3, 17.5)): u = Vector((0, 1, 0)); v = ax.cross(u); tube(f'Det_revers{q}{i}', [(*(c + ax * d + (u * math.cos(g) + v * math.sin(g)) * 25.1), .8) for g in np.linspace(0, 2 * math.pi, 24, endpoint=False)], M['cuff'], 80, 6, closed=True)
    H = MAIN[q]; fuse(f'Doigts{q}', H.paume() + [H.doigt(d) for d in mains.DOIGTS] + [H.pouce(), tube('t', s([(96, 4, 376, 14), (109, 4, 357, 13.6), (120, 3.4, 341, 12.4), (131, 2.6, 327, 10.8), (138, 2.2, 317.5, 9.8), (142.5, 2, 310, 9.4), (145, 2, 305, 8)]), None, 50, 32, up=(1, 0, 0), flat=.74)], M['limb'], .55, 7); H.ongles(M['ongle'])
for q in (-1, 1): arm(q)
# brassard
SS = smooth(SL, 400); i0, i1 = [int(np.argmin(np.abs(SS[:, 2] - z))) for z in (433, 409)]
def brass_(name, t0, t1, a0, a1, off, mat, full=False):             # morceau de cylindre autour de la manche droite
    S = SS[i0:i1 + 1]; T, N, B = frames(SS[:, :3], (0, 1, 0)); P = []
    for t in np.linspace(t0, t1, 22):
        i = i0 + int(t * (i1 - i0)); c = SS[i]; row = []
        for a in np.linspace(a0, a1, 72 if full else 14, endpoint=not full): d = -N[i] * math.cos(a) + np.array((T[i][2], 0, -T[i][0])) * -math.sin(a); p = c[:3] + d * (c[3] + off); row.append((-p[0], p[1], p[2]))
        P.append(row)
    o = grid(name, P, mat, full, (False, False)); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = 1.6 if full else .8; s.offset = 0; return apply(o)
brass_('Brassard', 0, 1, 0, 2 * math.pi, 2.6, M['arm'], True)
for i, t in enumerate((.04, .96)): brass_(f'Det_brassard{i}', t - .02, t + .02, 0, 2 * math.pi, 3.4, M['cuff'], True)
AC = .85; brass_('Croix_b1', .36, .64, AC - .42, AC + .42, 3.7, M['cross']); brass_('Croix_b2', .13, .87, AC - .15, AC + .15, 3.75, M['cross'])

# pantalon
loft('Pantalon_h', [(376, 1, 45, -14, 33.5), (366, 1, 45, -14, 33.5), (350, 0, 46.5, -13, 35), (330, 0, 52, -11, 39), (310, 0, 56, -9, 41), (301, 0, 54, -8, 40), (295, 0, 40, -8, 32), (290, 0, 20, -8, 20), (288, 0, 5, -8, 6)], M['trousers'], 50, 90, 2.3, lambda p: .8 * cloth(p))
LEG = [(325, 27, 27, -9, 39), (300, 29, 29, -8, 40), (270, 33, 29.5, -7, 38), (240, 37, 28.5, -6, 36), (215, 40, 27.5, -5, 34.5), (190, 42, 27, -4, 34), (168, 44, 29, -3.5, 35), (150, 49, 28, -1, 35), (138, 52, 28, 1.5, 35.5), (120, 54, 30, 1, 35), (108, 54.5, 27, 1.5, 29), (100, 56, 21, 2, 25), (90, 57.5, 19, 2.5, 23)]
def leg(q):
    def fl(p):
        amp = np.interp(p[2], [90, 115, 180, 230, 300], [1.4, 2.2, 1.6, .9, .5]); k = amp * (1.1 * fbm(p, 40, 40, 18, 11 + q) + .4 * fbm(p, 18, 18, 11, 4 + q))
        for z, s_, a in ((172, .3, 1.8), (152, -.3, 2.4), (134, .25, 2.4), (117, -.3, 2.4), (105, .2, 2.0)): k += a * math.exp(-((p[2] - z - s_ * (p[0] * q - 52) - .12 * p[1]) / 5.0) ** 2) * (.5 + .5 * math.sin(p[0] * .09 + z))
        return k
    loft(f'Pantalon{q}', [(z, q * x, a, y, b) for z, x, a, y, b in LEG], M['trousers'], 150, 96, 2.25, fl)
    tube(f'Couture{q}', [(q * (x + a * 1.0), y + 4, z, 1.0) for z, x, a, y, b in LEG[2:11]], M['trousers'], 60, 6)
    loft(f'Ourletp{q}', [(80, q * 57.5, 18, 2.5, 21.5), (79, q * 57.5, 21.5, 2.5, 25), (81, q * 57.5, 23, 2.5, 26.5), (98, q * 57.5, 23.5, 2.5, 27), (101, q * 57.5, 22, 2.5, 25.5), (99, q * 57.5, 17, 2.5, 20)], M['hem'], 40, 72, 2.3, lambda p: .9 * fbm(p, 16, 16, 10, 6 + q))
for q in (-1, 1): leg(q)
ph = bvh(C.objects['Pantalon_h']); fl_ = [(2, 368), (2, 345), (2, 322), (1, 306)]
tube('Det_braguette', [(*(hit(ph, x, z)[0] + Vector((0, -.3, 0))), .8) for x, z in fl_], M['trousers'], 40, 6); tube('Det_braguette2', [(*(hit(ph, x, z)[0] + Vector((0, -.3, 0))), .7) for x, z in ((11, 356), (11, 330), (9, 318), (2, 311))], M['trousers'], 40, 6)

# bottes
def boot(q):
    ang = q * .20; O = Matrix.Translation((q * 70, 7, 0)) @ Matrix.Rotation(ang, 4, 'Z'); Ov = lambda v: O @ Vector((v[0] - q * max(0, v[2] - 24) * .17, v[1], v[2])); T = lambda x, y, z: tuple(Ov((x, y, z)))
    shaft = []; 
    for z, a, cy, b in ((90, 16.5, 0, 20.5), (72, 17, 0, 21), (60, 17.6, -1, 22.5), (46, 19.4, -4, 25.5), (30, 21.6, -8, 30.5), (14, 22, -10, 33)):
        x, y = section(48, a, b, 2.3); shaft.append([T(u, v + cy, z) for u, v in zip(x, y)])
    top = []
    for y, a, h in ((24, 14, 28), (18, 20, 36), (5, 21.5, 44), (-12, 22, 46), (-26, 22.5, 40), (-40, 23.6, 33), (-54, 24.4, 29), (-66, 22, 25), (-74, 15, 19), (-77, 6, 12)):
        x, z = section(40, a, h * .5, 2.6); top.append([T(u, y, 11 + h * .5 + v) for u, v in zip(x, z)])
    fuse(f'Botte{q}', [grid('t', smooth_rows(shaft, 26), None), grid('t', smooth_rows(top, 40), None)], M['boots'], 1.6, 8)
    out = []
    for g in np.linspace(0, 2 * math.pi, 120, endpoint=False):
        s_, c_ = math.sin(g), math.cos(g); y = -26 - 53 * c_; w = np.interp(y, [-79, -55, -30, 0, 27], [25, 26.8, 23.5, 21.5, 20.5]); out.append((math.copysign(abs(s_) ** .72, s_) * w, -26 - 53 * math.copysign(abs(c_) ** .86, c_)))
    rows = []
    for z, k in ((0, .94), (1, .97), (6, .985), (6.5, 1.0), (9, 1.02), (11, 1.01), (11.6, .97), (12, .8)): rows.append([T(x * k, -26 + (y + 26) * k, max(z, 5.6 * min(1, max(0, 1 - abs(-26 + (y + 26) * k + 9) / 9) * 6))) for x, y in out])
    so = grid(f'Semelle{q}', rows, M['sole'])
    tube(f'Trepointe{q}', [(*T(x * 1.0, -26 + (y + 26) * 1.0, 11.8), 1.3) for x, y in out[::6]], M['strap'], 90, 6, closed=True)
    tr = bvh(C.objects[f'Botte{q}'])                                 # coutures de la botte
    for y, w_ in ((-50, 1.0), (14, 1.0)): 
        a, nn = cling(tr, [T(28 * math.sin(g), y + (6 if y < 0 else -4) * math.cos(g) , 16 + 34 * max(0, math.cos(g))) for g in np.linspace(-1.55, 1.55, 15)], .3); tube(f'Botte_couture{q}{y}', [(*p, 1.2) for p in a], M['strap'], 60, 6)
    box(f'Languette{q}', Ov((0, -21.5, 80)), (19, 6, 24), M['boots'], (0.16, 0, ang), 4.5, 4); arch = lambda t: (np.interp(t, [0, 1], [-24.5, -47]), np.interp(t, [0, 1], [70, 41]))
    def KL(x, y, z, o=None): p = Ov((x, y, z)); s_, n_, _, _ = tr.find_nearest(p); n_ = n_ if n_.y < 0 else -n_; return tuple(s_ + n_ * (1.4 + max(0, .10 * (18 - abs(x))) if o is None else o))
    for i in range(5):                                               # lacets
        y0, z0 = arch(i / 5 + .02); y1, z1 = arch((i + 1) / 5 + .02)
        for e in (-1, 1): tube(f'Lacet{q}{i}{e}', [(*KL(-e * 10, y0 + 2, z0), 1.09), (*KL(-e * 3, y0 - 3.6, (z0 * 2 + z1) / 3), 1.25), (*KL(e * 3, y1 - 3.4, (z0 + 2 * z1) / 3), 1.25), (*KL(e * 10, y1 + 2, z1), 1.09)], M['lace'], 16, 8); box(f'Oeillet{q}{i}{e}', Vector(KL(e * 11, y0 + 2.5, z0, .8)), (3.4, 3, 3.4), M['brass'], (.5, 0, ang), 1)
    for e in (-1, 1):
        tube(f'Noeud{q}{e}', [(*KL(0, -28, 70), 1.17), (*KL(e * 9, -30, 75), 1.25), (*KL(e * 17, -28, 71), 1.25), (*KL(e * 13, -31, 65), 1.25), (*KL(0, -29, 69), 1.09)], M['lace'], 28, 8); tube(f'Bout{q}{e}', [(*KL(0, -29, 70), 1.09), (*KL(e * 7, -33, 63), 1.17), (*KL(e * 11, -37, 54), 1.09)], M['lace'], 14, 8)
def smooth_rows(rows, n):
    R = np.array(rows); a, b, _ = R.shape; return smooth(R.reshape(a, -1), n).reshape(n, b, 3)
for q in (-1, 1): boot(q)


# ================================================================= SACOCHE
SN = Vector((-.94, -.34, 0)).normalized(); SR = basis(SN) @ Matrix.Rotation(.20, 4, 'X'); SCEN = surf(-1.16, 286, 0)[0] + SN * 21; sp = lambda x, y, z: SCEN + SR @ Vector((x, y, z)); sd = lambda x, y, z: tuple(SR @ Vector((x, y, z)))
box('Sacoche', SCEN, (78, 33, 80), M['canvas'], SR, 10, 5, lambda v: (v.x * (1 - .06 * (v.z + .5)), v.y * (1 - .30 * (v.z + .5)), v.z))
fp = [((0, 12, 30), (0, 1, .1)), ((0, 11.5, 38), (0, .8, .6)), ((0, 5, 43), (0, .2, 1)), ((0, -6, 43.5), (0, -.3, 1)), ((0, -14.5, 38), (0, -.85, .5)), ((0, -17.5, 26), (0, -1, .12)), ((0, -19.2, 10), (0, -1, .05)), ((0, -20.2, -6), (0, -1, 0)), ((0, -20, -9), (0, -1, 0))]
ribbon('Sacoche_rabat', [tuple(sp(*p)) for p, _ in fp], [sd(*n) for _, n in fp], 80, 3.4, M['canvas'], n=60, taper=([0, .9, .96, 1], [1, 1, .97, .88]))
for e in (-1, 1): tube(f'Det_rabat{e}', [(*sp(e * 36, p[1] - (3.9 if p[1] < 4 else -3.9) * (abs(p[1]) > 8), p[2] + (3.9 if abs(p[1]) <= 8 else 0)), .8) for p, _ in fp[1:-1]], M['strap'], 60, 6)
tube('Det_rabat_bas', [(*sp(x, -24.1, z), .8) for x, z in ((-36, 2), (-34, -4.5), (0, -5), (34, -4.5), (36, 2))], M['strap'], 60, 6)
box('Croix_s1', sp(0, -22.6, 14), (30, 1.8, 10), M['cross'], SR @ Matrix.Rotation(-.09, 4, 'X'), .6, 2); box('Croix_s2', sp(0, -22.7, 14), (10, 1.9, 30), M['cross'], SR @ Matrix.Rotation(-.09, 4, 'X'), .6, 2)
for e in (-1, 1):
    x = e * 20; ribbon(f'Sacoche_patte{e}', [tuple(sp(x, y, z)) for y, z in ((-23.4, 3), (-24.2, -5), (-23.4, -13), (-21.6, -22), (-20.4, -30))], [sd(0, -1, 0)] * 5, 8.5, 2.6, M['strap'], n=30, taper=([0, .85, 1], [1, 1, .45])); buckle(f'Sacoche_boucle{e}', sp(x, -26.6, -13), 11.5, 10, M['brass'], SR, 1.15); box(f'Sacoche_passant{e}', sp(x, -25.4, -20.5), (11, 3.4, 3.4), M['strap'], SR, 1)
    box(f'Sacoche_cote{e}', sp(e * 38.6, 0, 22), (3.4, 15, 27), M['strap'], SR, 1.4); buckle(f'Sacoche_anneau{e}', sp(e * 38.5, 0, 40), 16, 12, M['brass'], SR @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 1.3, False)
    tube(f'Det_soufflet{e}', [(*sp(e * (39 - .05 * abs(z)), y, z), .9) for y, z in ((-11, 30), (-13.5, 0), (-13.5, -30))], M['canvas'], 40, 6)
# bandoulière : devant, épaule gauche, dos
K, N_ = [], []
def add(p, n): K.append(tuple(p)); N_.append(tuple(n))
add(sp(40, 0, 42), sd(1, 0, .15))
for x, z, o in ((-49, 335, 4), (-39, 349, 6), (-28, 366, 7), (-14, 387, 5), (2, 411, 5.5), (18, 433, 5)): add(*on_front(x, z, o))
for x, z, o in ((30, 450, 4), (39, 463, 2.8)): add(on_front(x, z, o)[0], Vector((.12, -1, .35 + (z - 450) * .03)).normalized())
for p in ((43.5, -22, 473), (45, -8, 477), (42, 6, 475)): a_, n_ = cling(torso, [p], .6); add(a_[0], Vector((.35, (p[1] + 8) * .035, 1)).normalized())
add(on_front(35, 466, 2.4, 1)[0], Vector((.1, 1, .7)).normalized())
for x, z, o in ((20, 449, 2.6), (4, 428, 2.6), (-12, 402, 3), (-27, 377, 6), (-37, 362, 7), (-49, 347, 5)): add(*on_front(x, z, o, 1))
for g, z, o in ((-2.0, 338, 6), (-1.72, 333, 8)): add(*surf(g, z, o))
add(sp(-40, 0, 42), sd(-1, 0, .15))
ribbon('Bandouliere', K, N_, 13.5, 3.2, M['strap'], n=170); KS = smooth(K, 170); NS = smooth(N_, 170)
for e in (-1, 1): T_k = np.gradient(KS, axis=0); T_k /= np.linalg.norm(T_k, axis=1, keepdims=True); BB = np.cross(T_k, NS); BB /= np.linalg.norm(BB, axis=1, keepdims=True); tube(f'Det_bandouliere{e}', [(*(KS[i] + BB[i] * e * 5.2 + NS[i] * 3.1), .6) for i in range(4, 167, 6)], M['lace'], 160, 6)
for i, k in enumerate((12, 158)):
    p = Vector(KS[k]) + Vector(NS[k]).normalized() * 3.6; y = -Vector(NS[k]).normalized(); z = Vector(T_k[k]); z = (z - y * z.dot(y)).normalized(); buckle(f'Bandouliere_boucle{i}', p, 19, 14, M['brass'], Matrix((y.cross(z), y, z)).transposed().to_4x4(), 1.4)

# ================================================================= STETHOSCOPE
F = lambda x, z, o: tuple(on_front(x, z, o)[0]); col_ = bvh(C.objects['Col'], C.objects['Manteau1'], C.objects['Manteau-1'])
def pose(p, o): q, n, _, _ = col_.find_nearest(Vector(p)); d = (Vector(p) - q); return tuple(q + (d.normalized() if d.length > .3 else n) * o)
tour = [F(-39, 456, 4.5), F(-40, 466, 5.5), pose((-46, -30, 482), 3.4), pose((-44, -8, 494), 3.2), pose((-32, 18, 494), 3.2), pose((0, 34, 488), 3.2), pose((32, 18, 494), 3.2), pose((44, -8, 494), 3.2), pose((46, -30, 482), 3.4), F(41, 464, 5.5), F(42, 452, 4.6), F(42, 442, 4.6)]
tube('Stetho_tuyau', [(*p, 2.7) for p in tour], M['rubber'], 150, 14)
tube('Stetho_y', [(*F(x, z, 5), r) for x, z, r in ((-46.5, 434, 2.2), (-47.5, 446, 2.5), (-44, 455, 2.8), (-38, 457.5, 3.1), (-31, 455, 2.8), (-27, 446, 2.5), (-26.5, 438, 2.2))], M['rubber'], 60, 14)
for i, L in enumerate((((-46.5, 435), (-44.5, 424), (-39, 412), (-31, 405.5), (-24, 406), (-18, 409.5)), ((-26.5, 439), (-26, 426), (-28, 414), (-33, 406), (-39, 403.5), (-44, 405)))):
    tube(f'Stetho_tige{i}', [(*F(x, z, 5 + i * 1.6), 1.45) for x, z in L], M['metal'], 60, 10); p = Vector(F(*L[-1], 5 + i * 1.6)); tube(f'Stetho_embout{i}', [(p.x + k * (1 if i == 0 else -1), p.y, p.z + k * .4, r) for k, r in ((-3, 1.4), (-1.5, 2.8), (1, 3.3), (3, 2.2), (3.8, .5))], M['metal'], 18, 14)
q, n = on_front(42, 431, 1); R = basis(n); tube('Stetho_pavillon', [(*(q + R @ Vector((0, -y, 0))), r) for y, r in ((0, 6), (.5, 8.2), (2.6, 8.4), (3.2, 7.2), (3.4, 5.6), (6.2, 5.4), (7, 4.6), (7, .3))], M['metal'], 40, 32); tube('Stetho_col', [(*F(42, 445, 4.4), 2.2), (*F(42, 438, 4.6), 2.4)], M['metal'], 8, 12)
BM = MAIN[-1].pt(29, 1, 15); tube('Bande_main', [(BM.x + a * .1, BM.y + a, BM.z, r) for a, r in ((-15, 9.5), (-14, 11.5), (14, 11.5), (15, 9.5))], M['gauze'], 14, 28, up=(1, 0, 0)); tube('Bande_spirale', [(BM.x + (1 + 9.4 * k) * math.cos(k * 19), BM.y - 15.2, BM.z + (1 + 9.4 * k) * math.sin(k * 19), 1.1) for k in np.linspace(0, 1, 50)], M['cuff'], 120, 6)
kit.COLL = C

# ================================================================= SQUELETTE ET POIDS PROPRES AU PERSONNAGE
HB = 8                                                              # hauteur du buste par rapport à la Tireuse
OS = dict(bassin=((0, -6, 306), (0, -7, 348), 'racine'), dos=((0, -7, 348), (0, -7, 400), 'bassin'), torse=((0, -7, 400), (0, -6, 471), 'dos'), cou=((0, -7, 476), (0, -7, 503), 'torse'), tete=((0, -7, 505), (0, -5, 600), 'cou'),
          sacoche=(tuple(sp(0, 8, 44)), tuple(sp(0, 0, -36)), 'bassin'), stetho=((42, -52, 452), (42, -54, 425), 'torse'), bande=(tuple(BM), tuple(BM + Vector((0, 0, -20))), 'mainD'))
for q, n in ((1, 'G'), (-1, 'D')):
    OS.update({f'bras{n}': ((q * 54, -5, 455), (q * 93, 3, 382), 'torse'), f'avantbras{n}': ((q * 93, 3, 382), (q * 141, 2, 313), f'bras{n}'),
               f'cuisse{n}': ((q * 34, -7, 303), (q * 46, -3, 176), 'bassin'), f'tibia{n}': ((q * 46, -3, 176), (q * 66, 7, 48), f'cuisse{n}'), f'pied{n}': ((q * 66, 7, 48), (q * 77, -44, 16), f'tibia{n}'), f'orteils{n}': ((q * 77, -44, 16), (q * 82, -74, 14), f'pied{n}'),
               f'pan_av{n}': ((q * 38, -34, 346), (q * 58, -56, 180), 'bassin'), f'pan_ar{n}': ((q * 34, 22, 346), (q * 48, 52, 180), 'bassin')})
def pans(p, ss):                                                    # bas du manteau : quatre pans souples
    x, y, z = p; a = ss(z, 350, 306); f = ss(y, 26, -26); g = ss(x, -16, 16); return {'bassin': 1 - a, 'pan_avG': a * f * g, 'pan_avD': a * f * (1 - g), 'pan_arG': a * (1 - f) * g, 'pan_arD': a * (1 - f) * (1 - g)}
def poids(name, p, ss, spine):
    x, y, z = p; n = 'G' if x > 0 else 'D'
    if name.startswith('Doigts'): return MAIN[1 if x > 0 else -1].poids(n, p)
    if name.startswith('Bande_'): return dict(bande=1)
    if name.startswith('Manche'): a, b = ss(abs(x), 42, 64), ss(z, 402, 370); return {'torse': 1 - a, f'bras{n}': a * (1 - b), f'avantbras{n}': a * b}
    if name.startswith(('Bandeau', 'Anneau')): return dict(tete=1)
    if name.startswith('Cou') and not name.startswith('Couture'): a, b = ss(z, 470, 486), ss(z, 494, 510); return dict(torse=1 - a, cou=a * (1 - b), tete=a * b)
    if name.startswith(('Brassard', 'Croix_b')): return {f'bras{n}': 1}
    if name.startswith(('Revers_col', 'Col', 'Chemise')): return spine(z)
    if name.startswith(('Sacoche', 'Croix_s')): return dict(sacoche=1)
    if name.startswith('Bandouliere'):
        k = ss((Vector(p) - SCEN).length, 74, 48); w = spine(z); return {**{a: b * (1 - k) for a, b in w.items()}, 'sacoche': k}
    if name.startswith('Stetho'): k = ss(z, 458, 446) * (x > 20); return dict(torse=1 - k, stetho=k)
    if name.startswith('Gant'): return pans((*p0.xy, 285), ss)
    if name.startswith('Rouleau'): return dict(bassin=1)
    if name.startswith('Pantalon_h'): a = ss(z, 322, 288) * .85 * ss(abs(x), 0, 22); return {'bassin': 1 - a, f'cuisse{n}': a}
    if name.startswith('Ourletp'): return {f'tibia{n}': 1}
    if name.startswith(('Manteau', 'Bord', 'Poche', 'Bouton')) and z < 350: return pans(p, ss)
DETAILS = dict(Det_poche='poches', Det_rouleau='poches', Det_revers='chemise', Det_chemise='chemise', Det_ceinture='ceinture', Det_brassard='brassard', Det_braguette='pantalon', Det_rabat='sacoche', Det_soufflet='sacoche', Det_bandouliere='bandouliere')
TAUX = (('Boucle_e', .085), ('Boucle_s', .085), ('Anneau', .16), ('Boucle_', .2), ('Boucle', .16), ('Bandeau', .12), ('Manteau', .035), ('Chemise', .012), ('Col', .12), ('Revers_col', .2), ('Croix', .6), ('Brassard', .12), ('Sacoche_b', .3), ('Sacoche', .16), ('Bandouliere', .16), ('Stetho', .14), ('Rouleau', .06), ('Bande_', .15), ('Poche', .10), ('Gant', .07), ('Doigts', .05), ('Det_ongle', .5), ('Pantalon_h', .06), ('Botte', .05), ('Semelle', .16), ('Bord', .2), ('Emmanchure', .2))
FAMILLES = (('mains', ('Doigts',)), ('bande', ('Bande_',)), ('bandeau', ('Bandeau',)), ('anneaux', ('Anneau',)), ('boucles_e', ('Boucle_e',)), ('boucles_s', ('Boucle_s',)), ('col', ('Col', 'Revers_col')), ('sacoche', ('Sacoche', 'Croix_s')), ('bandouliere', ('Bandouliere',)), ('stetho', ('Stetho',)), ('brassard', ('Brassard', 'Croix_b')), ('manteau', ('Manteau', 'Manche', 'Bord', 'Emmanchure')), ('poches', ('Poche', 'Bouton', 'Passant', 'Rouleau')), ('gants', ('Gant',)), ('pantalon', ('Pantalon', 'Couture', 'Ourletp')), ('ceinture', ('Ceinture', 'Boucle_ceinture')))
print('objets', len(C.objects), 'triangles', sum(len(p.vertices) - 2 for o in C.objects for p in o.data.polygons))
