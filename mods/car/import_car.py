"""download/*.glb -> car_original.blend: real size, wheels on the ground, no helpers. blender -b --factory-startup -P import_car.py"""
import bpy; from pathlib import Path; from mathutils import Matrix,Vector as V; H=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(next((H/'download').glob('*.glb')))); S=bpy.context.scene; bpy.context.view_layer.update()
O=[o for o in S.objects if o.type=='MESH' and o.data.materials and 'Icosphere' not in o.name]; dg=bpy.context.evaluated_depsgraph_get(); new=[]
for o in O:
    e=o.evaluated_get(dg); m=bpy.data.meshes.new_from_object(e,depsgraph=dg); m.transform(o.matrix_world); new.append((o.name,m))
box=lambda L:(V([min(v.co[i] for m in L for v in m.vertices) for i in range(3)]),V([max(v.co[i] for m in L for v in m.vertices) for i in range(3)]))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
lo,hi=box([m for _,m in new]); k=100 if (hi-lo).y<.5 else 1; print('RAW',lo,hi,'scale',k); c=bpy.data.collections.new('Original'); S.collection.children.link(c); wz=min(v.co.z for n,m in new if 'Wheel1A' in n for v in m.vertices)*k
for n,m in new:
    m.transform(Matrix.Translation((0,0,-wz))@Matrix.Scale(k,4)); o=bpy.data.objects.new(n[:50],m); c.objects.link(o); l,h=box([m]); print('PART',n[:20],'|',m.materials[0].name[-28:],len(m.polygons),[round(x,2) for x in l],[round(x,2) for x in h])
lo,hi=box([m for _,m in new]); print('SIZE',[round(x,3) for x in lo],[round(x,3) for x in hi]); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=str(H/'car_original.blend'))
