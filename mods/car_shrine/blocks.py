"""The game's own shrine blocks, taken out of YOUR copy of the game -> modkit/cache/shrine_kit (kit.pkl, tex, obj). Private: never pass that folder on.   python blocks.py
The game stores every shrine as one big melted-together room. Each room's map still says which block stood where, so a block's triangles are those that are there at (nearly) every copy of it. Takes a few minutes, once."""
import sys,json,re,math,pickle,collections as C,numpy as np; from pathlib import Path; from concurrent.futures import ProcessPoolExecutor
ROOT=Path(__file__).resolve().parents[2]; sys.path[:0]=[str(ROOT/'modkit/lib'),str(ROOT/'modkit')]; K=ROOT/'modkit/cache/shrine_kit'; WORK=K/'work'; SHRINES=[f'Dungeon{i:03d}' for i in range(120)]
# ---- what stands where
def one_map(d):
    import files; from nx import byml; num=lambda v:v[1] if isinstance(v,tuple) else v; R=[]
    def v3(v,one): v=[num(x) for x in v] if isinstance(v,list) else num(v); return v if isinstance(v,list) else ([v]*3 if one else [0,v,0])
    for t in('Static','Dynamic'): R+=[(o['UnitConfigName'],[round(num(x),3) for x in o['Translate']],v3(o.get('Rotate',0.),0),v3(o.get('Scale',1.),1)) for o in byml(files.get(f'Pack/{d}.pack//Map/CDungeon/{d}/{d}_{t}.smubin'))['Objs']]
    return d,R
def groups(M):
    """shrines that share (nearly) the same parts at the same places count once"""
    I={d:{(n,*[round(x,1) for x in t]) for n,t,r,s in m if '_hrl_' in n.lower()} for d,m in M.items()}; left=list(SHRINES); out=[]
    while left: a=left.pop(0); g=[a]+[b for b in left if len(I[a]&I[b])/max(1,len(I[a]|I[b]))>.8]; left=[x for x in left if x not in g]; out.append(a)
    return out
def rot(r):
    x,y,z=r; a,b,c,d,e,f=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z); return np.array([[e,-f,0],[f,e,0],[0,0,1.]])@np.array([[c,0,d],[0,1,0],[-d,0,c]])@np.array([[1,0,0],[0,a,-b],[0,b,a]])
def dims(n):
    m=re.search(r'(?i)(?:box|cover|slope|stair|road\w*?|net\w*?|fence|bridge|wainscot|arch|pillar|floormark)(\d+)x(\d+)(?:x(\d+))?',n); return tuple(int(v) if v else None for v in m.groups()) if m else None
# ---- the melted rooms
def second(r,i):
    """the third texture place of every shape, in the same order as model()"""
    import refs; u=r.u; m=u('Q',0x28)+0x78*i; vt,sh=u('Q',m+0x28),u('Q',m+0x30); g=u('Q',u('Q',0x90)+8); L=[]
    for j in range(u('H',m+0x6a)):
        v=vt+96*u('H',sh+112*j+0x62); n=u('I',v+0x58); q=g+u('I',v+0x50); b=[]; A={}
        for k in range(u('B',v+0x55)): z=u('I',u('Q',v+0x38)+16*k); q=(q+7)&~7; b.append((q,z,u('I',u('Q',v+0x40)+16*k))); q+=z
        for a in range(u('B',v+0x54)):
            p=u('Q',v+0x10)+16*a; nm=r.st(u('Q',p)); f=u('H',p+8); of,k=u('2H',p+12)
            if nm=='_u2' and f in refs.FORMATS: t,c,dv=refs.FORMATS[f]; st,z,sd=b[k]; A[nm]=np.frombuffer(r.d,np.uint8,z,st).reshape(n,sd)[:,of:][:,:np.dtype(t).itemsize*c].copy().view(t).reshape(n,c).astype(float)/(dv or 1)
        L.append(A)
    return L
