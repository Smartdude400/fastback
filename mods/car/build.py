"""Builds the Fastback Car mod: a vehicle of its own that Link can drive. Made from the game's ridable vehicle; that one stays as it is.   python build.py"""
import sys,shutil,json,numpy as np; from pathlib import Path; H=Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent.parent/'modkit/lib')); from paths import MODS; import files,text,objects as O; from nx import sarc,byml; from PIL import Image
M=H/'mod/Fastback Car'; ON=[]          # built on the plain game; the kit puts the mods together (lib/combine.py)
BASE,NEW,ACTOR,OLD='Motorcycle','FastbackAA','GameROMFastback','GameROMMotorcycle'
BODY=np.array([0,.8745940,.1093243]); FRONT=np.array([0,.325,1.405]); REAR=np.array([0,.355,-1.31]); SEAT=np.array([.37,.55,-.25]); STEER=np.array([.365,.83,.27]); HINGE=np.array([.86,.60,.60])       # metres, y up, z forward
# part: (place in the model's bone list, bone's own place)
X=lambda v,x:np.array([x,v[1],v[2]])
PART=dict(body=(3,BODY*0),steer=(4,STEER),door=(5,HINGE),wheel_fl=(6,X(FRONT,.715)),wheel_fr=(7,X(FRONT,-.715)),wheel_rl=(8,X(REAR,.67)),wheel_rr=(9,X(REAR,-.67)))
# the game moves the bones of the bike itself and hides the footrests; the markers for cooking are free
FREE={3:24,4:25,5:26,6:27,7:28,8:29,9:30}                          # place in the bone list: bone
HEAD=np.array([0,1.417,.788])
KIND=2          # the game's kind 'DecoyHorse': no actor of the game uses it, so Link's moves for it are the car's alone
def put(j,todo):
    left=set(todo)
    def go(l):
        for o in l.get('objects',{}).values():
            for k in o:
                a=k.split(':')[0]
                if a in todo: o[k]=todo[a]; left.discard(a)
        for y in l.get('lists',{}).values(): go(y)
    go(j); assert not left,left; return j
BALL=(.35,.35)          # the two round wheels the game rolls on, both the same size
LIFT=.08          # the vehicle's own zero point lies this much under the ground
def own_model(shapes,T,B,like,values):
    import mesh; old=mesh.bones
    def bones(b,new,like=None): return places(old(b,new,like))
    mesh.bones=bones
    try: return O.model(M,BASE,NEW,shapes,T,B,like,values)
    finally: mesh.bones=old
def places(d):
    """hangs places of the model's bone list on other bones"""
    import struct; d=bytearray(d); u=lambda c,o:struct.unpack_from('<'+c,d,o)[0]; k=u('Q',u('Q',0x28)+0x20); want=[1,13,16,1,2,3,4,6,7,8,9,12,14,15,17]; at=[o for o in range(k,k+0x60,8) if 0<u('Q',o)<len(d)-30 and list(struct.unpack_from('<15H',d,u('Q',o)))==want]; assert len(at)==1,at
    for p,b in FREE.items(): struct.pack_into('<H',d,u('Q',at[0])+2*p,b)
    return bytes(d)
def model():
    parts,_=O.load(H/'data/car.npz'); lod=[]
    for l in(0,1):
        L=[]
        for p,(b,at) in PART.items(): m=dict(parts[p][l]); m['p']=(m['p']-at).astype(np.float32); m['b']=np.full(len(m['p']),b); L.append(m)
        n=np.cumsum([0]+[len(m['p']) for m in L]); lod.append({k:np.concatenate([m[k]+n[i] if k=='i' else m[k] for i,m in enumerate(L)]) for k in L[0]})
    B={b:(0,PART[p][1]+np.array([0,LIFT,0])) for p in PART for b in(FREE[PART[p][0]],)}; B[5]=(1,SEAT-BODY)
    pic=lambda n,c:np.asarray(Image.open(H/f'textures/Car_{n}.png').convert(c)); s=pic('Spm','L'); e=pic('Emm','RGB')
    T={'Motorcycle_Body_Alb':pic('Alb','RGB'),'Motorcycle_Body_Nrm':pic('Nrm','RGB'),'Motorcycle_Body_Emm':e,'Motorcycle_Body_Spm':np.dstack([s,np.zeros_like(s)])}
    P=np.concatenate([parts[p][0]['p'] for p in parts]); return own_model([lod,None,None,None,None,None],T,{b:dict(parent=p,at=tuple(map(float,a))) for b,(p,a) in B.items()},1,{'Mt_Motorcycle_BlueA':{'const_color0':[1.,1.,1.,1.]}}),P.min(0),P.max(0)
