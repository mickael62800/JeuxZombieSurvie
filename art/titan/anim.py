"""Animations du Titan et export GLB. Usage : blender -b --factory-startup titan_base.blend --python anim.py [-- essai]
Poses décrites en pixels de la planche (Z = 528 - ligne) puis converties en mètres ; chaque pièce suit un seul os. L'avant est -Y."""
import bpy, math, os, sys
import numpy as np
from mathutils import Matrix, Vector, Quaternion
from mathutils.bvhtree import BVHTree
HERE = 'E:/JeuxZombieSurvie/art/titan'; S = 1 / 350
sc = bpy.data.scenes['Titan']; arm = bpy.data.objects['Squelette']; corps = bpy.data.objects['Titan']; sc.render.fps = 30
REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}; PAR = {b.name: b.parent.name if b.parent else None for b in arm.data.bones}
HEAD = {b.name: b.head_local / S for b in arm.data.bones}; TAIL = {b.name: b.tail_local / S for b in arm.data.bones}; ORDER = [b.name for b in arm.data.bones]
T = lambda v: Matrix.Translation(Vector(v))
def R(d): return Matrix.Rotation(math.radians(d[2]), 4, 'Z') @ Matrix.Rotation(math.radians(d[0]), 4, 'X') @ Matrix.Rotation(math.radians(d[1]), 4, 'Y')
def about(p, r): return T(p) @ r @ T(-Vector(p))
def ik(D, a, b, cible, pole):
    A0, B0, C0 = HEAD[a], HEAD[b], TAIL[b]; A = D @ A0; l1, l2 = (B0 - A0).length, (C0 - B0).length; d = Vector(cible) - A; L = max(min(d.length, (l1 + l2) * .9995), abs(l1 - l2) + 1); d.normalize()
    pole = Vector(pole); pole = (pole - d * pole.dot(d)).normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x)); B = A + d * x + pole * h; C = A + d * L
    Q = D.to_quaternion(); q1 = (Q @ (B0 - A0)).rotation_difference(B - A) @ Q; q2 = (q1 @ (C0 - B0)).rotation_difference(C - B) @ q1
    return T(A) @ q1.to_matrix().to_4x4() @ T(-A0), T(B) @ q2.to_matrix().to_4x4() @ T(-B0), C
# sommets et faces par os
GRP = {g.index: g.name for g in corps.vertex_groups}; VOS = [GRP[max(v.groups, key=lambda g: g.weight).group] for v in corps.data.vertices]; PTS = {}; NUM = {}
for v, b in zip(corps.data.vertices, VOS): NUM[v.index] = len(PTS.setdefault(b, [])); PTS[b].append((*(v.co / S), 1))
PTS = {b: np.array(p) for b, p in PTS.items()}; FAC = {}
for f in corps.data.polygons: FAC.setdefault(VOS[f.vertices[0]], []).append([NUM[i] for i in f.vertices])
CORPS_SOL = {b: p for b, p in PTS.items() if not b.startswith('lum_')}
def bas(D, sel=lambda b: True): return min(((p @ np.array(D[b]).T)[:, 2].min(), b) for b, p in CORPS_SOL.items() if sel(b))
MAIN = {'G': ('mainG', 'doigt', 'pouce'), 'D': ('mainD', 'crochet')}
# pied : hauteur de cheville calculée pour que le point le plus bas de la semelle soit à la hauteur demandée, pointe ou talon restant en place
SEM = {n: PTS['pied' + n][:, :3] - np.array(HEAD['pied' + n]) for n in 'GD'}
def cheville(n, x, y, haut, rot):
    r = np.array(R(rot).to_3x3()); p = SEM[n] @ r.T; semelle = SEM[n][:, 2] < -40; k = np.where(semelle, SEM[n][:, 1], 0); i = k.argmin() if rot[0] > 0 else k.argmax()
    return (x, y + SEM[n][i, 1] - p[i, 1], haut - p[:, 2].min())
