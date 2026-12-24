"""Animations du Combattant de mêlée et export GLB (mêmes outils de pose que la Tireuse).
Usage : blender -b --factory-startup combattant_base.blend --python anim.py"""
import os
_src = open('E:/JeuxZombieSurvie/art/tireuse/anim.py', encoding='utf-8').read(); exec(_src[:_src.index("# ---------------------------------------------------------------- description d'une pose")].replace("bpy.data.scenes['Tireuse']", "bpy.data.scenes['Combattant']"))
_i = _src.index('def bake('); exec(_src[_i:_src.index('# =====', _i)])
HERE = 'E:/JeuxZombieSurvie/art/combattant'
if 'E:/JeuxZombieSurvie/art/tireuse' not in sys.path: sys.path.insert(0, 'E:/JeuxZombieSurvie/art/tireuse')
import mains
MAIN = mains.paire('combattant'); globals().update(mains.POSES); INFO, PRISES = {}, {}; KM = mains.PERSOS['combattant'][2]
# batte : G = milieu du manche, m = direction du bout ; tenue 1 = la main serre le manche, 0 = main libre (poignet dans le repère du buste)
BASE = dict(hip=(0, 0, -5), hipr=(0, 0, 0), dos=(0, 0, 0), torse=(0, 0, 0), cou=(0, 0, 0), tete=(0, 0, 0), piedG=(66, -8, 52), piedD=(-66, 14, 52), rotG=(0, 0, 0), rotD=(0, 0, 0), ortG=(0,), ortD=(0,), genou=(0,), sol=(0,), rel=(1,),
            G=(-100, -68, 416), m=(-.15, .60, .79), up=(1, 0, 0), tenueD=(1,), tenueG=(0,), phiD=(0,), phiG=(0,), mainG=(140, -14, 318), fG=(.02, -.28, -.96), pG=(-.95, .2, -.1), oriG=(.7,), curlG=REL, coudeG=(.75, .7, -.1), mainD=(-140, -14, 318), fD=(-.02, -.28, -.96), pD=(.95, .2, -.1), oriD=(.7,), curlD=REL, coudeD=(-.5, .2, -.9))
EB_, ZG = .56, 59.2; RB = [(25, 9.2), (60, 9.1), (109, 9.4), (112, 8.1), (145, 11.2), (172, 13.8)]; POSE_M = dict(D=(24, -13), G=(-18, 0))   # (place de la main sur le manche, inclinaison des doigts)
def manche(q, ph, m, u):
    n = 'D' if q < 0 else 'G'; s, th = POSE_M[n]; ph, th = math.radians(ph), math.radians(th); r = m.cross(u); p = -(r * math.cos(ph) + u * math.sin(ph)); s0 = p.cross(m) if q < 0 else m.cross(p); f = s0 * math.cos(th) + m * math.sin(th); return f, p, m * s - f * 23 * KM - p * (5.2 * KM + 9.2)
def prise(q):
    if q not in PRISES:
        n = 'D' if q < 0 else 'G'; f, p, w = manche(q, 0, Vector((0, 0, 1)), Vector((-1, 0, 0))); F0 = frame((TAIL['main' + n] - HEAD['main' + n]).normalized(), (-q, 0, 0)); M = T(w) @ (frame(f, p) @ F0.transposed()).to_4x4() @ T(-HEAD['main' + n])
        def dist(v): v = M @ v; return math.hypot(v.x, v.y) - float(np.interp(v.z + ZG, *zip(*RB)))
        g, t = MAIN[q].serrer(dist, None, (62, 104, 72)); PRISES[q] = tuple(g) + tuple(t)
    return PRISES[q]
