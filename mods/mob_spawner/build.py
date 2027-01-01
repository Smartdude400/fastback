"""Builds the mod menu (folder and mod are still called Mob Spawner, because the car needs it by that name): menu from spawner_ui.png, monsters from mobs.txt, items and places from lists.py, program from source/."""
import sys,json,shutil,numpy as np; from pathlib import Path; H=Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent.parent/'modkit/lib')); from paths import MODS,ROMFS; import files,ui,lists,math,objects as O,mod; from nx import byml; from PIL import Image
M=H/'mod/Mob Spawner'; ON=[]          # built on the plain game; the kit puts the mods together (lib/combine.py)
shutil.rmtree(M,ignore_errors=True); M.mkdir(parents=True)
(M/'info.json').write_text(json.dumps(dict(name='Mob Spawner',version='2.0',description='The mod menu: cheats, hearts and stamina, items, teleport, time and weather, monsters and vehicles. Ctrl + R (controller: press both sticks).')))
G=[]; known={a['name'] for a in byml(files.get('Actor/ActorInfo.product.sbyml',ON))['Actors']}|{f.stem for f in MODS.glob('*/romfs/Actor/Pack/*.sbactorpack')}; OWN={'GameROMFastback':'Fastback Car'}          # things from other mods: they appear only while that mod is on; without it nothing happens
for l in (H/'mobs.txt').read_text(encoding='utf-8').splitlines():
    l=l.split('#')[0].strip()
    if not l: continue
    if l[0]=='[': G.append((l.strip('[]'),[])); continue
    p=[x.strip() for x in l.split('|')]+['']*3; gear=[x.strip() for x in p[2].split(',') if x.strip()]; assert len(p[0])<30 and len(gear)<4,l
    for n in[p[1]]+gear: assert n in known or n in OWN,f'{n} is not in the game (mobs.txt: {p[0]})'
    G[-1][1].append((p[0],p[1],gear,float(p[3] or 6)))
c=['/* written by build.py from mobs.txt */','typedef struct { const char*name,*actor,*gear[3]; f32 far; int vehicle; } Mob; typedef struct { const char*name; int n; const Mob*mob; } Group;',f'#define GROUPS {len(G)}']; q=lambda s:'"'+s.replace('"','')+'"'
for i,(n,L) in enumerate(G): assert 0<len(L)<100; c.append(f'static const Mob G{i}[]={{'+','.join(f'{{{q(a)},{q(b)},{{{",".join([q(x) for x in g]+["0"]*(3-len(g)))}}},{d}f,{int(b in OWN)}}}' for a,b,g,d in L)+'};')
c.append('static const Group GROUP[GROUPS]={'+','.join(f'{{{q(n)},{len(L)},G{i}}}' for i,(n,L) in enumerate(G))+'};'); (H/'source/mobs.h').write_text('\n'.join(c)+'\n'); print(sum(len(L) for _,L in G),'monsters and animals in',len(G),'groups')
def unlock_lists():
    """the names of the game's memories as numbers (CRC32, as the game itself keeps them)"""
    import zlib; U,num,K=lists.unlocks(); z=lambda L:','.join(f'{zlib.crc32(x.encode()):#x}' for x in L); c=['typedef struct { const char*name; int n; const u32*f; } Quest; typedef struct { const char*name; int n; const Quest*q; } QuestPage;']
    for k,L in U.items(): c.append(f'static const u32 U_{k}[{len(L)}]={{{z(L)}}};')
    for i,(t,L) in enumerate(K): c+=[f'static const u32 K{i}_{j}[]={{{z(f)}}};' for j,(_,_2,f) in enumerate(L)]; c.append(f'static const Quest KP{i}[]={{'+','.join(f'{{{q(a)},{len(f)},K{i}_{j}}}' for j,(a,_,f) in enumerate(L))+'};')
    c.append(f'#define QUESTPAGES {len(K)}'); c.append('static const QuestPage QUESTPAGE[]={'+','.join(f'{{{q(t)},{len(L)},KP{i}}}' for i,(t,L) in enumerate(K))+'};'); print('can be unlocked:',{k:len(v) for k,v in U.items()},{t:len(L) for t,L in K}); return c