BASE = dict(hip=(0, 0, 0), hipr=(0, 0, 0), dos=(0, 0, 0), torse=(0, 0, 0), tete=(0, 0, 0), piedG=(79, 5, 43), piedD=(-79, 5, 43), rotG=(0, 0, 0), rotD=(0, 0, 0), genouG=(0,), genouD=(0,), solG=(0,), solD=(0,), poseG=(0,), poseT=(0,), ecart=(0,), lum=(1,), reac=(1,),
            mainG=(165, -42, 216), coudeG=(.5, .8, -.1), poigG=(0, 0, 0), dG=(0, 0, 0), mainD=(-165, -42, 216), coudeD=(-.5, .8, -.1), poigD=(0, 0, 0), dD=(0, 0, 0))
def epaule(D, n):
    """L'épaulière suit presque tout le balancement avant-arrière du bras, très peu l'écartement : elle ne touche ni la tête ni les pots."""
    q = 1 if n == 'G' else -1; v = (D['torse'].inverted() @ D['bras' + n]).to_quaternion() @ (TAIL['bras' + n] - HEAD['bras' + n]).normalized(); yz = math.hypot(v.y, v.z)
    a = -math.atan2(-v.y - .04, -v.z) * min(1, yz / .8); a = max(-1.45, min(.8, a * .9)); lat = max(-.05, min(.21, .3 * (math.asin(max(-1, min(1, v.x * q))) - .39)))
    return D['torse'] @ about(HEAD['epaule' + n], Matrix.Rotation(-q * lat, 4, 'Y') @ Matrix.Rotation(a, 4, 'X'))
def solve(P):
    D = {'racine': Matrix.Identity(4)}; D['bassin'] = T(P['hip']) @ about(HEAD['bassin'], R(P['hipr']))
    for b, p in (('dos', 'bassin'), ('torse', 'dos'), ('tete', 'torse')): D[b] = D[p] @ about(HEAD[b], R(P[b]))
    for k in 'CGD': D['lum_oeil' + k] = D['tete']
    D['lum_reacteur'] = D['torse']; tq = D['torse'].to_quaternion()
    for n, q in (('G', 1), ('D', -1)):
        s = P['sol' + n][0]; cible = (D['torse'] @ Vector(P['main' + n])).lerp(Vector(P['main' + n]), s)
        D['bras' + n], D['avantbras' + n], C = ik(D['torse'], 'bras' + n, 'avantbras' + n, cible, tq.slerp(Quaternion(), s) @ Vector(P['coude' + n])); D['epaule' + n] = epaule(D, n)
        f = (TAIL['main' + n] - HEAD['main' + n]).normalized(); y = Vector((0, 1, 0)); y = (y - f * y.dot(f)).normalized(); x = y.cross(-f); K = Matrix((x, y, -f)).transposed().to_4x4(); w = P['poig' + n]; M = D['main' + n] = D['avantbras' + n] @ about(HEAD['main' + n], K @ R((w[0], w[1] * q, w[2] * q)) @ K.transposed())
        d = P['d' + n]; ro = lambda b, a, ax: about(HEAD[b], Matrix.Rotation(math.radians(a), 4, ax))
        if n == 'G':                                                # d = (ouverture des doigts, ouverture des bouts, ouverture du pouce)
            for i, k in enumerate('ABC'): D[f'doigt{k}1G'] = M @ ro(f'doigt{k}1G', -d[0] * (1 - .12 * i), y); D[f'doigt{k}2G'] = D[f'doigt{k}1G'] @ ro(f'doigt{k}2G', -d[1] * (1 - .12 * i), y)
            D['pouce1G'] = M @ ro('pouce1G', d[2], y); D['pouce2G'] = D['pouce1G'] @ ro('pouce2G', d[2] * .6, y)
        else:                                                       # d = ouverture des crochets A, B, C
            for i, (k, sg, ax) in enumerate((('A', 1, y), ('B', -1, y), ('C', 1, x))): D[f'crochet{k}1'] = M @ ro(f'crochet{k}1', d[i] * sg, ax); D[f'crochet{k}2'] = D[f'crochet{k}1'] @ ro(f'crochet{k}2', d[i] * sg * .5, ax)
        pole = Vector((q * .22, -1, .1)); pole.rotate(D['bassin'].to_quaternion()); pole = pole.lerp(Vector((q * .15, -.35, -1)), P['genou' + n][0]) + Vector((q, 0, .9)) * P['ecart'][0]
        D['cuisse' + n], D['tibia' + n], A = ik(D['bassin'], 'cuisse' + n, 'tibia' + n, P['pied' + n], pole); D['pied' + n] = T(A) @ R(P['rot' + n]) @ T(-HEAD['pied' + n])
    return D
