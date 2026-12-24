"""Mains communes à tous les personnages : forme, os, poids et fermeture des doigts.
Repère de la main : f = du poignet vers les doigts, u = vers le pouce, p = côté paume (unités de la planche)."""
from kit import *
# doigt : (longueur de paume jusqu'à l'articulation, écart latéral, longueur, rayon, ouverture en degrés)
DOIGTS = dict(index=(30.5, 12.2, 29.5, 3.6, 4), majeur=(32, 4.0, 32.5, 3.7, 0), annulaire=(30.6, -4.3, 30.0, 3.55, -4), auriculaire=(27.4, -11.9, 24.0, 3.1, -9))
PHAL = (0, .44, .74, 1); POUCE = ((6, 7, 2), (19, 17, 4.6), (30, 22.4, 6), (40.5, 26, 7)); RP = (4.4, 3.8, 3.4, 2.8)
ss_ = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
def seg_dist(p, a, b): d = b - a; t = min(1, max(0, (p - a).dot(d) / d.length_squared)); return (p - a - d * t).length
class Main:
    def __init__(s, q, W, F, k=1.0):
        s.q, s.k, s.W, s.F = q, k, Vector(W), Vector(F).normalized(); U = Vector((0, -1, 0)); s.U = (U - s.F * U.dot(s.F)).normalized(); s.P = s.F.cross(s.U)
        if s.P.x * q > 0: s.P = -s.P
        s.J = {}; s.R = {}
        for n, (f, u, L, r, a) in DOIGTS.items(): a = math.radians(a); d = s.F * math.cos(a) + s.U * math.sin(a); o = s.pt(f, u, -.012 * u * u); s.J[n] = [o + d * L * t * k for t in PHAL]; s.R[n] = r * k
        s.J['pouce'] = [s.pt(*x) for x in POUCE]; s.R['pouce'] = RP[1] * k
    def pt(s, f, u, p=0): return s.W + (s.F * f + s.U * u + s.P * p) * s.k
    def loc(s, v): v = (Vector(v) - s.W) / s.k; return v.dot(s.F), v.dot(s.U), v.dot(s.P)
    # ------------------------------------------------------------ forme
    def paume(s, plus=0, f0=-13):
        P = []
        for f, a0, a1, h, c in smooth([(f0, -6.5, 6.5, 4.2, 0), (-6, -8.8, 8.6, 5.6, 0), (0, -9.4, 9.2, 5.8, 0), (7, -11.2, 11.0, 5.8, .4), (15, -13.4, 13.2, 5.5, .6), (23, -14.9, 14.9, 4.9, .4), (28, -14.9, 15.4, 4.3, 0), (31.5, -13.6, 14.6, 3.5, -.3), (33.5, -10, 11, 2.4, -.4)], 40):
            x, y = section(44, (a1 - a0) / 2 + plus, h + plus, 2.5); P.append([s.pt(f, (a0 + a1) / 2 + u, c + v - .010 * ((a0 + a1) / 2 + u) ** 2) for u, v in zip(x, y)])
        def bosse(f, u, p, a, b, c): return grid('t', [[s.pt(f + a * math.sin(t), u + b * math.cos(t) * math.cos(g), p + c * math.cos(t) * math.sin(g)) for g in np.linspace(0, 2 * math.pi, 20, endpoint=False)] for t in np.linspace(-1.5, 1.5, 12)], None)
        return [grid('t', P, None), bosse(14, 9.4, 2.8, 13 + plus, 7 + plus, 4.6 + plus), bosse(14, -9, 2.4, 14 + plus, 5.4 + plus, 4.0 + plus)]
    def doigt(s, n, t0=-.10, t1=1.0, plus=0, bout=True):
        J, r = s.J[n], s.R[n]; d = J[3] - J[0]; ks = [(-.10, .92), (0, 1.03), (.10, .97), (.24, .90), (.38, .95), (.45, 1.0), (.53, .92), (.64, .86), (.73, .89), (.80, .85), (.89, .81), (.95, .64), (.985, .36), (1.0, .10)]
        K = [(t, k) for t, k in ks if t0 < t < t1]; f = lambda t: np.interp(t, *zip(*ks)); K = [(t0, f(t0))] + K + [(t1, f(t1))]
        return tube('t', [(*(J[0] + d * t), k * r + plus) for t, k in K], None, 60, 24, up=tuple(s.P), flat=.96)
    def pouce(s, t1=3.0, plus=0, t0=0.0):
        J = s.J['pouce']; k = s.k; at = lambda t: J[min(2, int(t))].lerp(J[min(2, int(t)) + 1], t - min(2, int(t))); ks = [(0, 3.4), (.4, 4.5), (1, 4.0), (1.4, 3.5), (2, 3.6), (2.4, 3.4), (2.7, 2.95), (2.88, 2.1), (2.97, 1.1), (3, .3)]; f = lambda t: np.interp(t, *zip(*ks))
        K = [t0] + [t for t, _ in ks if t0 < t < t1] + [t1]; return tube('t', [(*at(t), f(t) * k + plus) for t in K], None, 60, 24, up=tuple(s.P), flat=.92)
    def ongles(s, mat):
        for n in s.J:
            J, r = s.J[n], s.R[n]; d = (J[3] - J[2]).normalized(); c = J[2].lerp(J[3], .55); dos = -s.P if n != 'pouce' else (s.U * .45 - s.P * .9).normalized(); dos = (dos - d * dos.dot(d)).normalized(); l = d.cross(dos); h = r * (.80 if n != 'pouce' else .84); P = []
            for v in np.linspace(-1, 1, 9): P.append([tuple(c + d * v * 2.3 * s.k + l * x * r * .60 * (1 - .22 * max(0, v) ** 4 - .1 * max(0, -v) ** 4) + dos * (h * math.sqrt(max(0, 1 - (x * .62) ** 2)) + .16 - .95 * max(0, v) ** 2 - .15 * max(0, -v))) for x in np.linspace(-1, 1, 9)])
            o = grid(f'Det_ongle{s.q}{n}', P, mat, False); m = o.modifiers.new('e', 'SOLIDIFY'); m.thickness = .4; m.offset = 0; apply(o)
    # ------------------------------------------------------------ os et poids
    def os(s, n):
        B = {f'main{n}': (tuple(s.W), tuple(s.pt(31, 0)), f'avantbras{n}')}
        for d, J in s.J.items():
            for i in range(3): B[f'{d}{i + 1}{n}'] = (tuple(J[i]), tuple(J[i + 1]), f'main{n}' if i == 0 else f'{d}{i}{n}')
        return B
    def poids(s, n, v):
        v = Vector(v); f, u, _ = s.loc(v); k = s.k; a = ss_(f, -12, 8); w = {f'avantbras{n}': 1 - a}
        if a <= 0: return w
        D = {d: min(seg_dist(v, J[i], J[i + 1]) for i in range(3)) - s.R[d] for d, J in s.J.items()}; meta = min(seg_dist(v, s.pt(4, x[1] * .55), s.J[d][0]) for d, x in DOIGTS.items()) - 3.6 * k; long_ = min(D[d] for d in DOIGTS)
        J = s.J['pouce']; pw = ss_(min(meta, long_) - D['pouce'], -3.0 * k, 2.2 * k) * ss_(u, 8, 14.5) if f < 47 else 0; reste = a
        if pw > 0:
            cut = []
            for i in (1, 2): d = ((J[i + 1] - J[i]).normalized() + (J[i] - J[i - 1]).normalized()).normalized(); cut.append(ss_((v - J[i]).dot(d), -3.2 * k, 3.2 * k))
            w[f'pouce1{n}'] = a * pw * (1 - cut[0]); w[f'pouce2{n}'] = a * pw * cut[0] * (1 - cut[1]); w[f'pouce3{n}'] = a * pw * cut[0] * cut[1]; reste = a * (1 - pw)
        E = {d: math.exp(-(D[d] - long_) / (.55 * k)) for d in DOIGTS}; tot = sum(E.values()); palm = 0
        for d, e in E.items():
            e /= tot; J = s.J[d]; x = (J[3] - J[0]).normalized(); t = (v - J[0]).dot(x); c1 = ss_(t, -3.8 * k, 3.4 * k); c2 = ss_((v - J[1]).dot(x), -2.8 * k, 2.8 * k); c3 = ss_((v - J[2]).dot(x), -2.4 * k, 2.4 * k)
            palm += e * (1 - c1); w[f'{d}1{n}'] = reste * e * c1 * (1 - c2); w[f'{d}2{n}'] = reste * e * c1 * c2 * (1 - c3); w[f'{d}3{n}'] = reste * e * c1 * c2 * c3
        w[f'main{n}'] = reste * palm; w = {b: x for b, x in w.items() if x > .02}; w = dict(sorted(w.items(), key=lambda x: -x[1])[:4]); t = sum(w.values()); return {b: x / t for b, x in w.items()}
    # ------------------------------------------------------------ pose : 16 angles (ouverture, 3 flexions par doigt) + pouce (opposition, écart, 2 flexions)
    def axes(s, d): J = s.J[d]; x = (J[3] - J[0]).normalized(); return x.cross(s.P).normalized()
    def articuler(s, D, n, angles, pouce):
        rot = lambda p, ax, deg: Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, ax) @ Matrix.Translation(-p)
        for i, d in enumerate(DOIGTS):
            J, ax = s.J[d], s.axes(d); e, *fl = angles[i * 4:i * 4 + 4]; M = D[f'main{n}'] @ rot(J[0], s.F.cross(s.U), e)
            for j in range(3): M = M @ rot(J[j], ax, fl[j]); D[f'{d}{j + 1}{n}'] = M.copy()
        J = s.J['pouce']; op, ec, f2, f3 = pouce; M = D[f'main{n}'] @ rot(J[0], s.U.cross(s.P), op) @ rot(J[0], s.U.cross(s.F), -ec)
        D[f'pouce1{n}'] = M.copy(); ax = (s.U * .86 + s.P * .5).cross(s.F).normalized(); ax2 = (J[2] - J[1]).normalized(); ax = (ax - ax2 * ax.dot(ax2)).normalized()
        # flexion du pouce : vers la paume et vers l'intérieur
        ax = ax2.cross((s.P * .55 - s.U * .85).normalized()).normalized()
        for j, a in ((1, f2), (2, f3)): M = M @ rot(J[j], ax, a); D[f'pouce{j + 1}{n}'] = M.copy()
    def pointe(s, D, d, j, n): return D[f'{d}{j}{n}'] @ s.J[d][j]
    # ------------------------------------------------------------ fermeture automatique autour d'un objet
    def serrer(s, dist, fixe=None, butee=(92, 104, 72)):
        """dist(point) = distance à l'objet, dans le repère de la main au repos. Chaque phalange se ferme jusqu'au contact."""
        out = []; I = {'mainX': Matrix.Identity(4)}
        for i, d in enumerate(DOIGTS):
            J, ax = s.J[d], s.axes(d); e = -DOIGTS[d][4] * .85; pts = list(J); r = s.R[d]; R0 = Matrix.Rotation(math.radians(e), 3, s.F.cross(s.U)); pts = [J[0] + R0 @ (p - J[0]) for p in J]; ax = R0 @ ax; fl = []
            if fixe and d in fixe: out += [e, *fixe[d]]; continue
            for j in range(3):
                best = 0; lim = butee[j]
                for a in np.arange(0, lim + .1, 3):
                    R = Matrix.Rotation(math.radians(a), 3, ax); b = pts[j] + R @ (pts[j + 1] - pts[j]); k = (.95, .9, .82)[j]
                    if min(dist(pts[j].lerp(b, t)) for t in (.35, .7, 1)) < r * k - .5 * s.k: break
                    best = a
                R = Matrix.Rotation(math.radians(best), 3, ax); pts = pts[:j + 1] + [pts[j] + R @ (p - pts[j]) for p in pts[j + 1:]]; fl.append(best)
            out += [e, *fl]
        best = None                                                  # pouce : on cherche la pose au contact, sans traverser
        for op in range(0, 101, 10):
            for ec in (-25, -10, 5, 20):
                for f2 in (0, 15, 30, 45):
                    for f3 in (0, 20, 40, 60):
                        M = dict(I); s.articuler(M, 'X', (0,) * 16, (op, ec, f2, f3)); p = [M['pouce1X'] @ s.J['pouce'][1], M['pouce2X'] @ s.J['pouce'][2], M['pouce3X'] @ s.J['pouce'][3]]; r = s.R['pouce'] * .9; ds = [dist(p[0]), dist(p[0].lerp(p[1], .5)), dist(p[1]), dist(p[1].lerp(p[2], .5)), dist(p[2])]
                        c = sum(max(0, r - .4 - x) ** 2 for x in ds) * 6 + sum(abs(x - r) for x in ds[2:]) + .004 * (f2 + f3) + .004 * abs(op - 45) + .01 * abs(ec)
                        if best is None or c < best[0]: best = (c, (op, ec, f2, f3))
        return tuple(out), best[1]