def room(d):
    """triangles of a real room with everything the paint needs"""
    import files,refs; r=refs.Bfres(files.get(f'Pack/{d}.pack//Model/DgnMrgPrt_{d}.sbfres')); O={k:[] for k in('p','uv','u2','n','c')}; Mt=[]; mats={}
    for i in range(r.count()):
        m=r.model(i)
        for h,e in zip(m['shapes'],second(r,i)):
            ix=h['ix']; c=np.ones((len(h['p']),4))
            if h['c'] is not None: c[:,:h['c'].shape[1]]=h['c'][:,:4]
            for k,v in(('p',h['p']),('uv',h['uv']),('u2',e.get('_u2',np.zeros((len(h['p']),2)))),('n',h['n']),('c',c)): O[k].append(v[ix])
            Mt+=[h['mat']['name']]*len(ix); mats[h['mat']['name']]=dict(tex={k:v for k,v in h['mat']['tex'].items() if 'bake' not in k})
    O={k:np.concatenate(v) for k,v in O.items()}; O['p']=O['p'].astype(float); pickle.dump({**O,'m':np.array(Mt),'mats':mats},open(WORK/f'{d}.pkl','wb')); return d
canon=lambda n,t:(re.sub(r'_DUP\d+$','',n),t.get('_a0'),t.get('_e0'))
G=[]; MAPS={}
def big(n): return bool(re.search('BaseRoom',n))
def placed(d): return [(n,np.array(t,float),rot(r),np.array(s,float)) for n,t,r,s in MAPS[d] if re.search(r'(?i)DgnObj_\w*(hrl_|BoxShutterBase)',n) and not re.search('CandleStandA|GoalSystem_A_01|Warpin',n)]
def load(d): return pickle.load(open(WORK/f'{d}.pkl','rb'))
def keys(p,mk):
    """a name for each triangle that does not depend on corner order"""
    q=np.floor(p*40+.37).astype(np.int64); h=(q[...,0]*73856093)^(q[...,1]*19349663)^(q[...,2]*83492791); return h.sum(1)*31+mk