I=lists.items(); P=lists.places(); c=['/* written by build.py from lists.py */','typedef struct { const char*name,*actor,*best; int value; } Thing; typedef struct { const char*name; int n,extra; const Thing*item; } ItemPage; typedef struct { const char*name; f32 x,y,z,a; } Place; typedef struct { const char*name; int n; const Place*place; } PlacePage;',f'#define ITEMPAGES {len(I)}',f'#define PLACEPAGES {len(P)}']
for i,(n,x,L) in enumerate(I): c.append(f'static const Thing I{i}[]={{'+','.join(f'{{{q(a)},{q(b)},{q(m) if m else 0},{v}}}' for a,b,m,v in L)+'};')
for i,(n,L) in enumerate(P): c.append(f'static const Place P{i}[]={{'+','.join(f'{{{q(a)},{float(X):.2f}f,{float(Y):.2f}f,{float(Z):.2f}f,{math.radians(r):.4f}f}}' for a,X,Y,Z,r in L)+'};')
c.append('static const ItemPage ITEMPAGE[]={'+','.join(f'{{{q(n)},{len(L)},{x},I{i}}}' for i,(n,x,L) in enumerate(I))+'};'); c.append('static const PlacePage PLACEPAGE[]={'+','.join(f'{{{q(n)},{len(L)},P{i}}}' for i,(n,L) in enumerate(P))+'};'); c+=unlock_lists(); (H/'source/lists.h').write_text('\n'.join(c)+'\n'); print(sum(len(L) for *_,L in I),'items,',sum(len(L) for _,L in P),'places')
u=ui.Screen(files.get('Pack/Bootup.pack',ON)); art=Image.open(H/'spawner_ui.png').convert('RGBA'); GAUGE=H.parent/'car/speed_strip.png'          # the car's speed display fills the empty part of the picture (from row 112)
if GAUGE.exists(): art.alpha_composite(Image.open(GAUGE).convert('RGBA'),(0,112))
t=u.texture('Nt_GamePadBGJPja_01^r',np.asarray(art)); m=u.picture_material('M_MobPicture',t); cream=u.text_material('M_MobCream',(255,252,198)); white=u.text_material('M_MobWhite',(240,248,250)); W=320
kids=[u.pic('P_MobTop_00',0,156,W,72,m,(0,0,320,72)),u.pic('P_MobMid_00',0,0,W,240,m,(0,74,320,86)),u.pic('P_MobLow_00',0,-156,W,72,m,(0,88,320,160)),u.pic('P_MobRow_00',0,106,290,30,m,(327,3,509,35)),u.pic('P_MobLeft_00',-134,163,16,20,m,(332,42,352,66)),u.pic('P_MobRight_00',134,163,16,20,m,(362,42,382,66)),
 u.text('T_MobTitle_00',0,163,240,30,cream,'Mod menu',22,0,32)]+[u.text(f'T_MobRow_0{i}',-132,106-30*i,270,26,white,' ',19,1,32) for i in range(8)]+[u.text(f'T_MobVal_0{i}',132,106-30*i,150,26,cream,' ',18,2,24) for i in range(8)]+[u.text('T_MobMany_00',-132,-146,200,24,cream,' ',17,1,32),u.text('T_MobPage_00',132,-146,80,24,cream,'1 / 8',17,2,24),u.text('T_MobHelp_00',0,-171,300,20,white,'E: open     Shift: close',13,0,64)]
u.panel('N_MobMenu_00',430,86,kids)
if GAUGE.exists():
    def see(q,a): d=bytearray(q[1]); d[2]=a; return [q[0],bytes(d)]          # how see-through a pane is, 0 to 255
    cell=lambda i:(28*(i%18),168+44*(i//18),28*(i%18)+28,212+44*(i//18)); bar=lambda n,i:u.pic(f'P_Car{n}_{i:02d}',-78.5+7*i,0.55,17.5,27.5,m,cell(i)); lit=u.text_material('M_CarLit',(88,203,255)); hot=u.text_material('M_CarHot',(255,120,20)); black=u.text_material('M_CarShade',(0,0,0))
    say=lambda n,x,y,ma,a:[see(u.text(f'T_Car{n}No_00',x-3,y,80,26,ma,' ',20,2,8,.18),a),see(u.text(f'T_Car{n}Un_00',x+1,y-1.6,60,22,ma,'km/h',15,1,8,.18),a)]
    u.panel('N_CarSpeed_00',0,-302,[u.pic('P_CarEndL_00',-93.125,0,13.75,28.75,m,(330,113,352,159)),u.pic('P_CarMid_00',0,0,172.5,28.75,m,(364,113,376,159)),u.pic('P_CarEndR_00',93.125,0,13.75,28.75,m,(391,113,413,159)),
     *[see(bar('Ghost',i),16 if i<18 else 11) for i in range(24)],*[bar('Bar',i) for i in range(24)],*say('Shade',1,21.8,black,190),*say('Lit',0,23,lit,255),*say('Hot',0,23,hot,255)])
b,n=u.save(); O.write(M,'Pack/Bootup.pack',b); print('sizes set for',O.sizes(M,[('Layout/Common.blarc',n)],ON),'files')
shutil.copytree(H/'source',M/'source'); mod.build(M)
