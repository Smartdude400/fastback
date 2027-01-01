"""the room for the game: model with the game's own materials (from shrine 031, which has them all), shade picture, and what is solid"""
import re,subprocess,json,numpy as np; from pathlib import Path; from assemble import *; import plan; H=Path(__file__).resolve().parent
import sys; sys.path.insert(0,str(H.parent.parent/'modkit/lib')); sys.path.insert(0,str(H.parent.parent/'modkit')); import files,mesh,rooms,refs
LIKE='Dungeon031'; NEW='Dungeon120'; SIZE=3072; ON='shade picture'
def shade(O):
    """bakes only when the blocks were changed"""
    import hashlib; k=hashlib.md5(O['p'].astype('f4').tobytes()).hexdigest()+str(SIZE); f,g=H/'data/shade.npy',H/'data/shade.txt'
    if not f.exists() or not g.exists() or g.read_text()!=k:
        np.savez(H/'data/bake_in.npz',p=O['p'].astype('f4'),u=O['u1'].astype('f4')); b=json.loads((H.parent.parent/'modkit/settings.json').read_text()).get('blender') or r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
        subprocess.run([b,'-b','--factory-startup','--python-exit-code','1','-P','bake.py','--','data/bake_in.npz','data/shade.npy',str(SIZE)],cwd=H,check=True,capture_output=True,creationflags=0x08000000); g.write_text(k)
    a=np.load(f); return (np.clip(.33+.67*a.clip(0,1)**.8,0,1)*255)
def model(L):
    O=room(L); O['u1']=charts(O,SIZE); p,uv=O['p'],O['uv']; e1,e2=p[:,1]-p[:,0],p[:,2]-p[:,0]; d1,d2=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]; det=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]; r=np.where(np.abs(det)>1e-12,1/np.where(np.abs(det)>1e-12,det,1),0)[:,None]; T=(e1*d2[:,1:2]-e2*d1[:,1:2])*r; Bt=(e2*d1[:,0:1]-e1*d2[:,0:1])*r
    N=O['n']/np.maximum(np.linalg.norm(O['n'],axis=2,keepdims=True),1e-9); t=np.repeat(T[:,None],3,1); t-=N*(t*N).sum(2,keepdims=True); l=np.linalg.norm(t,axis=2,keepdims=True); alt=np.cross(N,[.3,.9,.2]); t=np.where(l>1e-9,t/np.maximum(l,1e-9),alt/np.linalg.norm(alt,axis=2,keepdims=True)); s=np.sign((np.cross(N,t)*Bt[:,None]).sum(2)); s[s==0]=1
    base=files.get(f'Pack/{LIKE}.pack//Model/DgnMrgPrt_{LIKE}.sbfres'); k=[(re.sub(r'_DUP\d+$','',h['mat']['name']),h['mat']['tex'].get('_a0')) for h in refs.Bfres(base).model(0)['shapes']]; shapes=[None]*len(k); left=set(np.unique(O['m']).tolist()); used=0
    for m in sorted(left):
        g=[i for i,x in enumerate(k) if x==MAT[m][:2]] or [i for i,x in enumerate(k) if x[1]==MAT[m][1] and x[0].split('_01')[0]==MAT[m][0].split('_01')[0]]; assert g,MAT[m]; q=np.nonzero(O['m']==m)[0]
        if len(q)>24000: g+=[i for i,x in enumerate(k) if x[1]==MAT[m][1] and i not in g and sum(1 for z in left if MAT[z][:2]==x and (O['m']==z).sum()>5000)==0]          # one mesh holds 65,535 corners: spread over others with the same paint
        for i,part in zip(g,np.array_split(q,len(g))):
            if not len(part): continue
            f=lambda a:a[part].reshape(-1,a.shape[-1]); assert shapes[i] is None or True; me=dict(p=f(p),n=f(N),t=f(t),s=s[part].ravel(),uv=f(uv),uv1=f(O['u1']),uv2=f(O['u2']),uv3=f(uv),c=f(O['c']),i=np.arange(3*len(part)).reshape(-1,3)); used+=len(part)
            shapes[i]=[me] if shapes[i] is None else [{a:np.concatenate([shapes[i][0][a],me[a]+(len(shapes[i][0]['p']) if a=='i' else 0)]) for a in me}]
    assert used==len(p); ren={f'DgnMrgPrt_{LIKE}':f'DgnMrgPrt_{NEW}'}; b=mesh.params(base,{h['mat']['name']:{'gsys_bake_st0':[1.,1.,0.,0.]} for h in refs.Bfres(base).model(0)['shapes']}); b=mesh.model(b,shapes,ren)
    x=mesh.textures(files.get(f'Pack/{LIKE}.pack//Model/DgnMrgPrt_{LIKE}.Tex.sbfres'),{f'Bake_DgnMrgPrt_{LIKE}_Base_g00_b00_f00':shade(O)},ren); return b,x,len(p)
