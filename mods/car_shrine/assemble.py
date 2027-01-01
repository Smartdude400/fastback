"""turns the blocks of room.blend into one room: triangles that can be seen, sorted by paint, and simple solid boxes"""
import json,re,math,numpy as np; from parts_lib import PART,MAT,dims
SOLID=lambda n: re.match(r'Box\d+x\d+x\d+',n) and 'Hole' not in n
def matrices(L):
    out=[]
    for n,m in L: m=np.array(m,float); out.append((n,m[:3,:3],m[:3,3]))
    return out
def boxes(L):
    """every full block as (low corner, high corner); only right angles"""
    B=[]
    for n,R,t in L:
        if not SOLID(n): continue
        w,l,h=dims(n); c=np.array([[a*w/2,y,b*l/2] for a in(-1,1) for y in(0,h) for b in(-1,1)])@R.T+t; B.append((c.min(0),c.max(0)))
    return np.array(B)
def room(L):
    """what can be seen of all blocks: p (n,3,3), n, uv, u2, c, m. Faces pressed against or inside another block are left out"""
    B=boxes(L); lo,hi=B[:,0]-.012,B[:,1]+.012; O={k:[] for k in('p','n','uv','u2','c','m','i')}; cut=0
    for no,(n,R,t) in enumerate(L):
        q=PART[n]; p=q['p']@R.T+t; N=q['n']@R.T; keep=np.ones(len(p),bool)
        if not n.startswith('BaseRoom'):
            a,b=p.min((0,1))-.3,p.max((0,1))+.3; near=((B[:,0]<b)&(B[:,1]>a)).all(1); f=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); f/=np.maximum(np.linalg.norm(f,axis=1),1e-9)[:,None]; w=np.array([[i,j,9-i-j] for i in range(10) for j in range(10-i)])*.9/9+1/30; s=(w@p)+f[:,None]*.045; ins=np.zeros((len(p),len(w)),bool)          # many places just in front of each triangle: with four, big sides beside a door vanished (holes.py finds such holes)
            for g,h in zip(lo[near],hi[near]): ins|=((s>g)&(s<h)).all(2)
            edge=np.abs(f).max(1)<.97; deep=np.zeros((len(p),len(w)),bool)          # the slanted edges of a block stay, unless they are far inside another one: without them there is a crack at every joint
            for g,h in zip(B[near][:,0]+.12,B[near][:,1]-.12): deep[edge]|=(((w@p[edge])>g)&((w@p[edge])<h)).all(2)
            keep=np.where(edge,~deep.all(1),~ins.all(1)); cut+=(~keep).sum()
        else:                                              # pieces of the hall that lie inside our blocks
            e=np.abs(p[...,0]).max(1)<23; deep=np.zeros((e.sum(),4),bool); w=np.array([[1/3]*3,[.96,.02,.02],[.02,.96,.02],[.02,.02,.96]]); q_=w@p[e]
            for g,h in zip(B[:,0]-.2,B[:,1]+.2): deep|=((q_>g)&(q_<h)).all(2)
            keep[np.nonzero(e)[0][deep.all(1)]]=False; print('hall pieces inside our walls left out',int(deep.all(1).sum()))
        for k,v in(('p',p),('n',N),('uv',q['uv']),('u2',q['u2']),('c',q['c']),('m',q['m']),('i',np.full(len(p),no if not n.startswith('BaseRoom') else -1))): O[k].append(v[keep])
    O={k:np.concatenate(v) for k,v in O.items()}; print('triangles',len(O['p']),'hidden ones left out',int(cut)); return O
def charts(O,size=2048,block=5.,hall=2.2,pad=3):
    """places for the shade picture: every block side gets a rectangle of its own"""
    p=O['p']; f=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); ax=np.abs(f).argmax(1); sg=np.take_along_axis(f,ax[:,None],1)[:,0]>0; A=np.array([[2,1],[0,2],[0,1]])[ax]; q=np.take_along_axis(p,np.repeat(A[:,None,:],3,1),2); c=p.mean(1); d=np.take_along_axis(c,ax[:,None],1)[:,0]
    h=O['i']<0; key=np.stack([O['i'],ax*2+sg,np.where(h,np.round(d),0),np.where(h,np.floor(q.mean(1)[:,0]/24),0),np.where(h,np.floor(q.mean(1)[:,1]/24),0)],1).astype(int); _,g=np.unique(key,axis=0,return_inverse=True); g=g.ravel(); n=g.max()+1
    lo=np.full((n,2),1e9); hi=-lo; [np.minimum.at(lo,g,q[:,j]) or np.maximum.at(hi,g,q[:,j]) for j in range(3)]; den=np.full(n,block); den[g[h]]=hall
    for k in range(60):
        wh=np.ceil((hi-lo)*den[:,None]).astype(int)+2*pad; od=np.lexsort((-wh[:,0],-wh[:,1])); at=np.zeros((n,2),int); x=y=row=0
        for i in od:
            if x+wh[i,0]>size: x=0; y+=row; row=0
            if not row: row=wh[i,1]
            at[i]=x,y; x+=wh[i,0]
        if y+row<=size: break
        den*=.96
    print('shade picture: charts',n,'dots per metre',round(float(den.max()),1),'filled',round((y+row)/size,2)); return ((q-lo[g][:,None])*den[g][:,None,None]+at[g][:,None]+pad)/size