def physics(j):
    """a car's shape instead of a bike's: low body, cabin, small wheels"""
    R=j['lists']['ParamSet']['lists']['RigidBodySet']['lists']
    for S in R.values():
        for rb in S['lists'].values():
            o=rb['objects']; pk=next(q for q,v in o.items() if 'motion_type:str32' in v); P=o[pk]; name=next(v for q,v in P.items() if q.startswith('rigid_body_name'))
            def st(q,v):
                k=[x for x in P if x.split(':')[0]==q]; assert k,q; P[k[0]]=v
            if name=='MotorcycleChassis':
                box=dict(o['ShapeParam_0']); [o.pop(q) for q in list(o) if q.startswith('ShapeParam_')]
                for i,(at,size) in enumerate((((0,.62,.02),(1.55,.42,4.3)),((0,1.05,-.45),(1.15,.45,1.7)))): y=dict(box); y['translate_0:vec3']=list(map(float,at)); y['translate_1:vec3']=list(map(float,size)); o[f'ShapeParam_{i}']=y
                st('shape_num',2); st('center_of_mass',[0.,.45,.1]); st('bounding_center',[0.,.85,0.]); st('bounding_extents',[1.6,.9,4.4])
            elif 'Wheel' in name:
                r=BALL[0] if 'Front' in name else BALL[1]; r+=.02*('Sensor' in name); o['ShapeParam_0']['radius:f32']=r; st('bounding_extents',[2*r]*3)
    return j
def actor(lo,hi):
    A={a['name']:a for a in byml(files.get('Actor/ActorInfo.product.sbyml',ON))['Actors']}; xyz=lambda v:{k:float(x) for k,x in zip('XYZ',v)}; info={**A[OLD],'horseUnitRiddenAnimalType':KIND,'bfres':NEW,'mainModel':NEW,'aabbMin':xyz(lo),'aabbMax':xyz(hi),'boundingForTraverse':2.6,'rigidBodyCenterY':.45}; pk={}
    for k,v in sarc(files.get(f'Actor/Pack/{OLD}.sbactorpack')).items():
        n=k.replace(f'ActorLink/{OLD}',f'ActorLink/{ACTOR}').replace('ModelList/GameROMBike',f'ModelList/{ACTOR}').replace(f'Physics/{OLD}',f'Physics/{ACTOR}').replace(f'GeneralParamList/{OLD}',f'GeneralParamList/{ACTOR}')
        if '/ActorLink/' in k: v=put(text.to_json(v),dict(ActorNameJpn='Fastback',ModelUser=ACTOR,PhysicsUser=ACTOR,GParamUser=ACTOR,AttentionUser=ACTOR))
        elif '/ModelList/' in k: v=put(text.to_json(v),dict(Folder=NEW,UnitName=NEW))
        elif '/GeneralParamList/' in k: v=put(text.to_json(v),dict(FullEnergyLastSec=1000000.,RiddenAnimalType=KIND))
        elif '/Physics/' in k: v=physics(text.to_json(v))
        elif '/AttClientList/' in k: v=json.loads(json.dumps(text.to_json(v)).replace(OLD+'_',ACTOR+'_')); n=n.replace(OLD,ACTOR)
        elif '/AttClient/' in k:
            n=n.replace(OLD,ACTOR); v=text.to_json(v)
            if '_Ride' in k: v=put(v,dict(Min=[.2,-2.,-1.3],Max=[2.3,3.,1.3]))
        pk[n]=v
    return O.actor(M,ACTOR,pk,info,ON)