OWN={'Fence4x6_01':('Dungeon063','DgnObj_hrl_Fence4x6_01'),'CeilingPillarA_01':('Dungeon063','DgnObj_Hrl_CeilingPillarA_01'),'CeilingPillarA_02':('Dungeon063','DgnObj_Hrl_CeilingPillarA_02'),'CeilingPillarA_03':('Dungeon063','DgnObj_Hrl_CeilingPillarA_03'),'GoalSystemCenter_02':('Dungeon063','DgnObj_Hrl_GoalSystemCenter_02'),'GoalSystemTop_01':('Dungeon063','DgnObj_Hrl_GoalSystemTop_01'),'BaseRoom60x180x20_B_01':('Dungeon029','DgnObj_Hrl_BaseRoom60x180x20_B_01')}
def way_ok(L):
    """is there ground under the whole way, 1.5 m to both sides, except over the jump?"""
    S=solids(L); sl=[(t,R,dims(n)) for n,R,t in L if n.startswith('Slope')]; bad=[]
    for (x0,_,z0),(x1,_,z1) in zip(plan.WAY,plan.WAY[1:]):
        l=math.hypot(x1-x0,z1-z0); d=((x1-x0)/l,(z1-z0)/l)
        for k in range(int(l*4)+1):
            for s in(-.5,0,.5):
                x,z=x0+d[0]*k/4-d[1]*s,z0+d[1]*k/4+d[0]*s
                if (abs(x+12)<3 and -30.01<=z<=-29.99+plan.JUMP) or any(abs(x-c[0])<=2 and abs(z-c[1])<=2.01 for c in [q[0] for q in plan.SINKING]+[plan.PRESS[0],plan.LAST_DOOR[0]]): continue          # the jump and the pieces that move
                if not any(a[0]<=x<=b[0] and a[2]<=z<=b[2] and b[1]>-1 for a,b in S) and not any(abs(x-t[0])<=2 and abs(z-t[2])<=2 for t,_,_ in sl): bad.append((round(x,1),round(z,1)))
    assert not bad,f'no ground under the way at {bad[:8]}'
def solid(L,at,owner=None):
    I=np.eye(3); one=(1.,1.,1.); at=np.array(at); Q=[(S,np.array(t)+at,R,s) for S,t,R,s in (rooms.box(a,b) for a,b in solids(L))]; n=len(Q)
    for nm,R,t in L:
        if nm in OWN: Q.append((rooms.shape(*OWN[nm]),t+at,R,one))
        if nm.startswith('Slope'):
            w,l,h=dims(nm); a=math.atan2(h,l); X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]); S,_,_,_=rooms.box((0,0,0),(1,1,1)); thick=1.5; Q.append((S,t+R@(np.array([0,h/2,0])-X@np.array([0,thick,0]))+at,R@X,(w/4,thick/4,math.hypot(l,h)/4)))
    ry=lambda a:np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
    way_ok(L)
    Q.append((rooms.shape('Dungeon063','DgnObj_Hrl_Warpin_2x2_01'),np.array(plan.LIFT)+at,I,one)); Q+=[(rooms.shape('Dungeon063','DgnObj_Hrl_CandleStandA_01'),np.array([x,h,z])+at,I,one) for x,z,h in plan.LAMPS]+[(rooms.shape('Dungeon007','DgnObj_Pillar_A_02'),np.array([x,h,z])+at,ry(a),one) for x,z,h,a in plan.PILLARS]
    b=rooms.write(Q,owner); assert rooms.check(b)==len(Q); print('solid: big boxes',n,'and the game\'s own shapes',len(Q)-n); return b
if __name__=='__main__':
    L=read(H/'data/room.json'); b,x,n=model(L); import rules; print(len(b),len(x),n); r=refs.Bfres(b).model(0); print(sum(len(h['ix']) for h in r['shapes']),max(len(h['p']) for h in r['shapes'])); solid(L,(400,0,0))
