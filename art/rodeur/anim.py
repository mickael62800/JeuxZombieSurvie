"""Animations du Rôdeur et export GLB. Usage : blender -b --factory-startup rodeur_base.blend --python anim.py
Poses décrites en pixels de la planche (Z = 579 - ligne) puis converties en mètres ; chaque pièce suit un seul os."""
import bpy, math, os, sys
import numpy as np
from mathutils import Matrix, Vector, Quaternion
HERE = 'E:/JeuxZombieSurvie/art/rodeur'; S = 1 / 350
sc = bpy.data.scenes['Rodeur']; arm = bpy.data.objects['Squelette']; corps = bpy.data.objects['Rodeur']; sc.render.fps = 30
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
GRP = {g.index: g.name for g in corps.vertex_groups}; PTS = {}
for v in corps.data.vertices: PTS.setdefault(GRP[max(v.groups, key=lambda g: g.weight).group], []).append((*(v.co / S), 1))
PTS = {b: np.array(p) for b, p in PTS.items()}
def bas(D): return min(((p @ np.array(D[b]).T)[:, 2].min(), b) for b, p in PTS.items())
# pied : hauteur de cheville calculée pour que le point le plus bas de la semelle soit à la hauteur demandée
SEM = {n: PTS['pied' + n][:, :3] - np.array(HEAD['pied' + n]) for n in 'GD'}
def cheville(n, x, y, haut, rot):
    r = np.array(R(rot).to_3x3()); p = SEM[n] @ r.T; semelle = SEM[n][:, 2] < -44; k = np.where(semelle, SEM[n][:, 1], 0); i = k.argmin() if rot[0] > 0 else k.argmax()
    return (x, y + SEM[n][i, 1] - p[i, 1], haut - p[:, 2].min())   # l'appui (pointe ou talon) reste en place
BASE = dict(hip=(0, 0, 0), hipr=(0, 0, 0), dos=(0, 0, 0), torse=(0, 0, 0), cou=(0, 0, 0), tete=(0, 0, 0), piedG=(72, 14, 47), piedD=(-72, 26, 47), rotG=(0, 0, 0), rotD=(0, 0, 0), genou=(0,), sol=(0,), lum=(1,),
            mainG=(128, -22, 292), coudeG=(.55, .8, -.1), poigG=(0, 0, 0), dG=(6, 8, 10, 10, 0, 0), mainD=(-132, -24, 292), coudeD=(-.55, .8, -.1), poigD=(0, 0, 0), dD=(6, 8, 10, 10, 0, 0))
def solve(P):
    D = {'racine': Matrix.Identity(4)}; D['bassin'] = T(P['hip']) @ about(HEAD['bassin'], R(P['hipr']))
    for b, p in (('dos', 'bassin'), ('torse', 'dos'), ('cou', 'torse'), ('tete', 'cou')): D[b] = D[p] @ about(HEAD[b], R(P[b]))
    D['lum_oeil'] = D['tete']; D['lum_fente'] = D['torse']; tq = D['torse'].to_quaternion(); s = P['sol'][0]
    for n, q in (('G', 1), ('D', -1)):
        cible = (D['torse'] @ Vector(P['main' + n])).lerp(Vector(P['main' + n]), s)
        D['bras' + n], D['avantbras' + n], C = ik(D['torse'], 'bras' + n, 'avantbras' + n, cible, tq.slerp(Quaternion(), s) @ Vector(P['coude' + n]))
        f = (TAIL['main' + n] - HEAD['main' + n]).normalized(); y = Vector((0, 1, 0)); y = (y - f * y.dot(f)).normalized(); x = y.cross(-f); K = Matrix((x, y, -f)).transposed().to_4x4(); w = P['poig' + n]; M = D['main' + n] = D['avantbras' + n] @ about(HEAD['main' + n], K @ R((w[0], w[1] * q, w[2] * q)) @ K.transposed())
        d = P['d' + n]
        for i, (t, e) in enumerate((('doigtA', 1), ('doigtB', 1), ('pouce', -1))):
            D[f'{t}1{n}'] = M @ about(HEAD[f'{t}1{n}'], Matrix.Rotation(math.radians(d[i * 2] * q * e), 4, y)); D[f'{t}2{n}'] = D[f'{t}1{n}'] @ about(HEAD[f'{t}2{n}'], Matrix.Rotation(math.radians(d[i * 2 + 1] * q * e), 4, y))
        pole = Vector((q * .30, -1, .1)); pole.rotate(D['bassin'].to_quaternion()); pole = pole.lerp(Vector((q * .25, -.2, -1)), P['genou'][0])
        D['cuisse' + n], D['tibia' + n], A = ik(D['bassin'], 'cuisse' + n, 'tibia' + n, P['pied' + n], pole); D['pied' + n] = T(A) @ R(P['rot' + n]) @ T(-HEAD['pied' + n])
    return D
