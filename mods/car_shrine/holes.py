"""where can you look through the room? Every half metre of every solid side that can be seen must have paint on it.   holes.py"""
import numpy as np,collections; from assemble import *
def holes(L,O=None,step=.5,low=-12.):
    O=O or room(L); p=O['p']; f=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); l=np.linalg.norm(f,axis=1); k=l>1e-9; p,f=p[k],f[k]/l[k][:,None]; B=boxes(L); names=[n for n,R,t in L if SOLID(n)]; out=[]; lo,hi=p.min(1),p.max(1)
    for no,(a,b) in enumerate(B):
        if b[1]<low: continue
        near=((B[:,0]<b+.3)&(B[:,1]>a-.3)).all(1); nl,nh=B[near][:,0],B[near][:,1]
        for ax in range(3):
            for s in(-1,1):
                u,v=[i for i in range(3) if i!=ax]; gu=np.arange(a[u]+step/2,b[u],step); gv=np.arange(a[v]+step/2,b[v],step); q=np.zeros((len(gu)*len(gv),3)); q[:,u],q[:,v]=[x.ravel() for x in np.meshgrid(gu,gv,indexing='ij')]; q[:,ax]=(b if s>0 else a)[ax]
                o=q.copy(); o[:,ax]+=s*.1; free=~((o[:,None]>nl)&(o[:,None]<nh)).all(2).any(1)
                if not free.any(): continue
                c=(f[:,ax]*s>.5)&(np.abs(p[...,ax].mean(1)-q[0,ax])<.6)&(hi[:,u]>a[u])&(lo[:,u]<b[u])&(hi[:,v]>a[v])&(lo[:,v]<b[v]); t=p[c]; w=q[free]; ok=np.zeros(len(w),bool)
                for T in t:
                    A=T[:,[u,v]]; e=lambda i,j:(A[j,0]-A[i,0])*(w[:,v]-A[i,1])-(A[j,1]-A[i,1])*(w[:,u]-A[i,0]); d=np.stack([e(0,1),e(1,2),e(2,0)]); ok|=(d>=-1e-3).all(0)|(d<=1e-3).all(0)
                if (~ok).any(): out.append((names[no],'xyz'[ax]+'-+'[s>0],int((~ok).sum()),len(w),a,b))
    return out
if __name__=='__main__':
    L=read('data/room.json'); H_=holes(L); c=collections.Counter(); [c.update({(n,d):k}) for n,d,k,_,_,_ in H_]; print(len(H_),'sides with holes'); [print(k,v) for k,v in c.most_common(25)]; above=[h for h in H_ if h[5][1]>-1]; print('near the floors:'); [print(h[0],h[1],h[2],'of',h[3],h[4].round(1),h[5].round(1)) for h in sorted(above,key=lambda h:-h[2])[:40]]
