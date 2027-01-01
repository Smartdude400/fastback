"""The Dungeon120 pack: what stands in the shrine and what sets what off. Taken over from the game's own shrines group by group and moved to our places."""
import sys,json,copy,zlib,math; from pathlib import Path; H=Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent.parent/'modkit/lib'))
import files,text; from nx import byml,sarc; from wr import byml_w,sarc_w; from fast import enc,dec
D='Dungeon120'; AT=(400.,0.,0.)          # our room stands here (the car's program knows the shrine by this place)
from plan import *
U=lambda n:('u32',n&0xffffffff); num=lambda v:v[1] if isinstance(v,tuple) else v&0xffffffff; hid=lambda o:num(o['HashId']); C=lambda s:zlib.crc32(('fastback shrine '+s).encode())&0xffffffff
def objs(d,t='Static'): return byml(files.get(f'Pack/{d}.pack//Map/CDungeon/{d}/{d}_{t}.smubin'))['Objs']
def moved(L,by,tag,about=None):
    """a group of the game's objects at another place; new numbers, links only inside the group. about: also turned by half a turn around this place (counted before moving)"""
    L=copy.deepcopy(L); new={hid(o):C(f'{tag} {hid(o)}') for o in L}
    for o in L:
        o['HashId']=U(new[hid(o)]); o.pop('SRTHash',None); T=lambda v:[a+b+c for a,b,c in zip([2*about[0]-v[0],v[1],2*about[2]-v[2]] if about else v,by,AT)]; o['Translate']=T(o['Translate'])
        if about: r=o.get('Rotate',0.); o['Rotate']=(r+2*math.pi)%(2*math.pi)-math.pi if not isinstance(r,list) else r; assert not isinstance(r,list)
        if 'LinksToObj' in o:
            o['LinksToObj']=[{**l,'DestUnitHashId':U(new[num(l['DestUnitHashId'])])} for l in o['LinksToObj'] if num(l['DestUnitHashId']) in new]
            if not o['LinksToObj']: del o['LinksToObj']
        p=o.get('!Parameters',{})
        if 'TraversePos' in p: p['TraversePos']=dict(zip('XYZ',T([p['TraversePos'][k] for k in 'XYZ'])))
    return L
def one(name,at,key,turn=0.,par=None,links=(),**more):
    o={'HashId':U(C(key)),'Translate':[float(a+b) for a,b in zip(at,AT)],'UnitConfigName':name,**more}
    if turn: o['Rotate']=turn if isinstance(turn,list) else float(turn)
    if par is not None: o['!Parameters']=par
    if links: o['LinksToObj']=[{'DefinitionName':d,'DestUnitHashId':U(C(k)),**({'!Parameters':{'NoAutoDemoMember':False}} if d.startswith('BasicSig') else {})} for d,k in links]
    return o
OBJ={'DropTable':'Normal','SharpWeaponJudgeType':0}
TAG={'IncrementSave':False,'MakeSaveFlag':0,'NoChangeSignal':False,'SaveFlagOnOffType':0}
AREA={'AutoSave':False,'CameraPriority':1,'CameraSet':'-','ForceCalcInEvent':False,'Shape':'Box'}
def frame():
    """arrival, way out, monk, pit: from the game's shrine 047; the rune terminal: from 038"""
    A={hid(o):o for o in objs('Dungeon047')}; sync=3065772214; sub=lambda a,b:tuple(x-y for x,y in zip(a,b))
    entry=[A[h] for h in(762421846,2634587801,3629555213,327653754,352099987,sync)]
    goal=[A[h] for h in(110619455,155454961,767446312,931131810,950802284,1534861910,1754491953,2433284630,2699092107,2939356741,3437441919,3471075205,4245367266,sync)]
    B={hid(o):o for o in objs('Dungeon038')}; term=[copy.deepcopy(B[h]) for h in(2308174590,3914627867,2656258957,2909255127,123345463,4271161960)]
    for o in term:
        if o['UnitConfigName']=='EventTag': o['!Parameters']['EventFlowEntryName']='Item05'
    L=moved(entry,sub(LIFT,(8.,3.,57.)),'entry')+moved(goal,sub(STAGE,(4.,14.,-96.)),'goal',(4.,14.,-96.))+moved(term,sub(TERMINAL,(-63.,37.55,14.5)),'terminal')
    at=(TERMINAL[0]+2,TERMINAL[1],TERMINAL[2]); L+=[one('LinkTagAnd',at,'has rune',par={**TAG,'SaveFlag':'IsGet_Obj_Motorcycle'},links=[('BasicSig','no rune')]),one('LinkTagNAnd',at,'no rune',par=TAG,links=[('BasicSig','rest')]),one('LinkTagNAnd',at,'rest',par=TAG,links=[('ForbidAttention','x')])]; L[-1]['LinksToObj'][0]['DestUnitHashId']=U(C('terminal 2308174590'))          # once is enough; only the game's 'not' tag may close a terminal
    L+=[one('Area',(0,-122.,0),'pit area',par=AREA,Scale=[150.,100.,200.]),one('BottomTag',(2,0,76),'bottom',links=[('AreaCol','pit area')],OnlyOne=True),one('DungeonPit',(0,-45.,0),'pit',Scale=20.,OnlyOne=True)]
    L+=[one('DgnObj_Hrl_CandleStandA_01',(x,h,z),f'lamp {i}',par=OBJ) for i,(x,z,h) in enumerate(LAMPS)]+[one('DgnObj_Pillar_A_02',(x,h,z),f'pillar {i}',t,par=OBJ) for i,(x,z,h,t) in enumerate(PILLARS)]
    L.append(one('DgnObj_Hrl_BaseRoom60x180x20_B_01',(0,0,0),'the hall',par=OBJ,SRTHash=1234567))          # everything solid belongs to it (game_room.solid)
    m=next(o for o in objs('Dungeon047') if o['UnitConfigName']=='DgnMrgPrt_Dungeon047'); L.append({**copy.deepcopy(m),'HashId':U(C('the room')),'Translate':[float(v) for v in AT],'UnitConfigName':'DgnMrgPrt_'+D})
    return L
