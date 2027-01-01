"""car.blend + data/motions.npz -> car_animation.blend: the car and Link (from your own game), get in - drive - get out, press Space to watch.
blender -b car.blend --python-exit-code 1 -P scene_build.py"""
import bpy,math,numpy as np; from pathlib import Path; from mathutils import Matrix,Vector as V; H=Path(bpy.data.filepath).parent; Z=np.load(H/'data/motions.npz'); S=bpy.context.scene; S.name='Car and driver'; S.render.fps=30; FIX=Matrix.Rotation(math.pi/2,4,'X'); g=lambda p:V((p[0],-p[2],p[1]))         # game axes -> Blender
N=[str(n) for n in Z['names']]; PAR=Z['par'].tolist(); R=Z['rest']; IX={n:i for i,n in enumerate(N)}
def link(o,c): c.objects.link(o); return o
def empty(n,at,parent=None,rot=None,size=.15):
    o=link(bpy.data.objects.new(n,None),rig); o.empty_display_size=size; o.empty_display_type='ARROWS'; M=Matrix.Translation(at)@(rot or Matrix()); o.matrix_world=M
    if parent: o.parent=parent; o.matrix_parent_inverse=parent.matrix_world.inverted()
    return o
rig=bpy.data.collections.new('Handles'); S.collection.children.link(rig); drv=bpy.data.collections.new('Driver'); S.collection.children.link(drv); env=bpy.data.collections.new('Ground and light'); S.collection.children.link(env)
bpy.context.view_layer.update()
car=empty('CAR',(0,0,0),size=.6); ax=g(Z['axis']).normalized(); door=empty('DOOR hinge',g(Z['hinge']),car); steer=empty('STEERING WHEEL',g(Z['wheel']),car,ax.to_track_quat('Z','Y').to_matrix().to_4x4()); wh={}
for n,at in dict(wheel_fl=(.715,-1.405,.325),wheel_fr=(-.715,-1.405,.325),wheel_rl=(.67,1.31,.355),wheel_rr=(-.67,1.31,.355)).items(): k=empty(n+' steer',at,car); wh[n]=(k,empty(n+' roll',at,k))
bpy.context.view_layer.update()
for c,p in dict(body=car,door=door,steer=steer,**{n:w[1] for n,w in wh.items()}).items():
    for o in bpy.data.collections[c].objects: o.parent=p; o.matrix_parent_inverse=p.matrix_world.inverted()
# ---- the driver: skeleton
with bpy.data.libraries.load(str(H/'data/link_base.blend')) as (src,dst): dst.collections=['Link']
for o in list(dst.collections[0].objects): drv.objects.link(o)
arm=next(o for o in drv.objects if o.type=='ARMATURE'); bpy.data.collections.remove(dst.collections[0]); arm.animation_data_clear(); arm.matrix_world=FIX; arm.parent=car; arm.matrix_parent_inverse=Matrix(); arm.show_in_front=False
assert set(N)==set(b.name for b in arm.data.bones); assert max(abs(np.array(arm.data.bones[n].matrix_local)-R[IX[n]]).max() for n in N)<1e-3
for b in arm.pose.bones: b.rotation_mode='QUATERNION'
def mat(n,c,ro=.7,me=0.): m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=ro; b.inputs['Metallic'].default_value=me; return m
# ---- the show: get in, drive, get out
def W(n): m=Z['W/'+n].copy(); m[:,:,:3,3]-=Z['root/'+n] if 'root/'+n in Z.files else Z['seat']; return m          # counted from the rider's root, as the game does it
arm.location=g(Z['seat'])
EN,DR,TU,EX=W('Car_Enter'),W('Car_Drive'),W('Car_Turn'),W('Car_Exit'); nE,nD,nX=len(EN),300,len(EX); LAST=nE+nD+nX; T=np.arange(nD)/30.
sp=np.interp(T,[0,.5,3.2,6.5,9.3,10],[0,0,8.5,8.5,0,0]); st=np.interp(T,[0,2.6,3.4,4.6,5.6,6.8,7.8,10],[0,0,45,45,-45,-45,0,0]); q=np.ones(9)/9; st=np.convolve(np.pad(st,4,'edge'),q,'valid'); x=y=h=roll=0.; path=[]                     # steering in degrees of the steering wheel, + = right; road wheels a sixth of it at this speed
for v,s in zip(sp,st): w=v/2.715*math.tan(math.radians(s/7)); h-=w/30; x+=math.sin(h)*v/30; y-=math.cos(h)*v/30; roll+=v/30; path.append((x,y,h,roll,s,v))
def frame(f):
    if f<nE: return EN[f],float(Z['door/Car_Enter'][f]),0,(0,0,0,0,0,0)
    if f<nE+nD: p=path[f-nE]; u=45+p[4]/60*45; i=int(min(89,u)); a=u-i; return ('mix',TU[i],TU[i+1],a),0.,p[4],p
    i=f-nE-nD; return EX[i],float(Z['door/Car_Exit'][i]),0,path[-1][:4]+(0,0)
