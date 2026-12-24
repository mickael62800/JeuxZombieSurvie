"""Animations de la Médecin et export GLB (mêmes outils de pose que la Tireuse).
Usage : blender -b --factory-startup medecin_base.blend --python anim.py"""
import os
_src = open('E:/JeuxZombieSurvie/art/tireuse/anim.py', encoding='utf-8').read(); exec(_src[:_src.index("# ---------------------------------------------------------------- description d'une pose")].replace("bpy.data.scenes['Tireuse']", "bpy.data.scenes['Medecin']"))
_i = _src.index('def mixp('); exec(_src[_i:_src.index('def bake(')])
HERE = 'E:/JeuxZombieSurvie/art/medecin'
if 'E:/JeuxZombieSurvie/art/tireuse' not in sys.path: sys.path.insert(0, 'E:/JeuxZombieSurvie/art/tireuse')
import mains
MAIN = mains.paire('medecin'); globals().update(mains.POSES)
# mains : position du poignet dans le repère du buste ; f = direction des doigts, p = côté paume ; ori = 1 pour imposer cette orientation ; curl = fermeture des doigts
BASE = dict(hip=(0, 0, 0), hipr=(0, 0, 0), dos=(0, 0, 0), torse=(0, 0, 0), cou=(0, 0, 0), tete=(0, 0, 0), piedG=(50, 4, 48), piedD=(-50, 10, 48), rotG=(0, 0, 0), rotD=(0, 0, 0), ortG=(0,), ortD=(0,), genou=(0,), sol=(0,),
            mainG=(100, -8, 303), fG=(.12, -.22, -.97), pG=(-.95, .1, -.1), oriG=(.7,), curlG=REL, coudeG=(.65, .75, -.2), mainD=(-104, -20, 318), fD=(-.10, -.45, -.88), pD=(.95, -.1, -.1), oriD=(.7,), curlD=REL, coudeD=(-.65, .75, -.2),
            sac=(0, 0, 0), ste=(0, 0, 0), bande=(0,))
