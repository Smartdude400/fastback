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
if __name__=='__main__':
    import sys; sys.stdout.reconfigure(errors='replace'); [print(t,len(r),r[:3],r[-1]) for t,x,r in items()]; [print(t,len(r),r[:2]) for t,r in places()]
