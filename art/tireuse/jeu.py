"""Version jeu : maillage allégé, textures cuites, squelette et poids. Usage : blender -b --factory-startup --python jeu.py
Pour un autre personnage : PERSO=medecin ; son build.py peut fournir OS, poids(), FAMILLES, DETAILS, TAUX, HB et TETE_Z."""
import time, os; ONLY = os.environ.get('CUIRE', '').split(',') if os.environ.get('CUIRE') else None; T0 = time.time()
PERSO = os.environ.get('PERSO', 'tireuse'); HERE = 'E:/JeuxZombieSurvie/art/' + PERSO
exec(compile(open(HERE + '/build.py', encoding='utf-8').read(), HERE + '/build.py', 'exec'))
HERE = 'E:/JeuxZombieSurvie/art/' + PERSO; PROPRE = globals(); HB = PROPRE.get('HB', 0); S_ = SCALE; hi = list(C.objects); ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
# ---------------------------------------------------------------- squelette (coordonnées de la planche)
BONES = dict(racine=((0, 0, 0), (0, -40, 0), None), bassin=((0, -4, 300), (0, -4, 340), 'racine'), dos=((0, -4, 340), (0, -2, 392), 'bassin'), torse=((0, -2, 392), (0, 0, 462), 'dos'), cou=((0, -2, 468), (0, -4, 494), 'torse'), tete=((0, -4, 496), (0, -4, 590), 'cou'),
             echarpe1=((31, -50, 450), (35, -58, 405), 'torse'), echarpe2=((35, -58, 405), (39, -62, 350), 'echarpe1'), fusil=((240, 0, 115), (240, 0, 215), 'racine'))
for q, n in ((1, 'G'), (-1, 'D')):
    BONES.update({f'bras{n}': ((q * 54, 4, 444), (q * 91, 14, 380), 'torse'), f'avantbras{n}': ((q * 91, 14, 380), (q * 137, 13, 308), f'bras{n}'),
                  f'cuisse{n}': ((q * 36, -5, 300), (q * 51, -1, 175), 'bassin'), f'tibia{n}': ((q * 51, -1, 175), (q * 67, 9, 46), f'cuisse{n}'), f'pied{n}': ((q * 67, 9, 46), (q * 77, -42, 16), f'tibia{n}'), f'orteils{n}': ((q * 77, -42, 16), (q * 82, -72, 14), f'pied{n}')})
for q, n in ((1, 'G'), (-1, 'D')): BONES.update(MAIN[q].os(n))
BONES.update(PROPRE.get('OS', {}))
def spine(z):
    a, b = ss(z, 322 + HB, 358 + HB), ss(z, 372 + HB, 412 + HB); return dict(bassin=1 - a, dos=a * (1 - b), torse=a * b)
def weights(name, p):
    if 'poids' in PROPRE:
        w = PROPRE['poids'](name, p, ss, spine)
        if w is not None: return w
    x, y, z = p; n = 'G' if x > 0 else 'D'; k = name.rstrip('0123456789-.')
    if name.startswith('Fusil'): return dict(fusil=1)
    if k in ('Tete', 'Coiffe', 'Chignon', 'Torsade', 'Boucle', 'Frisottis') or k.startswith(('Oreille', 'Meche')): return dict(tete=1)
    if k == 'Cou': a, b = ss(z, 462, 476), ss(z, 484, 500); return dict(torse=1 - a, cou=a * (1 - b), tete=a * b)
    if name.startswith('Pan_'): a, b = ss(z, 455, 435), ss(z, 420, 385); return dict(torse=1 - a, echarpe1=a * (1 - b), echarpe2=a * b)
    if name.startswith('Echarpe'): b = ss(z, 470, 492) * .5; return dict(torse=1 - b, cou=b)
    if name.startswith(('Sac', 'Rouleau', 'Couverture', 'Spirale')): return dict(torse=.85, dos=.15)
    if name.startswith('Manche'): a, b = ss(abs(x), 44, 66), ss(z, 396, 366); return {'torse': 1 - a, f'bras{n}': a * (1 - b), f'avantbras{n}': a * b}
    if name.startswith('Revers'): return {f'bras{n}': .12, f'avantbras{n}': .88}
    if name.startswith('Avant_bras'): return {f'avantbras{n}': 1}
    if name.startswith('Poignet'): return {f'avantbras{n}': .7, f'main{n}': .3}
    if name.startswith(('Mitaine', 'Doigts')): return MAIN[1 if x > 0 else -1].poids(n, p)
    if name.startswith(('Pantalon', 'Couture')): a, b, c = ss(z, 316, 288), ss(z, 200, 150), ss(z, 86, 66) * .3; return {'bassin': 1 - a, f'cuisse{n}': a * (1 - b), f'tibia{n}': a * b * (1 - c), f'pied{n}': a * b * c}
    if name.startswith(('Poche_j', 'Sangle_cuisse')): return {f'cuisse{n}': 1}
    if name.startswith(('Botte', 'Semelle', 'Crampon', 'Trepointe', 'Col_botte', 'Languette', 'Lacet', 'Oeillet', 'Noeud', 'Bout1', 'Bout-', 'Bout')) and not name.startswith('Boucle'): a, b = ss(z, 70, 40), ss(y, -34, -54); return {f'tibia{n}': 1 - a, f'pied{n}': a * (1 - b), f'orteils{n}': a * b}
    w = spine(z)                                                    # veste, ceintures, sangles, poches
    if z < 322: a = ss(z, 326, 284) * .92 * ss(abs(x), 0, 22); w = {'bassin': 1 - a, f'cuisse{n}': a}
    return w
