"""Rendus haute définition. Usage : blender -b --factory-startup --python rendu.py -- dossier vue1 vue2 ...
Les vues face, profil et dos reprennent exactement le cadre de la planche (2 pixels de rendu par pixel de planche)."""
import sys, bpy, math, time
from mathutils import Vector
HERE = 'E:/JeuxZombieSurvie/art/titan'; t0 = time.time()
exec(compile(open(HERE + '/build.py', encoding='utf-8').read(), HERE + '/build.py', 'exec')); print('construction', round(time.time() - t0, 1), 's')
args = sys.argv[sys.argv.index('--') + 1:]; out, views = args[0], args[1:]
def studio(sc):
    w = bpy.data.worlds.new('w'); w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.66, .66, .66, 1); b.inputs[1].default_value = .75; sc.world = w; sc.view_settings.view_transform = 'Standard'
    for n, e, d in (('key', 2.0, (-.4, .8, -1.1)), ('fill', .7, (.8, .5, -.6)), ('back', 1.3, (0, -1, -.6))): l = bpy.data.objects.new(n, bpy.data.lights.new(n, 'SUN')); l.data.energy = e; l.data.angle = .6; l.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(l)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_end = 100; return cam
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in pr.devices]; sc.cycles.device = 'GPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
m = bpy.data.materials.new('lum'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, .25, .02, 1); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.8, .2, .02, 1); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .6
for n in LUM: bpy.data.objects[n].data.materials.clear(); bpy.data.objects[n].data.materials.append(m)
cam = studio(sc)
V_ = dict(face=((0, -1, 0), (-10, 0, 258), 540, (900, 1080)), profil=((1, 0, 0), (0, -10, 258), 540, (460, 1080)), dos=((0, 1, 0), (0, 0, 258), 540, (900, 1080)), quart=((-.47, -.88, .06), (0, 0, 252), 540, (900, 1080)),
          tete=((0, -1, 0), (0, 0, 425), 130, (900, 700)), torse=((0, -1, 0), (0, 0, 385), 315, (1260, 860)), tetep=((.94, -.34, .06), (60, -10, 395), 210, (1000, 940)), pince=((-.12, -.98, .08), (-168, -40, 215), 230, (800, 900)), poing=((.8, -.55, .1), (168, -45, 210), 230, (800, 900)), poingi=((-.5, -.85, .1), (168, -45, 210), 230, (800, 900)),
          pieds=((-.5, -.8, .25), (0, 0, 80), 300, (1100, 800)), jambe=((.8, .55, .1), (30, 0, 130), 320, (800, 900)), dessus=((.3, .5, .8), (0, 0, 350), 420, (1000, 900)))
for v in views:
    d, c, h, res = V_[v]; d = Vector(d).normalized(); cam.location = (Vector(c) + d * 1500) * SCALE; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = h * SCALE; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f'{out}/{v}.png'; bpy.ops.render.render(write_still=True, scene=sc.name)
print('fini', round(time.time() - t0, 1), 's')