def mixp(cles, f):
    ks = sorted(cles); full = {}; cur = dict(BASE)
    for k in ks: cur = {**cur, **cles[k]}; full[k] = cur
    if f <= ks[0]: return full[ks[0]]
    for a, b in zip(ks, ks[1:]):
        if f <= b:
            t = (f - a) / (b - a); g = cles[b].get('_vite'); t = t ** g[0] if g else t * t * (3 - 2 * t)      # _vite > 1 : accélère jusqu'au choc
            return {n: tuple(np.array(full[a][n], float) * (1 - t) + np.array(full[b][n], float) * t) for n in BASE}
    return full[ks[-1]]
PAIRES = [('epauleG', 'tete'), ('epauleD', 'tete'), ('epauleG', 'torse'), ('epauleD', 'torse'), ('avantbrasG', 'cuisseG'), ('avantbrasD', 'cuisseD'), ('avantbrasG', 'torse'), ('avantbrasD', 'torse'), ('avantbrasG', 'epauleG'), ('avantbrasD', 'epauleD'), ('avantbrasG', 'tete'), ('mainG', 'cuisseG'), ('mainD', 'cuisseD'), ('mainG', 'tibiaG'), ('mainD', 'tibiaD'), ('mainG', 'torse'), ('mainD', 'torse'), ('cuisseG', 'cuisseD'), ('tibiaG', 'tibiaD'), ('piedG', 'piedD'), ('avantbrasG', 'tibiaG'), ('mainG', 'tete')]
def arbre(b, D): return BVHTree.FromPolygons([tuple(v) for v in (PTS[b] @ np.array(D[b]).T)[:, :3]], FAC[b])
def croise(D): return {pq: len(arbre(pq[0], D).overlap(arbre(pq[1], D))) for pq in PAIRES}
REPOS0 = croise({b: Matrix.Identity(4) for b in ORDER})
def bake(name, n, fn, contact=False):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    if not arm.animation_data: arm.animation_data_create()
    arm.animation_data.action = act; prev = {}; mini = []; pires = {}; sem = {'G': [], 'D': []}; court = []
    for f in range(n + 1):
        P = dict(fn(f)); D = solve(P)
        for n_ in 'GD':                                             # aucune semelle ne passe sous le sol
            z = (PTS['pied' + n_] @ np.array(D['pied' + n_]).T)[:, 2].min(); w = P['pied' + n_]
            if z < 0: P['pied' + n_] = (w[0], w[1], w[2] - z)
        D = solve(P)
        for _ in range(4 if P['poseG'][0] > 0 else 0):              # frappe : le poing se pose exactement sur le sol
            z = bas(D, lambda b: b.startswith(MAIN['G'])or b == 'avantbrasG')[0]; w = P['mainG']; P['mainG'] = (w[0], w[1], w[2] - z * P['poseG'][0]); D = solve(P)
        for _ in range(4 if P['poseT'][0] > 0 else 0):              # chute : le poids du tronc le plaque au sol
            z = bas(D, lambda b: b in ('bassin', 'dos', 'torse', 'tete'))[0]; w = P['hip']; P['hip'] = (w[0], w[1], w[2] - z * P['poseT'][0]); D = solve(P)
        for _ in range(6 if contact else 0):                        # chute : le tronc repose sur le sol, puis chaque bras
            zc = bas(D, lambda b: b in ('bassin', 'dos', 'torse', 'tete') or b.startswith(('cuisse', 'tibia', 'epaule')))[0]; w = P['hip']
            if zc < 0: P['hip'] = (w[0], w[1], w[2] - zc)
            for n_ in 'GD':
                zm = bas(D, lambda b: b.startswith(MAIN[n_]) or b == 'avantbras' + n_)[0]; w = P['main' + n_]
                if zm < 0: P['main' + n_] = (w[0], w[1], w[2] - zm * 1.05)
            D = solve(P)
        z = bas(D)[0]
        if z < 0:                                                   # reste éventuel : tout le corps remonte d'autant
            for k in ('hip', 'piedG', 'piedD') + tuple('main' + n_ for n_ in 'GD' if P['sol' + n_][0] > .5): w = P[k]; P[k] = (w[0], w[1], w[2] - z)
            D = solve(P)
        z, b = bas(D); mini.append((round(z, 1), f, b)); X = croise(D)
        for pq, k in X.items():
            if k - REPOS0[pq] > pires.get(pq, (0, 0))[0]: pires[pq] = (k - REPOS0[pq], f)
        for n_ in 'GD':
            sem[n_].append((PTS['pied' + n_] @ np.array(D['pied' + n_]).T)[:, :3]); court.append((round((D['pied' + n_] @ HEAD['pied' + n_] - Vector(P['pied' + n_])).length, 1), f, n_))
        for b in ORDER:
            Dm = D[b].copy(); Dm.translation = Dm.translation * S; Mx = Dm @ REST[b]; pb = arm.pose.bones[b]
            if PAR[b]: Dp = D[PAR[b]].copy(); Dp.translation = Dp.translation * S; B = (REST[PAR[b]].inverted() @ REST[b]).inverted() @ (Dp @ REST[PAR[b]]).inverted() @ Mx
            else: B = REST[b].inverted() @ Mx
            q = B.to_quaternion()
            if b in prev and prev[b].dot(q) < 0: q.negate()
            prev[b] = q.copy(); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q
            if b != 'racine' and not b.startswith('lum_'): pb.keyframe_insert('rotation_quaternion', frame=f)
            if b == 'bassin' or b.startswith('epaule'): pb.location = B.to_translation(); pb.keyframe_insert('location', frame=f)
            if b.startswith('lum_'): pb.scale = (max(.001, P['reac' if b == 'lum_reacteur' else 'lum'][0]),) * 3; pb.keyframe_insert('scale', frame=f)
    # glissement : déplacement horizontal des points de semelle posés deux images de suite (moins l'avance constante de la marche)
    gl = []
    for n_ in 'GD':
        for f, (a, b) in enumerate(zip(sem[n_], sem[n_][1:])):
            k = (a[:, 2] < .6) & (b[:, 2] < .6)
            if k.any(): v = (b - a)[k][:, :2].mean(0) - np.array((0, AVANCE if name == 'marche' else 0)); gl.append((round(float(np.hypot(*v)), 2), f, n_))
    gl.sort(reverse=True); print('CTL', name, 'plus bas', min(mini), '| plus haut', max(mini), '| jambe trop courte', max(court), '| glisse max', gl[:4], '| croisements en plus', {'/'.join(k): v for k, v in sorted(pires.items(), key=lambda x: -x[1][0])[:7]}); return act

