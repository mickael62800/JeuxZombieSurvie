"""Version jeu du Titan : pièces allégées, texture cuite (couleur + normales), squelette rigide. Usage : blender -b --factory-startup --python jeu.py"""
import time, functools; print = functools.partial(print, flush=True); DEBUT = time.time(); HERE = 'E:/JeuxZombieSurvie/art/titan'
exec(compile(open(HERE + '/build.py', encoding='utf-8').read(), HERE + '/build.py', 'exec'))
S_ = SCALE; SZ = 2048; FIN = 1024; TAUX = .52
def low(o, os, tris):
    me = (BASSE[o.name] if o.name in BASSE else o.data).copy(); l = bpy.data.objects.new(o.name + '_low', me); C.objects.link(l); l.scale = o.scale; n = sum(len(p_.vertices) - 2 for p_ in me.polygons); but = max(tris * TAUX, min(tris, 28))
    if but < n: m = l.modifiers.new('d', 'DECIMATE'); m.ratio = but / n; apply(l)
    l.vertex_groups.new(name=os).add(range(len(l.data.vertices)), 1, 'REPLACE')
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
# dépliage commun, tête et réacteur un peu agrandis
for l in bas_:
    l.data.materials.clear()
    for u in list(l.data.uv_layers): l.data.uv_layers.remove(u)
    l.data.uv_layers.new(name='UV'); l.data.set_sharp_from_angle(angle=math.radians(62))
bpy.ops.object.select_all(action='DESELECT'); [l.select_set(True) for l in bas_]; bpy.context.view_layer.objects.active = bas_[0]
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.18, island_margin=0, area_weight=.3, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
for g, k in (('tete', 1.45), ('yeux', 1.35), ('reacteur', 1.25), ('torse', 1.15), ('epaule', 1.1), ('tete_n', .6), ('torse2', .5), ('hanche', .7), ('bras_n', .75), ('mains_n', .7), ('ventre', .7), ('bassin_n', .55), ('pied_n', .7), ('dorsal2', .7), ('barreaux', .8)):
    for d in G_[g][1].data.uv_layers.active.data: d.uv = d.uv * k
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0020); bpy.ops.object.mode_set(mode='OBJECT'); print('UV', round(time.time() - DEBUT, 1), 's')
# cuisson
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in pr.devices]; sc.cycles.device = 'GPU'
col = bpy.data.images.new('titan_couleur', SZ, SZ); nor = bpy.data.images.new('titan_normales', SZ, SZ); nor.colorspace_settings.name = 'Non-Color'; nor.generated_color = (.5, .5, 1, 1); col.generated_color = (1, 0, 1, 1)
mt = bpy.data.materials.new('Titan'); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = .68; bs.inputs['Specular IOR Level'].default_value = .4; tc = nt.nodes.new('ShaderNodeTexImage'); tc.image = col; tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = nor
for l in bas_: l.data.materials.append(mt)
for m in M.values():
    n = m.node_tree; b = n.nodes.get('Principled BSDF') or next(x for x in n.nodes if x.type == 'BSDF_PRINCIPLED'); s = b.inputs['Base Color']; e = n.nodes.new('ShaderNodeEmission')
    if s.links: n.links.new(s.links[0].from_socket, e.inputs[0])
    n.links.new(e.outputs[0], next(x for x in n.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0])
for kind, node, smp in (('EMIT', tc, 12), ('NORMAL', tn, 4)):
    nt.nodes.active = node; sc.cycles.samples = smp
    for g, (h, l) in G_.items():
        for h2, l2 in G_.values(): l2.hide_render = l2 is not l; h2.hide_render = h2 is not h
        bpy.ops.object.select_all(action='DESELECT'); h.select_set(True); l.select_set(True); bpy.context.view_layer.objects.active = l
        bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=2.0 * S_, max_ray_distance=5 * S_, margin=3, margin_type='EXTEND', use_clear=False)
    print('cuisson', kind, round(time.time() - DEBUT, 1), 's')