def moves():
    """Link's moves in the car: a new motion file, and one new branch in the selectors of the ride"""
    from fast import enc; from wr import sarc_w; import copy
    T='Pack/TitleBG.pack'; K='Actor/Pack/GameROMPlayer.sbactorpack'; an=(H/'data/Player_Fastback_Animation.sbfres').read_bytes(); from fast import dec
    raw=dec(an) if an[:4]==b'Yaz0' else an; O.write(M,'Model/Player_Fastback_Animation.sbfres',enc(raw,0x2000)); tp=sarc(files.get(T,ON)); pl=sarc(tp[K]); Z=[('Model/Player_Fastback_Animation.bfres',len(raw))]; A='Actor/AS/Player_'
    lists=lambda j:j['lists']['Elements']['lists']; wait=lists(text.to_json(pl[A+'MotorcycleWait.bas'])); on_=lists(text.to_json(pl[A+'RideonWaitHorse.bas'])); steer=wait['Element11']; get=on_['Element88']; kind=on_['Element86']
    assert steer['objects']['Parameters']['TypeIndex:i32']==14 and get['objects']['Parameters']['TypeIndex:i32']==67
    def leaf(n,hold=True,at=None):
        e=copy.deepcopy(get); P=e['objects']['Parameters']; P['FileName:str64']=n; P['Morph:f32']=0. if n=='Car_Exit' else 6.; X=e['lists']['Extend']['lists']; X.pop('FrameCtrl',None); t=X['TriggerEvents']['objects']; keep={k:v for k,v in t.items() if at is not None and v['TypeIndex:i32']==4}
        for v in keep.values(): v['Frame:f32']=float(at)
        if keep: X['TriggerEvents']['objects']=keep
        else: X.pop('TriggerEvents')
        h=X['HoldEvents']['objects']; X['HoldEvents']['objects']={k:v for k,v in h.items() if v['TypeIndex:i32'] in(36,37,38,39)}
        for v in X['HoldEvents']['objects'].values(): v['StartFrame:f32']=0.; v['EndFrame:f32']=-1.
        return e
    def branch(name,new):
        f=f'{A}{name}.bas'; j=text.to_json(pl[f]); E=lists(j); n=len(E); assert n+len(new)+2<=512; E[f'Element{n}']=E['Element0']; top=copy.deepcopy(kind); top['objects']['Parameters'].update({'TypeIndex:i32':50,'JudgeOnce:bool':True}); top['objects']['Children']={'Child0:i32':n+1,'Child1:i32':n}
        top['lists']['Extend']['lists']['StringArray']['objects']={'StringArray0':{'Value0:str64':'DecoyHorse','Value1:str64':'default'}}; E['Element0']=top
        for i,e in enumerate(new): e=copy.deepcopy(e); c=e['objects'].get('Children'); c and e['objects'].__setitem__('Children',{k:v+n+1 for k,v in c.items()}); E[f'Element{n+1+i}']=e
        old=len(pl[f]); pl[f]=text.from_json(j); Z.append((f,len(pl[f])+4096+12*(len(new)+2)+max(0,len(pl[f])-old)))
    s=copy.deepcopy(steer); s['objects']['Children']={'Child0:i32':1,'Child1:i32':2,'Child2:i32':3}; drive=[s,leaf('Car_Right'),leaf('Car_Drive'),leaf('Car_Left')]
    for n in('MotorcycleWait','MotorcycleMove','MotorcycleDashWait','MotorcycleTurn','MotorcycleDrift','MotorcycleSlide','MotorcycleLand','MotorcycleFall','MotorcycleWheelie'): branch(n,drive)
    branch('MotorcycleBack',[leaf('Car_Back')])
    for n in('RideonWaitHorse','RideonAboveHorse','RideonRunHorse'): branch(n,[leaf('Car_Enter',at=96)])
    branch('DismountHorse',[leaf('Car_Exit')])
    for n in('AimHorseLowerF','AimHorseLowerB','AimHorseLowerBtoF','AimHorseLowerTurnF','AimHorseLowerTurnB','AimHorseLowerWaitB'): branch(n,[leaf('Car_Lean')])          # aiming the bow: out of the window
    k='Actor/ASList/Player.baslist'; j=text.to_json(pl[k]); q=j['lists']['AddReses']['objects']; q[f'AddRes_{len(q)}']={'Anim:str64':'Player_Fastback_Animation'}; pl[k]=text.from_json(j); Z.append((k,len(pl[k])))
    w=sarc_w(pl,0x80); tp[K]=enc(w); O.write(M,T,sarc_w(tp,0x2000)); Z.append((K.replace('.sb','.b'),len(w))); return Z
