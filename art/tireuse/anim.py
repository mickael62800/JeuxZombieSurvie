"""Animations de la Tireuse et export GLB.
Usage : blender -b --factory-startup tireuse_base.blend --python anim.py [-- dossier_apercus]
Les poses sont décrites dans l'unité de la planche (pixels, Z = 605 - ligne), puis converties en mètres."""
import bpy, math, sys
if "E:/JeuxZombieSurvie/art/tireuse" not in sys.path: sys.path.insert(0, "E:/JeuxZombieSurvie/art/tireuse")
import numpy as np
from mathutils import Matrix, Vector, Quaternion
HERE = 'E:/JeuxZombieSurvie/art/tireuse'; S = 1 / 350; FPS = 30
sc = bpy.data.scenes['Tireuse']; arm = bpy.data.objects['Squelette']; sc.render.fps = FPS
REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}; PAR = {b.name: b.parent.name if b.parent else None for b in arm.data.bones}
HEAD = {b.name: b.head_local / S for b in arm.data.bones}; TAIL = {b.name: b.tail_local / S for b in arm.data.bones}
ORDER = [b.name for b in arm.data.bones]
T = lambda v: Matrix.Translation(Vector(v))
def R(deg): return (Matrix.Rotation(math.radians(deg[2]), 4, 'Z') @ Matrix.Rotation(math.radians(deg[0]), 4, 'X') @ Matrix.Rotation(math.radians(deg[1]), 4, 'Y'))
def about(p, r): return T(p) @ r @ T(-Vector(p))
def frame(f, p):
    f = Vector(f).normalized(); p = Vector(p); p = (p - f * p.dot(f)).normalized(); return Matrix((f, p, f.cross(p))).transposed()
def ik(D, a, b, hinge_target, pole):
    """Membre à deux os : renvoie les matrices de déformation des deux os pour atteindre la cible."""
    A0, B0, C0 = HEAD[a], HEAD[b], TAIL[b]; A = D @ A0; l1, l2 = (B0 - A0).length, (C0 - B0).length; d = Vector(hinge_target) - A; L = min(d.length, (l1 + l2) * .9995); L = max(L, abs(l1 - l2) + 1); d.normalize()
    pole = Vector(pole); pole = (pole - d * pole.dot(d)).normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x)); B = A + d * x + pole * h; C = A + d * L
    Q = D.to_quaternion(); q1 = ((Q @ (B0 - A0)).rotation_difference(B - A) @ Q); q2 = ((q1 @ (C0 - B0)).rotation_difference(C - B) @ q1)
    return T(A) @ q1.to_matrix().to_4x4() @ T(-A0), T(B) @ q2.to_matrix().to_4x4() @ T(-B0), C

# ---------------------------------------------------------------- description d'une pose
BASE = dict(hip=(0, 0, 0), hipr=(0, 0, 0), dos=(0, 0, 0), torse=(0, 0, 0), cou=(0, 0, 0), tete=(0, 0, 0), G=(-54, -52, 336), m=(.78, -.6, -.2), up=(0, -.12, .8), rel=(1,), hold=(1,),
            piedG=(50, 4, 46), piedD=(-50, 10, 46), rotG=(0, 0, 0), rotD=(0, 0, 0), ortG=(0,), ortD=(0,), mainG=(120, -20, 300), mainD=(-120, -20, 300), ech1=(0, 0, 0), ech2=(0, 0, 0), genou=(0,), priseD=(44, 46, -22), priseG=(-105, 17, 85), coudeD=(-.8, .38, -.7), coudeG=(.8, .22, -.65))
