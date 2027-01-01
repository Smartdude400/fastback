"""Builds the shrine of the car rune.   build.py"""
import sys,json,numpy as np; from shrine import *; from paths import MODS; import items,objects as O,testworld as W,game_room
M=H/'mod/Fastback Shrine'; ON=[]          # built on the plain game; the kit puts the mods together (lib/combine.py)
def forecourt_():
    import terrain; from PIL import Image; parts,col=O.load(H/'data/apron.npz'); pic=lambda n:np.asarray(Image.open(H/f'textures/Apron_{n}.png').convert('RGB'))
    return items.thing(M,'Obj_FastbackApron_A',[parts['apron'],None],{'Obj_BoxWood_A_01_Alb':pic('Alb'),'Obj_BoxWood_A_01_Nrm':pic('Nrm')},col,'Shrine forecourt',new='Obj_FbkAprn_A',material=('Stone','Stone'),on=ON)+O.put_on_map(M,[forecourt(terrain.height(*PLACE))],src=ON)
WALLS='Obj_FastbackWalls_A'
def walls_(M_=None):
    """what is solid of the entrance. In the open world the game keeps that in one file for each map square, so the copied entrance had none. Its sister DgnObj_DungeonEntranceSP (the same building) carries the exact shape itself: an object of our own holds it, at the same place. Its visible part is the forecourt once more, hidden 30 cm inside the real one"""
    M_=M_ or M; import terrain; A='Obj_FastbackApron_A'; P=sarc(dec((M/f'romfs/Actor/Pack/{A}.sbactorpack').read_bytes())); S=sarc(files.get('Actor/Pack/DgnObj_DungeonEntranceSP.sbactorpack')); Q={}
    for k,v in P.items():
        n=k.replace(A,WALLS)
        if k.endswith('.bphysics'):
            j=text.to_json(next(b for a,b in S.items() if a.endswith('.bphysics'))); r=j['lists']['ParamSet']['lists']['RigidBodySet']['lists']
            for q in list(r):
                if next(iter(r[q]['objects'].values()))['type:str32']!='from_resource': del r[q]          # only the building itself, not its hints for walking monsters
            assert len(r)==1; next(iter(j['lists']['ParamSet']['objects'].values()))['use_rigid_body_set_num:i32']=1; Q[n]=j
        elif k.endswith('.bxml'): j=text.to_json(v); t=j['objects']['LinkTarget']; [t.__setitem__(a,WALLS) for a,b in t.items() if b==A and not a.startswith('ModelUser')]; Q[n]=j
        else: Q[k]=v
    k=next(k for k in S if k.endswith('.hkrb')); Q[k]=S[k]; row=next(a for a in byml(files.get('Actor/ActorInfo.product.sbyml',[M]+ON))['Actors'] if a['name']==A); xyz=lambda *v:dict(zip('XYZ',map(float,v))); g=terrain.height(*PLACE)
    u,L,_=outside(g); e=next(o for o in L if o['UnitConfigName']=='DgnObj_DungeonEntrance_A_01')
    return O.actor(M_,WALLS,Q,{**row,'aabbMin':xyz(-9,-2,-10),'aabbMax':xyz(9,14,15)},ON)+O.put_on_map(M_,[{'name':WALLS,'at':tuple(e['Translate']),'turn':e['Rotate'],'key':'fastback shrine walls','more':{'!Parameters':OBJ}}],src=ON)