def solve(P):
    D = {'racine': Matrix.Identity(4)}; D['bassin'] = T(P['hip']) @ about(HEAD['bassin'], R(P['hipr']))
    for b, p in (('dos', 'bassin'), ('torse', 'dos'), ('cou', 'torse'), ('tete', 'cou')): D[b] = D[p] @ about(HEAD[b], R(P[b]))
    for b in ('echarpe1', 'echarpe2'): D[b] = D['torse']
    rel = P['rel'][0]; tq = D['torse'].to_quaternion(); G = (D['torse'] @ Vector(P['G'])).lerp(Vector(P['G']), 1 - rel); m0, u0 = Vector(P['m']).normalized(), Vector(P['up'])
    m = ((tq @ m0) * rel + m0 * (1 - rel)).normalized(); u = (tq @ u0) * rel + u0 * (1 - rel); u = (u - m * u.dot(m)).normalized(); D['fusil'] = T(G) @ (frame(m, u) @ frame((0, 0, 1), (-1, 0, 0)).transposed()).to_4x4() @ T(-HEAD['fusil'])
    for n, q in (('G', 1), ('D', -1)):
        h = P['tenue' + n][0]; f1, p1, w1 = manche(q, P['phi' + n][0], m, u); libre = (D['torse'] @ Vector(P['main' + n])).lerp(Vector(P['main' + n]), P['sol'][0]); tgt = libre.lerp(G + w1, h)
        D['bras' + n], D['avantbras' + n], C = ik(D['torse'], 'bras' + n, 'avantbras' + n, tgt, tq @ Vector(P['coude' + n])); f0 = (TAIL['main' + n] - HEAD['main' + n]).normalized(); F0 = frame(f0, (-q, 0, 0)); qf = D['avantbras' + n].to_quaternion()
        fr_ = tq.slerp(Quaternion(), P['sol'][0]); Rl = qf.slerp((frame(fr_ @ Vector(P['f' + n]), fr_ @ Vector(P['p' + n])) @ F0.transposed()).to_quaternion(), P['ori' + n][0]); Rh = Rl.slerp((frame(f1, p1) @ F0.transposed()).to_quaternion(), h)
        fa = (qf @ (TAIL['avantbras' + n] - HEAD['avantbras' + n])).normalized(); INFO[n] = (round(math.degrees(fa.angle(Rh @ f0))), round((C - tgt).length, 1)); ax = (TAIL['avantbras' + n] - HEAD['avantbras' + n]).normalized(); dq = qf.inverted() @ Rh; tw = 2 * math.atan2(Vector(dq[1:]).dot(ax), dq[0]); tw = (tw + math.pi) % (2 * math.pi) - math.pi; INFO['t' + n] = round(math.degrees(tw))
        E = D['avantbras' + n]; D['avantbras' + n] = E @ about(HEAD['avantbras' + n], Quaternion(ax, tw * .55).to_matrix().to_4x4()); D['main' + n] = T(C) @ Rh.to_matrix().to_4x4() @ T(-HEAD['main' + n])
        c = [x * h + y * (1 - h) for x, y in zip(prise(q), P['curl' + n])] if h > .01 else P['curl' + n]; MAIN[q].articuler(D, n, c[:16], c[16:])
        fr = P['rot' + n]; pole = Vector((q * .24, -1, .1)); pole.rotate(D['bassin'].to_quaternion()); pole = pole.lerp(Vector((q * .25, -.2, -1)), P['genou'][0]) if P['genou'][0] else pole
        but = Vector(P['pied' + n]); Rp = R((fr[0], fr[1], fr[2] - q * 4)); Ro = about(HEAD['orteils' + n], R((P['ort' + n][0], 0, 0)))   # la cheville monte dès que la botte toucherait le sol
        def bas(z): Mp = T((but.x, but.y, z)) @ Rp @ T(-HEAD['pied' + n]); return min([(Mp @ Ro @ Vector((q * x, y, h))).z for x, y, h in ((90, -92, 1), (62, -88, 1), (104, -84, 1), (86, -90, 34), (82, -74, 46))] + [(Mp @ Vector((q * x, y, h))).z for x, y, h in ((62, 50, 1), (82, -52, 0), (66, 46, 30))])
        but.z += max(0, -bas(but.z))
        D['cuisse' + n], D['tibia' + n], A = ik(D['bassin'], 'cuisse' + n, 'tibia' + n, but, pole); D['pied' + n] = T(A) @ Rp @ T(-HEAD['pied' + n]); D['orteils' + n] = D['pied' + n] @ Ro
    return D
def regler(P, avant=None):
    """Tourne chaque main autour du manche jusqu'à la position où le poignet est le plus droit et l'avant-bras le moins tordu."""
    P = dict(P)
    for n in 'DG':
        if P['tenue' + n][0] < .5: P['phi' + n] = avant['phi' + n] if avant else (0,); continue
        L = []
        for a in range(-180, 180, 10): solve({**P, 'phi' + n: (a,)}); L.append((INFO[n][0] + .22 * max(0, abs(INFO['t' + n]) - 50) + 30 * INFO[n][1], a))
        a = min(L)[1]
        if avant: a0 = avant['phi' + n][0]; a = a0 + (a - a0 + 180) % 360 - 180
        P['phi' + n] = (a,)
    return P