# ================================================================= ANIMATIONS
sin = lambda x: math.sin(2 * math.pi * x); merged = lambda **k: {**BASE, **k}
def servo(t, cles):                                                 # moteur lourd : départ progressif, léger dépassement, arrêt
    for (a, va), (b, vb) in zip(cles, cles[1:]):
        if t <= b: k = (t - a) / (b - a); return va if va == vb else va + (vb - va) * (k * k * (3 - 2 * k) + .06 * math.sin(math.pi * k) * k)
    return cles[-1][1]
TB = [(0, 0), (6, 0), (24, -26), (40, -26), (62, 26), (78, 26), (90, 0)]
def coeur(t): t %= 1; return .90 + .10 * math.exp(-((t - .12) / .07) ** 2) + .07 * math.exp(-((t - .32) / .07) ** 2)      # battement double du réacteur
def repos(f):                                                       # 3 s, boucle : respiration mécanique, tête qui balaie, réacteur qui palpite
    t = f / 90; b = sin(t); c = sin(2 * t - .1); y = servo(f, TB)
    return merged(hip=(1.5 * b, 2, -9 + 2.2 * c), hipr=(1, .5 * b, 0), dos=(1 - .8 * c, 0, 0), torse=(1.5 - 1.6 * c, .6 * b, y * .10), tete=(2 + 1.5 * c, 0, y * .9), mainG=(166, -46 + 1.5 * b, 219 + 3 * c), mainD=(-166, -46 - 1.5 * b, 219 + 3 * c),
        dG=(5 + 4 * c, 4 + 3 * c, 3), dD=(5 + 5 * sin(2 * t + .2), 5 + 5 * sin(2 * t + .2), 4), reac=(coeur(2 * t),))