import mains
MAIN = mains.paire('tireuse'); INFO, PRISES = {}, {}
# fusil, dans son propre repère (x vers le bas, z vers le canon, échelle EF) : mêmes cotes que rifle() dans build.py ; la poignée G est en (GX, 0, GZ)
EF, GX, GZ = .66, 5 / .66, 109 / .66
BOIS = np.array([(0, 14, 33, 12), (60, 11, 29, 12.5), (110, 7, 22, 11.5), (138, 3, 14.5, 10.5), (160, 2, 13, 10.5), (178, 5, 17, 12), (215, 4, 17, 12.5), (290, 1, 14, 12), (380, 0, 12, 11), (455, 0, 10, 9.5)])
PIECES = [((-9, 0, 245), (7.5, 8.5, 49)), ((-13, 0, 318), (3.5, 4.5, 13)), ((0, 0, 372), (13.8, 12.8, 4.5)), ((23, 0, 193), (11, 2.4, 20))]   # culasse, hausse, bague, pontet (plein)
bois = lambda z: [float(np.interp(z, BOIS[:, 0], BOIS[:, i])) for i in (1, 2, 3)]
def dist_fusil(x, y, z):
    cx, a, b = bois(z); d = (((abs(x - cx) / a) ** 2.4 + (abs(y) / b) ** 2.4) ** (1 / 2.4) - 1) * min(a, b)
    for c, h in PIECES:
        q = [abs(v - o) - k for v, o, k in zip((x, y, z), c, h)]; d = min(d, math.sqrt(sum(max(0, v) ** 2 for v in q)) + min(0, max(q)))
    return d * EF
def appui(q, ph, th, s, m, u):
    """Paume posée sur le bois à la distance s de la poignée, du côté phi, doigts inclinés de th vers le canon : direction des doigts, paume, poignet (relatif à G)."""
    ph, th = math.radians(ph), math.radians(th); r = m.cross(u); p = -(r * math.cos(ph) + u * math.sin(ph)); s0 = p.cross(m) if q < 0 else m.cross(p); f = s0 * math.cos(th) + m * math.sin(th)
    cx, a, b = bois(GZ + s / EF); e = (abs(math.cos(ph)) * b + abs(math.sin(ph)) * a) * EF; return f, p, m * s + u * (GX - cx) * EF - f * 28 - p * (4.6 + e)
def prise(q, pr):
    """Fermeture des doigts jusqu'au contact avec le fusil ; ne dépend que du réglage de la prise."""
    cle = (q, *(round(x, 1) for x in pr))
    if cle not in PRISES:
        n = 'D' if q < 0 else 'G'; f, p, w = appui(q, *pr, Vector((0, 0, 1)), Vector((-1, 0, 0))); F0 = frame((TAIL['main' + n] - HEAD['main' + n]).normalized(), (-q, 0, 0)); M = T(w) @ (frame(f, p) @ F0.transposed()).to_4x4() @ T(-HEAD['main' + n])
        def dist(v): v = M @ v; return dist_fusil(GX + v.x / EF, v.y / EF, GZ + v.z / EF)
        g, t = MAIN[q].serrer(dist); PRISES[cle] = tuple(g) + tuple(t)
    return PRISES[cle]