def suite(keys):
    """Interpolation entre poses clés ; 'passe' = image traversée sans ralentir (élan d'un coup)."""
    ks = sorted(keys); full, cur, av = {}, dict(BASE), None; vite = {k for k in ks if keys[k].get('passe')}
    for k in ks: cur = {**cur, **{a: b for a, b in keys[k].items() if a != 'passe'}}; av = regler(cur, av) if k != ks[-1] or 'phiD' not in full.get(ks[0], {}) else {**cur, **{x: tuple(av[x][0] + (full[ks[0]][x][0] - av[x][0] + 180) % 360 - 180 for _ in (0,)) for x in ('phiD', 'phiG')}}; full[k] = av
    A = {n: np.array([np.array(full[k][n], float) for k in ks]) for n in BASE}
    def pente(n, i): return (A[n][i + 1] - A[n][i - 1]) / (ks[i + 1] - ks[i - 1]) if ks[i] in vite else 0 * A[n][i]
    def f_(f):
        if f <= ks[0]: return full[ks[0]]
        if f >= ks[-1]: return full[ks[-1]]
        i = next(i for i in range(len(ks) - 1) if f <= ks[i + 1]); d = ks[i + 1] - ks[i]; t = (f - ks[i]) / d; h = (2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2)
        return {n: tuple(h[0] * A[n][i] + h[1] * d * pente(n, i) + h[2] * A[n][i + 1] + h[3] * d * pente(n, i + 1)) for n in BASE}
    return f_

# ================================================================= ANIMATIONS
sin = lambda x: math.sin(2 * math.pi * x)
_b = regler({**BASE, 'hip': (-4, 0, -8)}); PHI = dict(phiD=_b['phiD'], phiG=_b['phiG'])
def merged(**k): return {**BASE, **PHI, **k}
def repos(f):                                                       # 3 s, boucle : batte posée sur l'épaule droite
    t = f / 90; b = sin(t); return merged(hip=(-4 + 1.6 * sin(t), 0, -8 + .9 * b), hipr=(0, 1.0, 2 + sin(t)), dos=(.8 * b, -.5, 0), torse=(-1.3 * b, -.4, -2), cou=(.5 * b, 0, 0), tete=(1 + .8 * sin(t + .15), 1.2 * sin(t), 7 * sin(t + .1)), piedG=(68, -16, 52), piedD=(-66, 16, 52), rotG=(0, 0, 8), rotD=(0, 0, -8), G=(-100, -68, 416 + 1.2 * b), mainG=(138 + b, -20 + 1.5 * sin(t - .1), 320 + 1.2 * b))
def foot(t):
    t %= 1
    if t < .6: k = t / .6; return -44 + 90 * k, 52 + np.interp(k, [0, .14, .6, 1], [6, 0, 0, 17]), np.interp(k, [0, .14, .6, 1], [-18, 0, 0, 32]), np.interp(k, [0, .6, 1], [0, 0, -28])
    k = (t - .6) / .4; e = k * k * (3 - 2 * k); return 46 - 90 * e, 52 + 17 * (1 - k) + 6 * k + 22 * math.sin(math.pi * k), np.interp(k, [0, .35, .8, 1], [32, 28, -13, -18]), np.interp(k, [0, .4, 1], [-28, 0, 0])
def marche(f):                                                      # 1 s, boucle, sur place : pas lourd, épaules qui roulent
    t = f / 30; yg, zg, rg, tg = foot(t); yd, zd, rd, td = foot(t + .5); s = math.cos(2 * math.pi * t); w = sin(2 * t)
    return merged(hip=(6 * sin(t + .02), 0, -13 + 4.5 * sin(2 * t - .1)), hipr=(3, 2.4 * sin(t), -7 * s), dos=(2, -1.6 * sin(t), 5 * s), torse=(3, -2.2 * sin(t), 7 * s), cou=(-1, 0, -2 * s), tete=(-3 - 1.2 * w, 0, -4 * s), piedG=(50, yg, zg), piedD=(-50, yd, zd), rotG=(rg, 0, 5), rotD=(rd, 0, -5), ortG=(tg,), ortD=(td,),
        G=(-100, -68, 416 + 1.6 * sin(2 * t - .2)), mainG=(136, -16 + 46 * s, 322 + 9 * abs(s) - 6 * s), fG=(.02, -.4 + .28 * s, -.92), curlG=concat_(POING, REL, .45))