def run():
    from scipy.spatial import cKDTree
    names={}; use=C.defaultdict(list)
    for d in G:
        for x in placed(d): use[x[0]].append((d,x))
    rooms={}; 
    for d in G:
        Z=load(d); mid=dict((m,canon(m,Z['mats'][m]['tex'])) for m in Z['mats']); ids={}; 
        for v in mid.values(): names.setdefault(v,len(names))
        Z['k']=np.array([names[mid[m]] for m in Z['m']]); Z['tree']=cKDTree(Z['p'].mean(1)); rooms[d]=Z
    lib={}; rep=[]
    for n,L in use.items():
        isbox=False; L=[x for x in L if np.allclose(x[1][3],1)] or L; rr=np.random.default_rng(1); 
        by=C.defaultdict(list); [by[d].append(x) for d,x in L]; pick=[]
        ks=list(by); 
        while len(pick)<45 and any(by.values()):
            for d in ks:
                if by[d]: pick.append((d,by[d].pop(rr.integers(len(by[d])))))
        pick=pick[:45]; D=dims(n) if not re.search('(?i)fence|netwall|arch|pillar|support|ladder',n) else None; rad=300 if big(n) else 9 if re.search('(?i)fence|netwall|arch|support',n) else (max(v or 0 for v in D)*.9+3 if D else 16); cnt=C.Counter(); keep={}; geo={}
        for d,(nn,t,M,s) in pick:
            Z=rooms[d]; I=np.array(Z['tree'].query_ball_point(t+M@np.array([0,(D[2] or 0)/2 if D else 0,0]),rad),int)
            if not len(I): continue
            q=(Z['p'][I]-t)@M/s
            if D and not big(n):
                w,l,h=D[0],D[1],D[2] or 1; e=.45; lo=np.array([-w/2-e,-2.2,-l/2-e]); hi=np.array([w/2+e,(h if D[2] else 1.5)+(0 if re.search('Slope|Stair',n) else 0)+e+(4 if re.search('Fence|Net|Pillar',n) else 0),l/2+e]); ok=((q>lo)&(q<hi)).all((1,2)); I,q=I[ok],q[ok]
            isbox=bool(D) and bool(re.search(r'(?i)_box(\d+x\d+x|cover)',n))
            if isbox and len(I):
                c=q.mean(1); nn_=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); nn_/=np.maximum(np.linalg.norm(nn_,axis=1),1e-9)[:,None]; w,l,h=D[0]/2,D[1]/2,(D[2] or 0); cov='over' in n; e=.24
                inside=(np.abs(q[...,0])<w+e).all(1)&(np.abs(q[...,2])<l+e).all(1)&(q[...,1]>(-.12 if cov else -.02)).all(1)&(q[...,1]<h+.03).all(1); fx=np.maximum(np.abs(c[:,0])-w,-9); fz=np.maximum(np.abs(c[:,2])-l,-9); side=np.maximum(fx,fz)>-.13; ou=np.where(fx>fz,nn_[:,0]*np.sign(c[:,0]),nn_[:,2]*np.sign(c[:,2])); ud=np.abs(nn_[:,1])>.6; top=(c[:,1]>h-.13)&(nn_[:,1]>.6); bot=(c[:,1]<.02)&(nn_[:,1]<-.6)&(not cov)
                ok=inside&((np.maximum(fx,fz)>-.02)&(c[:,1]<1.1)&(c[:,1]>.004)&(not cov)|(side&(ou>-.25)&~ud)|top|bot|(side&ud&(np.maximum(fx,fz)>-.1)&~((c[:,1]>h-.02)&(nn_[:,1]<0)))); I,q=I[ok],q[ok]
            k=keys(q,Z['k'][I]); 
            for a in set(k.tolist()): cnt[a]+=1
            for a,i,qq in zip(k.tolist(),I,q): geo.setdefault(a,(d,i,qq,M))
        th=len(pick) if len(pick)<3 else max(2,(.1 if isbox else .45)*len(pick)); good=[a for a,c in cnt.items() if c>=th]; lib[n]=dict(n=len(pick),tri=[geo[a][2] for a in good],src=[(geo[a][0],int(geo[a][1]),geo[a][3]) for a in good],key=good,share=[cnt[a]/len(pick) for a in good])
    return names,rooms,lib,use
def clean(a):
    """one layer only: faces cut into triangles in another way in another room are dropped. Most common first, whole rooms preferred"""
    nm,T,mk,share,isbox=a
    if not isbox: return nm,np.arange(len(T))
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(n,axis=1); good=ar>1e-6; n=n/np.maximum(ar,1e-9)[:,None]
    order=np.lexsort((-ar,-share.round(1))); kept=[]; P=np.array([[1/3,1/3,1/3],[.7,.15,.15],[.15,.7,.15],[.15,.15,.7]])
    for i in order:
        if not good[i]: continue
        pts=P@T[i]; hit=False
        if kept:
            K=np.array(kept); K=K[(mk[K]==mk[i])&((n[K]@n[i])>.995)]
            if len(K):
                A,B,C_=T[K,0],T[K,1],T[K,2]; N=n[K]; cov=np.zeros(4,bool)
                for z,x in enumerate(pts):
                    if not (np.abs(((x-A)*N).sum(1))<.012).any(): continue
                    s=lambda u,v:(np.cross(v-u,x-u)*N).sum(1)>-1e-5
                    cov[z]=((np.abs(((x-A)*N).sum(1))<.012)&s(A,B)&s(B,C_)&s(C_,A)).any()
                hit=cov.sum()>=2
        if not hit: kept.append(i)
    return nm,np.array(kept)