def avec_doigts(P): return {**P, **{'doigts' + n: prise(q, P['prise' + n]) for n, q in (('G', 1), ('D', -1))}}
def solve(P):
    D = {'racine': Matrix.Identity(4)}
    D['bassin'] = T(P['hip']) @ about(HEAD['bassin'], R(P['hipr']))
    for b, p in (('dos', 'bassin'), ('torse', 'dos'), ('cou', 'torse'), ('tete', 'cou')): D[b] = D[p] @ about(HEAD[b], R(P[b]))
    D['echarpe1'] = D['torse'] @ about(HEAD['echarpe1'], R(P['ech1'])); D['echarpe2'] = D['echarpe1'] @ about(HEAD['echarpe2'], R(P['ech2']))
    # fusil : G = poignée, m = direction du canon, up = dessus de l'arme
    rel = P['rel'][0]; tq = D['torse']; G = (tq @ Vector(P['G'])).lerp(Vector(P['G']), 1 - rel); rq = tq.to_quaternion(); m0, u0 = Vector(P['m']).normalized(), Vector(P['up']).normalized()
    m = ((rq @ m0) * rel + m0 * (1 - rel)).normalized(); u = (rq @ u0) * rel + u0 * (1 - rel); u = (u - m * u.dot(m)).normalized(); r = m.cross(u)
    RF = frame(m, u) @ frame((0, 0, 1), (-1, 0, 0)).transposed(); D['fusil'] = T(G) @ RF.to_4x4() @ T(-HEAD['fusil'])
    h = P['hold'][0]
    for n, q in (('G', 1), ('D', -1)):
        # prise : phi = côté de l'arme où se pose la paume (0 à droite, 90 dessus, -90 dessous), th = inclinaison des doigts vers le canon
        f, p, w = appui(q, *P['prise' + n], m, u); tgt = (G + w) * h + Vector(P['main' + n]) * (1 - h); out = tq.to_quaternion() @ Vector(P['coude' + n])
        D['bras' + n], D['avantbras' + n], C = ik(D['torse'], 'bras' + n, 'avantbras' + n, tgt, out)
        f0 = (TAIL['main' + n] - HEAD['main' + n]).normalized(); F0 = frame(f0, (-q, 0, 0)); Rh = (frame(f, p) @ F0.transposed()).to_quaternion(); qf = D['avantbras' + n].to_quaternion(); fa = (qf @ (TAIL['avantbras' + n] - HEAD['avantbras' + n])).normalized()
        INFO[n] = (round(math.degrees(fa.angle(f))), round((C - tgt).length, 1)); Rh = qf.slerp(Rh, h)
        ax = (TAIL['avantbras' + n] - HEAD['avantbras' + n]).normalized(); dq = qf.inverted() @ Rh; tw = 2 * math.atan2(Vector(dq[1:]).dot(ax), dq[0]); tw = (tw + math.pi) % (2 * math.pi) - math.pi   # torsion répartie dans l'avant-bras
        E = D['avantbras' + n]; D['avantbras' + n] = E @ about(HEAD['avantbras' + n], Quaternion(ax, tw * .55).to_matrix().to_4x4()); D['main' + n] = T(C) @ Rh.to_matrix().to_4x4() @ T(-HEAD['main' + n])
        libre = mains.POSES['REL']; g = libre
        if h > .02: g = P['doigts' + n] if 'doigts' + n in P else prise(q, P['prise' + n])
        g = [x * h + y * (1 - h) for x, y in zip(g, libre)]; MAIN[q].articuler(D, n, g[:16], g[16:])
        fr = P['rot' + n]; pole = Vector((q * .22, -1, .1)); pole.rotate(D['bassin'].to_quaternion()); pole = pole.lerp(Vector((q * .25, -.2, -1)), P['genou'][0]) if P['genou'][0] else pole
        D['cuisse' + n], D['tibia' + n], A = ik(D['bassin'], 'cuisse' + n, 'tibia' + n, P['pied' + n], pole)
        D['pied' + n] = T(A) @ R((fr[0], fr[1], fr[2] - q * 4)) @ T(-HEAD['pied' + n]); D['orteils' + n] = D['pied' + n] @ about(HEAD['orteils' + n], R((P['ort' + n][0], 0, 0)))
    return D

def mixp(keys, f):
    """Interpolation douce entre des poses clés {image: réglages}, chaque pose héritant de la précédente."""
    ks = sorted(keys); full = {}; cur = dict(BASE)
    for k in ks: cur = {**cur, **keys[k]}; full[k] = globals().get('avec_doigts', dict)(cur)
    if f <= ks[0]: return full[ks[0]]
    for a, b in zip(ks, ks[1:]):
        if f <= b:
            t = (f - a) / (b - a); t = t * t * (3 - 2 * t); return {n: tuple(np.array(full[a][n], float) * (1 - t) + np.array(full[b][n], float) * t) for n in full[a]}
    return full[ks[-1]]

