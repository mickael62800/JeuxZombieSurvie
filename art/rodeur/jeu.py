"""Version jeu du Rôdeur : pièces allégées, texture cuite (couleur + normales), squelette rigide. Usage : blender -b --factory-startup --python jeu.py"""
import time; DEBUT = time.time(); HERE = 'E:/JeuxZombieSurvie/art/rodeur'
exec(compile(open(HERE + '/build.py', encoding='utf-8').read(), HERE + '/build.py', 'exec'))
S_ = SCALE; SZ = 2048; FIN = 1024; TAUX = .70
def low(o, os, tris):
    me = o.data.copy(); l = bpy.data.objects.new(o.name + '_low', me); C.objects.link(l); l.scale = o.scale; n = sum(len(p_.vertices) - 2 for p_ in me.polygons); but = max(tris * TAUX, min(tris, 40))
    if but < n: m = l.modifiers.new('d', 'DECIMATE'); m.ratio = but / n; apply(l)
    if o.name in SOUPLE:                                            # seule pièce souple : le câble suit les deux os du bras
        a, b, z0, z1 = SOUPLE[o.name]; ga, gb = l.vertex_groups.new(name=a), l.vertex_groups.new(name=b)
        for v in l.data.vertices: t = min(1, max(0, (z0 - v.co.z) / (z0 - z1))); t = t * t * (3 - 2 * t); ga.add([v.index], 1 - t, 'REPLACE'); gb.add([v.index], t, 'REPLACE')
    else: l.vertex_groups.new(name=os).add(range(len(l.data.vertices)), 1, 'REPLACE')
    l.data.transform(Matrix.Scale(S_, 4)); l.scale = (1, 1, 1); return l
def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; return o
F = {}; T = {}
for nom, (os_, tris, grp) in PIECES.items():
    o = bpy.data.objects[nom]; l = None
    if tris: l = low(o, os_, tris); T[nom] = sum(len(p_.vertices) - 2 for p_ in l.data.polygons)
    F.setdefault(grp, []).append((o, l))
bpy.context.view_layer.update(); lum = []
for nom, os_ in LUM.items(): o = bpy.data.objects[nom]; o.vertex_groups.new(name=os_).add(range(len(o.data.vertices)), 1, 'REPLACE'); o.data.transform(Matrix.Scale(S_, 4)); o.scale = (1, 1, 1); lum.append(o); o.hide_render = True
lum = join(lum, 'Lumieres')
G_ = {g: (join([o for o, _ in v], 'haut_' + g), join([l for _, l in v if l], 'bas_' + g)) for g, v in F.items()}; bas_ = [l for _, l in G_.values()]
print('triangles', sum(T.values()), sorted(T.items(), key=lambda x: -x[1])[:12], round(time.time() - DEBUT, 1), 's')
# dépliage commun, crâne un peu agrandi
for l in bas_:
    l.data.materials.clear()
    for u in list(l.data.uv_layers): l.data.uv_layers.remove(u)
    l.data.uv_layers.new(name='UV'); l.data.set_sharp_from_angle(angle=math.radians(62))
bpy.ops.object.select_all(action='DESELECT'); [l.select_set(True) for l in bas_]; bpy.context.view_layer.objects.active = bas_[0]
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.18, island_margin=0, area_weight=.3, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
for g, k in (('crane', 1.6), ('disque', 1.35), ('torse', 1.2)):
    for d in G_[g][1].data.uv_layers.active.data: d.uv = d.uv * k
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0030); bpy.ops.object.mode_set(mode='OBJECT'); print('UV', round(time.time() - DEBUT, 1), 's')
# cuisson
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in pr.devices]; sc.cycles.device = 'GPU'
col = bpy.data.images.new('rodeur_couleur', SZ, SZ); nor = bpy.data.images.new('rodeur_normales', SZ, SZ); nor.colorspace_settings.name = 'Non-Color'; nor.generated_color = (.5, .5, 1, 1); col.generated_color = (1, 0, 1, 1)
mt = bpy.data.materials.new('Rodeur'); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = .68; bs.inputs['Specular IOR Level'].default_value = .4; tc = nt.nodes.new('ShaderNodeTexImage'); tc.image = col; tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = nor
for l in bas_: l.data.materials.append(mt)
for m in M.values():
    n = m.node_tree; b = n.nodes.get('Principled BSDF') or next(x for x in n.nodes if x.type == 'BSDF_PRINCIPLED'); s = b.inputs['Base Color']; e = n.nodes.new('ShaderNodeEmission')
    if s.links: n.links.new(s.links[0].from_socket, e.inputs[0])
    n.links.new(e.outputs[0], next(x for x in n.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0])
for kind, node, smp in (('EMIT', tc, 12), ('NORMAL', tn, 4)):
    nt.nodes.active = node; sc.cycles.samples = smp
    for g, (h, l) in G_.items():
        for h2, l2 in G_.values(): l2.hide_render = l2 is not l; h2.hide_render = kind == 'NORMAL' and h2 is not h
        bpy.ops.object.select_all(action='DESELECT'); h.select_set(True); l.select_set(True); bpy.context.view_layer.objects.active = l
        bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=2.0 * S_, max_ray_distance=5 * S_, margin=3, margin_type='EXTEND', use_clear=False)
    print('cuisson', kind, round(time.time() - DEBUT, 1), 's')