def mixp(cles, f):
    ks = sorted(cles); full = {}; cur = dict(BASE)
    for k in ks: cur = {**cur, **cles[k]}; full[k] = cur
    if f <= ks[0]: return full[ks[0]]
    for a, b in zip(ks, ks[1:]):
        if f <= b: t = (f - a) / (b - a); t = t * t * (3 - 2 * t); return {n: tuple(np.array(full[a][n], float) * (1 - t) + np.array(full[b][n], float) * t) for n in BASE}
    return full[ks[-1]]
def bake(name, n, fn, step=1, contact=False):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    if not arm.animation_data: arm.animation_data_create()
    arm.animation_data.action = act; prev = {}; mini = []
    for f in sorted(set(list(range(0, n + 1, step)) + [n])):
        P = dict(fn(f)); D = solve(P)
        for n in 'GD':                                              # aucune semelle ne passe sous le sol
            z = (PTS['pied' + n] @ np.array(D['pied' + n]).T)[:, 2].min()
            if z < 0: w = P['pied' + n]; P['pied' + n] = (w[0], w[1], w[2] - z)
        D = solve(P); z, b = bas(D)
        for _ in range(5 if contact else 0):                        # chute : le tronc repose sur le sol, puis chaque bras
            zc = min((p @ np.array(D[b_]).T)[:, 2].min() for b_, p in PTS.items() if b_ in ('bassin', 'dos', 'torse', 'cou', 'tete') or b_.startswith(('cuisse', 'tibia'))); w = P['hip']
            if zc < 0: P['hip'] = (w[0], w[1], w[2] - zc)
            for n in 'GD':
                zm = min((p @ np.array(D[b_]).T)[:, 2].min() for b_, p in PTS.items() if b_[-1] == n and b_.startswith(('avantbras', 'main', 'doigt', 'pouce'))); w = P['main' + n]
                if zm < 0: P['main' + n] = (w[0], w[1], w[2] - zm)
            D = solve(P); z, b = bas(D)
        mini.append((round(z, 1), f, b)); k = P['lum'][0]
        for b in ORDER:
            Dm = D[b].copy(); Dm.translation = Dm.translation * S; Mx = Dm @ REST[b]; pb = arm.pose.bones[b]
            if PAR[b]: Dp = D[PAR[b]].copy(); Dp.translation = Dp.translation * S; B = (REST[PAR[b]].inverted() @ REST[b]).inverted() @ (Dp @ REST[PAR[b]]).inverted() @ Mx
            else: B = REST[b].inverted() @ Mx
            q = B.to_quaternion()
            if b in prev and prev[b].dot(q) < 0: q.negate()
            prev[b] = q.copy(); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q
            if b not in ('racine', 'lum_oeil', 'lum_fente'): pb.keyframe_insert('rotation_quaternion', frame=f)
            if b == 'bassin': pb.location = B.to_translation(); pb.keyframe_insert('location', frame=f)
            if b.startswith('lum_'): pb.scale = (max(.001, k),) * 3; pb.keyframe_insert('scale', frame=f)
    print('SOL', name, 'plus bas', min(mini), 'plus haut', max(mini)); return act

# ================================================================= ANIMATIONS
sin = lambda x: math.sin(2 * math.pi * x); merged = lambda **k: {**BASE, **k}
def servo(t, cles):                                                 # mouvement de servomoteur : départ sec, léger dépassement, arrêt net
    for (a, va), (b, vb) in zip(cles, cles[1:]):
        if t <= b: k = (t - a) / (b - a); e = 1 - (1 - k) ** 3 * math.cos(k * 5.2) if va != vb else 0; return va + (vb - va) * min(e, 1.08) if k < 1 else vb
    return cles[-1][1]