# ---------------------------------------------------------------- allègement
RATE = (('Tete', .08), ('Coiffe', .14), ('Veste', .032), ('Manche', .10), ('Pantalon', .055), ('Botte', .06), ('Mitaine', .05), ('Doigts', .07), ('Echarpe', .07), ('Pan_a', .10), ('Meche', .07), ('Torsade', .08), ('Boucle_', .22), ('Boucle', .12), ('Frisottis', .16), ('Lacet', .22), ('Pan_', .10), ('Fusil', .22), ('Crampon', .05), ('Semelle', .16))
def low(o):
    me = o.data.copy(); l = bpy.data.objects.new(o.name + '_low', me); C.objects.link(l); l.scale = o.scale; tris = sum(len(p.vertices) - 2 for p in me.polygons)
    r = next((r for k, r in (*PROPRE.get('TAUX', ()), *RATE) if o.name.startswith(k)), .09); target = max(36, tris * r)
    if target < tris: m = l.modifiers.new('d', 'DECIMATE'); m.ratio = target / tris; apply(l)
    else: l.data = me
    for v in l.data.vertices:
        for b, w in weights(o.name, v.co).items():
            if w > .003: (l.vertex_groups.get(b) or l.vertex_groups.new(name=b)).add([v.index], w, 'REPLACE')
    l.data.transform(Matrix.Scale(S_, 4)); l.scale = (1, 1, 1); l['src'] = o.name; return l
lows = [None if o.name.startswith('Det_') else low(o) for o in hi]; bpy.context.view_layer.update()
def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; return o
def fam(n):
    if n.startswith('Det_ongle'): return 'mains'
    if n.startswith('Det_'): return next((f for k, f in PROPRE.get('DETAILS', {}).items() if n.startswith(k)), 'manteau')
    for f, ks in PROPRE.get('FAMILLES', ()):
        if n.startswith(ks): return f
    for f, ks in (('cheveux1', ('Meche_a', 'Meche_n', 'Meche_r')), ('cheveux2', ('Meche_c', 'Torsade')), ('cheveux3', ('Meche_f', 'Boucle0', 'Boucle1', 'Boucle2', 'Boucle3', 'Boucle4', 'Boucle5', 'Boucle6', 'Boucle7', 'Boucle8', 'Boucle9', 'Frisottis')), ('coiffe', ('Coiffe', 'Chignon')), ('tete', ('Tete', 'Cou', 'Oreille')), ('mains', ('Doigts', 'Avant_bras')),
                  ('veste', ('Veste', 'Manche', 'Pantalon')), ('chemise', ('Chemise', 'Revers', 'Mitaine')), ('echarpe', ('Echarpe', 'Pan_')), ('bottes', ('Botte', 'Semelle')), ('lacets', ('Lacet', 'Noeud', 'Bout1', 'Bout-', 'Oeillet', 'Trepointe')), ('fusil', ('Fusil',)), ('sac', ('Sac', 'Couverture'))):
        if n.startswith(ks) and not (f == 'tete' and n.startswith('Couv')) and not (f == 'tete' and n.startswith('Couture')): return f
    if n.startswith(('Sac_', 'Rouleau')): return 'sac2'
    return 'divers'
