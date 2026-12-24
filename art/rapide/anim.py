"""Animations du Rapide et export GLB. Usage : blender -b --factory-startup rapide_base.blend --python anim.py
Poses décrites en pixels de la planche (Z = 575 - ligne) puis converties en mètres ; chaque pièce suit un seul os."""
import bpy, math, os, sys
import numpy as np
from mathutils import Matrix, Vector, Quaternion
HERE = 'E:/JeuxZombieSurvie/art/rapide'; S = 1 / 350
sc = bpy.data.scenes['Rapide']; arm = bpy.data.objects['Squelette']; corps = bpy.data.objects['Rapide']; sc.render.fps = 30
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
# pied : on donne la pointe de la lame (x, y, hauteur) et sa rotation ; la position du jarret s'en déduit, sans jamais passer sous le sol
SEM = {n: PTS['pied' + n][:, :3] - np.array(HEAD['pied' + n]) for n in 'GD'}; APPUI = {n: Vector(TAIL['pied' + n]) - Vector(HEAD['pied' + n]) for n in 'GD'}
def jarret(n, pointe, rot):
    M = R(rot).to_3x3(); p = SEM[n] @ np.array(M).T; c = M @ APPUI[n]; return Vector((pointe[0] - c.x, pointe[1] - c.y, pointe[2] - p[:, 2].min()))
BASE = dict(hip=(0, 0, 0), hipr=(0, 0, 0), dos=(0, 0, 0), torse=(0, 0, 0), cou=(0, 0, 0), tete=(0, 0, 0), piedG=(106, -36, 0), piedD=(-106, -52, 0), rotG=(0, 0, 0), rotD=(0, 0, 0), genou=(0,), sol=(0,), lum=(1,),
            mainG=(144, -33, 301), coudeG=(.6, .9, .1), poigG=(0, 0, 0), dG=(0, 0, 0), mainD=(-144, -33, 301), coudeD=(-.6, .9, .1), poigD=(0, 0, 0), dD=(0, 0, 0))
OUVERT = []
def solve(P):
    D = {'racine': Matrix.Identity(4)}; D['bassin'] = T(P['hip']) @ about(HEAD['bassin'], R(P['hipr']))
    for b, p in (('dos', 'bassin'), ('torse', 'dos'), ('cou', 'torse'), ('tete', 'cou')): D[b] = D[p] @ about(HEAD[b], R(P[b]))
    D['lum_visiere'] = D['tete']; tq = D['torse'].to_quaternion(); s = P['sol'][0]
    for n, q in (('G', 1), ('D', -1)):
        cible = (D['torse'] @ Vector(P['main' + n])).lerp(Vector(P['main' + n]), s)
        D['bras' + n], D['avantbras' + n], C = ik(D['torse'], 'bras' + n, 'avantbras' + n, cible, tq.slerp(Quaternion(), s) @ Vector(P['coude' + n]))
        f = (TAIL['main' + n] - HEAD['main' + n]).normalized(); y = Vector((0, 1, 0)); y = (y - f * y.dot(f)).normalized(); x = y.cross(-f); K = Matrix((x, y, -f)).transposed().to_4x4(); w = P['poig' + n]; M = D['main' + n] = D['avantbras' + n] @ about(HEAD['main' + n], K @ R((w[0], w[1] * q, w[2] * q)) @ K.transposed())
        for k, e, d in (('griffeA', 1, 0), ('griffeB', 1, 1), ('pouce', -1, 2)): D[k + n] = M @ about(HEAD[k + n], Matrix.Rotation(math.radians(P['d' + n][d] * q * e), 4, y))
        pole = Vector((q * .30, -1, .25)); pole.rotate(D['bassin'].to_quaternion()); pole = pole.lerp(Vector((q, -.35, .35)), P['genou'][0])
        D['cuisse' + n], D['tibia' + n], A = ik(D['bassin'], 'cuisse' + n, 'tibia' + n, jarret(n, P['pied' + n], P['rot' + n]), pole); D['pied' + n] = T(A) @ R(P['rot' + n]) @ T(-HEAD['pied' + n])
        v = 'verin' + n; tb = D['tibia' + n]; h = tb @ HEAD[v]; Q = tb.to_quaternion(); vis = D['pied' + n] @ TAIL[v] - h; e = min(1, max(0, (abs(vis.length - 60) - 14) / 16)); vis = vis.normalized().lerp((A - h).normalized(), e * e * (3 - 2 * e)); OUVERT.append(e); Q = (Q @ (TAIL[v] - HEAD[v])).rotation_difference(vis) @ Q; D[v] = T(h) @ Q.to_matrix().to_4x4() @ T(-HEAD[v])   # le vérin vise la plaque du jarret, ou se replie le long du tibia si l'angle s'ouvre trop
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
    arm.animation_data.action = act; prev = {}; mini = []; ecart = []
    for f in sorted(set(list(range(0, n + 1, step)) + [n])):
        P = dict(fn(f)); D = solve(P)
        for n in 'GD':                                              # contrôle : la jambe atteint-elle le point demandé ?
            e = (D['pied' + n].to_translation() + D['pied' + n].to_3x3() @ HEAD['pied' + n] - jarret(n, P['pied' + n], P['rot' + n])).length; ecart.append((round(e, 1), f, n))
        D = solve(P); z, b = bas(D)
        for _ in range(5 if contact else 0):                        # chute : le tronc repose sur le sol, puis chaque bras
            zc = min((p @ np.array(D[b_]).T)[:, 2].min() for b_, p in PTS.items() if b_ in ('bassin', 'dos', 'torse', 'cou', 'tete') or b_.startswith(('cuisse', 'tibia'))); w = P['hip']
            if zc < 0: P['hip'] = (w[0], w[1], w[2] - zc)
            for n in 'GD':
                zm = min((p @ np.array(D[b_]).T)[:, 2].min() for b_, p in PTS.items() if b_[-1] == n and b_.startswith(('avantbras', 'main', 'griffe', 'pouce'))); w = P['main' + n]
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
            if b not in ('racine', 'lum_visiere'): pb.keyframe_insert('rotation_quaternion', frame=f)
            if b == 'bassin': pb.location = B.to_translation(); pb.keyframe_insert('location', frame=f)
            if b.startswith('lum_'): pb.scale = (max(.001, k),) * 3; pb.keyframe_insert('scale', frame=f)
    print('SOL', name, 'plus bas', min(mini), 'plus haut', max(mini), 'jambe trop courte', max(ecart), 'vérin replié', round(max(OUVERT), 2)); OUVERT.clear(); return act