def gate():
    """the car in the finish bay opens the gate to the monk; it stays open while the car stands there"""
    x,y,z=BAY; mid=(x+9,y+2,z-2)
    return [one('Area',(x,y+1.,z),'bay area',par=AREA,Scale=[6.,2.,6.5]),
     one('ActorObserverTag',mid,'bay watch',par={'ActorName':'GameROMFastback','Count':1,'DefaultBasicSignal':False,'ForceCalcInEvent':False,'IsMagneGrabbed':0,'IsSendMessage':False,'IsStopFromStopTimer':0},links=[('AreaCol','bay area'),('BasicSig','bay on')]),
     one('LinkTagAnd',mid,'bay on',par=TAG,links=[('BasicSig','bay fence'),('BasicSigOnOnly','bay sound')]),
     one('EventTag',mid,'bay sound',par={'EventFlowEntryName':'OnlySE','EventFlowName':'Demo024_2','IsEndlessEvent':False,'LaunchEventByOffSignal':False,'LaunchEventByOnSignal':True}),
     one('SwitchStep',(x,y-PLATE_DEEP,z),'bay plate',par=OBJ,OnlyOne=True),          # only to look at and to press down: the watcher above opens the gate
     one('DgnObj_ShutterFence_A_06',GATE,'bay fence',par={**OBJ,'MoveAxis':1,'MoveDis':-7.,'MoveSpeed':1.},OnlyOne=True),
     one('DgnObj_ShutterFenceFrame_A_06',GATE,'bay frame',OnlyOne=True)]
def moving():
    """blocks that go up and down by themselves, and the last door with its time limit. As in the game's shrine 063: a clock, a tag that passes its beat on, a block that moves while the tag is on"""
    L=[one('SwitchTimer',(18.5,12.,8.),'clock',par={**OBJ,'WaitTime':BEAT*30.},links=[('BasicSig','beat 0'),('BasicSig','beat 1')])]; to={0:[],1:[]}
    def block(c,y,by,key,speed): L.append(one('DgnObj_BoxShutter_4x4x4_Slow',(c[0],y,c[1]),key,par={**OBJ,'MoveAxis':1,'MoveDis':float(by),'MoveSpeed':speed},OnlyOne=True))
    for i,(c,h,b) in enumerate(SINKING): block(c,h-4,-SINK_DEEP,f'sinking {i}',SINK_SPEED); to[b].append(f'sinking {i}')
    c,h,b=PRESS; block(c,h-4,4,'press',PRESS_SPEED)          # these blocks are 16 m high: let into the road, they rise out of it as a wall
    to[b].append('press')
    for b in(0,1): L.append(one(('LinkTagAnd','LinkTagNAnd')[b],(18.5,12.,4.-4*b),f'beat {b}',par=TAG,links=[('BasicSig',k) for k in to[b]]))
    (x,z),h=LAST_DOOR; block((x,z),h,-4,'last door',PRESS_SPEED); a=START_LINE
    return L+[one('Area',(a[0],a[1]+1.,a[2]),'start area',par=AREA,Scale=[2.,2.,1.5]),
     one('ActorObserverTag',(a[0]+6,a[1]+6,a[2]),'start watch',par={'ActorName':'GameROMFastback','Count':1,'DefaultBasicSignal':False,'ForceCalcInEvent':False,'IsMagneGrabbed':0,'IsSendMessage':False,'IsStopFromStopTimer':0},links=[('AreaCol','start area'),('BasicSig','started')]),
     one('LinkTagAnd',(a[0]+6,a[1]+6.5,a[2]),'started',par=TAG,links=[('BasicSig','time')]),          # needed: a watcher cannot talk to the time limit directly. The time counts from the moment the car leaves the line
     one('SwitchTimeLimited',(a[0]+6,a[1]+7,a[2]),'time',par={**OBJ,'WaitTime':TIME*30.},links=[('BasicSig','in time')]),
     one('LinkTagAnd',(x,h+9.,z),'in time',par=TAG,links=[('BasicSig','last door')])]