def solve(P):
    D = {'racine': Matrix.Identity(4), 'fusil': Matrix.Identity(4)}
    D['bassin'] = T(P['hip']) @ about(HEAD['bassin'], R(P['hipr']))
    for b, p in (('dos', 'bassin'), ('torse', 'dos'), ('cou', 'torse'), ('tete', 'cou')): D[b] = D[p] @ about(HEAD[b], R(P[b]))
    for b in ('echarpe1', 'echarpe2'): D[b] = D['torse']
    tq = D['torse'].to_quaternion(); D['stetho'] = D['torse'] @ about(HEAD['stetho'], R(P['ste'])); av = {}
    for n, q in (('G', 1), ('D', -1)):
        tgt = (D['torse'] @ Vector(P['main' + n])).lerp(Vector(P['main' + n]), P['sol'][0])
        D['bras' + n], D['avantbras' + n], C = ik(D['torse'], 'bras' + n, 'avantbras' + n, tgt, tq @ Vector(P['coude' + n]))
        f0 = (TAIL['main' + n] - HEAD['main' + n]).normalized(); F0 = frame(f0, (-q, 0, 0)); qf = D['avantbras' + n].to_quaternion(); f, p = Vector(P['f' + n]), Vector(P['p' + n]); fr_ = tq.slerp(Quaternion(), P['sol'][0]); f = fr_ @ f; p = fr_ @ p
        Rh = qf.slerp((frame(f, p) @ F0.transposed()).to_quaternion(), P['ori' + n][0]); fa = (qf @ (TAIL['avantbras' + n] - HEAD['avantbras' + n])).normalized(); INFO[n] = (round(math.degrees(fa.angle(Rh @ f0))), round((C - tgt).length, 1))
        ax = (TAIL['avantbras' + n] - HEAD['avantbras' + n]).normalized(); dq = qf.inverted() @ Rh; tw = 2 * math.atan2(Vector(dq[1:]).dot(ax), dq[0]); tw = (tw + math.pi) % (2 * math.pi) - math.pi
        E = D['avantbras' + n]; D['avantbras' + n] = E @ about(HEAD['avantbras' + n], Quaternion(ax, tw * .55).to_matrix().to_4x4()); D['main' + n] = T(C) @ Rh.to_matrix().to_4x4() @ T(-HEAD['main' + n])
        c = P['curl' + n]; MAIN[q].articuler(D, n, c[:16], c[16:])
        fr = P['rot' + n]; pole = Vector((q * .22, -1, .1)); pole.rotate(D['bassin'].to_quaternion()); pole = pole.lerp(Vector((q * .25, -.2, -1)), P['genou'][0]) if P['genou'][0] else pole
        D['cuisse' + n], D['tibia' + n], A = ik(D['bassin'], 'cuisse' + n, 'tibia' + n, P['pied' + n], pole)
        D['pied' + n] = T(A) @ R((fr[0], fr[1], fr[2] - q * 4)) @ T(-HEAD['pied' + n]); D['orteils' + n] = D['pied' + n] @ about(HEAD['orteils' + n], R((P['ort' + n][0], 0, 0)))
        v = D['bassin'].to_quaternion().inverted() @ (D['tibia' + n] @ HEAD['tibia' + n] - D['cuisse' + n] @ HEAD['cuisse' + n]); av[n] = math.degrees(math.atan2(-v.y, -v.z)); lat = math.degrees(math.atan2(v.x * q, -v.z)) - 5
        # pans du manteau : ils s'ouvrent quand la cuisse les pousse et reviennent sinon
        fa_, ar_ = max(-3, av[n] * .92), min(4, av[n] * .80); D['pan_av' + n] = D['bassin'] @ about(HEAD['pan_av' + n], R((-fa_, 0, 0)) @ R((0, -q * max(0, lat) * .8, 0))); D['pan_ar' + n] = D['bassin'] @ about(HEAD['pan_ar' + n], R((-ar_, 0, 0)) @ R((0, -q * max(0, lat) * .8, 0)))
    s = P['sac']; D['sacoche'] = D['bassin'] @ about(HEAD['sacoche'], R((s[0] - max(0, av['D']) * .30, s[1] + max(0, av['D']) * .14, s[2])))
    D['bande'] = D['mainD']; TAILLE['bande'] = max(.001, P['bande'][0]); return D
INFO, TAILLE = {}, {}
def bake(name, n, fn, step=1):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    if not arm.animation_data: arm.animation_data_create()
    arm.animation_data.action = act; prev = {}
    for f in sorted(set(list(range(0, n + 1, step)) + [n])):
        D = solve(fn(f))
        for b in ORDER:
            Dm = D[b].copy(); Dm.translation = Dm.translation * S; Mx = Dm @ REST[b]; pb = arm.pose.bones[b]
            if PAR[b]: Dp = D[PAR[b]].copy(); Dp.translation = Dp.translation * S; B = (REST[PAR[b]].inverted() @ REST[b]).inverted() @ (Dp @ REST[PAR[b]]).inverted() @ Mx
            else: B = REST[b].inverted() @ Mx
            q = B.to_quaternion()
            if b in prev and prev[b].dot(q) < 0: q.negate()
            prev[b] = q.copy(); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=f)
            if b == 'bassin': pb.location = B.to_translation(); pb.keyframe_insert('location', frame=f)
            if b == 'bande': pb.scale = (TAILLE[b],) * 3; pb.keyframe_insert('scale', frame=f)
    return act