def bake(name, n, fn, step=1):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    if not arm.animation_data: arm.animation_data_create()
    arm.animation_data.action = act; prev = {}
    for f in sorted(set(list(range(0, n + 1, step)) + [n])):
        D = solve(fn(f))
        for b in ORDER:
            Dm = D[b].copy(); Dm.translation = Dm.translation * S; M = Dm @ REST[b]; pb = arm.pose.bones[b]
            if PAR[b]: Dp = D[PAR[b]].copy(); Dp.translation = Dp.translation * S; B = (REST[PAR[b]].inverted() @ REST[b]).inverted() @ (Dp @ REST[PAR[b]]).inverted() @ M
            else: B = REST[b].inverted() @ M
            q = B.to_quaternion()
            if b in prev and prev[b].dot(q) < 0: q.negate()
            prev[b] = q.copy(); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=f)
            if b in ('bassin', 'fusil'): pb.location = B.to_translation(); pb.keyframe_insert('location', frame=f)
    return act

# ================================================================= ANIMATIONS
sin = lambda x: math.sin(2 * math.pi * x)
def merged(**k): return {**BASE, **k}
def repos(f):                                                       # 3 s, boucle
    t = f / 90; b = sin(t); return merged(hip=(1.6 * sin(t), 0, -4 + .9 * b), hipr=(0, 0, 1.2 * sin(t)), dos=(.8 * b, 0, 0), torse=(1.0 - 1.5 * b, 0, 0), cou=(.5 * b, 0, 0), tete=(-1 + .8 * sin(t + .15), 1.2 * sin(t), 7 * sin(t + .1)),
        G=(-54, -52, 336 + 2.2 * sin(t - .08)), piedG=(50, -8, 46), piedD=(-50, 16, 46), rotD=(0, 0, -10), rotG=(0, 0, 4), ech1=(-2 - 2.2 * sin(t - .2), 0, 0), ech2=(-2 - 3.5 * sin(t - .3), 0, 1.5 * b))
def foot(t):
    """Trajectoire d'un pied : appui au sol (0 à 0,6) puis passage en l'air."""
    t %= 1
    if t < .6: k = t / .6; y = -40 + 82 * k; roll = np.interp(k, [0, .14, .6, 1], [-20, 0, 0, 34]); z = 46 + np.interp(k, [0, .14, .6, 1], [5, 0, 0, 15]); toe = np.interp(k, [0, .6, 1], [0, 0, -30])
    else: k = (t - .6) / .4; e = k * k * (3 - 2 * k); y = 42 - 82 * e; roll = np.interp(k, [0, .35, .8, 1], [34, 30, -14, -20]); z = 46 + 15 * (1 - k) + 5 * k + 21 * math.sin(math.pi * k); toe = np.interp(k, [0, .4, 1], [-30, 0, 0])
    return y, z, roll, toe
def marche(f):                                                      # 1 s, boucle, sur place : 137 unités (0,39 m) par pas
    t = f / 30; yg, zg, rg, tg = foot(t); yd, zd, rd, td = foot(t + .5); s = math.cos(2 * math.pi * t); w = sin(2 * t)
    return merged(hip=(4.5 * sin(t + .02), 0, -8 + 4 * sin(2 * t - .1)), hipr=(3, 2.4 * sin(t), -7 * s), dos=(2, -1.5 * sin(t), 5 * s), torse=(3, -1.5 * sin(t), 8 * s), cou=(-2, 0, -2 * s), tete=(-5 - 1.2 * w, 0, -4 * s),
        G=(-54 + 2 * s, -53, 336 + 3 * sin(2 * t - .25)), piedG=(35, yg, zg), piedD=(-35, yd, zd), rotG=(rg, 0, 3), rotD=(rd, 0, -3), ortG=(tg,), ortD=(td,), ech1=(-7 - 5 * sin(2 * t - .2), 0, 3 * s), ech2=(-5 - 8 * sin(2 * t - .35), 0, 4 * s))