def lire(im): a = np.empty(SZ * SZ * 4, 'f'); im.pixels.foreach_get(a); return a.reshape(SZ, SZ, 4)
a = lire(col); trou = ((a[..., 0] > .9) & (a[..., 1] < .1) & (a[..., 2] > .9)) | (a[..., :3].max(-1) < .012)
def couverture():                                                   # texels réellement utilisés par la géométrie, pour compter les manques de cuisson
    m_ = np.zeros((SZ, SZ), bool)
    for l in bas_:
        me = l.data; me.calc_loop_triangles(); uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2) * SZ - .5
        for t_ in me.loop_triangles:
            q = uv[list(t_.loops)]; x0, y0 = np.floor(q.min(0)).astype(int).clip(0, SZ - 1); x1, y1 = np.ceil(q.max(0)).astype(int).clip(0, SZ - 1); d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
            if abs(d) < 1e-6: continue
            Y, X = np.mgrid[y0:y1 + 1, x0:x1 + 1]; a_ = ((q[1, 0] - X) * (q[2, 1] - Y) - (q[2, 0] - X) * (q[1, 1] - Y)) / d; b_ = ((q[2, 0] - X) * (q[0, 1] - Y) - (q[0, 0] - X) * (q[2, 1] - Y)) / d; m_[y0:y1 + 1, x0:x1 + 1] |= (a_ >= 0) & (b_ >= 0) & (a_ + b_ <= 1)
    return m_
couv = couverture(); print('texels utilisés', round(couv.mean() * 100, 1), '% ; sans couleur avant comblement', int((trou & couv).sum()), 'sur', int(couv.sum()))
for _ in range(24):                                                 # manques et marges : couleur du voisin
    if not trou.any(): break
    ok = (~trou)[..., None].astype('f'); som = 0; nb = 0
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)): som = som + np.roll(a[..., :3] * ok, (dy, dx), (0, 1)); nb = nb + np.roll(ok, (dy, dx), (0, 1))
    n_ = trou & (nb[..., 0] > 0); a[n_, :3] = (som / np.maximum(nb, 1))[n_]; trou &= ~n_
print('sans couleur après comblement', int((trou & couv).sum())); a[trou, :3] = a[~trou, :3].mean(0); im = {}
for nom, d in (('couleur', a), ('normales', lire(nor))):            # réduction 2048 -> FIN par moyenne
    k = SZ // FIN; d = d.reshape(FIN, k, FIN, k, 4).mean((1, 3)); i = bpy.data.images.new('titan_' + nom + '_jeu', FIN, FIN); i.colorspace_settings.name = 'sRGB' if nom == 'couleur' else 'Non-Color'; d[..., 3] = 1; i.pixels.foreach_set(d.ravel()); i.update(); i.filepath_raw = f'{HERE}/textures/jeu_{nom}.png'; i.file_format = 'PNG'; i.save(); i.pack(); im[nom] = i
tc.image = im['couleur']; tn.image = im['normales']; nt.links.new(tc.outputs[0], bs.inputs['Base Color']); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tn.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], bs.inputs['Normal'])
# lumières : œil à gauche, cœur du réacteur (braises) à droite
n = 128; y, x = np.mgrid[:n, :n]; u, v = (x + .5) / n, (y + .5) / n; lin1 = lambda t, k, c: np.stack([np.interp(t, k, [q[i] for q in c]) for i in range(3)], -1)
ro = np.hypot((u - .25) / .235, (v - .5) / .47); rr = np.hypot((u - .75) / .235, (v - .5) / .47); br = np.array([[noise.noise(Vector((a * 9, b * 4.5, 3.1))) * .6 + noise.noise(Vector((a * 22, b * 11, 7.7))) * .4 for a in u[0]] for b in v[:, 0]])
rgb = np.where((u < .5)[..., None], lin1(ro, (0, .20, .42, .72, 1), ((255, 232, 150), (255, 196, 84), (255, 92, 30), (214, 30, 12), (96, 10, 6))), lin1(np.clip(rr + br * .42, 0, 1), (0, .3, .55, .8, 1), ((255, 218, 96), (255, 178, 52), (250, 118, 22), (214, 58, 10), (112, 22, 6)))) / 255
li = bpy.data.images.new('titan_lumiere', n, n); li.pixels.foreach_set(np.concatenate([rgb, np.ones((n, n, 1))], -1).astype('f').ravel()); li.update(); li.pack()
ml = bpy.data.materials.new('Titan_lumiere'); ml.use_nodes = True; nl = ml.node_tree; bl = nl.nodes['Principled BSDF']; bl.inputs['Base Color'].default_value = (.02, .006, .002, 1); bl.inputs['Roughness'].default_value = .3; tl = nl.nodes.new('ShaderNodeTexImage'); tl.image = li; nl.links.new(tl.outputs[0], bl.inputs['Emission Color']); bl.inputs['Emission Strength'].default_value = 1
lum.data.materials.clear(); lum.data.materials.append(ml); lum.hide_render = False
[bpy.data.objects.remove(h) for h, _ in G_.values()]; [setattr(l, 'hide_render', False) for l in bas_]; body = join(bas_ + [lum], 'Titan')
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
bpy.ops.wm.save_as_mainfile(filepath=HERE + '/titan_base.blend'); print('terminé', round(time.time() - DEBUT, 1), 's')