RL=[Matrix((np.linalg.inv(R[p])@R[i] if p>=0 else R[i]).tolist()) for i,p in enumerate(PAR)]; IL=[m.inverted() for m in RL]; quat=np.zeros((LAST,len(N),4)); loc=np.zeros((LAST,len(N),3))
def local(M): return [np.linalg.inv(M[p])@M[i] if p>=0 else M[i] for i,p in enumerate(PAR)]
for f in range(LAST):
    P,d,s,p=frame(f)
    if isinstance(P,tuple): A1,B1=local(P[1]),local(P[2]); L=[(Matrix(a.tolist()),Matrix(b.tolist()),P[3]) for a,b in zip(A1,B1)]; L=[a.lerp(b,t) for a,b,t in L]
    else: L=[Matrix(a.tolist()) for a in local(P)]
    for i,m in enumerate(L):
        B=IL[i]@m; q=B.to_quaternion()
        if f and np.dot(quat[f-1,i],q)<0: q.negate()
        quat[f,i]=q; loc[f,i]=B.to_translation()
    arm.location=g(Z['root/Car_Exit'] if f>=nE+nD else Z['seat']); arm.keyframe_insert('location',frame=f+1)
    car.location=(p[0],p[1],0); car.rotation_euler=(0,0,p[2]); door.rotation_mode='XYZ'; door.rotation_euler=(0,0,-math.radians(d)); steer.delta_rotation_euler=(0,0,0)
    for o in(car,): o.keyframe_insert('location',frame=f+1); o.keyframe_insert('rotation_euler',frame=f+1)
    door.keyframe_insert('rotation_euler',frame=f+1); steer.rotation_mode='QUATERNION'; steer.rotation_quaternion=ax.to_track_quat('Z','Y')@Matrix.Rotation(-math.radians(s),4,'Z').to_quaternion(); steer.keyframe_insert('rotation_quaternion',frame=f+1)
    for n,(k,r) in wh.items():
        r.rotation_euler=(p[3]/(.325 if n[6]=='f' else .355),0,0); r.keyframe_insert('rotation_euler',frame=f+1)
        if n[6]=='f': k.rotation_euler=(0,0,-math.radians(s/3)); k.keyframe_insert('rotation_euler',frame=f+1)
a=bpy.data.actions.new('Get in, drive, get out'); arm.animation_data_create(); sl=a.slots.new(id_type='OBJECT',name='Driver'); bag=a.layers.new('Motion').strips.new(type='KEYFRAME').channelbag(sl,ensure=True)
for i,n in enumerate(N):
    for path_,X in((f'pose.bones["{n}"].location',loc[:,i]),(f'pose.bones["{n}"].rotation_quaternion',quat[:,i])):
        if abs(X-X[0]).max()<1e-6: X=X[:1]
        for c in range(X.shape[1]): fc=bag.fcurves.new(path_,index=c); fc.keyframe_points.add(len(X)); fc.keyframe_points.foreach_set('co',np.stack([np.arange(len(X))+1,X[:,c]],1).ravel()); fc.update()