def pack(M,static,dynamic=(),env=('L',135.),room=None,solid=None):
    """writes Pack/Dungeon120.pack; returns what the size table must know"""
    old=sarc(files.get('Pack/Dungeon047.pack')); P={}; K=lambda o:hid(o)
    for t,L in(('Static',static),('Dynamic',dynamic)):
        L=sorted(L,key=K); assert len({hid(o) for o in L})==len(L); m={'Objs':L,'Rails':[]}
        if t=='Static': m={**{k:byml(files.get('Pack/Dungeon047.pack//Map/CDungeon/Dungeon047/Dungeon047_Static.smubin'))[k] for k in('LocationPosX','LocationPosZ','LocationSize')},**m}
        P[f'Map/CDungeon/{D}/{D}_{t}.smubin']=enc(byml_w(m))
    for k,v in old.items():
        n=k.replace('Dungeon047',D)
        if k.endswith('.shknm2'): P[n]=v
        if k.endswith('.shksc'): P[n]=enc(solid)
        if k.endswith('.sblwp'): P[n]=next(b for a,b in old.items() if a.endswith('TeraTree.sblwp'))          # both empty: they would bring back pieces of the old shrine
        if 'DgnMrgPrt' in k:                          # the room itself
            r=dec(v)
            if k.endswith('.sbfres'): P[n]=enc(room[1] if '.Tex' in k else room[0],0x2000); continue
            P[n]=enc(sarc_w({a.replace('Dungeon047',D):b.replace(b'Dungeon047',D.encode()) for a,b in sarc(r).items()},16)) if k.endswith('actorpack') else enc(r.replace(b'Dungeon047',D.encode()),0x2000)
        if k.endswith('.bdgnenv'): j=text.to_json(v); e=j['objects']['DungeonEnv']; e['DungeonSize:str32'],e['LightLongitude:f32']=env; P[n]=text.from_json(j)
    f=M/f'romfs/Pack/{D}.pack'; f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes(sarc_w(P,0x2000))
    return [(k.replace('.s','.',1) if v[:4]==b'Yaz0' else k,len(dec(v)) if v[:4]==b'Yaz0' else len(v)) for k,v in P.items()]