# ================================================================= ANIMATIONS
sin = lambda x: math.sin(2 * math.pi * x); merged = lambda **k: {**BASE, **k}
def saccade(t, cles, d=4):                                          # tête d'oiseau : tourne en d images puis se fige
    v = cles[0][1]
    for (a, va), (b, vb) in zip(cles, cles[1:]):
        if t >= b: v = vb
        elif t > b - d: k = (t - b + d) / d; return va + (vb - va) * k * k * (3 - 2 * k)
    return v
TY = [(0, 0), (12, 26), (26, 20), (30, 30), (44, -8), (50, -30), (66, -24), (70, -34), (84, 0)]; TX = [(0, 0), (12, -6), (26, 6), (44, 8), (50, -4), (66, 9), (84, 0)]; TI = [(0, 0), (12, 0), (26, 13), (44, 0), (66, -14), (84, 0)]
def repos(f):                                                       # 3 s, boucle : accroupi, prêt à bondir ; griffes et tête jamais tranquilles
    t = f / 90; b = sin(2 * t); c = sin(t); y = saccade(f, TY); g = max(0, sin(3 * t + .1)); h = max(0, sin(3 * t + .55))
    return merged(hip=(3 * c, 4 + 1.5 * b, -14 + 3 * b), hipr=(2 - 1.2 * b, 1.2 * c, 2 * c), dos=(1, 0, y * .04), torse=(1 + 1.5 * b, 0, y * .12), cou=(-1, 0, y * .22), tete=(saccade(f, TX) - 2, saccade(f, TI), y * .72),
        mainG=(138, -48 + 2 * c, 306 + 3 * b), mainD=(-138, -44 - 2 * c, 304 - 3 * b), dG=(16 * g, 22 * h, 14 * g), dD=(20 * h, 14 * g, 12 * h), poigG=(4 * b, 0, 0), poigD=(-4 * b, 0, 0))
def pas(t, appui, long, haut, r0, r1, rv):                          # pointe de lame : appui à vitesse constante, puis lancer haut
    t %= 1
    if t < appui: k = t / appui; return -long / 2 + long * k, 0, float(np.interp(k, [0, .35, 1], [r0, 2, r1]))
    k = (t - appui) / (1 - appui); m = 1 - appui; h = k * k * k * (k * (6 * k - 15) + 10); v = long / appui * m   # raccord de vitesse aux deux bouts
    y = long / 2 - long * h + v * (k * (1 - k) ** 3 - k ** 3 * (1 - k)) * .6; return y, haut * math.sin(math.pi * k) ** 1.1, float(np.interp(k, [0, .35, .75, 1], [r1, rv, -10, r0]))
