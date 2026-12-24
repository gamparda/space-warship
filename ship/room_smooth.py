"""Evens out a light map that has been baked already.   blender -b --factory-startup --python room_smooth.py -- ../game/godot NAME"""
import bpy, sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from room_kit import smoother
G, name = sys.argv[sys.argv.index('--') + 1:][:2]; G = os.path.abspath(G); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
bpy.ops.import_scene.gltf(filepath=f'{G}/models/interior_{name}.glb'); L = [o for o in bpy.data.objects if o.type == 'MESH']; bpy.ops.object.select_all(action='DESELECT')
for o in L: o.select_set(True)
bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.transform_apply(); bpy.ops.object.join(); ob = bpy.context.object; me = ob.data; me.uv_layers.active_index = 1; print('UV', [u.name for u in me.uv_layers])
src = bpy.data.images.load(f'{G}/textures/interior_{name}.png'); src.colorspace_settings.name = 'Non-Color'; N = src.size[0]; im = bpy.data.images.new('LM', N, N, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; mt = bpy.data.materials.new('M'); mt.use_nodes = True; ti = mt.node_tree.nodes.new('ShaderNodeTexImage'); ti.image = im; mt.node_tree.nodes.active = ti; me.materials.clear(); me.materials.append(mt); me.polygons.foreach_set('material_index', np.zeros(len(me.polygons), np.int32))
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.use_denoising = False; buf = np.zeros(N * N * 4, np.float32); aux = []
for ty in ('POSITION', 'NORMAL'): bpy.ops.object.bake(type=ty, use_clear=True, margin=0, normal_space='OBJECT'); im.pixels.foreach_get(buf); aux.append(buf.reshape(N, N, 4)[..., :3].copy())
PO, NO, OK = aux[0], aux[1] * 2 - 1, aux[1].sum(-1) > 0; f = smoother(PO, NO, OK); src.pixels.foreach_get(buf); a = buf.reshape(N, N, 4)
for ch in range(3):
    if a[..., ch].max() > 0: a[..., ch] = np.where(OK, np.sqrt(np.maximum(0, f(a[..., ch] ** 2))), a[..., ch])
a[..., 3] = 1; out = bpy.data.images.new('O', N, N); out.colorspace_settings.name = 'Non-Color'; out.pixels.foreach_set(a.ravel()); out.filepath_raw = f'{G}/textures/interior_{name}.png'; out.file_format = 'PNG'; out.save(); print('SMOOTHED', name)