import math
PLACE,FACE=(185.,30.),-math.pi/2          # where the shrine stands in Hyrule (x east, z south) and which way its front looks
def outside(ground):
    """the entrance with everything that belongs to it: taken from shrine 119, turned and moved. ground: height of the land there"""
    A={hid(o):o for o in byml(files.get('Pack/TitleBG.pack//Map/MainField/J-6/J-6_Static.smubin'))['Objs']}; ids=(23786180,195133386,462064718,1285706703,1369924471,1557861106,1788542657,1832061039,2281603178,2372852029,2401072069,2491167921,2542256471,2623912634,2808071685,2911739943,2941400251,3392545121,3718465678,3979964585)
    L=copy.deepcopy([A[h] for h in ids]); new={h:C(f'outside {h}') for h in ids}; mid=A[1285706703]['Translate']; was=A[1285706703]['Rotate']; a=FACE-was; base=ground-.3          # like the game's own ones: the foot in the earth, the apron .7 above the grass
    def place(p): x,y,z=p[0]-mid[0],p[1]-mid[1],p[2]-mid[2]; return [PLACE[0]+x*math.cos(a)+z*math.sin(a),base+y,PLACE[1]-x*math.sin(a)+z*math.cos(a)]
    wrap=lambda r:(r+math.pi)%(2*math.pi)-math.pi
    for o in L:
        o['HashId']=U(new[hid(o)]); o['Translate']=place(o['Translate'])
        if o['UnitConfigName'] not in('LinkTagAnd','LocationTag') or 'Rotate' in o: o['Rotate']=wrap(o.get('Rotate',0.)+a)
        if 'LinksToObj' in o: o['LinksToObj']=[{**l,'DestUnitHashId':U(new[num(l['DestUnitHashId'])])} for l in o['LinksToObj'] if num(l['DestUnitHashId']) in new]
        p=o.get('!Parameters',{})
        for k,v in list(p.items()):
            if v=='Dungeon119': p[k]=D
            if v=='Location_Dungeon119': p[k]='Location_'+D
        if 'TraversePos' in p: p['TraversePos']=dict(zip('XYZ',place([p['TraversePos'][k] for k in 'XYZ'])))
    B=byml(files.get('Pack/Bootup.pack//Map/MainField/Static.smubin')); import world; u=world.unit(*PLACE)
    def static(e):
        e=copy.deepcopy(e); e['Translate']=dict(zip('XYZ',place([e['Translate'][k] for k in 'XYZ'])))
        if 'Rotate' in e: e['Rotate']={**e['Rotate'],'Y':math.degrees(wrap(math.radians(e['Rotate']['Y'])+a))}
        return {k:(v.replace('119','120').replace('J-6',u) if isinstance(v,str) else v) for k,v in e.items()}
    S={'LocationMarker':[static(e) for e in B['LocationMarker'] if e.get('MessageID')=='Dungeon119'],'StartPos':[static(e) for e in B['StartPos'] if '119' in e.get('PosName','')]}; assert len(S['StartPos'])==2 and len(S['LocationMarker'])==1
    return u,L,S

APRON=.7                                      # the forecourt lies this much above the land
def forecourt(ground):
    return {'name':'Obj_FastbackApron_A','at':(PLACE[0],ground,PLACE[1]),'turn':FACE,'key':'fastback shrine forecourt','more':{'!Parameters':OBJ}}
def rune_scene(M,ON):
    """the scene at the terminal: the game's own for the first four runes, with a fifth entry for the car"""
    f='Event/Demo003_0.sbeventpack'; P=sarc(files.get(f,[M]+ON)); k='EventFlow/Demo003_0.bfevfl'; j=text.to_json(P[k]); F=j['flows'][0]; E={e['name']:e for e in F['events']}; old=next(e for e in F['entries'] if e['name']=='Item04'); seen=[]
    def walk(n):
        if not n or n in seen: return
        seen.append(n); e=E[n]; [walk(e.get(q)) for q in('next','join')]; [walk(x) for x in e.get('branches',[])]; [walk(x) for x in (e.get('cases') or {}).values()]
    walk(old['start']); new={n:f'Event{900+i}' for i,n in enumerate(seen)}
    def ren(v): return new.get(v,v) if isinstance(v,str) else [ren(x) for x in v] if isinstance(v,list) else {a:ren(b) for a,b in v.items()} if isinstance(v,dict) else v
    for n in seen:
        e=copy.deepcopy(E[n]); p=e.get('params'); e={a:(b if a=='params' else ren(b)) for a,b in e.items()}
        if p:
            if p.get('FlagName')=='IsGet_Obj_IceMaker': e['params']['FlagName']='IsGet_Obj_Motorcycle'
            if e.get('do')=='Demo_OpenItemDownloadDemo': e['params']['ItemType']=5
        F['events'].append(e)
    F['entries'].append({'name':'Item05','start':new[old['start']],'flows':ren(old['flows'])}); P[k]=text.from_json(j); w=sarc_w(P,0x2000); O=M/'romfs'/f; O.parent.mkdir(parents=True,exist_ok=True); O.write_bytes(enc(w,0x2000)); Z=[(f.replace('.s','.'),len(w)),(k,len(P[k]))]
    q='Pack/Bootup.pack//Event/EventInfo.product.sbyml'; b=byml(files.get(q,[M]+ON)); a=b['Demo003_0<Item04>']; b['Demo003_0<Item05>']=copy.deepcopy(a); w=byml_w(b); files.put(M,q,w,ON); files._c.clear(); return Z+[('Event/EventInfo.product.byml',len(w))]