def final(names,rooms,lib):
    F={}
    J=[(nm,np.array(q['tri']),np.array([rooms[d]['k'][i] for d,i,_ in q['src']]),np.array(q['share']),bool(dims(nm)) and bool(re.search(r'(?i)_box(\d+x\d+x|cover)',nm))) for nm,q in lib.items() if q['tri']]
    with ProcessPoolExecutor(8) as p: K=dict(p.map(clean,J,chunksize=2))
    for nm,k in K.items():
        q=lib[nm]
        o=dict(p=np.array(q['tri'])[k],uv=[],u2=[],n=[],c=[],m=[])
        for j in k:
            d,i,M=q['src'][j]; Z=rooms[d]; o['uv'].append(Z['uv'][i]); o['u2'].append(Z['u2'][i]); o['n'].append(Z['n'][i]@M); o['c'].append(Z['c'][i]); o['m'].append(Z['k'][i])
        F[nm]={a:np.array(b) for a,b in o.items()}
    return F
def hall(inv0,F,n='DgnObj_Hrl_BaseRoom60x180x20_B_01',th=.17):
    """the long hall again with a lower bar: pieces that some shrines hide behind their own blocks"""
    L=[(d,x) for d in G for x in placed(d) if x[0]==n]; back={v:k for k,v in inv0.items()}; cnt=C.Counter(); geo={}
    for d,(nn,t,M,s) in L:
        Z=load(d); mid={m:back[canon(m,Z['mats'][m]['tex'])] for m in Z['mats'] if canon(m,Z['mats'][m]['tex']) in back}; k0=np.array([mid.get(m,-9) for m in Z['m']]); q=(Z['p']-t)@M/s; k=keys(q,k0)
        ok=(np.abs(q[...,0])>25.5).all(1)|(np.abs(q[...,2])>85.5).all(1)|(q[...,1]>22).all(1); I=np.nonzero(ok&(k0>=0))[0]
        for a in set(k[I].tolist()): cnt[a]+=1
        for i in I: geo.setdefault(int(k[i]),(q[i],Z['uv'][i],Z['u2'][i],Z['n'][i]@M,Z['c'][i],k0[i]))
    good=[a for a,c in cnt.items() if c>=max(3,th*len(L))]; T=np.array([geo[a][0] for a in good]); mk=np.array([geo[a][5] for a in good]); sh=np.array([cnt[a]/len(L) for a in good]); old=len(F[n]['p'])
    # only what fills a hole: not what lies on something already there
    base=F[n]['p']; bn=np.cross(base[:,1]-base[:,0],base[:,2]-base[:,0]); bn/=np.maximum(np.linalg.norm(bn,axis=1),1e-9)[:,None]; bk=set(keys(base,F[n]['m']).tolist()); add=[]; from scipy.spatial import cKDTree
    for j in np.argsort(-sh):
        if good[j] in bk: continue
        t=T[j]; f=np.cross(t[1]-t[0],t[2]-t[0]); a=np.linalg.norm(f)
        if a<1e-3: continue
        f/=a; pts=np.array([[1/3]*3,[.7,.15,.15],[.15,.7,.15],[.15,.15,.7]])@t; B=np.concatenate([base,T[add]]) if add else base; N=np.concatenate([bn,np.array([np.cross(T[z][1]-T[z][0],T[z][2]-T[z][0])/max(1e-9,np.linalg.norm(np.cross(T[z][1]-T[z][0],T[z][2]-T[z][0]))) for z in add])]) if add else bn
        q=(np.abs(((t[0]-B[:,0])*N).sum(1))<.03)&((N@f)>.99); K=np.nonzero(q)[0]; cov=0
        for x in pts:
            s=lambda u,v:(np.cross(v-u,x-u)*N[K]).sum(1)>-1e-4; cov+=bool((s(B[K,0],B[K,1])&s(B[K,1],B[K,2])&s(B[K,2],B[K,0])).any()) if len(K) else 0
        if cov<2: add.append(j)
    print(n,'rooms',len(L),'had',old,'added',len(add),'area',round(float(sum(np.linalg.norm(np.cross(T[z][1]-T[z][0],T[z][2]-T[z][0]))/2 for z in add)),1)); 
    if add: g=[geo[good[j]] for j in add]; F[n]={k:np.concatenate([F[n][k],np.array([x[i] for x in g])]) for i,k in enumerate(('p','uv','u2','n','c','m'))}