def lire(im): a = np.empty(SZ * SZ * 4, 'f'); im.pixels.foreach_get(a); return a.reshape(SZ, SZ, 4)
a = lire(col); trou = ((a[..., 0] > .9) & (a[..., 1] < .1) & (a[..., 2] > .9)) | (a[..., :3].max(-1) < .012)
for _ in range(24):                                                 # manques et marges : couleur du voisin
    if not trou.any(): break
    ok = (~trou)[..., None].astype('f'); som = 0; nb = 0
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)): som = som + np.roll(a[..., :3] * ok, (dy, dx), (0, 1)); nb = nb + np.roll(ok, (dy, dx), (0, 1))
    n_ = trou & (nb[..., 0] > 0); a[n_, :3] = (som / np.maximum(nb, 1))[n_]; trou &= ~n_
a[trou, :3] = a[~trou, :3].mean(0); im = {}
for nom, d in (('couleur', a), ('normales', lire(nor))):            # réduction 2048 -> FIN par moyenne
    k = SZ // FIN; d = d.reshape(FIN, k, FIN, k, 4).mean((1, 3)); i = bpy.data.images.new('rodeur_' + nom + '_jeu', FIN, FIN); i.colorspace_settings.name = 'sRGB' if nom == 'couleur' else 'Non-Color'; d[..., 3] = 1; i.pixels.foreach_set(d.ravel()); i.update(); i.filepath_raw = f'{HERE}/textures/jeu_{nom}.png'; i.file_format = 'PNG'; i.save(); i.pack(); im[nom] = i
tc.image = im['couleur']; tn.image = im['normales']; nt.links.new(tc.outputs[0], bs.inputs['Base Color']); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tn.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], bs.inputs['Normal'])
# lumières : petit dégradé émissif (œil à gauche, fente à droite)
n = 64; y, x = np.mgrid[:n, :n]; u, v = (x + .5) / n, (y + .5) / n; r = np.hypot((u - .25) / .235, (v - .5) / .47); f = np.abs(u - .75) / .23; g = np.maximum(f, np.maximum(0, np.abs(v - .5) / .47 * 6 - 5)); lin1 = lambda t, k, c: np.stack([np.interp(t, k, [q[i] for q in c]) for i in range(3)], -1)
rgb = np.where((u < .5)[..., None], lin1(r, (0, .22, .42, .72, 1), ((255, 236, 150), (255, 205, 80), (255, 128, 24), (200, 58, 10), (92, 20, 6))), lin1(g, (0, .4, .8, 1), ((255, 214, 104), (255, 182, 56), (244, 112, 18), (170, 60, 10)))) / 255
li = bpy.data.images.new('rodeur_lumiere', n, n); li.pixels.foreach_set(np.concatenate([rgb, np.ones((n, n, 1))], -1).astype('f').ravel()); li.update(); li.pack()
ml = bpy.data.materials.new('Rodeur_lumiere'); ml.use_nodes = True; nl = ml.node_tree; bl = nl.nodes['Principled BSDF']; bl.inputs['Base Color'].default_value = (.02, .006, .002, 1); bl.inputs['Roughness'].default_value = .3; tl = nl.nodes.new('ShaderNodeTexImage'); tl.image = li; nl.links.new(tl.outputs[0], bl.inputs['Emission Color']); bl.inputs['Emission Strength'].default_value = 1
lum.data.materials.clear(); lum.data.materials.append(ml); lum.hide_render = False
[bpy.data.objects.remove(h) for h, _ in G_.values()]; [setattr(l, 'hide_render', False) for l in bas_]; body = join(bas_ + [lum], 'Rodeur')
print('matériaux', [m.name for m in body.data.materials], 'total', sum(len(p_.vertices) - 2 for p_ in body.data.polygons))
# armature
arm = bpy.data.objects.new('Squelette', bpy.data.armatures.new('Squelette')); C.objects.link(arm); bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
for n, (h, tl_, p_) in OS.items(): b = arm.data.edit_bones.new(n); b.head = Vector(h) * S_; b.tail = Vector(tl_) * S_; b.parent = arm.data.edit_bones[p_] if p_ else None
bpy.ops.object.mode_set(mode='OBJECT'); body.parent = arm; m = body.modifiers.new('Squelette', 'ARMATURE'); m.object = arm; print('sommets sans poids', sum(not v.groups for v in body.data.vertices), 'os', len(OS))
for m in list(bpy.data.materials):
    if m.users == 0 or m.name.startswith('TR_'): bpy.data.materials.remove(m)
for i in list(bpy.data.images):
    if i.users == 0 or i in (col, nor): bpy.data.images.remove(i)
for s_ in list(bpy.data.scenes):
    if s_ != sc: bpy.data.scenes.remove(s_)
bpy.ops.wm.save_as_mainfile(filepath=HERE + '/rodeur_base.blend'); print('terminé', round(time.time() - DEBUT, 1), 's')