# every move as an action of its own, for 'kit.py link export'
for name in('Car_Enter','Car_Lean','Car_Drive','Car_Turn','Car_Back','Car_Left','Car_Right','Car_Exit'):
    M_=[local(m) for m in W(name)]; act=bpy.data.actions.new(name); act.use_fake_user=True; act.use_cyclic=name in('Car_Drive','Car_Back','Car_Left','Car_Right'); s2=act.slots.new(id_type='OBJECT',name='Driver'); b2=act.layers.new('Motion').strips.new(type='KEYFRAME').channelbag(s2,ensure=True)
    for i,n in enumerate(N):
        B=[IL[i]@Matrix(m[i].tolist()) for m in M_]; qs=[b.to_quaternion() for b in B]
        for u,v in zip(qs,qs[1:]):
            if u.dot(v)<0: v.negate()
        for path_,X in((f'pose.bones["{n}"].location',np.array([b.to_translation() for b in B])),(f'pose.bones["{n}"].rotation_quaternion',np.array([tuple(q) for q in qs]))):
            if abs(X-X[0]).max()<1e-6: X=X[:1]
            for c in range(X.shape[1]): fc=b2.fcurves.new(path_,index=c); fc.keyframe_points.add(len(X)); fc.keyframe_points.foreach_set('co',np.stack([np.arange(len(X))+1,X[:,c]],1).ravel()); fc.update()
arm.animation_data.action=a; arm.animation_data.action_slot=sl; S.frame_start,S.frame_end=1,LAST
for n,f in(('Get in',1),('Drive',nE+1),('Get out',nE+nD+1)): S.timeline_markers.new(n,frame=f)
# ---- ground, light, camera that follows
bpy.ops.mesh.primitive_plane_add(size=240); gr=bpy.context.object; [c.objects.unlink(gr) for c in list(gr.users_collection)]; env.objects.link(gr); gr.name='Ground'; gm=mat('Ground',(.30,.36,.25),.95); nt=gm.node_tree; ck=nt.nodes.new('ShaderNodeTexChecker'); tc=nt.nodes.new('ShaderNodeTexCoord'); ck.inputs['Scale'].default_value=.5; ck.inputs['Color1'].default_value=(.30,.36,.25,1); ck.inputs['Color2'].default_value=(.24,.30,.21,1); nt.links.new(tc.outputs['Object'],ck.inputs['Vector']); nt.links.new(ck.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']); gr.data.materials.append(gm)
sun=link(bpy.data.objects.new('Sun',bpy.data.lights.new('Sun','SUN')),env); sun.data.energy=3.2; sun.rotation_euler=(.75,.25,.9); w=bpy.data.worlds.new('Sky'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.70,.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
def camera(n,at_,to,lens,parent): c=link(bpy.data.objects.new(n,bpy.data.cameras.new(n)),env); c.data.lens=lens; c.data.clip_start=.03; c.location=at_; c.rotation_euler=(V(to)-V(at_)).to_track_quat('-Z','Y').to_euler(); c.parent=parent; return c
c1=camera('Side camera',(5.2,.9,1.7),(.8,.1,.7),42,car); c2=camera('Chase camera',(1.6,7.2,2.6),(0,-.5,.6),35,car); c3=camera('Driver camera',(1.75,-1.35,1.25),(.35,.15,.8),32,car); S.camera=c1
for f,c in((1,c1),(nE+1,c3),(nE+75,c2),(nE+nD-50,c1)): m=S.timeline_markers.new('cam '+c.name,frame=f); m.camera=c
S.render.engine='BLENDER_EEVEE'; S.eevee.taa_render_samples=16; S.render.resolution_x,S.render.resolution_y=960,540
tx=bpy.data.texts.new('READ ME'); tx.write('Press Space in the 3D view to watch. 0 on the number pad looks through the camera; it changes by itself.\nFrames 1-101 get in, 102-401 drive, 402-498 get out.\nLink comes from your own game files (kit.py link new): private, never share this file.\nThe moves come from motions.py.\nCar model: see CREDITS.md.\n')
S.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=str(H/'car_animation.blend')); print('SCENE',LAST,'frames, get in',nE,'drive',nD,'get out',nX,'path end',[round(v,1) for v in path[-1][:3]])