def concat_(a, b, k): return tuple(x * k + y * (1 - k) for x, y in zip(a, b))
def foulee(t):
    t %= 1
    if t < .36: k = t / .36; return -56 + 122 * k, 52 + np.interp(k, [0, .5, 1], [3, 0, 19]), np.interp(k, [0, .25, .55, 1], [-8, 0, 4, 40]), np.interp(k, [0, .5, 1], [0, 0, -28])
    k = (t - .36) / .64; e = k * k * (3 - 2 * k); return 66 - 122 * e + 16 * math.sin(math.pi * k) * (1 - k), 52 + 19 * (1 - k) + 3 * k + 58 * math.sin(math.pi * min(1, k * 1.05)) ** 1.2 * (1 - .35 * k), np.interp(k, [0, .3, .7, 1], [40, 60, 14, -8]), np.interp(k, [0, .3, 1], [-28, 0, 0])
def course(f):                                                      # 0,67 s, boucle : charge, batte sur l'épaule
    t = f / 20; yg, zg, rg, tg = foulee(t); yd, zd, rd, td = foulee(t + .5); s = math.cos(2 * math.pi * (t - .02)); b = sin(2 * t - .17)
    return merged(hip=(3 * sin(t), -4, -20 + 7 * b), hipr=(11, 2 * sin(t), -9 * s), dos=(6, 0, 6 * s), torse=(7, -2 * sin(t), 9 * s), cou=(-6, 0, -3 * s), tete=(-14, 0, -5 * s), piedG=(40, yg, zg), piedD=(-40, yd, zd), rotG=(rg, 0, 5), rotD=(rd, 0, -5), ortG=(tg,), ortD=(td,),
        G=(-100, -72, 418 + 3 * b), mainG=(112 - 10 * max(0, -s), -56 + 66 * s, 386 - 26 * s), fG=(-.25, -.8 + .25 * s, .35 - .75 * s), pG=(-1, 0, 0), oriG=(.75,), curlG=POING, coudeG=(.6, 1, -.2))
REP0 = {**repos(0)}
ATTAQUE = suite({0: REP0,
    4: dict(hip=(-4, 4, -14), hipr=(0, 0, -8), torse=(0, 0, -12), G=(-84, -84, 426), m=(-.22, .45, .87), tenueG=(.6,), mainG=(40, -90, 400), coudeG=(.8, .1, -.6), tete=(2, 0, 14), passe=1),
    9: dict(hip=(-8, 10, -20), hipr=(0, 0, -20), dos=(0, 0, -13), torse=(-4, 0, -24), tete=(4, 0, 46), G=(-46, -96, 430), m=(-.42, .52, .74), tenueG=(1,), coudeG=(.8, .1, -.6), coudeD=(-.9, .2, -.35), piedG=(62, -34, 52), piedD=(-70, 34, 52), rotD=(0, 0, -34)),
    13: dict(hip=(-2, -4, -22), hipr=(3, 0, 2), dos=(3, 0, 2), torse=(4, 0, 4), tete=(2, 0, -4), G=(-46, -92, 400), m=(-.80, -.58, .12), coudeG=(.6, -.4, -.7), piedG=(62, -52, 52), passe=1),
    15: dict(hip=(2, -10, -23), hipr=(4, 0, 14), dos=(4, 0, 9), torse=(5, 0, 14), tete=(0, 0, -30), G=(-6, -94, 406), m=(-.30, -.94, -.06), coudeD=(-.6, 0, -.8), coudeG=(.6, -.35, -.75), passe=1),
    18: dict(hip=(4, -10, -22), hipr=(4, 0, 24), dos=(3, 0, 13), torse=(3, 0, 22), tete=(2, 0, -48), G=(4, -110, 408), m=(.56, -.80, .10), coudeG=(.45, .1, -.95), rotD=(20, 0, -20), piedD=(-64, 30, 58), ortD=(-18,), passe=1),
    22: dict(hip=(4, -8, -20), hipr=(3, 0, 28), torse=(0, 0, 26), tete=(2, 0, -54), G=(30, -108, 420), m=(.80, -.38, .48), coudeG=(.5, .1, -.9)),
    28: dict(hip=(0, 0, -14), hipr=(1, 0, 8), dos=(1, 0, 3), torse=(0, 0, 4), tete=(2, 0, -10), G=(-58, -106, 412), m=(-.05, -.35, .93), tenueG=(.35,), mainG=(96, -50, 350), coudeD=(-.6, .2, -.8), rotD=(0, 0, -8), piedD=(-66, 16, 52), ortD=(0,), passe=1), 36: REP0})