def marche(f):                                                      # 1,3 s, boucle : approche de prédateur, basse et souple
    t = f / 40; yg, zg, rg = pas(t, .6, 46, 34, -6, 16, 34); yd, zd, rd = pas(t + .5, .6, 46, 34, -6, 16, 34); s = math.cos(2 * math.pi * t); b = sin(2 * t - .1)
    return merged(hip=(6 * sin(t), 4, -24 + 4 * b), hipr=(6, 3 * sin(t), -6 * s), dos=(2, 0, 3 * s), torse=(4 + b, -2 * sin(t), 7 * s), cou=(-4, 0, -2 * s), tete=(-7 - 1.5 * b, 0, -2 * s), piedG=(92, yg - 44, zg), piedD=(-92, yd - 44, zd), rotG=(rg, 0, 0), rotD=(rd, 0, 0),
        mainG=(132, -58 + 18 * s, 318 + 4 * b), mainD=(-132, -58 - 18 * s, 318 + 4 * b), dG=(12, 16, 10), dD=(16, 12, 10))
def course(f):                                                      # 0,67 s, boucle : foulées bondissantes, buste couché, griffes en arrière
    t = f / 20; yg, zg, rg = pas(t, .42, 62, 74, -10, 34, 62); yd, zd, rd = pas(t + .5, .42, 62, 74, -10, 34, 62); s = math.cos(2 * math.pi * (t - .04)); b = -math.cos(4 * math.pi * (t - .21))
    return merged(hip=(5 * sin(t), 2, -20 + 11 * b), hipr=(15 - 2 * b, 3 * sin(t), -9 * s), dos=(4, 0, 4 * s), torse=(8 + 2 * b, -3 * sin(t), 11 * s), cou=(-9, 0, -3 * s), tete=(-15 - 2 * b, 0, -3 * s), piedG=(80, yg - 34, zg), piedD=(-80, yd - 34, zd), rotG=(rg, 0, 0), rotD=(rd, 0, 0),
        mainG=(118, 18 + 44 * s, 332 - 10 * s), mainD=(-118, 18 - 44 * s, 332 + 10 * s), coudeG=(.7, .8, .3), coudeD=(-.7, .8, .3), dG=(24, 28, 18), dD=(28, 24, 18))
R0 = repos(0); OUV = (-26, -20, -22); FER = (34, 38, 26)
ATTAQUE = {0: R0, 6: dict(hip=(0, 26, -74), hipr=(14, 0, 0), dos=(6, 0, 0), torse=(8, 0, 0), cou=(-10, 0, 0), tete=(-18, 0, 0), mainG=(150, 44, 330), mainD=(-150, 44, 330), coudeG=(.7, .6, .5), coudeD=(-.7, .6, .5), dG=OUV, dD=OUV), 7: dict(hip=(0, 24, -78)),
           10: dict(hip=(0, -34, 44), hipr=(-4, 0, 0), dos=(-6, 0, 0), torse=(-12, 0, 0), cou=(2, 0, 0), tete=(4, 0, 0), mainG=(122, -72, 520), mainD=(-122, -72, 520), coudeG=(1, .5, .2), coudeD=(-1, .5, .2), poigG=(-22, 0, 0), poigD=(-22, 0, 0), piedG=(88, 0, 34), piedD=(-88, 4, 30), rotG=(52, 0, 0), rotD=(56, 0, 0)),
           12: dict(hip=(0, -72, 40), piedG=(94, -90, 62), piedD=(-94, -84, 56), rotG=(4, 0, 0), rotD=(8, 0, 0), torse=(-6, 0, 6)),
           15: dict(hip=(0, -80, -46), hipr=(16, 0, 0), dos=(9, 0, 0), torse=(15, 0, -4), cou=(-12, 0, 0), tete=(-20, 0, 0), mainG=(24, -154, 366), mainD=(-40, -150, 338), coudeG=(1, .2, .1), coudeD=(-1, .2, .1), poigG=(24, 0, 0), poigD=(24, 0, 0), dG=FER, dD=FER, piedG=(100, -118, 0), piedD=(-100, -112, 0), rotG=(0, 0, 0), rotD=(0, 0, 0)),
           17: dict(hip=(0, -76, -58), mainG=(-8, -128, 318), mainD=(-6, -126, 296), torse=(18, 0, -6)), 19: {}, 22: dict(hip=(0, -34, -30), piedG=(102, -80, 30), piedD=(-102, -78, 0), rotG=(14, 0, 0), mainG=(110, -80, 330), mainD=(-112, -80, 326), poigG=(0, 0, 0), poigD=(0, 0, 0), dG=(10, 10, 6), dD=(10, 10, 6)), 25: dict(piedG=(106, -36, 0), rotG=(0, 0, 0), piedD=(-104, -66, 26), rotD=(12, 0, 0), hip=(0, -6, -22)), 30: R0}
