"""blender -b --factory-startup -P room_build.py [-- look]     makes room.blend: every block of the shrine is an object that can be moved, turned by right angles, copied or deleted. An older room.blend is kept as room_before.blend.
'look' only takes the pictures of the room.blend that is there."""
import bpy,sys,math,shutil,json,numpy as np; from pathlib import Path; from mathutils import Matrix,Vector,Euler
H=Path(__file__).resolve().parent; sys.path.insert(0,str(H)); from plan import *; from parts_lib import PART,MAT,K
g2b=lambda p:np.stack([p[...,0],-p[...,2],p[...,1]],-1); C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1))); TX={f.name.split('@')[0]:f for f in (K/'tex').glob('*.png')}
def image(n,data):
    k=n+('#d' if data else ''); i=bpy.data.images.get(k)
    if not i: i=bpy.data.images.load(str(TX[n])); i.name=k; i.colorspace_settings.name='Non-Color' if data else 'sRGB'; i.alpha_mode='CHANNEL_PACKED'
    return i
def material(name,a0,e0):
    key=f'{name}|{a0}'[:62]; m=bpy.data.materials.get(key)
    if m: return m
    m=bpy.data.materials.new(key); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; s=N['Principled BSDF']; s.inputs['Roughness'].default_value=.5
    def tex(n,d=False): x=N.new('ShaderNodeTexImage'); x.image=image(n,d); return x
    if a0 in TX: a=tex(a0); L.new(a.outputs[0],s.inputs['Base Color'])
    nr=(a0 or '')[:-4]+'_Nrm'
    if nr in TX: z=N.new('ShaderNodeSeparateColor'); L.new(tex(nr,True).outputs[0],z.inputs[0]); c=N.new('ShaderNodeCombineColor'); L.new(z.outputs[0],c.inputs[0]); L.new(z.outputs[1],c.inputs[1]); c.inputs[2].default_value=1; b=N.new('ShaderNodeNormalMap'); L.new(c.outputs[0],b.inputs['Color']); L.new(b.outputs[0],s.inputs['Normal'])
    if e0 in TX:
        z=N.new('ShaderNodeSeparateColor'); L.new(tex(e0).outputs[0],z.inputs[0]); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=(0,0,0,1); x.inputs[7].default_value=(.75,.92,1,1) if 'Ceiling' in e0 and 'Tile' in e0 else (1,.3,.05,1) if any(w in e0 for w in('Star','Fiber','Bridge','Monyo')) else (.04,.3,1,1); L.new(z.outputs[0],x.inputs[0]); L.new(x.outputs[2],s.inputs['Emission Color']); s.inputs['Emission Strength'].default_value=4 if 'CeilingTile' in e0 else 2
    if any(w in name for w in('LineLight','Net_A','Seal','PartsAutoAnim01','Monyo','GoalSystem_C','GoalSystem_D')) and a0 in TX: g=N.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.5; L.new(a.outputs[1],g.inputs[0]); L.new(g.outputs[0],s.inputs['Alpha'])
    return m
def part(n):
    me=bpy.data.meshes.get(n)
    if me: return me
    q=PART[n]; P=q['p'].reshape(-1,3); me=bpy.data.meshes.new(n); k=len(q['p']); me.vertices.add(3*k); me.vertices.foreach_set('co',g2b(P).astype('f4').ravel()); me.loops.add(3*k); me.loops.foreach_set('vertex_index',np.arange(3*k)); me.polygons.add(k); me.polygons.foreach_set('loop_start',np.arange(k)*3)
    ms=sorted(set(q['m'].tolist())); [me.materials.append(material(*MAT[a])) for a in ms]; me.polygons.foreach_set('material_index',np.array([ms.index(a) for a in q['m']],'i4')); u=q['uv'].reshape(-1,2).astype('f4').copy(); u[:,1]=1-u[:,1]; me.uv_layers.new(name='uv').data.foreach_set('uv',u.ravel()); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(k,bool)); nn=g2b(q['n'].reshape(-1,3)); me.normals_split_custom_set((nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)).tolist()); return me