# ================================================================= ANIMATIONS
sin = lambda x: math.sin(2 * math.pi * x)
def merged(**k): return {**BASE, **k}
SAC = dict(mainD=(-95, -12, 347), fD=(.30, -.92, -.30), pD=(.05, -.15, -1), oriD=(1,), curlD=SACM, coudeD=(-.8, .75, .05))                        # main droite posée sur la sacoche
def repos(f):                                                       # 3 s, boucle : une main sur la sacoche, l'autre le long du corps
    t = f / 90; b = sin(t); return merged(hip=(-3 + 1.4 * sin(t), 0, -4 + .9 * b), hipr=(0, 1.0, 1.0 * sin(t)), dos=(.8 * b, -.6, 0), torse=(.6 - 1.4 * b, -.4, 0), cou=(.5 * b, 0, 0), tete=(-1 + .8 * sin(t + .15), 1.5 * sin(t), 8 * sin(t + .1)),
        piedG=(54, -10, 48), piedD=(-50, 12, 48), rotG=(0, 0, 8), rotD=(0, 0, -8), **{**SAC, 'mainD': (-95, -14, 354 + 1.0 * b)}, mainG=(98 + b, -12 + 1.5 * sin(t - .1), 304 + 1.2 * b), sac=(.6 * sin(t - .2), 0, 0), ste=(1.5 * sin(t - .15), 0, 1.2 * sin(t - .3)))
def foot(t):
    t %= 1
    if t < .6: k = t / .6; return -38 + 78 * k, 48 + np.interp(k, [0, .14, .6, 1], [5, 0, 0, 15]), np.interp(k, [0, .14, .6, 1], [-20, 0, 0, 34]), np.interp(k, [0, .6, 1], [0, 0, -30])
    k = (t - .6) / .4; e = k * k * (3 - 2 * k); return 40 - 78 * e, 48 + 15 * (1 - k) + 5 * k + 20 * math.sin(math.pi * k), np.interp(k, [0, .35, .8, 1], [34, 30, -14, -20]), np.interp(k, [0, .4, 1], [-30, 0, 0])
def marche(f):                                                      # 1 s, boucle, sur place
    t = f / 30; yg, zg, rg, tg = foot(t); yd, zd, rd, td = foot(t + .5); s = math.cos(2 * math.pi * t); w = sin(2 * t)
    return merged(hip=(4 * sin(t + .02), 0, -8 + 4 * sin(2 * t - .1)), hipr=(2, 2.2 * sin(t), -7 * s), dos=(1.5, -1.4 * sin(t), 5 * s), torse=(2, -1.4 * sin(t), 7 * s), cou=(-1, 0, -2 * s), tete=(-3 - 1.2 * w, 0, -4 * s),
        piedG=(37, yg, zg), piedD=(-37, yd, zd), rotG=(rg, 0, 3), rotD=(rd, 0, -3), ortG=(tg,), ortD=(td,),
        mainG=(97, -10 + 40 * s, 310 + 8 * abs(s) - 5 * s), fG=(.05, -.35 + .25 * s, -.93), mainD=(-106, -28 - 24 * s, 326 + 6 * s), fD=(-.05, -.55 - .2 * s, -.8), curlG=REL, curlD=REL, sac=(3 * sin(2 * t - .2), 2 * sin(t - .15), 0), ste=(5 * sin(2 * t - .2), 0, 5 * sin(t - .2)))
def foulee(t):
    t %= 1
    if t < .34: k = t / .34; return -50 + 112 * k, 48 + np.interp(k, [0, .5, 1], [3, 0, 17]), np.interp(k, [0, .25, .55, 1], [-8, 0, 4, 42]), np.interp(k, [0, .5, 1], [0, 0, -30])
    k = (t - .34) / .66; e = k * k * (3 - 2 * k); return 62 - 112 * e + 16 * math.sin(math.pi * k) * (1 - k), 48 + 17 * (1 - k) + 3 * k + 60 * math.sin(math.pi * min(1, k * 1.05)) ** 1.2 * (1 - .35 * k), np.interp(k, [0, .3, .7, 1], [42, 62, 14, -8]), np.interp(k, [0, .3, 1], [-30, 0, 0])
