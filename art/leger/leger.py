"""Version de jeu d’un survivant : maillage réduit et textures 1024, à partir du .blend animé.
blender -b --factory-startup art/<nom>/<nom>.blend -P art/leger/leger.py -- <Corps>[,<Arme>] <triangles du corps> <sortie.glb>"""
import bpy, sys, os
noms, but, sortie = sys.argv[sys.argv.index('--') + 1:]; noms = noms.split(','); but = int(but)
tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
bpy.ops.object.select_all(action='DESELECT')
for k, n in enumerate(noms):
    o = bpy.data.objects[n]; avant = tri(o); cible = but if k == 0 else 900
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    if cible < avant:
        m = o.modifiers.new('leger', 'DECIMATE'); m.ratio = cible / avant; m.use_collapse_triangulate = True
        while o.modifiers[0].name != m.name: bpy.ops.object.modifier_move_up(modifier=m.name)      # avant le squelette, sinon la pose serait figée
        bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.ops.object.vertex_group_limit_total(limit=4) if o.vertex_groups else None
    print(n, avant, '->', tri(o))
for i in bpy.data.images:
    if i.size[0] == 2048: i.scale(1024, 1024); i.pack()
bpy.data.objects['Squelette'].select_set(True)
bpy.ops.export_scene.gltf(filepath=sortie, export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='ACTIONS', export_image_format='WEBP', export_image_quality=86, export_yup=True, export_optimize_animation_size=True, export_def_bones=False)
print('GLB', os.path.getsize(sortie) // 1024, 'Ko')