def solids(L):
    """the same blocks as few big boxes: counted on a grid of half metres, so a road is one box without seams"""
    B=boxes(L); g=np.floor(B[:,0].min(0)*2)/2; n=np.ceil((B[:,1].max(0)-g)*2).astype(int); V=np.zeros(n,bool)
    for a,b in B: i=np.rint((a-g)*2).astype(int); j=np.rint((b-g)*2).astype(int); assert (j>i).all(); V[i[0]:j[0],i[1]:j[1],i[2]:j[2]]=True
    for n_,R,t in L:                                       # floors without a block under them are 1 m thick
        if n_.startswith('BoxCover'):
            w,l,_=dims(n_); c=np.array([[a*w/2,0,b*l/2] for a in(-1,1) for b in(-1,1)])@R.T+t; i=np.rint((c.min(0)-g)*2).astype(int); j=np.rint((c.max(0)-g)*2).astype(int); V[i[0]:j[0],i[1]-2:i[1],i[2]:j[2]]=True
    out=[]; W=V.copy(); tops=sorted({int(np.rint((b[1]-g[1])*2)) for a,b in B}|{0},reverse=True)
    while W.any():
        ys=np.nonzero(W.any((0,2)))[0]; y=ys[-1]; P=W[:,y,:]; best=None                       # highest free layer first: floors get the biggest boxes
        h=np.zeros(P.shape[1],int)
        for x in range(P.shape[0]):
            h=np.where(P[x],h+1,0); st=[]
            for z in range(P.shape[1]+1):
                c=h[z] if z<P.shape[1] else 0; s=z
                while st and st[-1][1]>=c:
                    s,k=st.pop(); a=k*(z-s)
                    if k and (best is None or a>best[0]): best=(a,x-k+1,x+1,s,z)
                st.append((s,c))
        _,x0,x1,z0,z1=best; y0=y
        while y0>0 and W[x0:x1,y0-1,z0:z1].all(): y0-=1
        W[x0:x1,y0:y+1,z0:z1]=False; out.append((np.array([x0,y0,z0])/2+g,np.array([x1,y+1,z1])/2+g))
    return out
def slopes(L): return [(n,R,t) for n,R,t in L if n.startswith('Slope')]
def read(f): return matrices([(n.split('.')[0],m) for n,m in json.load(open(f))])
if __name__=='__main__':
    import room_layout,collections; from pathlib import Path
    def rot(t):
        r=(0,t*math.pi/2,0) if not isinstance(t,(tuple,list)) else t; a,b,c,d,e,f=math.cos(r[0]),math.sin(r[0]),math.cos(r[1]),math.sin(r[1]),math.cos(r[2]),math.sin(r[2]); return np.array([[e,-f,0],[f,e,0],[0,0,1.]])@np.array([[c,0,d],[0,1,0],[-d,0,c]])@np.array([[1,0,0],[0,a,-b],[0,b,a]])
    L=[(n,rot(t),np.array(at)) for n,at,t in room_layout.layout()]; O=room(L); C=collections.Counter(O['m'].tolist()); [print(v,MAT[k]) for k,v in C.most_common()]; S=solids(L); print('solid boxes',len(S)); 
    import sys; sys.path.insert(0,'../../modkit/lib'); sys.path.insert(0,'../../modkit/cache/shrine_kit'); import pickle
    G=json.load(open('../../modkit/cache/refs/shrines/geom.json')); need={(MAT[k][0],MAT[k][1]) for k in C}; R=[]
    for d,v in G.items(): h={(re.sub(r'_DUP\d+$','',m['name']),m['tex'].get('_a0','-').split('@')[0]) for m in v['mats']}; R.append((len(need-h),len(v['groups']),d,sorted(need-h)[:4]))
    print(sorted(R)[:6])