NM, APPUI, LONG = 38, .64, 72; AVANCE = LONG / (APPUI * NM)          # marche : durée, part d'appui, longueur d'appui, avance par image
def pas(t):                                                         # appui à vitesse constante, puis transfert : soulevé, porté, écrasé au sol
    t %= 1
    if t < APPUI: k = t / APPUI; return -LONG / 2 + LONG * k, 0, float(np.interp(k, [0, .07, .80, 1], [-5, 0, 0, 11]))
    m = 1 - APPUI; k = (t - APPUI) / m; h = k * k * k * (k * (6 * k - 15) + 10); v = LONG / APPUI * m; y = LONG / 2 - LONG * h + v * (k * (1 - k) ** 3 - k ** 3 * (1 - k)) * .6
    return y, 30 * math.sin(math.pi * k ** .85) ** 1.2, float(np.interp(k, [0, .3, .75, 1], [11, 9, -4, -5]))
def ressort(t, retard, amorti=.13):                                  # secousse amortie après chaque contact (deux par cycle)
    u = ((t - retard) * 2) % 1; return math.exp(-u / amorti * .5) * math.sin(min(1, u / .10) * math.pi / 2) * math.cos(u * 9)
def marche(f):                                                      # 1,27 s, boucle, sur place
    t = f / NM; yg, zg, rg = pas(t); yd, zd, rd = pas(t + .5); s = math.cos(2 * math.pi * t); l = math.cos(2 * math.pi * (t - .07)); ch, ch2 = ressort(t, 0), ressort(t, .035)
    return merged(hip=(13 * sin(t - .04), 0, -17 + 4.5 * sin(2 * t - .14) - 6 * ch), hipr=(4, 2.5 * sin(t - .04), -5 * s), dos=(2 + 1.5 * ch2, -2.5 * sin(t - .06), 3 * s), torse=(4 + 4 * ch2, -2 * sin(t - .10), 6 * l), tete=(-3 - 3.5 * ressort(t, .06), 0, -4 * l),
        piedG=cheville('G', 72, yg + 5, zg, (rg, 0, 0)), piedD=cheville('D', -72, yd + 5, zd, (rd, 0, 0)), rotG=(rg, 0, 0), rotD=(rd, 0, 0), mainG=(166, -50 + 24 * l, 222 - 5 * ch2 + 4 * abs(l)), mainD=(-166, -50 - 24 * l, 222 - 5 * ch2 + 4 * abs(l)),
        dG=(4, 4, 2), dD=(8 + 6 * ch2, 8 + 6 * ch2, 6), reac=(coeur(2 * t),))