def room():
    """only the highest mod's size table counts: take the biggest number of every installed mod, so that each of them still fits"""
    import work,struct; from fast import dec,enc; f='System/Resource/ResourceSizeTable.product.srsizetable'; mine=M/'romfs'/f; T,rest,n2=work.rstb(dec(mine.read_bytes())); k=0
    for p in sorted(MODS.glob('*/romfs/'+f)):
        if M.name in p.parts: continue
        for h,v in work.rstb(dec(p.read_bytes()))[0].items():
            if v>T.get(h,0): T[h]=v; k+=1
    mine.write_bytes(enc(b'RSTB'+struct.pack('<II',len(T),n2)+b''.join(struct.pack('<II',h,T[h]) for h in sorted(T))+rest)); print('room kept for the other mods:',k,'entries')
def numbers():
    N=[]
    for l in (H/'drive.txt').read_text(encoding='utf-8').splitlines():
        p=[x.strip() for x in l.split('#')[0].split('|')]
        if len(p)>1 and p[0]: N.append((p[0],float(p[1])))
    assert all(v>0 for _,v in N),'drive.txt: every number must be above 0'; return 'enum { '+','.join('N_'+n for n,_ in N)+' };\nstatic const f32 DRIVE[]={'+','.join(f'{v}f' for _,v in N)+'};\n#define R(n) DRIVE[N_##n]\n'
def program():
    """source/main.c with the numbers of this car"""
    import mod; Z=np.load(H/'data/motions.npz'); f=lambda a:'{'+','.join(f'{float(x):.4f}f' for x in a)+'}'; W=[PART[p] for p in('wheel_fl','wheel_fr','wheel_rl','wheel_rr')]; a,b=Z['door/Car_Enter'],Z['door/Car_Exit']
    (H/'source/car.h').write_text('/* written by build.py */\n'+numbers()+f'#define SET_SPIN 0x12d32a8\n#define OUT_X {Z["root/Car_Exit"][0]:.3f}f\n#define OUT_Z {Z["root/Car_Exit"][2]:.3f}f\n#define LIFT {LIFT}f\n#define BALL_F {BALL[0]}f\n#define BALL_R {BALL[1]}f\n#define BONE_BODY {FREE[3]}\n#define FRONT_R .325f\n#define REAR_R .355f\n#define WHEEL_TURNS 6.f\n#define AXIS_Y {Z["axis"][1]:.4f}f\n#define AXIS_Z {Z["axis"][2]:.4f}f\n#define DOOR_IN_N {len(a)}\n#define DOOR_OUT_N {len(b)}\n#define BONE_DOOR {FREE[PART["door"][0]]}\n#define BONE_STEER {FREE[PART["steer"][0]]}\nstatic const f32 DOOR_IN[]={f(a)};\nstatic const f32 DOOR_OUT[]={f(b)};\nstatic const u32 BONE_W[4]={{{",".join(str(FREE[p]) for p,_ in W)}}};\nstatic const f32 AT_W[4][3]={{{",".join(f(v) for _,v in W)}}};\nstatic const f32 AT_DOOR[3]={f(HINGE)};\nstatic const f32 AT_STEER[3]={f(STEER)};\n')
    shutil.rmtree(M/'source',ignore_errors=True); shutil.copytree(H/'source',M/'source'); mod.build(M)
if __name__=='__main__':
    if 'code' in sys.argv: program(); sys.exit()
    shutil.rmtree(M,ignore_errors=True); M.mkdir(parents=True); (M/'info.json').write_text(json.dumps(dict(name='Fastback Car',version='0.1',needs=['Mob Spawner'],description='A car that Link can drive. Car model by Ddiaz Design (sketchfab.com/ddiaz-design), CC BY-NC-SA 4.0, changed. Not for commercial use.')))
    Z,lo,hi=model(); Z+=actor(lo,hi)+moves(); print('sizes set for',O.sizes(M,Z,ON),'files; car',lo.round(2),hi.round(2))
    room(); program()