COUP = {0: R0, 3: dict(hip=(8, 26, -6), hipr=(-10, 6, 14), dos=(-8, 4, 8), torse=(-13, 6, 14), cou=(-6, 0, 6), tete=(-10, 20, -28), mainG=(150, -40, 366), mainD=(-154, -6, 350), dG=OUV, dD=OUV, lum=(.25,)), 5: dict(lum=(1,)), 6: dict(lum=(.4,), piedD=(-108, -34, 14), rotD=(10, 0, 0)), 7: dict(lum=(1,)),
        10: dict(hip=(2, 10, -40), hipr=(8, -2, -4), dos=(6, 0, -3), torse=(9, -2, -6), cou=(-3, 0, 0), tete=(4, -14, 12), piedD=(-108, -52, 0), rotD=(0, 0, 0), mainG=(128, -62, 318), mainD=(-132, -58, 314), dG=(20, 20, 14), dD=(20, 20, 14)), 13: dict(tete=(-6, 8, -6)), 20: R0}
MORT = {0: R0, 4: dict(hip=(6, 28, -8), hipr=(-12, 5, 10), dos=(-10, 4, 6), torse=(-14, 6, 10), cou=(-8, 0, 0), tete=(-14, 18, -24), mainG=(148, -44, 380), mainD=(-150, -20, 372), dG=OUV, dD=OUV, lum=(.2,)), 6: dict(lum=(1,)), 8: dict(lum=(.15,), tete=(-8, -20, 14)), 10: dict(lum=(.9,), hip=(0, 26, -50), hipr=(2, 0, 0), dos=(2, 0, 0), torse=(6, 0, 0)), 13: dict(lum=(.1,)), 15: dict(lum=(.7,)),
        18: dict(hip=(0, 34, -150), hipr=(16, 3, 0), dos=(8, 0, 0), torse=(14, 0, -5), cou=(4, 0, 0), tete=(12, 14, 8), piedG=(130, 14, 0), piedD=(-132, 6, 0), rotG=(24, 0, 14), rotD=(22, 0, -14), genou=(.7,), mainG=(168, -96, 300), mainD=(-168, -90, 300), dG=(6, 6, 4), dD=(6, 6, 4), lum=(.4,)),
        22: dict(hip=(0, 38, -168), torse=(18, 0, -5), tete=(18, 16, 8), lum=(.5,)), 25: dict(lum=(.05,)), 27: dict(lum=(.35,)),
        33: dict(hip=(0, 46, -262), hipr=(62, 4, 0), dos=(4, 0, 0), torse=(2, 0, 0), cou=(-14, 0, 6), tete=(-34, 18, 20), piedG=(146, 172, 0), piedD=(-138, 190, 0), rotG=(96, 0, 18), rotD=(100, 0, -14), genou=(1,), sol=(1,), mainG=(150, -148, 40), mainD=(-128, -196, 40), coudeG=(1, .1, .6), coudeD=(-1, .1, .6), poigG=(-30, 0, 0), poigD=(-30, 0, 0), dG=(-10, -6, 0), dD=(-6, -10, 0), lum=(.1,)),
        36: dict(hip=(0, 46, -252), lum=(0,)), 40: dict(hip=(0, 47, -264), tete=(-30, 26, 22)), 50: {}}
ANIMS = [('repos', 90, repos, 1, False), ('marche', 40, marche, 1, False), ('course', 20, course, 1, False), ('attaque', 30, lambda f: mixp(ATTAQUE, f), 1, False), ('coup', 20, lambda f: mixp(COUP, f), 1, False), ('mort', 50, lambda f: mixp(MORT, f), 1, True)]
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
acts = {n: bake(n, k, fn, st, c) for n, k, fn, st, c in ANIMS}
arm.animation_data.action = acts['repos']; sc.frame_start, sc.frame_end = 0, 90; sc.frame_set(0)
if '--essai' not in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=HERE + '/rapide.blend'); out = 'E:/JeuxZombieSurvie/apps/web/public/models/rapide.glb'
    bpy.ops.object.select_all(action='DESELECT'); [bpy.data.objects[n].select_set(True) for n in ('Squelette', 'Rapide')]
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='ACTIONS', export_image_format='WEBP', export_image_quality=88, export_yup=True, export_optimize_animation_size=True, export_def_bones=False)
    print('GLB', round(os.path.getsize(out) / 1e6, 2), 'Mo')