def matrix(at,turn): r=(0,turn*math.pi/2,0) if not isinstance(turn,(tuple,list)) else turn; return C@(Matrix.Translation(at)@Euler(r,'XYZ').to_matrix().to_4x4())@C.inverted()
def thing(n):
    me=bpy.data.meshes.get(n)
    if me: return me
    if not (K/'obj'/f'{n}.npz').exists(): me=bpy.data.meshes.new(n); w=.5 if 'Candle' in n else 1.5; h=1.6 if 'Candle' in n else .1; me.from_pydata([(a*w,b*w,c*h) for a in(-1,1) for b in(-1,1) for c in(0,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); return me
    D=np.load(K/'obj'/f'{n}.npz'); Q=json.loads(str(D['mats'])); me=bpy.data.meshes.new(n); V=[];F=[];b=0
    for j in range(len(Q)):
        if Q[j]['mode']=='translucent': continue
        V+=g2b(D[f'p{j}']).tolist(); F+=(D[f'i{j}']+b).tolist(); b+=len(D[f'p{j}'])
    me.from_pydata(V,[],F); m=bpy.data.materials.get('thing') or bpy.data.materials.new('thing'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.22,.14,.07,1); me.materials.append(m); return me
def build():
    from room_layout import layout
    if (H/'room.blend').exists(): shutil.copy2(H/'room.blend',H/'room_before.blend')
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; B,A,O=[bpy.data.collections.new(n) for n in('blocks','hall','only to look')]; [S.collection.children.link(c) for c in(B,A,O)]
    for i,(n,at,t) in enumerate(layout()): o=bpy.data.objects.new(n,part(n)); o.matrix_world=matrix(at,t); (A if n.startswith('BaseRoom') else B).objects.link(o)
    def show(n,x,y,z,yaw=0): o=bpy.data.objects.new(n,thing(n)); o.matrix_world=matrix((x,y,z),(0,yaw,0)); O.objects.link(o)
    show('DgnObj_Hrl_GoalSystem_A_01',*STAGE); show('DgnObj_Hrl_Warpin_2x2_01',*LIFT); show('DgnObj_DownloadTerminalBody_A_01',*TERMINAL)
    for x,z,h in LAMPS:
        show('DgnObj_Hrl_CandleStandA_01',x,h,z); l=bpy.data.lights.new('lamp','POINT'); l.energy=120; l.color=(.1,.5,1); o=bpy.data.objects.new('lamp light',l); o.location=(x,-z,h+2.2); O.objects.link(o)
    for x,z,h,t in PILLARS: show('DgnObj_Pillar_A_02',x,h,z,t)
    car=H.parent/'car/car.blend'
    s=bpy.data.lights.new('light from above','SUN'); s.energy=1.6; s.color=(.35,.8,1); s.angle=.02; o=bpy.data.objects.new('light from above',s); al=math.radians(65); az=math.radians(135); o.matrix_world=Vector((-math.sin(az)*math.cos(al),math.cos(az)*math.cos(al),math.sin(al))).to_track_quat('Z','Y').to_matrix().to_4x4(); O.objects.link(o)
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.2,.5,.55,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    for n,p,l in VIEWS: c=bpy.data.objects.new(n,bpy.data.cameras.new(n)); O.objects.link(c); c.data.lens=22; c.data.clip_end=900; c.location=(p[0],-p[2],p[1]); c.rotation_euler=(Vector((l[0],-l[2],l[1]))-c.location).to_track_quat('-Z','Y').to_euler()
    S.camera=bpy.data.objects['see_start']; bpy.ops.file.make_paths_relative() if bpy.data.filepath else None; bpy.ops.wm.save_as_mainfile(filepath=str(H/'room.blend'),relative_remap=True); print('blocks',len(B.objects))
VIEWS=[('see_start',(8,2.6,82),(9,2.6,60)),('see_crooked',(8,3.2,55),(12,0,38)),('see_press',(12,3,20),(12,2,0)),('see_sinking',(12,4,-9),(12,1,-26)),('see_turn',(13,6,-50),(0,3,-66)),('see_jump',(-12,8,-52),(-11,8,-30)),('see_beam',(-9,7,-10),(-10,3,20)),('see_monk',(-13,7,43),(-10,8,70)),('see_above',(9,30,30),(9,0,0)),('see_above2',(-10,30,0),(-10,0,-30))]
def look(names=()):
    S=bpy.context.scene; S.render.engine='BLENDER_EEVEE'; S.render.resolution_x,S.render.resolution_y=960,540; S.eevee.taa_render_samples=12; S.view_settings.view_transform='Standard'; hide=bpy.data.objects.get('sun_block')
    for o in bpy.data.collections['hall'].objects: o.visible_shadow=False
    for o in bpy.data.objects:
        if o.type=='CAMERA' and (not names or o.name in names): S.camera=o; S.render.filepath=str(H/f'pictures/{o.name}.png'); bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if 'look' in a: bpy.ops.wm.open_mainfile(filepath=str(H/'room.blend')) if 'new' not in a else build(); look([x for x in a if x.startswith('see_')])
    else: build()