TB = [(0, 0), (8, 0), (17, -34), (34, -34), (38, -26), (46, -26), (57, 34), (74, 34), (84, 0), (90, 0)]; TI = [(0, 0), (8, 0), (17, 5), (34, 5), (38, -7), (46, -7), (57, 6), (74, 6), (84, 0), (90, 0)]
def repos(f):                                                       # 3 s, boucle : balayage de la tête, corps presque immobile
    t = f / 90; b = sin(t); y = servo(f, TB); c = sin(2 * t); return merged(hip=(-2 + 1.2 * b, -2, -9 + .8 * c), hipr=(3, 0, .8 * b), dos=(3, 0, y * .03), torse=(4 + .7 * c, 0, y * .10), cou=(2, 0, y * .25), tete=(3, servo(f, TI), y * .75),
        mainG=(128, -24 + 1.5 * b, 293 + c), mainD=(-132, -26 - 1.5 * b, 292 + c), dG=(8 + 5 * c, 10, 14 - 5 * c, 12, 4 * b, 0), dD=(10 - 4 * c, 12, 8 + 6 * b, 10, -4 * b, 0), lum=(1 if f not in (36, 37) else .9,))
def pas(t):                                                         # appui 60 % : talon, à plat, pointe ; puis transfert haut et raide
    t %= 1
    if t < .6: k = t / .6; return -40 + 80 * k, 0, float(np.interp(k, [0, .10, .72, 1], [-9, 0, 0, 17]))
    k = (t - .6) / .4; e = k * k * (3 - 2 * k); return 40 - 80 * e, 25 * math.sin(math.pi * k) ** .8, float(np.interp(k, [0, .3, .75, 1], [17, 14, -6, -9]))
def marche(f):                                                      # 1 s, boucle, sur place : pas lourds, buste raide
    t = f / 30; yg, zg, rg = pas(t); yd, zd, rd = pas(t + .5); s = math.cos(2 * math.pi * t); choc = max(0, 1 - abs(((2 * t) % 1) - .10) / .12)
    return merged(hip=(7 * sin(t + .02), -4, -15 + 3.5 * sin(2 * t - .12) - 3.5 * choc), hipr=(4, 3 * sin(t), -7 * s), dos=(3, -2 * sin(t), 3 * s), torse=(5 + 2.2 * choc, -2 * sin(t), 8 * s), cou=(1, 0, -2 * s), tete=(1 + 2.5 * choc, 1.5 * sin(t), -3 * s),
        piedG=cheville('G', 56, yg + 8, zg, (rg, 0, -4)), piedD=cheville('D', -56, yd + 8, zd, (rd, 0, 4)), rotG=(rg, 0, -4), rotD=(rd, 0, 4), mainG=(124, -34 + 34 * s, 300 + 5 * abs(s) - 5 * s), mainD=(-126, -44 - 26 * s, 306 + 5 * abs(s) + 4 * s), dG=(14, 14, 18, 14, 0, 4), dD=(16, 16, 12, 14, 0, 4))
R0 = repos(0); GRIFFE = (-16, -26, -10, -22, -18, -14)
ATTAQUE = {0: R0, 7: dict(hip=(-6, 12, -16), hipr=(-1, 0, -16), dos=(-3, 0, -10), torse=(-5, 4, -18), cou=(0, 0, 14), tete=(5, 0, 26), mainD=(-122, 6, 500), coudeD=(-.9, .55, -.1), poigD=(-25, 0, 0), dD=GRIFFE, mainG=(104, -78, 372), coudeG=(.9, .3, -.4), dG=(20, 25, 20, 25, 8, 10), piedD=(-74, 40, 47), piedG=(66, 2, 47)),
           8: {}, 11: dict(hip=(0, -24, -24), hipr=(9, 0, 16), dos=(8, 0, 10), torse=(12, -4, 18), cou=(-4, 0, -12), tete=(-10, 0, -22), mainD=(-46, -150, 462), coudeD=(-.8, 0, -.5), poigD=(14, 0, 0), dD=(2, 26, -4, 24, 4, 14), mainG=(128, 2, 318), coudeG=(.5, .9, 0)),
           14: dict(hip=(2, -26, -27), mainD=(-2, -134, 400), poigD=(26, 0, 0), dD=(34, 40, 30, 38, 14, 16), torse=(14, -4, 24)), 17: {}, 27: R0}