def forme(m, p, d, ouv=0, cascade=(.8, 1, 1.12, 1.22), index=None):
    """Main libre : flexions moyennes, réparties naturellement de l'index à l'auriculaire."""
    o = []
    for i, k in enumerate(cascade): fl = index if index and i == 0 else (m * k, p * k, d * k); o += [ouv * (1, .15, -.6, -1.2)[i], *fl]
    return tuple(o)

def concat(a, b): return tuple(a) + tuple(b)
POSES = dict(REL=concat(forme(14, 22, 12, 1), (18, 0, 8, 10)), SACM=concat(forme(7, 15, 9, 3), (22, 4, 5, 8)), POING=concat(forme(84, 98, 58, -3, (.97, 1, 1, 1)), (64, -8, 30, 42)), OUVERT=concat(forme(-4, 6, 4, 7), (5, 12, 0, 0)), TIENT=concat(forme(42, 48, 28), (60, 0, 15, 20)), BAND=concat(forme(24, 30, 18), (38, 0, 12, 15)))
PERSOS = dict(tireuse=((137, 13, 308), (25, -1, -46), 1.1), medecin=((141, 2, 313), (25, -1, -47), 1.0), combattant=((156, 10, 314), (14, -4, -70), 1.36))
def paire(nom): (x, y, z), (a, b, c), k = PERSOS[nom]; return {q: Main(q, (q * x, y, z), (q * a, b, c), k) for q in (-1, 1)}
