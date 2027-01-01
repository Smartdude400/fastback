"""blender -b --factory-startup -P bake.py -- <in.npz> <out.npy> <size>     how much light reaches every place (soft shade in corners), worked out on the graphics card"""
import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:]; Z=np.load(a[0]); n=int(a[2]); p=Z['p']; k=len(p); S=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
q=np.stack([p[...,0],-p[...,2],p[...,1]],-1).reshape(-1,3); me=bpy.data.meshes.new('r'); me.vertices.add(3*k); me.vertices.foreach_set('co',q.astype('f4').ravel()); me.loops.add(3*k); me.loops.foreach_set('vertex_index',np.arange(3*k)); me.polygons.add(k); me.polygons.foreach_set('loop_start',np.arange(k)*3); u=Z['u'].reshape(-1,2).astype('f4').copy(); u[:,1]=1-u[:,1]; me.uv_layers.new(name='b').data.foreach_set('uv',u.ravel()); me.update(calc_edges=True); o=bpy.data.objects.new('r',me); S.collection.objects.link(o)
m=bpy.data.materials.new('m'); m.use_nodes=True; im=bpy.data.images.new('b',n,n,float_buffer=True); im.colorspace_settings.name='Non-Color'; x=m.node_tree.nodes.new('ShaderNodeTexImage'); x.image=im; m.node_tree.nodes.active=x; me.materials.append(m)
S.render.engine='CYCLES'; P=bpy.context.preferences.addons['cycles'].preferences
for t in('OPTIX','CUDA'):
    try: P.compute_device_type=t; P.get_devices(); [setattr(d,'use',True) for d in P.devices]; S.cycles.device='GPU'; break
    except TypeError: pass
S.cycles.samples=96; S.cycles.use_denoising=False; w=S.world or bpy.data.worlds.new('w'); S.world=w; w.light_settings.distance=7.; bpy.context.view_layer.objects.active=o; o.select_set(True); S.render.bake.margin=3; S.render.bake.margin_type='EXTEND'
bpy.ops.object.bake(type='AO'); v=np.empty(n*n*4,'f4'); im.pixels.foreach_get(v); np.save(a[1],v.reshape(n,n,4)[::-1,:,0]); print('baked',float(v.reshape(-1,4)[:,0].mean()))