def course(f):                                                      # 0,6 s, boucle : bras gauche qui pompe, main droite qui retient la sacoche
    t = f / 18; yg, zg, rg, tg = foulee(t); yd, zd, rd, td = foulee(t + .5); s = math.cos(2 * math.pi * (t - .02)); b = sin(2 * t - .17)
    return merged(hip=(2.5 * sin(t), -4, -16 + 7 * b), hipr=(9, 2 * sin(t), -10 * s), dos=(5, 0, 7 * s), torse=(6, -2 * sin(t), 10 * s), cou=(-5, 0, -3 * s), tete=(-11, 0, -5 * s), piedG=(28, yg, zg), piedD=(-28, yd, zd), rotG=(rg, 0, 4), rotD=(rd, 0, -4), ortG=(tg,), ortD=(td,),
        mainG=(80 - 8 * max(0, -s), -48 + 62 * s, 378 - 26 * s), fG=(-.25, -.8 + .25 * s, .35 - .75 * s), pG=(-1, 0, 0), oriG=(.8,), curlG=POING, coudeG=(.45, 1, -.25), **{**SAC, 'mainD': (-97, -20, 363 + 2 * b)}, sac=(4 * sin(2 * t - .25), 3 * sin(t), 0), ste=(9 * sin(2 * t - .25), 0, 8 * sin(t - .1)))
REP0 = repos(0)
SOIN = {0: REP0, 10: dict(hip=(-5, 0, -8), dos=(6, 0, -5), torse=(8, 0, -8), tete=(16, 0, -16), mainD=(-96, -62, 338), fD=(.3, -.35, -.9), pD=(.9, .3, 0), curlD=REL, coudeD=(-.9, .5, .3), sac=(-4, 0, 0), mainG=(66, -72, 366), fG=(-.45, -.85, -.1), pG=(-.55, 0, -.8), oriG=(.85,), curlG=REL, coudeG=(.8, .3, -.5)),
        16: dict(mainD=(-94, -60, 330), curlD=TIENT), 17: dict(bande=(1,)),
        26: dict(hip=(0, -6, -12), dos=(8, 0, 0), torse=(9, 0, 0), tete=(18, 0, 0), sac=(0, 0, 0), mainD=(-30, -108, 392), fD=(.62, -.72, .15), pD=(.55, .3, -.75), oriD=(.85,), coudeD=(-.85, .1, -.6), mainG=(34, -106, 378), fG=(-.62, -.75, .05), pG=(-.2, -.1, 1), curlG=BAND),
        33: dict(mainD=(-20, -112, 410)), 38: dict(mainD=(-34, -118, 398)), 43: dict(mainD=(-28, -106, 384)), 48: dict(mainD=(-20, -112, 410)), 53: dict(mainD=(-34, -118, 398)), 58: dict(mainD=(-28, -106, 384)), 60: {}, 61: dict(bande=(0,)), 78: REP0}
ATTAQUE = {0: REP0, 6: dict(hip=(0, 6, -10), hipr=(0, 0, -14), dos=(0, 0, -10), torse=(-2, 0, -14), tete=(2, 0, 30), mainD=(-92, -30, 420), fD=(.05, -.95, .3), pD=(.95, 0, -.2), oriD=(.85,), curlD=POING, coudeD=(-.7, .7, -.2), mainG=(48, -78, 404), fG=(-.3, -.6, .75), pG=(-.9, 0, 0), oriG=(.85,), curlG=POING, coudeG=(.8, .2, -.6), piedG=(44, -34, 48), piedD=(-54, 40, 48), rotD=(0, 0, -28)),
           11: dict(hip=(0, -14, -14), hipr=(5, 0, 16), dos=(5, 0, 12), torse=(6, 0, 16), tete=(-6, 0, -34), mainD=(-30, -142, 446), fD=(.05, -1, .02), mainG=(58, -40, 400), coudeD=(-.6, .1, -.7), sac=(8, 0, 0), ste=(12, 0, 6)), 14: {}, 27: REP0}