R0 = repos(0)
IMPACT = 16
ATTAQUE = {0: R0,                                                    # armé lent sur la jambe droite, pas en avant qui écrase, poing au sol
    5: dict(hip=(-10, 10, -16), hipr=(-1, 0, 6), dos=(-2, 0, 6), torse=(-3, 2, 8), tete=(4, 0, -12), mainG=(160, -86, 300), coudeG=(1, .2, -.4), piedG=(79, 3, 48), rotG=(5, 0, 0), mainD=(-162, -60, 236), dG=(0, 0, 0)),
    7: dict(mainG=(188, -124, 400)), 10: dict(hip=(-20, 26, -20), hipr=(-6, -3, 14), dos=(-7, -2, 10), torse=(-10, -3, 14), tete=(8, 0, -26), mainG=(166, -40, 488), coudeG=(1, -.7, -.7), poigG=(-14, 0, 0), piedG=cheville('G', 80, -14, 36, (-6, 0, 0)), rotG=(-6, 0, 0), mainD=(-158, -84, 262), dD=(18, 18, 14), reac=(1,)),
    12: dict(hip=(-20, 28, -22), torse=(-12, -3, 16), mainG=(164, -28, 494), piedG=cheville('G', 84, -26, 40, (-6, 0, 0))),
    14: dict(hip=(-4, -4, -36), hipr=(8, 0, 4), dos=(8, 0, 0), torse=(8, 0, 0), tete=(2, 0, -6), mainG=(140, -186, 408), coudeG=(1, -.2, -.1), poigG=(4, 0, 0), piedG=(88, -44, 43), rotG=(0, 0, 0)),
    16: dict(hip=(6, -14, -92), hipr=(24, 2, -12), dos=(17, 0, -8), torse=(20, 0, -12), tete=(-10, 0, 14), mainG=(62, -250, 96), solG=(1,), poseG=(1,), coudeG=(1, .1, .5), poigG=(6, 0, 0), mainD=(-170, -34, 246), coudeD=(-.8, .7, .1), _vite=(1.5,)),
    18: dict(hip=(6, -13, -84), torse=(17, 0, -12), tete=(-14, 0, 14)), 20: dict(hip=(6, -14, -93), torse=(20, 0, -12), tete=(-10, 0, 10)), 23: dict(hip=(5, -12, -90)), 26: dict(hip=(0, -6, -66), hipr=(17, 0, -8), dos=(12, 0, -5), torse=(15, 0, -8), mainG=(152, -214, 176), poseG=(0,), poigG=(0, 0, 0)),
    28: dict(hip=(-8, 0, -40), hipr=(9, 0, -4), dos=(8, 0, -3), torse=(10, 0, -4), tete=(-4, 0, 4), mainG=(158, -120, 238), solG=(0,), poseG=(0,), coudeG=(.8, .6, -.1), poigG=(0, 0, 0), mainD=(-166, -46, 230), coudeD=(-.5, .8, -.1), dD=(8, 8, 6)),
    29: dict(piedG=(88, -44, 43)), 32: dict(hip=(-8, 2, -22), piedG=cheville('G', 82, -20, 18, (4, 0, 0)), rotG=(4, 0, 0)), 34: dict(piedG=(79, 5, 43), rotG=(0, 0, 0), hip=(-2, 2, -14)), 36: R0}
COUP = {0: R0, 3: dict(hip=(2, 7, -13), hipr=(-2, 0, 4), dos=(-3, 0, 3), torse=(-5, 3, 6), tete=(-6, 5, -14), mainG=(170, -52, 232), mainD=(-170, -40, 230), dD=(16, 16, 12), dG=(10, 8, 6), lum=(.25,), reac=(.72,)), 4: dict(lum=(.9,)), 6: dict(lum=(.3,), reac=(.95,)), 7: dict(lum=(1,)),
    8: dict(hip=(1, 1, -17), hipr=(3, 0, 1), dos=(3, 0, 0), torse=(5, -1, 0), tete=(4, -4, 6), mainG=(166, -52, 216), mainD=(-166, -52, 216), dD=(4, 4, 4), dG=(2, 2, 2)), 9: dict(lum=(.55,)), 10: dict(lum=(1,)), 13: dict(tete=(1, 2, -3), torse=(2, 0, 1), hip=(0, 2, -11)), 20: R0}