def foulee(t):
    """Pied en course : appui court (0 à 0,34), puis talon ramené vers les fesses."""
    t %= 1
    if t < .34: k = t / .34; return -52 + 116 * k, 46 + np.interp(k, [0, .5, 1], [3, 0, 17]), np.interp(k, [0, .25, .55, 1], [-8, 0, 4, 42]), np.interp(k, [0, .5, 1], [0, 0, -30])
    k = (t - .34) / .66; e = k * k * (3 - 2 * k); return 64 - 116 * e + 16 * math.sin(math.pi * k) * (1 - k), 46 + 17 * (1 - k) + 3 * k + 66 * math.sin(math.pi * min(1, k * 1.05)) ** 1.2 * (1 - .35 * k), np.interp(k, [0, .3, .7, 1], [42, 66, 14, -8]), np.interp(k, [0, .3, 1], [-30, 0, 0])
def course(f):                                                      # 0,6 s, boucle, sur place : 341 unités (0,97 m) par cycle
    t = f / 18; yg, zg, rg, tg = foulee(t); yd, zd, rd, td = foulee(t + .5); s = math.cos(2 * math.pi * (t - .02)); b = sin(2 * t - .17)
    return merged(hip=(2.5 * sin(t), -4, -17 + 7 * b), hipr=(11, 2 * sin(t), -10 * s), dos=(5, 0, 7 * s), torse=(6, -2 * sin(t), 11 * s), cou=(-6, 0, -3 * s), tete=(-13, 0, -5 * s), G=(-52 + 3 * s, -56, 342 + 5 * sin(2 * t - .3)), m=(.8, -.56, -.08),
        piedG=(26, yg, zg), piedD=(-26, yd, zd), rotG=(rg, 0, 4), rotD=(rd, 0, -4), ortG=(tg,), ortD=(td,), ech1=(-26 - 9 * sin(2 * t - .25), 0, 5 * s), ech2=(-16 - 14 * sin(2 * t - .4), 0, 7 * s))
AIM = dict(hip=(-4, 6, -12), hipr=(4, 0, -12), dos=(4, 0, -9), torse=(4, 0, -20), cou=(3, 0, 16), tete=(12, -19, 21), G=(-62, -127, 437), m=(.02, -1, -.02), up=(0, 0, 1), rel=(0,), priseD=(20, 46, -23), priseG=(-76, 32, 71), coudeD=(-1, .9, .02), coudeG=(.45, .08, -.6), piedG=(44, -44, 46), piedD=(-56, 42, 46), rotG=(0, 0, 4), rotD=(0, 0, -34), ech1=(-6, 0, 6), ech2=(-4, 0, 4))
REP0 = repos(0)
TIR = {0: REP0, 9: AIM, 15: {}, 17: dict(G=(-62, -114, 444), m=(.03, -1, .10), torse=(-3, 0, -25), dos=(1, 0, -10), tete=(9, -17, 26), hip=(-4, 11, -14), ech1=(-18, 0, 6), ech2=(-20, 0, 4)), 24: AIM, 31: {}, 45: REP0}
def tir(f):
    """Épauler et redescendre : le coude s'ouvre en premier et l'arme s'écarte un peu du corps, pour que le poignet ne casse pas."""
    P = mixp(TIR, f); w = smooth01(f / 9) if f < 9 else 1 - smooth01((f - 31) / 14) if f > 31 else 1; b = 4 * w * (1 - w); k = min(1, 2.6 * w)
    P['coudeD'] = tuple(x * (1 - k) + y * k for x, y in zip(REP0['coudeD'], AIM['coudeD'])); P['G'] = tuple(x + y * b for x, y in zip(P['G'], (-15, 4, -10))); return P
