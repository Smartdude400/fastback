"""Collects the long lists of the mod menu from the game's own files: items with their English names, and the places to teleport to. build.py calls it."""
import json,re,unicodedata; from pathlib import Path; import files,show; from nx import byml,sarc; from paths import ROMFS
H=Path(__file__).resolve().parent
def plain(t):                                                                  # the menu's letters: no control codes, straight apostrophes, no accents
    t=re.sub(r'[\x00-\x1f]','',re.sub(r'\x0e...','',t,flags=re.S)).replace('’',"'").replace('‘',"'").replace('\x92',"'").replace('\ufffd',"'"); return unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().strip()
def messages(): return sarc(files.get('Pack/Bootup_USen.pack//Message/Msg_USen.product.ssarc',[]))
# what can be taken: title, kinds of actor, what X changes (see KIND in main.c): 1 amount, 2 bonus of a blade, 3 of a bow, 4 of a shield, 5 upgrades of clothes
PAGES=[('One-handed weapons',('WeaponSmallSword',),2),('Two-handed weapons',('WeaponLargeSword',),2),('Spears',('WeaponSpear',),2),('Bows',('WeaponBow',),3),('Arrows',(),1),('Shields',('WeaponShield',),4),('Headgear',('ArmorHead',),5),('Body clothes',('ArmorUpper',),5),('Leg clothes',('ArmorLower',),5),('Food and plants',(),1),('Monster parts and ore',(),1)]          # no finished meals: given this way they would heal nothing
def items(M=None):
    A={a['name']:a for a in byml(files.get('Actor/ActorInfo.product.sbyml',[]))['Actors']}; T={}
    for f,b in (M or messages()).items():
        if f.startswith('ActorType/'): T.update({l[:-5]:plain(t) for l,t in show.msbt(b).items() if l.endswith('_Name')})
    good=lambda n:T.get(n) and (A[n].get('sortKey') or 0)>0 and (ROMFS/f'Actor/Pack/{n}.sbactorpack').exists(); G=[]
    def top(n):                                                                # the same piece of clothing, fully upgraded
        k=n
        while A[k].get('armorNextRankName') in A: k=A[k]['armorNextRankName']
        return k
    for title,kinds,x in PAGES:
        if title=='Arrows': L=[n for n in('NormalArrow','FireArrow','IceArrow','ElectricArrow','BombArrow_A','AncientArrow') if n in A]
        elif not kinds: food=title.startswith('Food'); L=[n for n,a in A.items() if a.get('profile') in('Item','CapturedActor') and good(n) and a['sortKey']>=30000 and re.match(r'Item_|Animal_|BeeHome',n) and (not re.match('Item_(Enemy|Ore)',n))==food]
        else: L=[n for n,a in A.items() if a.get('profile') in kinds and good(n) and (x!=5 or a.get('armorStarNum',1)<2)]
        if title!='Arrows': L.sort(key=lambda n:(A[n]['sortKey'],n))
        r=[]; seen=set()
        for n in L:
            t=T.get(n,n)
            if t in seen: continue                                              # the same thing twice under one name (story copies)
            seen.add(t); m=top(n) if x==5 else ''; r.append((t[:30],n,m if m!=n else '',(A[n].get('generalLife') or 1)*100 if x in(2,3,4) else 1))
        G.append((title,x,r))
    return G
def places(M=None):
    """(title, [(name, x, y, z, direction Link looks in degrees)])"""
    S=byml(files.get('Pack/Bootup.pack//Map/MainField/Static.smubin',[])); M=M or messages(); T={k:plain(v) for k,v in show.msbt(M['StaticMsg/LocationMarker.msbt']).items()}; at={s.get('PosName'):s for s in S['StartPos']}; own=json.loads((H/'places.json').read_text(encoding='utf-8')); R={}
    for l in S['LocationMarker']:
        s=at.get(l.get('WarpDestPosName'))
        if l.get('Icon') in('Dungeon','Tower') and s: p,r=s['Translate'],s.get('Rotate') or {'Y':0}; R.setdefault(l['Icon'],[]).append((T[l['MessageID']][:30],p['X'],p['Y'],p['Z'],r['Y']))
    D=sorted(R['Dungeon']); cut=[]                                              # four pages, cut between first letters
    for c in sorted({d[0][0] for d in D}):
        q=[d for d in D if d[0][0]==c]
        if cut and len(cut[-1])+len(q)<=len(D)/3.2: cut[-1]+=q
        else: cut.append(q)
    G=[('Towers',sorted(R['Tower'])),('Towns and villages',own['towns']),('Stables',own['stables']),('Other places',own['others'])]
    return G+[(f'Shrines {c[0][0][0]}'+(f' to {c[-1][0][0]}' if c[0][0][0]!=c[-1][0][0] else ''),c) for c in cut]