MORT = {0: R0, 4: dict(hip=(3, 12, -14), hipr=(-4, 0, 6), dos=(-4, 0, 4), torse=(-8, 4, 8), tete=(-6, 8, -16), mainG=(172, -60, 246), mainD=(-172, -50, 244), dD=(24, 24, 18), dG=(24, 18, 14), lum=(.25,), reac=(.7,)), 6: dict(lum=(1,), reac=(.95,)), 8: dict(lum=(.2,), tete=(-2, -8, 10)), 10: dict(lum=(.85,), reac=(.6,), hip=(4, 4, -26), hipr=(4, 0, 0), dos=(6, 0, 0), torse=(9, 0, 0)), 12: dict(lum=(.2,)), 14: dict(lum=(.7,), reac=(.75,)),
    11: dict(piedD=(-79, 5, 43)), 15: dict(hip=(6, 4, -44), piedD=cheville('D', -79, 5, 0, (16, 0, 0)), rotD=(16, 0, 0), torse=(12, 0, -4), tete=(8, 4, 6), mainG=(168, -70, 214), mainD=(-168, -64, 210)),
    16: dict(piedD=(-79, 14, 88), rotD=(26, 0, 0)), 18: dict(piedD=(-80, 52, 128), rotD=(62, 0, 0), genouD=(.3,)), 20: dict(piedD=(-80, 92, 116), rotD=(108, 0, 0), genouD=(.7,)),
    22: dict(hip=(2, 8, -116), hipr=(6, 4, -6), dos=(8, 0, 0), torse=(13, 2, -4), tete=(8, 8, 6), piedG=(79, 5, 43), piedD=(-80, 122, 45), rotD=(150, 0, 0), genouD=(1,), mainG=(188, -76, 236), mainD=(-170, -66, 220), dD=(4, 4, 4), dG=(8, 6, 4), lum=(.4,), reac=(.5,), _vite=(1.6,)),
    24: dict(hip=(2, 7, -108), torse=(17, 2, -4), tete=(10, 10, 6)), 26: dict(hip=(0, 6, -112), lum=(.1,), reac=(.35,), piedG=(79, 5, 43)), 27: dict(piedG=(80, 14, 88), rotG=(22, 0, 0)), 28: dict(lum=(.35,), piedG=(83, 48, 114), rotG=(48, 0, 0), genouG=(.4,)), 30: dict(piedG=(86, 92, 104), rotG=(112, 0, 0), genouG=(.8,)),   # genou droit au sol, puis le gauche cède
    31: dict(hip=(0, 6, -118), hipr=(8, 0, 0), dos=(10, 0, 0), torse=(16, 0, -2), piedG=(86, 124, 45), rotG=(155, 0, 0), genouG=(1,), mainG=(176, -70, 218), lum=(.12,), reac=(.25,), _vite=(1.5,)), 33: dict(hip=(0, 4, -110), torse=(20, 0, -2), tete=(12, 12, 6)), 35: dict(hip=(0, 0, -118), hipr=(12, 0, 0), lum=(.3,), reac=(.2,)),
    44: dict(hip=(0, -62, -170), poseT=(1,), ecart=(1.4,), hipr=(66, 0, 2), dos=(5, 0, 0), torse=(6, 0, 5), tete=(4, 10, 16), piedG=(98, 122, 50), rotG=(152, 0, 8), piedD=(-94, 118, 50), rotD=(152, 0, -8), solG=(1,), solD=(1,), mainG=(232, -262, 44), mainD=(-250, -190, 44), coudeG=(1, .6, .15), coudeD=(-1, .7, .15), lum=(.05,), reac=(.1,), _vite=(1.9,)),
    47: dict(hip=(0, -63, -152), poseT=(0,), hipr=(63, 0, 2), lum=(0,), reac=(.05,)), 51: dict(hip=(0, -64, -172), poseT=(1,), hipr=(68, 0, 2), tete=(6, 13, 18), reac=(0,)), 60: {}}
ANIMS = [('repos', 90, repos, False), ('marche', NM, marche, False), ('attaque', 36, lambda f: mixp(ATTAQUE, f), False), ('coup', 20, lambda f: mixp(COUP, f), False), ('mort', 60, lambda f: mixp(MORT, f), True)]
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
acts = {n: bake(n, k, fn, c) for n, k, fn, c in ANIMS}
arm.animation_data.action = acts['repos']; sc.frame_start, sc.frame_end = 0, 90; sc.frame_set(0); bpy.ops.wm.save_as_mainfile(filepath=HERE + '/titan.blend')
if 'essai' not in sys.argv:
    out = 'E:/JeuxZombieSurvie/apps/web/public/models/titan.glb'
    bpy.ops.object.select_all(action='DESELECT'); [bpy.data.objects[n].select_set(True) for n in ('Squelette', 'Titan')]
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='ACTIONS', export_image_format='WEBP', export_image_quality=88, export_yup=True, export_optimize_animation_size=True, export_def_bones=False)
    print('GLB', round(os.path.getsize(out) / 1e6, 2), 'Mo')