COUP = suite({0: REP0, 4: dict(hip=(-4, 16, -16), hipr=(-7, 0, 8), dos=(-8, 0, 6), torse=(-11, 5, 10), cou=(-6, 0, 0), tete=(-13, 8, -12), piedD=(-68, 36, 54), G=(-98, -76, 420), m=(-.18, .52, .83), mainG=(104, -84, 392), fG=(-.3, -.72, .5), pG=(-.4, -.8, -.4), curlG=OUVERT, coudeG=(.9, .3, -.5)), 9: dict(hip=(0, 10, -18), dos=(7, 0, 2), torse=(9, 0, 0), cou=(4, 0, 0), tete=(10, 0, 0), hipr=(4, 0, 2)), 21: REP0})
MORT = suite({0: REP0, 5: dict(hip=(0, 14, -16), hipr=(-6, 0, 4), dos=(-9, 0, 0), torse=(-12, 0, 6), tete=(-18, 6, -8), G=(-108, -80, 412), m=(-.3, .3, .9), mainG=(120, -60, 372)),
    18: dict(hip=(0, 8, -160), hipr=(2, 0, 0), dos=(14, 0, 0), torse=(18, 0, 0), cou=(10, 0, 0), tete=(20, 0, 0), piedG=(60, 130, 42), piedD=(-60, 134, 42), rotG=(158, 0, 0), rotD=(158, 0, 0), genou=(1,), sol=(1,), tenueD=(0,), rel=(0,), G=(-150, -92, 60), m=(-.35, -.75, .1), mainG=(124, -56, 200), mainD=(-128, -62, 206), oriG=(0,), oriD=(0,)),
    22: dict(hip=(0, 2, -162), G=(-152, -104, 15), m=(-.42, -.9, .02)), 34: dict(hip=(0, -96, -240), hipr=(89, 0, 0), dos=(2, 0, 0), torse=(-1, 0, 0), cou=(4, 0, 0), tete=(8, 0, 46), piedG=(66, 168, 44), piedD=(-62, 172, 44), rotG=(168, 0, 10), rotD=(168, 0, -10), mainG=(150, -296, 20), mainD=(-150, -272, 20), oriG=(1,), oriD=(1,), fG=(-.15, -.98, -.02), fD=(.15, -.98, -.02), pG=(0, 0, -1), pD=(0, 0, -1), coudeG=(1, .5, .3), coudeD=(-1, .5, .3)), 37: dict(hip=(0, -97, -236)), 41: dict(hip=(0, -97, -240)), 50: {}})
ANIMS = [('repos', 90, repos, 3), ('marche', 30, marche, 1), ('course', 20, course, 1), ('attaque', 36, ATTAQUE, 1), ('coup', 21, COUP, 1), ('mort', 50, MORT, 1)]
if __name__ == '__main__' and 'MESURE' in os.environ:
    for n, k, fn, _ in ANIMS:
        L = []
        for f in range(k + 1): P_ = fn(f); solve(P_); L.append((f, INFO['D'], INFO['tD'], INFO['G'], INFO['tG'], P_['tenueD'][0], P_['tenueG'][0]))
        print('PLI', n, 'droit', max((x[1][0], x[0]) for x in L), 'torsion', max((abs(x[2]), x[0]) for x in L), 'gauche', max((x[3][0], x[0]) for x in L), 'torsion', max((abs(x[4]), x[0]) for x in L), 'écart', max(max((x[1][1], x[0]), (x[3][1], x[0])) for x in L))
    raise SystemExit
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
acts = {n: bake(n, k, fn, st) for n, k, fn, st in ANIMS}
arm.animation_data.action = acts['repos']; sc.frame_start, sc.frame_end = 0, 90; sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=HERE + '/combattant.blend')

# ================================================================= EXPORT
out = 'E:/JeuxZombieSurvie/apps/web/public/models/combattant.glb'
bpy.ops.object.select_all(action='DESELECT')
for n in ('Squelette', 'Combattant', 'Batte'): bpy.data.objects[n].select_set(True)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='ACTIONS', export_image_format='WEBP', export_image_quality=88, export_yup=True, export_optimize_animation_size=True, export_def_bones=False)
print('GLB', round(os.path.getsize(out) / 1e6, 2), 'Mo')