COUP = {0: REP0, 4: dict(hip=(-4, 16, -14), hipr=(-7, 0, 8), dos=(-9, 0, 6), torse=(-12, 5, 11), cou=(-6, 0, 0), tete=(-15, 8, -14), piedD=(-54, 32, 50), mainG=(84, -68, 388), fG=(-.3, -.72, .5), pG=(-.4, -.8, -.4), oriG=(.75,), curlG=OUVERT, coudeG=(.9, .3, -.5), mainD=(-86, -62, 384), fD=(.35, -.75, .45), pD=(.35, -.8, -.45), oriD=(.75,), curlD=OUVERT, coudeD=(-.9, .3, -.5), sac=(12, 0, 4), ste=(-16, 0, 6)),
        9: dict(hip=(0, 10, -16), dos=(8, 0, 2), torse=(11, 0, 0), cou=(4, 0, 0), tete=(12, 0, 0), hipr=(4, 0, 2), sac=(-6, 0, 0), ste=(10, 0, 0)), 21: REP0}
MORT = {0: REP0, 5: dict(hip=(0, 14, -14), hipr=(-6, 0, 4), dos=(-10, 0, 0), torse=(-14, 0, 6), tete=(-20, 6, -8), mainG=(90, -50, 372), mainD=(-92, -54, 372), sac=(8, 0, 0), ste=(-12, 0, 0)),
        18: dict(hip=(0, 8, -154), hipr=(2, 0, 0), dos=(16, 0, 0), torse=(20, 0, 0), cou=(10, 0, 0), tete=(22, 0, 0), piedG=(46, 124, 32), piedD=(-46, 128, 32), rotG=(82, 0, 0), rotD=(82, 0, 0), genou=(1,), sol=(1,), mainG=(98, -50, 196), mainD=(-100, -58, 200), oriG=(0,), oriD=(0,), sac=(4, 0, 0), ste=(20, 0, 0)), 22: dict(hip=(0, 2, -156)),
        34: dict(hip=(0, -92, -248), hipr=(84, 0, 0), dos=(2, 0, 0), torse=(-2, 0, 0), cou=(-8, 0, 0), tete=(-10, 0, 40), piedG=(52, 150, 28), piedD=(-50, 154, 28), rotG=(88, 0, 10), rotD=(88, 0, -10), mainG=(108, -282, 18), mainD=(-104, -270, 18), sac=(-10, -20, 0), ste=(30, 0, 20)), 37: dict(hip=(0, -93, -245)), 41: dict(hip=(0, -93, -248)), 50: {}}
ANIMS = [('repos', 90, repos, 3), ('marche', 30, marche, 1), ('course', 18, course, 1), ('soin', 78, lambda f: mixp(SOIN, f), 1), ('attaque', 27, lambda f: mixp(ATTAQUE, f), 1), ('coup', 21, lambda f: mixp(COUP, f), 1), ('mort', 50, lambda f: mixp(MORT, f), 1)]
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
acts = {n: bake(n, k, fn, st) for n, k, fn, st in ANIMS}
arm.animation_data.action = acts['repos']; sc.frame_start, sc.frame_end = 0, 90; sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=HERE + '/medecin.blend')

# ================================================================= EXPORT
out = 'E:/JeuxZombieSurvie/apps/web/public/models/medecin.glb'
bpy.ops.object.select_all(action='DESELECT')
for n in ('Squelette', 'Medecin'): bpy.data.objects[n].select_set(True)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='ACTIONS', export_image_format='WEBP', export_image_quality=88, export_yup=True, export_optimize_animation_size=True, export_def_bones=False)
print('GLB', round(os.path.getsize(out) / 1e6, 2), 'Mo')