F = {}
for o, l in zip(hi, lows):
    f = fam(o.name)
    if PERSO == 'tireuse' and o.name.startswith(('Sac_sangle', 'Sac_boucle', 'Sac_passant', 'Rouleau', 'Spirale')) : f = 'sac2'
    if PERSO == 'tireuse' and ('_rabat' in o.name or '_bouton' in o.name or '_pli' in o.name): f = 'rabats'
    F.setdefault(f, []).append((o, l))
G_ = {f: ([join([o for o, _ in v], 'haut_' + f)], join([l for _, l in v if l], 'low_' + f)) for f, v in F.items()}
allow = [l for _, l in G_.values()]; print('triangles jeu', {f: sum(len(p.vertices) - 2 for p in l.data.polygons) for f, (_, l) in G_.items()}, 'total', sum(len(p.vertices) - 2 for l in allow for p in l.data.polygons), round(time.time() - T0, 1), 's')
# ---------------------------------------------------------------- dépliage commun
bpy.ops.object.select_all(action='DESELECT'); [l.select_set(True) for l in allow]; bpy.context.view_layer.objects.active = allow[0]
for l in allow: l.data.uv_layers.new(name='UV') if not l.data.uv_layers else None
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0, area_weight=.2, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
t = G_['tete'][1]; uv = t.data.uv_layers.active.data                  # visage : projection de face, trois fois plus de détails
for p in t.data.polygons:
    c = p.center
    for li in p.loop_indices:
        v = t.data.vertices[t.data.loops[li].vertex_index].co
        if c.z > (487 + PROPRE.get('TETE_Z', 0)) * S_ and p.normal.y < -.18: uv[li].uv = (v.x * 1.0, v.z)
for l in allow:                                                     # échelle réelle partout, puis visage agrandi
    pass
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
face = {li for p in t.data.polygons if p.center.z > (487 + PROPRE.get('TETE_Z', 0)) * S_ and p.normal.y < -.18 for li in p.loop_indices}
uv = t.data.uv_layers.active.data
for li in face: uv[li].uv = uv[li].uv * 2.7
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0024); bpy.ops.object.mode_set(mode='OBJECT'); print('UV', round(time.time() - T0, 1), 's')
# ---------------------------------------------------------------- cuisson
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in pr.devices]; sc.cycles.device = 'GPU'
SZ = 2048; col = bpy.data.images.new(PERSO + '_couleur', SZ, SZ); nor = bpy.data.images.new(PERSO + '_normales', SZ, SZ); nor.colorspace_settings.name = 'Non-Color'; nor.generated_color = (.5, .5, 1, 1); col.generated_color = (1, 0, 1, 1)
mt = bpy.data.materials.new(PERSO.capitalize()); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = .78; bs.inputs['Specular IOR Level'].default_value = .3; tc = nt.nodes.new('ShaderNodeTexImage'); tc.image = col; tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = nor
for l in allow: l.data.materials.clear(); l.data.materials.append(mt)
for m in list(M.values()):                                          # la couleur finale part en émission
    n = m.node_tree; src = n.nodes['Principled BSDF'].inputs['Base Color']; e = n.nodes.new('ShaderNodeEmission'); n.links.new(src.links[0].from_socket, e.inputs[0]) if src.links else None; n.links.new(e.outputs[0], next(x for x in n.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0])
for kind, node, smp in (('EMIT', tc, 10), ('NORMAL', tn, 4)):
    nt.nodes.active = node; sc.cycles.samples = smp
    for f, (hs, l) in G_.items():
        if ONLY and f not in ONLY: continue
        for o in C.objects: o.hide_render = o in allow or (kind == 'NORMAL' and o not in hs)
        l.hide_render = False; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in hs]; l.select_set(True); bpy.context.view_layer.objects.active = l
        bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=2.2 * S_, max_ray_distance=5 * S_, margin=2, margin_type='EXTEND', use_clear=False); print('  ', kind, f, round(time.time() - T0, 1), flush=True)
    print('cuisson', kind, round(time.time() - T0, 1), 's')
if ONLY: raise SystemExit
def lire(im): a = np.empty(SZ * SZ * 4, 'f'); im.pixels.foreach_get(a); return a.reshape(SZ, SZ, 4)
def combler(im, trou):                                              # points que la cuisson a manqués : valeur du voisin le plus proche
    a = lire(im); trou = trou.copy(); print('points comblés', int(trou.sum()))
    for _ in range(24):
        if not trou.any(): break
        som = np.zeros((SZ, SZ, 3), 'f'); nb = np.zeros((SZ, SZ, 1), 'f'); ok = (~trou)[..., None].astype('f')
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)): som += np.roll(a[..., :3] * ok, (dy, dx), (0, 1)); nb += np.roll(ok, (dy, dx), (0, 1))
        n_ = trou & (nb[..., 0] > 0); a[n_, :3] = (som / np.maximum(nb, 1))[n_]; trou &= ~n_
    a[trou, :3] = a[~trou, :3].mean(0); im.pixels.foreach_set(a.ravel()); im.update()