def unlocks(M=None):
    """everything that can be unlocked: ({name: [names of the game's memories]}, [(title, [(quest, [its memories in order])])]). Yes/no memories, except 'number' lists, which are whole numbers"""
    from fast import dec; raw=lambda f:(lambda b:dec(b) if b[:4]==b'Yaz0' else b)(files.get(f,[])); B,N=set(),set(); kept=set()
    for b in sarc(raw('Pack/Bootup.pack//GameData/gamedata.ssarc')).values():
        d=byml(b); B|={e['DataName'] for e in d.get('bool_data',[])}; kept|={e['DataName'] for e in d.get('bool_data',[]) if e['IsSave']}; N|={e['DataName'] for e in d.get('s32_data',[])}
    S=byml(files.get('Pack/Bootup.pack//Map/MainField/Static.smubin',[])); M=M or messages(); D=[f'Dungeon{i:03d}' for i in range(121)]; T=[f'{i:02d}' for i in range(1,16)]; G=D[:120]          # 120: the car's shrine; it is shown, but finishing it is up to the player
    book=sorted(x[len('IsRegisteredPictureBook_'):] for x in B if x.startswith('IsRegisteredPictureBook_') and (ROMFS/f"UI/PictureBook/{x[len('IsRegisteredPictureBook_'):]}.jpg").exists())
    U=dict(shrine_see=[f'Location_{d}' for d in D],shrine_open=[f'{k}_{d}' for d in D for k in('Open','Enter')],shrine_clear=[f'Clear_{d}' for d in G],
     tower=[f'MapTower_{t}' for t in T],tower_see=[f'Location_MapTower{t}' for t in T],
     place=sorted({x for x in N if x.startswith('Location_') and not re.match('Location_(Dungeon|MapTower)',x)}),
     rune=[f'IsGet_Obj_{x}' for x in('RemoteBomb','Magnetglove','StopTimer','IceMaker','Camera','Album','PictureBook','SheikSensor','SheikSensorLv2','RemoteBombLv2','StopTimerLv2')],
     beast=[f'Clear_Remains{x}' for x in('Water','Fire','Wind','Electric')],fairy=[f'RevivalGreatFairy{i}' for i in range(1,6)],
     korok=[k['Flag'] for k in S['KorokLocation']],book=[f'IsRegisteredPictureBook_{x}' for x in book],book_size=[f'PictureBookSize_{x}' for x in book],
     memory=[f'IsPlayed_Demo{i}_0' for i in [*range(126,140),*range(150,154)]],photo=[f'IsGet_MemoryPhoto_{i:03d}' for i in range(1,13)])
    numbers={'shrine_see','tower_see','place','book_size'}
    for k,L in U.items():
        for x in L: assert x in (N if k in numbers else B),f'{x} is not a memory of the game ({k})'
    K={'Main':('Main quests',[]),'Sub':('Shrine quests',[]),'Mini':('Side quests',[])}
    Q=byml(raw('Pack/TitleBG.pack//Quest/QuestProduct.sbquestpack'))
    for q in Q:
        n=q['Name']; f=f'QuestMsg/QL_{n}.msbt'
        if q.get('AocVersion') or f not in M: continue                          # needs the paid extra
        t=plain(show.msbt(M[f]).get(f'QL_{n}_Name','')); F=[x for x in [f'{n}_Ready']+[s.get('NextFlag') for s in q['Steps']] if x in kept and not re.search('Fail|Retire|Escape|Warning|GetOff|Again',x)]          # what goes wrong on the way is left out
        if t and F and n!='GanonQuest': K[q['Type']][1].append((t[:30],n,F))          # not the last one: the game would count itself as won
    return U,numbers,[(t,sorted(L) if t!='Main quests' else L) for t,L in K.values()]
if __name__=='__main__':
    import sys; sys.stdout.reconfigure(errors='replace'); [print(t,len(r),r[:3],r[-1]) for t,x,r in items()]; [print(t,len(r),r[:2]) for t,r in places()]; U,_,K=unlocks(); print({k:len(v) for k,v in U.items()}); [print(t,len(L),[(a,b,len(f)) for a,b,f in L]) for t,L in K]