def last_piece(inv0,F,n='DgnObj_Hrl_BaseRoom60x180x20_B_01'):
    """one piece of its side wall is missing where many shrines have a door"""
    back={v:k for k,v in inv0.items()}; found=C.Counter(); ge={}
    for d in G:
        for x in placed(d):
            if x[0]!=n: continue
            _,t,M,s=x; Z=load(d); q=(Z['p']-t)@M; c=q.mean(1); fn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); I=np.nonzero((c[:,0]<-28)&(c[:,0]>-36)&(np.abs(c[:,2]+.3)<2.3)&(c[:,1]>0)&(c[:,1]<6.5)&(fn[:,0]>1))[0]
            for i in I: k=(tuple(sorted(map(tuple,np.round(q[i],1).tolist()))),Z['m'][i].split('_DUP')[0]); found[k]+=1; ge.setdefault(k,(q[i],Z['uv'][i],Z['u2'][i],Z['n'][i]@M,Z['c'][i],back.get(canon(Z['m'][i],Z['mats'][Z['m'][i]]['tex']))))
    for k,v in found.most_common(6): print(v,k)
    have={tuple(sorted(map(tuple,np.round(t,1).tolist()))) for t in F[n]['p'] if t[:,0].max()<-27}
    add=[ge[k] for k,v in found.items() if v>=6 and k[0] not in have and ge[k][5] is not None]; print('add',len(add))
    if add: F[n]={k:np.concatenate([F[n][k],np.array([x[i] for x in add])]) for i,k in enumerate(('p','uv','u2','n','c','m'))}
# ---- only to look at the room in Blender: pictures and the things that are not blocks
LOOK=('DgnObj_Hrl_GoalSystem_A_01','DgnObj_EntranceElevator_A_01','DgnObj_Pillar_A_02','DgnObj_DownloadTerminal_A_01','DgnObj_DownloadTerminalBody_A_01','DgnObj_ShutterFence_A_06')
def pictures(MAT):
    import files,refs; from PIL import Image; (K/'tex').mkdir(exist_ok=True); need={x for m in MAT.values() for a in m[1:] if a for x in(a,a[:-4]+'_Nrm')}
    for d in G:
        if not need: break
        td=files.get(f'Pack/{d}.pack//Model/DgnMrgPrt_{d}.Tex.sbfres'); files._c.clear()
        for k,t in refs.tex_list(td).items():
            if k in need: Image.fromarray(refs.tex_image(td,t)).save(K/'tex'/f'{k}@o.png'); need.discard(k)
def things():
    import refs; (K/'obj').mkdir(exist_ok=True)
    for n in LOOK:
        try: m=refs.load(n)
        except (Exception,SystemExit): print('not shown in Blender:',n); continue
        D={}; Q=[]
        for j,h in enumerate(m['shapes']): D[f'p{j}']=h['p'].astype('f4'); D[f'i{j}']=h['ix'].astype('i4'); Q.append(dict(name=h['mat']['name'],mode=h['mat']['mode']))
        np.savez(K/'obj'/f'{n}.npz',mats=json.dumps(Q),**D)
def make():
    import os,shutil; WORK.mkdir(parents=True,exist_ok=True); w=max(1,min(5,(os.cpu_count() or 2)//2))
    with ProcessPoolExecutor(w) as p: MAPS.update(p.map(one_map,SHRINES)); G[:]=groups(MAPS); print('different shrines:',len(G),flush=True); print('rooms read:',len(list(p.map(room,G))),flush=True)
    names,rooms,lib,use=run(); inv={v:k for k,v in names.items()}; F=final(names,rooms,lib); rooms.clear(); hall(inv,F); last_piece(inv,F); pictures(inv); things()
    t=K/'kit.part'; pickle.dump((inv,F),open(t,'wb')); t.replace(K/'kit.pkl'); shutil.rmtree(WORK); print('kinds of blocks:',len(F))
if __name__=='__main__': make()
