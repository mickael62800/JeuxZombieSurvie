"""Rendus de contrôle. Usage : blender -b --python rendu.py -- dossier vue1 vue2 ..."""
import sys, bpy, math
from mathutils import Vector
HERE = 'E:/JeuxZombieSurvie/art/combattant'
import time; t0 = time.time()
exec(compile(open(HERE + '/build.py', encoding='utf-8').read(), HERE + '/build.py', 'exec'))
print('construction', round(time.time() - t0, 1), 's')
args = sys.argv[sys.argv.index('--') + 1:]; out, views = args[0], args[1:]
sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences
try:
    p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]; sc.cycles.device = 'GPU'
except Exception as e: print(e)
sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = False
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .62, .62, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .85; sc.world = w
for n, e, d in (('key', 2.2, (-.5, -.7, -1)), ('fill', 1.1, (.8, .5, -.6)), ('back', .8, (0, 1, -.4))):
    l = bpy.data.objects.new(n, bpy.data.lights.new(n, 'SUN')); l.data.energy = e; l.data.angle = .6; l.rotation_euler = Vector(d if n != 'back' else (0, -1, -.5)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(l)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_end = 100
V_ = dict(main_dos=((1, 0, .15), (0, -4, 285), 100, (900, 900)), main_paume=((-1, 0, -.15), (0, -4, 285), 100, (900, 900)), main_face=((0, -1, 0), (150, 0, 285), 110, (900, 900)), main_dessous=((-.5, -.8, -.5), (150, 0, 285), 110, (900, 900)), face=((0, -1, 0), (0, 0, 302), 620, (760, 1240)), profil=((1, 0, 0), (0, 0, 302), 620, (620, 1240)), dos=((0, 1, 0), (0, 0, 302), 620, (760, 1240)), quart=((-.62, -.78, .06), (0, 0, 302), 620, (760, 1240)),
          visage=((0, -1, 0), (0, 4, 548), 170, (1000, 1000)), visage_profil=((1, 0, 0), (0, 4, 548), 170, (1000, 1000)), visage_quart=((-.6, -.8, .05), (0, 4, 548), 170, (1000, 1000)), buste=((-.35, -.93, .1), (0, 0, 390), 300, (1100, 1100)), bottes=((-.5, -.85, .25), (0, 0, 70), 230, (1000, 800)), dos34=((.6, .8, .2), (0, 20, 400), 330, (1000, 1000)))
for v in views:
    if v in ('main_dos', 'main_paume'):
        for o in C.objects: o.hide_render = not (o.name.startswith(('Doigts1', 'Mitaine1', 'Det_ongle1', 'Poignet1')))
    for o in C.objects:
        if o.name.startswith('Batte'): o.hide_render = v in ('profil', 'visage_profil', 'dos34')
    d, c, h, res = V_[v]; d = Vector(d).normalized(); cam.location = (Vector(c) + d * 1500) * SCALE; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = h * SCALE * max(1, res[0] / res[1]); sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f'{out}/{v}.png'; bpy.ops.render.render(write_still=True, scene=sc.name)