def mow():
    """no tall grass where the shrine and its forecourt stand: the game's grass map, 0 = none"""
    import terrain; c,s=math.cos(FACE),math.sin(FACE); done={}
    for l in(7,6,5):
        w=terrain.SIZE*2**(8-l); q=w/64
        for i in range(int((PLACE[0]-22+8000)/q),int((PLACE[0]+22+8000)/q)+1):
            for j in range(int((PLACE[1]-22+8000)/q),int((PLACE[1]+22+8000)/q)+1):
                dx,dz=(i+.5)*q-8000-PLACE[0],(j+.5)*q-8000-PLACE[1]; x,z=dx*c-dz*s,dx*s+dz*c; e=q*.35
                if not(abs(x)<8.2+e and -6.5-e<z<15.2+e): continue
                a,b=i//64,j//64; k=terrain._code(a,b); f=f'5{l}{k&~3:08X}.grass.extm.sstera'
                if f not in done: done[f]=sarc(dec((terrain.T/f).read_bytes()))
                n=f'5{l}{k:08X}.grass.extm'; d=bytearray(done[f][n]); d[((j%64)*64+i%64)*4]=0; done[f][n]=bytes(d)
    for f,P in done.items(): g=M/'romfs/Terrain/A/MainField'/f; g.parent.mkdir(parents=True,exist_ok=True); g.write_bytes(enc(sarc_w(P,0x80)))
    print('grass cut in',len(done),'tiles')
NAME,MONK,TITLE='Drah Vin Shrine','Drah Vin','Hold the Road'
def words():
    c='\x0e\x00\x03\x02'; Z=[]
    for f,L in {'StaticMsg/Dungeon.msbt':{D:NAME,D+'_master':MONK,D+'_sub':TITLE},'StaticMsg/LocationMarker.msbt':{D:NAME},'ActorType/PlayerItem.msbt':{'Obj_Motorcycle_Name':'Fastback'},'LayoutMsg/AppMap_00.msbt':{'0036':'Fastback'},
      'LayoutMsg/AppTool_00.msbt':{'0024':'Call the Fastback.','0025':f'{c}\x04Brings a car to where you stand. Walk up to the\ndriver\'s door and {c}\x05get in{c}\x04. Call it again and it comes\nback to you, wherever you left it.{c}\uffff'}}.items(): Z+=items.label(M,f,L,ON)
    return Z[-2:]
def start_place():
    q='Pack/Bootup.pack//Map/CDungeon/Static.smubin'; b=byml(files.get(q,[M]+ON)); b['StartPos'].append({'Map':D,'PosName':'Entrance_1','Rotate':{'X':0.,'Y':180.,'Z':0.},'Translate':{k:float(a+c) for k,a,c in zip('XYZ',(LIFT[0],10.,LIFT[2]),AT)}}); w=byml_w(b); files.put(M,q,w,ON); files._c.clear(); return [(q.split('//')[1].replace('.s','.'),len(w))]
def world_side():
    import terrain; u,L,S=outside(terrain.height(*PLACE)); q=f'Pack/TitleBG.pack//Map/MainField/{u}/{u}_Static.smubin'; b=byml(files.get(q,[M]+ON)); b['Objs']=sorted(b['Objs']+L,key=hid); w=byml_w(b); files.put(M,q,w,ON); files._c.clear(); Z=[(q.split('//')[1].replace('.s','.'),len(w))]
    q='Pack/Bootup.pack//Map/MainField/Static.smubin'; b=byml(files.get(q,[M]+ON)); [b[k].extend(v) for k,v in S.items()]; w=byml_w(b); files.put(M,q,w,ON); files._c.clear(); return Z+[(q.split('//')[1].replace('.s','.'),len(w))]
if __name__=='__main__':
    items.fresh(M,M.name,'A shrine in Hyrule Field with a rune that calls the Fastback.'); i=M/'info.json'; i.write_text(json.dumps({**json.loads(i.read_text(encoding='utf-8')),'needs':['Fastback Car']}),encoding='utf-8')
    L=game_room.read(H/'data/room.json'); import holes; h=holes.holes(L); assert not h,f'you could look through the room at {[(q[0],q[1],q[4].tolist()) for q in h[:5]]}'; b,x,n=game_room.model(L); Z=pack(M,frame()+gate()+moving(),room=(b,x),solid=game_room.solid(L,AT,(C('the hall'),1234567)))
    Z+=world_side(); Z+=start_place(); Z+=forecourt_(); Z+=walls_(); mow(); Z+=rune_scene(M,ON); Z+=words(); Z+=items.icon(M,'Obj_Motorcycle','Obj_Motorcycle',__import__('PIL.Image').Image.open(H/'textures/rune.png'))
    print('sizes for',O.sizes(M,Z,ON),'files')
