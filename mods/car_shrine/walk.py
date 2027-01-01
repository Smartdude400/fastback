"""walks through the finished room in Blender, exactly the triangles the game gets: pictures at Link's height all along the way, and every place where one can look through.
blender -b --factory-startup -P walk.py -- [pictures] [holes]      needs data/walk.npz (python walk_data.py)"""
import bpy,sys,math,json,numpy as np; from pathlib import Path; from mathutils import Vector; from mathutils.bvhtree import BVHTree
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H)); a=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); import room_build as rb; from plan import *; from parts_lib import MAT
Z=np.load(H/'data/walk.npz'); P,U,M,KIND=Z['p'],Z['uv'],Z['m'],Z['kind']; S=bpy.context.scene; g=rb.g2b
def mesh(k,name):
    q=KIND==k; p=g(P[q]).reshape(-1,3).astype('f4'); n=len(p)//3
    if not n: return
    me=bpy.data.meshes.new(name); me.vertices.add(3*n); me.vertices.foreach_set('co',p.ravel()); me.loops.add(3*n); me.loops.foreach_set('vertex_index',np.arange(3*n)); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(n)*3); me.polygons.foreach_set('loop_total',np.full(n,3)) if False else None
    ms=sorted(set(M[q].tolist())); [me.materials.append(rb.material(*MAT[x])) for x in ms]; me.polygons.foreach_set('material_index',np.array([ms.index(x) for x in M[q]],'i4')); u=U[q].reshape(-1,2).astype('f4').copy(); u[:,1]=1-u[:,1]; me.uv_layers.new(name='UV').data.foreach_set('uv',u.ravel()); me.update(calc_edges=True); o=bpy.data.objects.new(name,me); S.collection.objects.link(o)
    for m in me.materials: m.use_backface_culling=True          # like the game: a side seen from behind is not there
mesh(0,'blocks'); mesh(1,'hall')
def thing(n,x,y,z,yaw=0): o=bpy.data.objects.new(n,rb.thing(n)); o.matrix_world=rb.matrix((x,y,z),(0,yaw,0)); S.collection.objects.link(o)
thing('DgnObj_Hrl_GoalSystem_A_01',*STAGE); thing('DgnObj_Hrl_Warpin_2x2_01',*LIFT); thing('DgnObj_DownloadTerminalBody_A_01',*TERMINAL); [thing('DgnObj_Hrl_CandleStandA_01',x,h,z) for x,z,h in LAMPS]; [thing('DgnObj_Pillar_A_02',x,h,z,t) for x,z,h,t in PILLARS]
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; b=nt.nodes['Background']; b.inputs[0].default_value=(.5,.6,.62,1); b.inputs[1].default_value=.5          # pink = nothing there
b2=nt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value=(1,0,1,1); mx=nt.nodes.new('ShaderNodeMixShader'); lp=nt.nodes.new('ShaderNodeLightPath'); nt.links.new(lp.outputs[0],mx.inputs[0]); nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(b2.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],nt.nodes['World Output'].inputs[0])
VIEW=json.loads(str(Z['views']))
if 'holes' in a:
    q=g(P).reshape(-1,3); T=BVHTree.FromPolygons([Vector(v) for v in q],[(3*i,3*i+1,3*i+2) for i in range(len(P))],epsilon=0.); rng=np.random.default_rng(4); bad=[]; n=0
    for v in VIEW:
        o=Vector(g(np.array(v['at'],float))); d=rng.normal(size=(9000,3)); d/=np.linalg.norm(d,axis=1)[:,None]
        for x in d:
            n+=1; x=Vector(x); h=T.ray_cast(o,x)
            if h[0] is None: bad.append((v['name'],'nothing',*[round(float(t),1) for t in x],0,0,0)); continue
            if h[1].dot(x)>1e-3:          # seen from behind = not there in the game: what comes after it?
                c=h[0]; k=c; N=h[1]
                for _ in range(12):
                    q2=T.ray_cast(k+x*.002,x)
                    if q2[0] is None: k=None; break
                    k=q2[0]
                    if q2[1].dot(x)<0: break
                far=99 if k is None else (k-c).length
                if far>.25: bad.append((v['name'],'hole',round(c.x,2),round(c.z,2),round(-c.y,2),*[round(float(t),1) for t in (N.x,N.z,-N.y)],round(far,1)))
    print('RAYS',n,'BAD',len(bad)); json.dump(bad,open(H/'data/walk_bad.json','w'))
if 'pictures' in a:
    l=bpy.data.lights.new('s','SUN'); l.energy=1.; o=bpy.data.objects.new('s',l); o.rotation_euler=(.5,.3,0); S.collection.objects.link(o); c=bpy.data.cameras.new('c'); c.lens=20; c.clip_start=.05; c.clip_end=900; k=bpy.data.objects.new('c',c); S.collection.objects.link(k); S.camera=k; p=bpy.data.lights.new('p','POINT'); p.energy=900; p.use_shadow=False; p.shadow_soft_size=.1; pl=bpy.data.objects.new('p',p); S.collection.objects.link(pl); l.use_shadow=False
    S.render.engine='BLENDER_EEVEE'; S.render.resolution_x,S.render.resolution_y=960,540; S.eevee.taa_render_samples=8; S.view_settings.view_transform='Standard'; (H/'pictures/walk').mkdir(exist_ok=True)
    for i,v in enumerate(VIEW):
        if 'look' not in v: continue
        A,B=(Vector(g(np.array(v[x],float))) for x in('at','look')); k.location=A; k.rotation_euler=(B-A).to_track_quat('-Z','Y').to_euler(); pl.location=A+Vector((0,0,1)); S.render.filepath=str(H/f"pictures/walk/{i:02d}_{v['name']}.png"); bpy.ops.render.render(write_still=True)