smooth01 = lambda t: t * t * (3 - 2 * t)
COUP = {0: REP0, 4: dict(hip=(-4, 17, -15), hipr=(-7, 0, 8), dos=(-9, 0, 6), torse=(-13, 5, 11), cou=(-6, 0, 0), tete=(-15, 8, -14), G=(-56, -52, 346), m=(.8, -.6, .02), piedD=(-54, 34, 48), ech1=(20, 0, 0), ech2=(24, 0, 0)), 9: dict(hip=(0, 10, -16), dos=(8, 0, 2), torse=(11, 0, 0), cou=(4, 0, 0), tete=(12, 0, 0), hipr=(4, 0, 2), ech1=(-14, 0, 0), ech2=(-20, 0, 0)), 21: REP0}
MORT = {0: REP0, 5: dict(hip=(0, 14, -14), hipr=(-6, 0, 4), dos=(-10, 0, 0), torse=(-14, 0, 6), tete=(-20, 6, -8), ech1=(18, 0, 0), ech2=(22, 0, 0)),
        18: dict(hip=(0, 8, -152), hipr=(2, 0, 0), dos=(16, 0, 0), torse=(20, 0, 0), cou=(10, 0, 0), tete=(22, 0, 0), piedG=(46, 124, 30), piedD=(-46, 128, 30), rotG=(82, 0, 0), rotD=(82, 0, 0), genou=(1,), hold=(.0,), mainG=(92, -50, 190), mainD=(-92, -52, 190), G=(-84, -96, 96), m=(.55, -.8, -.12), up=(-.9, -.4, .5), rel=(0,), ech1=(-20, 0, 0), ech2=(-20, 0, 0)),
        22: dict(hip=(0, 2, -154), G=(-104, -112, 14), m=(.42, -.9, 0), up=(-1, -.35, .12)),
        34: dict(hip=(0, -92, -246), hipr=(84, 0, 0), dos=(2, 0, 0), torse=(-2, 0, 0), cou=(-10, 0, 0), tete=(-14, 0, 38), piedG=(52, 150, 26), piedD=(-50, 154, 26), rotG=(88, 0, 10), rotD=(88, 0, -10), mainG=(104, -276, 20), mainD=(-62, -286, 20), ech1=(-58, 0, 22), ech2=(-10, 0, 12)),
        37: dict(hip=(0, -93, -243)), 41: dict(hip=(0, -93, -246)), 50: {}}
ANIMS = [('repos', 90, repos, 3), ('marche', 30, marche, 1), ('course', 18, course, 1), ('tir', 45, tir, 1), ('coup', 21, lambda f: mixp(COUP, f), 1), ('mort', 50, lambda f: mixp(MORT, f), 1)]
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
acts = {n: bake(n, k, fn, st) for n, k, fn, st in ANIMS}
arm.animation_data.action = acts['repos']; sc.frame_start, sc.frame_end = 0, 90; sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=HERE + '/tireuse.blend')

# ================================================================= EXPORT
out = 'E:/JeuxZombieSurvie/apps/web/public/models/tireuse.glb'
bpy.ops.object.select_all(action='DESELECT')
for n in ('Squelette', 'Tireuse', 'Fusil'): bpy.data.objects[n].select_set(True)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='ACTIONS', export_image_format='WEBP', export_image_quality=88, export_yup=True, export_optimize_animation_size=True, export_def_bones=False)
import os; print('GLB', round(os.path.getsize(out) / 1e6, 2), 'Mo')

# ================================================================= APERÇUS
if '--' in sys.argv:
    d = sys.argv[sys.argv.index('--') + 1]; sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .52, .56, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9; sc.world = w
    for e, v in ((3.0, (.5, .8, -1)), (1.1, (-.8, .4, -.4))): l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = e; l.rotation_euler = Vector(v).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(l)
    pl = bpy.data.meshes.new('sol'); pl.from_pydata([(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new('sol', pl))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    sc.render.resolution_x, sc.render.resolution_y = 380, 420
    V = Vector((-.62, -.76, .3)).normalized(); cam.rotation_euler = (-V).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = 2.25; cam.location = Vector((0, -.05, .82)) + V * 8
    for n, k, _, _ in ANIMS:
        arm.animation_data.action = acts[n]
        for i in range(6): sc.frame_set(round(k * i / 6) if n in ('marche', 'repos', 'course') else round(k * i / 5)); sc.render.filepath = f'{d}/a_{n}_{i}.png'; bpy.ops.render.render(write_still=True)