a = lire(col); envers = lire(nor)[..., 2] < .56                       # normale retournée = rayon parti dans l'intérieur d'un volume voisin (éclats sombres)
VIDE = ((a[..., 0] > .9) & (a[..., 1] < .1) & (a[..., 2] > .9)) | (a[..., :3].max(-1) < .012) | envers; combler(col, VIDE); combler(nor, envers)
for im, n in ((col, 'couleur'), (nor, 'normales')): im.filepath_raw = f'{HERE}/textures/jeu_{n}.png'; im.file_format = 'PNG'; im.save()
nt.links.new(tc.outputs[0], bs.inputs['Base Color']); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = .9; nt.links.new(tn.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], bs.inputs['Normal'])
gun = G_['fusil'][1] if 'fusil' in G_ else None; body = join([l for l in allow if l is not gun], PERSO.capitalize()); pieces = [body] + ([gun] if gun else [])
if gun: gun.name = PROPRE.get('ARME', 'Fusil')
[bpy.data.objects.remove(h[0]) for h, _ in G_.values()]
for o in pieces: o.hide_render = False
def eclats(o):
    """Triangles plus fins qu'un pixel dans la texture : aucun pixel n'est à eux, ils ressortent en éclats sombres. Ils reprennent la texture de la plus grande face voisine."""
    me = o.data; uv = me.uv_layers.active.data; P = me.polygons; E_ = {}
    def fin(p):
        a = [uv[l].uv * SZ for l in p.loop_indices]; s = abs(sum(a[i - 1].x * a[i].y - a[i].x * a[i - 1].y for i in range(len(a)))) / 2; c = sum(a, Vector((0, 0))) / len(a)
        return sum(bool(VIDE[int(q.y) % SZ, int(q.x) % SZ]) for q in (c, *(c.lerp(x, .6) for x in a))) >= 2, s
    F_ = [fin(p) for p in P]; [E_.setdefault(k, []).append(p.index) for p in P for k in p.edge_keys]; reste = {i for i, x in enumerate(F_) if x[0]}; n0 = len(reste)
    for _ in range(6):
        faits = []
        for i in reste:
            V_ = [(F_[j][1], j, k) for k in P[i].edge_keys for j in E_[k] if j != i and j not in reste]
            if not V_: continue
            _, j, k = max(V_); q = {me.loops[l].vertex_index: uv[l].uv.copy() for l in P[j].loop_indices}; c = sum(q.values(), Vector((0, 0))) / len(q)
            for l in P[i].loop_indices: v = me.loops[l].vertex_index; uv[l].uv = q[v] * .8 + c * .2 if v in k else c
            faits.append(i)
        reste -= set(faits)
        if not faits: break
    print('éclats repris', n0 - len(reste), 'sur', n0)
[eclats(o) for o in pieces]
# ---------------------------------------------------------------- armature
arm = bpy.data.objects.new('Squelette', bpy.data.armatures.new('Squelette')); C.objects.link(arm); bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
for n, (h, tl, p) in BONES.items(): b = arm.data.edit_bones.new(n); b.head = Vector(h) * S_; b.tail = Vector(tl) * S_; b.parent = arm.data.edit_bones[p] if p else None
bpy.ops.object.mode_set(mode='OBJECT')
for o in pieces: o.parent = arm; m = o.modifiers.new('Squelette', 'ARMATURE'); m.object = arm; bpy.ops.object.select_all(action='DESELECT')
bad = [v.index for v in body.data.vertices if not v.groups]; print('sommets sans poids', len(bad))
for m in list(bpy.data.materials):
    if m.name.startswith('TR_'): bpy.data.materials.remove(m)
for i in list(bpy.data.images):
    if i.users == 0: bpy.data.images.remove(i)
col.pack(); nor.pack()
for s_ in list(bpy.data.scenes):
    if s_ != sc: bpy.data.scenes.remove(s_)
bpy.ops.wm.save_as_mainfile(filepath=f'{HERE}/{PERSO}_base.blend'); print('terminé', round(time.time() - T0, 1), 's')
