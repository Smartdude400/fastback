"""the game's own shrine blocks (modkit/cache/shrine_kit: from your own game, private; blocks.py makes it)"""
import pickle,re,math,numpy as np; from pathlib import Path; K=Path(__file__).resolve().parent.parent.parent/'modkit/cache/shrine_kit'
MAT,PART=pickle.load(open(K/'kit.pkl','rb')); PART={re.sub('(?i)^DgnObj_hrl_','',k) if not re.match('DgnObj_Hrl_BaseRoom',k) else k[11:]:v for k,v in PART.items() if not (k.startswith('DgnObj_hrl_') and k.replace('hrl','Hrl',1) in PART)}
def dims(n):
    m=re.search(r'(\d+)x(\d+)(?:x(\d+))?',n); return tuple(int(v) if v else 0 for v in m.groups()) if m else (0,0,0)
for _n in [k for k in PART if re.match('Fence|NetWall',k)]:          # neighbours in the same row came along: keep one field
    _q=PART[_n]; _k=(np.abs(_q['p'][...,0])<2.45).all(1); PART[_n]={a:b[_k] for a,b in _q.items()}
for _n,_a,_b in(('CeilingPillarA_01',-.6,9.),('CeilingPillarA_02',-.01,99),('CeilingPillarA_03',-.01,8.19)):          # these came with scraps of the pillar below and above them, loose shards that hung behind the lift: keep one clean length (the pattern repeats every 8 m; 01 ends where 03 begins)
    _q=PART[_n]; _y=_q['p'][...,1]; _k=(_y.mean(1)>_a)&(_y.mean(1)<_b)&(_y.min(1)>_a-.05)&(_y.max(1)<_b+.05); PART[_n]={a:b[_k] for a,b in _q.items()}
_q=PART['CeilingPillarA_03']; _k=_q['p'][...,1].max(1)<2.5; PART['CeilingPillarA_03Short']={a:b[_k] for a,b in _q.items()}          # the piece between two lengths and the wide top
_q=PART['BaseRoom60x180x20_B_01']; _p=_q['p'].copy(); _p[...,2]+=np.where(_p[...,2]>89.8,.15,0); PART['BaseRoom60x180x20_B_01']={**_q,'p':_p}          # the hall's end wall lay in one plane with the wall of our first room (flickers)