COUP = {0: R0, 3: dict(hip=(-3, 16, -14), hipr=(-7, 0, 8), dos=(-8, 0, 6), torse=(-12, 6, 12), cou=(-6, 0, 4), tete=(-14, 14, -22), mainG=(140, -30, 340), mainD=(-142, -34, 336), dG=GRIFFE, dD=GRIFFE, piedD=(-74, 26, 47), lum=(.35,)), 5: dict(tete=(-10, 10, -10), lum=(1,)), 6: dict(lum=(.5,)), 7: dict(lum=(1,)),
        9: dict(hip=(0, 6, -20), hipr=(5, 0, 2), dos=(7, 0, 0), torse=(10, 0, -2), cou=(3, 0, 0), tete=(10, -12, 6), dG=(12, 12, 12, 12, 0, 0), dD=(12, 12, 12, 12, 0, 0), mainG=(126, -46, 306), mainD=(-130, -48, 306)), 12: dict(tete=(6, 8, -4)), 20: R0}
MORT = {0: R0, 4: dict(hip=(0, 12, -14), hipr=(-6, 0, 6), dos=(-9, 0, 4), torse=(-12, 4, 8), cou=(-6, 0, 0), tete=(-14, 14, -20), mainG=(138, -40, 356), mainD=(-140, -44, 352), dG=GRIFFE, dD=GRIFFE, lum=(.3,)), 6: dict(lum=(1,)), 8: dict(lum=(.2,), tete=(-8, -14, 10)), 10: dict(lum=(.9,), hip=(0, 10, -30), dos=(4, 0, 0), torse=(6, 0, 0)), 13: dict(lum=(.15,)), 15: dict(lum=(.7,)),
        20: dict(hip=(0, 10, -164), hipr=(4, 0, 0), dos=(12, 0, 0), torse=(18, 0, -4), cou=(8, 0, 0), tete=(24, 8, 4), piedG=(62, 148, 44), piedD=(-62, 152, 44), rotG=(126, 0, 0), rotD=(126, 0, 0), genou=(1,), sol=(1,), mainG=(128, -30, 150), mainD=(-130, -36, 156), dG=(6, 8, 10, 10, 0, 0), dD=(6, 8, 10, 10, 0, 0), lum=(.45,)),
        24: dict(hip=(0, 6, -170), torse=(22, 0, -4), tete=(30, 10, 4), lum=(.5,)), 27: dict(lum=(.1,)), 29: dict(lum=(.4,)),
        36: dict(hip=(0, -96, -262), hipr=(80, 0, 0), dos=(4, 0, 0), torse=(0, 0, 0), cou=(-4, 0, 0), tete=(-14, 0, 42), piedG=(78, 170, 44), piedD=(-70, 164, 44), rotG=(150, 0, 14), rotD=(146, 0, -14), mainG=(150, -140, 24), coudeG=(1, -.5, .35), mainD=(-150, -345, 24), coudeD=(-1, .5, .35), dG=(4, 6, 6, 8, 0, 0), dD=(4, 6, 6, 8, 0, 0), lum=(.12,)), 39: dict(hip=(0, -97, -250), lum=(.0,)), 43: dict(hip=(0, -98, -262)), 50: {}}
ANIMS = [('repos', 90, repos, 1, False), ('marche', 30, marche, 1, False), ('attaque', 27, lambda f: mixp(ATTAQUE, f), 1, False), ('coup', 20, lambda f: mixp(COUP, f), 1, False), ('mort', 50, lambda f: mixp(MORT, f), 1, True)]
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
acts = {n: bake(n, k, fn, st, c) for n, k, fn, st, c in ANIMS}
arm.animation_data.action = acts['repos']; sc.frame_start, sc.frame_end = 0, 90; sc.frame_set(0)
if '--essai' not in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=HERE + '/rodeur.blend'); out = 'E:/JeuxZombieSurvie/apps/web/public/models/rodeur.glb'
    bpy.ops.object.select_all(action='DESELECT'); [bpy.data.objects[n].select_set(True) for n in ('Squelette', 'Rodeur')]
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='ACTIONS', export_image_format='WEBP', export_image_quality=88, export_yup=True, export_optimize_animation_size=True, export_def_bones=False)
    print('GLB', round(os.path.getsize(out) / 1e6, 2), 'Mo')
