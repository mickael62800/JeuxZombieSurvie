"""Rendus haute définition. Usage : blender -b --python rendu.py -- dossier vue1 vue2 ..."""
import sys, bpy, math, time
from mathutils import Vector
HERE = 'E:/JeuxZombieSurvie/art/rapide'; t0 = time.time()
exec(compile(open(HERE + '/build.py', encoding='utf-8').read(), HERE + '/build.py', 'exec')); print('construction', round(time.time() - t0, 1), 's')
args = sys.argv[sys.argv.index('--') + 1:]; out, views = args[0], args[1:]
def studio(sc):
    w = bpy.data.worlds.new('w'); w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.62, .62, .62, 1); b.inputs[1].default_value = .85; sc.world = w; sc.view_settings.view_transform = 'Standard'
    for n, e, d in (('key', 2.2, (-.5, .7, -1)), ('fill', 1.1, (.8, .5, -.6)), ('back', .8, (0, -1, -.5))): l = bpy.data.objects.new(n, bpy.data.lights.new(n, 'SUN')); l.data.energy = e; l.data.angle = .6; l.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(l)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_end = 100; return cam
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in pr.devices]; sc.cycles.device = 'GPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
m = bpy.data.materials.new('lum'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, .10, .05, 1); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.9, .12, .06, 1); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .6
for n in LUM: bpy.data.objects[n].data.materials.clear(); bpy.data.objects[n].data.materials.append(m)
cam = studio(sc)
V_ = dict(face=((0, -1, 0), (0, 0, 287.5), 590, (800, 1180)), profil=((1, 0, 0), (0, -15, 287.5), 590, (800, 1180)), dos=((0, 1, 0), (0, 0, 287.5), 590, (800, 1180)), quart=((-.62, -.78, .05), (0, 0, 287.5), 590, (800, 1180)),
          tete=((0, -1, 0), (0, 0, 490), 150, (800, 800)), tetep=((-1, 0, 0), (0, -25, 490), 170, (900, 800)), buste=((-.55, -.8, .25), (0, 0, 440), 230, (900, 900)), bustedos=((.5, .85, .2), (0, 0, 420), 230, (900, 900)), main=((-.45, -.85, .15), (-150, -40, 255), 150, (700, 800)), brasD=((-.8, -.6, .1), (-100, 0, 350), 230, (700, 900)), jambe=((-1, -.15, .05), (-80, 0, 150), 330, (800, 900)), jambe2=((-.6, .8, .1), (-80, 0, 170), 380, (800, 900)))
for v in views:
    d, c, h, res = V_[v]; d = Vector(d).normalized(); cam.location = (Vector(c) + d * 1500) * SCALE; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = h * SCALE; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f'{out}/{v}.png'; bpy.ops.render.render(write_still=True, scene=sc.name)
print('fini', round(time.time() - t0, 1), 's')
