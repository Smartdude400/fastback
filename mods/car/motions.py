"""The driver's moves, made from scratch: poses at key moments, smoothed, hands and feet solved onto the car. -> data/motions.npz
Game axes: x = left, y = up, z = forward, metres, origin = middle of the car on the ground. 30 frames per second. Frame 0 = start."""
import json,numpy as np; from pathlib import Path; from scipy.interpolate import PchipInterpolator as Smooth; H=Path(__file__).resolve().parent; A=np.array
Z0=np.load(H/'data/link_rest.npz'); REST=Z0['rest'].astype(float); NAMES=[str(n) for n in Z0['names']]; PAR=Z0['par'].tolist(); IX={n:i for i,n in enumerate(NAMES)}; P0=REST[:,:3,3]
SEAT=A([0,1.138,.036]);          # where the game holds the rider's root on this vehicle (measured in the game)
HINGE=A([.86,.60,.60]); WHEEL=A([.365,.832,.277]); AXIS=A([0,.556,-.831]); RIM=.187; OPEN=62.          # AXIS points from the steering wheel to the driver
unit=lambda v:v/max(np.linalg.norm(v),1e-9)
def rot(ax,deg):
    a=np.radians(deg); x,y,z=unit(A(ax,float)); K=A([[0,-z,y],[z,0,-x],[-y,x,0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
X,Y,Z=np.eye(3); ease=lambda t:t*t*(3-2*t)
def body(yaw,pitch,roll): return rot(Y,yaw)@rot(X,pitch)@rot(Z,roll)                       # pitch + = leans forward, yaw + = turns left
def frame(d,n): d=unit(d); n=unit(n-d*(n@d)); return np.stack([d,n,np.cross(d,n)],1)
def track(keys,t):
    T=[k[0] for k in keys]; V=A([k[1] for k in keys],float); return Smooth(T,V)(np.clip(t,T[0],T[-1])) if len(T)>1 else V[0]
def door_point(p,deg): return HINGE+rot(Y,-deg)@(A(p)-HINGE)
def door_turn(deg): return rot(Y,-deg)
def rim(clock,steer):
    """point on the steering wheel: clock 0 = top, + = towards his right; steer + = turned right"""
    up=unit(np.cross(AXIS,X)); up=up*np.sign(up[1]); a=clock+steer; r=rot(AXIS,-a)@up; return WHEEL+r*RIM,r,np.cross(AXIS,r)
def grip(k,side,c):
    """a hand's place: wrist, direction of the fingers, direction the palm faces, curl of the fingers 0..1"""
    kind=k[0]; s=1 if side=='L' else -1
    if kind=='wheel':
        p,out,al=rim(k[1],c['steer']*k[2] if len(k)>2 else c['steer']); f=unit(-AXIS*.74+Y*.58-out*.10); palm=unit(-out*.9-Y*.25-AXIS*.10); return p+out*.028-f*.085,f,palm,.82
    if kind=='out': p=door_point((.875,.80,-.46),c['door']); R=door_turn(c['door']); return p+R@A([.075,-.01,0.]),R@unit(A([-.75,.05,.55 if s>0 else -.55])),R@unit(A([-.1,.35,-.9 if s>0 else .9])),.55
    if kind=='push': p=door_point((.88,.90,-.42),c['door']); R=door_turn(c['door']); return p+R@A([.09,0,0]),R@unit(A([-.50,.72,.45])),R@A([-1.,0,0]),.10
    if kind=='in': p=door_point((.655,.80,.20),c['door']); R=door_turn(c['door']); return p+R@A([-.05,.02,-.05]),R@unit(A([.35,-.05,.93])),R@unit(A([-.15,-.98,0])),.55
    if kind=='roof': p=A([.66,1.27,.02]); return p+A([.075,-.05,-.02]),unit(A([-.55,.8,.1])),unit(A([-.8,-.4,0])),.35
    q=A(k[1],float); F,N=(A(k[2],float),A(k[3],float)) if len(k)>3 else (A([0,-.96,.28]),A([-s*.95,0,.1])); B=c['yaw']; return c['hip']+B@q,B@unit(F),B@unit(N),.25          # 'body': measured from the hips
def limb(W,a,b,e,target,pole,bendrest):
    """two bones to a target; pole = where the elbow or knee points"""
    S=W[a][:3,3]; l1,l2=np.linalg.norm(P0[b]-P0[a]),np.linalg.norm(P0[e]-P0[b]); d=target-S; D=np.linalg.norm(d); m=min(D,(l1+l2)*.997); m=max(m,abs(l1-l2)+.02); u=unit(d); pole=unit(pole-u*(pole@u)); c=(l1*l1+m*m-l2*l2)/(2*l1*m); E=S+u*l1*c+pole*l1*np.sqrt(max(0,1-c*c)); T=S+u*m; r=unit(P0[e]-P0[a]); n0=np.cross(r,bendrest); n=np.cross(u,pole)
    put=lambda i,at,R:(W[i].__setitem__((slice(3),3),at),W[i].__setitem__((slice(3),slice(3)),R@REST[i][:3,:3]))
    R1=frame(E-S,n)@frame(P0[b]-P0[a],n0).T; R2=frame(T-E,n)@frame(P0[e]-P0[b],n0).T; put(a,S,R1); put(b,E,R2); return T,R1,R2,D-(l1+l2)
BEND,TURN=48.,95.          # degrees: how far a wrist may bend, and a hand may turn against the elbow
def forearm(R2,Rh,ax):
    """turns like a real arm: the forearm takes most of the hand's turn, the wrist bends only a little"""
    Q=R2.T@Rh; w=np.sqrt(max(0,1+np.trace(Q)))/2; v=A([Q[2,1]-Q[1,2],Q[0,2]-Q[2,0],Q[1,0]-Q[0,1]])/(4*max(w,1e-6)); tw=2*np.degrees(np.arctan2(v@ax,w)); tw=(tw+180)%360-180; S=Q@rot(ax,tw).T
    ang=np.degrees(np.arccos(np.clip((np.trace(S)-1)/2,-1,1))); sa=A([S[2,1]-S[1,2],S[0,2]-S[2,0],S[1,0]-S[0,1]]); over=max(0,ang-BEND); S=rot(sa,min(ang,BEND)) if ang>.01 and np.linalg.norm(sa)>1e-6 else S; t=np.clip(tw,-TURN,TURN); F=R2@S@rot(ax,t); return R2@rot(ax,t*.6),F,over
def pose(c):
    """c: everything about one moment -> world matrix of every bone, and how far hands and feet missed"""
    W=[None]*len(NAMES); miss={}; Bp=body(*c['hipr']); c['yaw']=rot(Y,c['hipr'][0]); G={'Root':np.eye(3),'Skl_Root':Bp,'Waist':Bp}; G['Spine_1']=Bp@body(*c['sp1']); G['Spine_2']=G['Spine_1']@body(*c['sp2']); G['Neck']=G['Spine_2']@body(*(c['head']*.4)); G['Head']=G['Spine_2']@body(*c['head']); hand={s:c['hand'+s] for s in'LR'}; done={}
    def child(i):
        n,p=NAMES[i],PAR[i]
        if p<0: M=np.eye(4); M[:3,3]=c['root']; M[:3,:3]=REST[i][:3,:3]; W[i]=M; done[i]=np.eye(3); return
        R=G.get(n,done[p]); M=np.eye(4); M[:3,3]=W[p][:3,3]+done[p]@(P0[i]-P0[p]); M[:3,:3]=R@REST[i][:3,:3]; W[i]=M; done[i]=R
        if n=='Skl_Root': M[:3,3]=c['hip']
        if n=='Waist': M[:3,3]=c['hip']
        s=n[-1]
        if n.startswith('Clavicle_') and n[-2:] in('_L','_R') and 'Assist' not in n:
            w,_,_,_=hand[s]; sh=M[:3,3]; to=unit(w-sh); e=done[i]@(X if s=='L' else -X); q=np.cross(e,to); done[i]=R=rot(q,min(18,np.degrees(np.arcsin(min(1,np.linalg.norm(q))))*.22))@R if np.linalg.norm(q)>1e-6 else R; M[:3,:3]=R@REST[i][:3,:3]
        if n in('Arm_1_L','Arm_1_R'): w,f,pl,cu=hand[s]; b,e=IX['Arm_2_'+s],IX['Wrist_'+s]; W[b]=np.eye(4); _,R1,R2,m=limb(W,i,b,e,w,c['elbow'+s],-Z); done[i]=R1; miss['hand'+s]=max(0,m); G['Arm_2_'+s]=R2; rf=X if s=='L' else -X; R2,Rh,over=forearm(R2,frame(f,pl)@frame(rf,-Y).T,rf); W[b][:3,:3]=R2@REST[b][:3,:3]; G['Arm_2_'+s]=R2; G['Wrist_'+s]=Rh; miss['bend'+s]=over/100
        if n in('Leg_1_L','Leg_1_R'): b,e=IX['Leg_2_'+s],IX['Ankle_'+s]; W[b]=np.eye(4); ft,yw,pt=c['foot'+s][:3],c['foot'+s][3],c['foot'+s][4]; kn=rot(Y,yw)@A([(.02 if s=='L' else -.10)+(.75 if s=='L' else -.75)*min(1,abs(ft[2]-(.505 if s=='L' else .52))/.16),.35,1.]) if c['hip'][1]<.75 else rot(Y,yw)@A([0,0,1.]); _,R1,R2,m=limb(W,i,b,e,ft,kn,Z); done[i]=R1; miss['foot'+s]=max(0,m); G['Leg_2_'+s]=R2; G['Ankle_'+s]=rot(Y,yw)@rot(X,pt)
        if n.startswith('Finger_'):
            k=int(n[9]); cu=hand[s][3]; sg=-1 if s=='L' else 1; ax=done[IX['Wrist_'+s]]@(Z*sg) if n[7]!='A' else done[IX['Wrist_'+s]]@unit(A([.25*(-sg),.9*sg*-1,.2])); done[i]=rot(ax,{1:62,2:78,3:46}[k]*cu if n[7]!='A' else {1:14,2:30,3:28}[k]*cu)@done[p]; M[:3,:3]=done[i]@REST[i][:3,:3]
        for h,t in(('Wrist_Assist_','Wrist_'),('Arm_1_Assist_','Arm_1_')): pass
    for i in range(len(NAMES)): child(i)
    return np.stack(W),miss
def mixgrip(keys,side,t,c):
    T=[k[0] for k in keys]; i=max(0,min(len(T)-1,np.searchsorted(T,t,'right')-1)); a=grip(keys[i][1],side,c)
    if i==len(T)-1 or keys[i][1]==keys[i+1][1]: return a
    b=grip(keys[i+1][1],side,c); u=ease((t-T[i])/(T[i+1]-T[i])); lift=np.sin(np.pi*u)*keys[i+1][2] if len(keys[i+1])>2 else 0; Fa,Fb=frame(a[1],a[2]),frame(b[1],b[2]); D=Fb@Fa.T; g=np.arccos(np.clip((np.trace(D)-1)/2,-1,1)); ax=A([D[2,1]-D[1,2],D[0,2]-D[2,0],D[1,0]-D[0,1]]); R=rot(ax,np.degrees(g)*u)@Fa if g>1e-4 and np.linalg.norm(ax)>1e-6 else Fa; return a[0]*(1-u)+b[0]*u+Y*lift,R[:,0],R[:,1],a[3]*(1-u)+b[3]*u
ANK=.117; HANGL,HANGR=('body',(.245,-.155,.05)),('body',(-.245,-.155,.05)); W10,W2=('wheel',-62),('wheel',62)
SIT=dict(hip=(.365,.475,-.135),hipr=(0,-31,0),sp1=(0,8,0),sp2=(0,6,0),head=(0,16,0)); GAS=(.27,.415,.52,-3,-38); REST_L=(.47,.405,.50,4,-34)
OUT=A([1.52,0,-.80])          # where he stands after getting out: the program holds him there from the start of that move
def clip(n,F,loop=False,root=SEAT,**K):
    out=[]; ms=[]
    for f in range(F+1):
        t=float(f); c={k:np.asarray(track(K[k],t),float) for k in('hip','hipr','sp1','sp2','head','footL','footR')}; c['door']=float(track(K.get('door',[(0,[0])]),t)[0]); c['steer']=float(track(K.get('steer',[(0,[0])]),t)[0]); c['root']=root; c['yaw']=rot(Y,c['hipr'][0]); br=np.sin(t/30*2*np.pi/ (F/30 if loop else 3.)); c['sp2']=c['sp2']+A([0,-.7*br,0])
        for s in'LR': c['hand'+s]=mixgrip(K['hand'+s],s,t,c); q=float(np.clip((c['hip'][1]-.52)/.3,0,1)); e=A([(1 if s=='L' else -1)*(.12+.40*q),-.9+.15*q,-.25-.1*q]); c['elbow'+s]=c['yaw']@e
        W,m=pose(c); out.append(W); ms.append(m)
    bent={k:round(100*max(m[k] for m in ms)) for k in ms[0] if k[:4]=='bend'}; ms=[{k:v for k,v in m.items() if k[:4]!='bend'} for m in ms]; lim={k:max(m[k] for m in ms) for k in ms[0]}; print(f'{n:10s} {F} frames; furthest miss (cm):',{k:round(float(v)*100,1) for k,v in lim.items()},'at',{k:int(np.argmax([m[k] for m in ms])) for k in lim if lim[k]>.02},'wrist asked too far (deg):',bent); return np.stack(out),[float(track(K.get('door',[(0,[0])]),f)[0]) for f in range(F+1)],[float(track(K.get('steer',[(0,[0])]),f)[0]) for f in range(F+1)]
def enter():
    F=lambda *r:[(t,v) for t,v in r]
    return clip('Car_Enter',100,     hip=F((0,(1.50,.97,-.78)),(10,(1.42,.95,-.76)),(21,(1.56,.965,-.80)),(28,(1.55,.965,-.78)),(36,(1.40,.96,-.60)),(48,(1.12,.94,-.28)),(56,(.92,.80,-.26)),(63,(.66,.62,-.22)),(69,(.43,.53,-.19)),(76,SIT['hip']),(100,SIT['hip'])),     hipr=F((0,(-90,4,0)),(10,(-84,9,0)),(24,(-72,3,0)),(36,(-60,3,0)),(48,(-22,8,0)),(56,(-8,14,-3)),(63,(0,10,-6)),(69,(0,8,-6)),(77,(0,-16,-2)),(84,SIT['hipr']),(100,SIT['hipr'])),     sp1=F((0,(0,2,0)),(10,(4,8,0)),(24,(0,0,0)),(48,(0,5,0)),(56,(0,10,-3)),(63,(0,10,-9)),(69,(0,11,-9)),(77,(6,10,-6)),(83,(8,9,-6)),(92,(0,8,0)),(100,SIT['sp1'])),     sp2=F((0,(0,2,0)),(10,(4,6,0)),(24,(0,2,0)),(48,(0,4,0)),(56,(0,10,-3)),(63,(0,10,-9)),(69,(0,11,-9)),(77,(8,7,-6)),(83,(10,6,-6)),(92,(0,5,0)),(100,SIT['sp2'])),     head=F((0,(0,8,0)),(10,(8,14,0)),(24,(14,8,0)),(36,(8,10,0)),(48,(-14,14,0)),(56,(-8,4,0)),(63,(-4,10,0)),(69,(0,20,-6)),(77,(12,14,-6)),(83,(14,8,-2)),(90,(6,8,0)),(100,SIT['head'])),     footL=F((0,(1.52,ANK,-.66,-90,0)),(14,(1.52,ANK,-.66,-90,0)),(19,(1.62,.19,-.72,-80,12)),(24,(1.68,ANK,-.74,-72,0)),(33,(1.66,ANK,-.72,-66,0)),(39,(1.45,.22,-.42,-45,14)),(45,(1.17,ANK,-.17,-16,0)),(66,(1.15,ANK,-.15,-10,0)),(71,(1.00,.42,.02,-4,-6)),(75,(.72,.50,.22,0,-14)),(79,(.52,.44,.40,2,-26)),(84,REST_L),(100,REST_L)),     footR=F((0,(1.52,ANK,-.90,-90,0)),(18,(1.52,ANK,-.90,-90,0)),(24,(1.66,.20,-.98,-76,14)),(29,(1.66,ANK,-.98,-66,0)),(31,(1.65,ANK,-.97,-64,4)),(38,(1.42,.23,-.70,-44,16)),(43,(1.18,.18,-.46,-24,10)),(48,(1.04,ANK,-.34,-12,0)),(51,(1.02,ANK,-.32,-8,4)),(56,(.86,.52,-.02,0,-2)),(61,(.50,.49,.20,0,-10)),(67,(.30,.42,.38,0,-24)),(75,GAS),(100,GAS)),     door=F((0,(0,)),(11,(0,)),(16,(8,)),(21,(27,)),(30,(OPEN,)),(70,(OPEN,)),(80,(48,)),(92,(0,)),(100,(0,))),
     handL=[(0,HANGL),(9,('out',)),(15,('out',)),(23,HANGL),(48,('body',(.30,.20,.22))),(58,('body',(.34,.16,.26))),(68,('body',(.30,.14,.30))),(80,('in',)),(92,('in',)),(99,W10,.03),(100,W10)],
     handR=[(0,HANGR),(40,HANGR),(52,('roof',),.05),(61,('roof',)),(72,('wheel',30),.0),(80,('wheel',40)),(92,W2),(100,W2)])
def drive(n,F,steer,loop=True,**more):
    K=dict(hip=[(0,SIT['hip'])],hipr=[(0,SIT['hipr'])],sp1=[(0,SIT['sp1'])],sp2=[(0,SIT['sp2'])],head=[(0,SIT['head'])],footL=[(0,REST_L)],footR=[(0,GAS)],handL=[(0,W10)],handR=[(0,W2)],steer=steer); K.update(more); return clip(n,F,loop,**K)
def leave():
    F=lambda *r:[(t,v) for t,v in r]
    return clip('Car_Exit',114,root=OUT,     hip=F((0,SIT['hip']),(22,SIT['hip']),(32,(.45,.53,-.19)),(39,(.67,.62,-.22)),(47,(.92,.80,-.26)),(55,(1.12,.94,-.28)),(65,(1.44,.96,-.46)),(75,(1.62,.945,-.58)),(81,(1.55,.945,-.68)),(87,(1.42,.94,-.74)),(95,(1.50,.965,-.79)),(104,(1.52,.965,-.80)),(114,(1.52,.97,-.80))),     hipr=F((0,SIT['hipr']),(14,(4,-19,0)),(23,(8,-10,-3)),(32,(12,8,-6)),(39,(16,10,-6)),(47,(18,14,-3)),(55,(14,8,0)),(65,(-6,4,0)),(75,(-44,12,0)),(81,(-66,11,0)),(87,(-80,12,0)),(94,(-74,5,0)),(106,(-12,3,0)),(114,(0,3,0))),     sp1=F((0,SIT['sp1']),(14,(6,8,-3)),(23,(6,10,-6)),(32,(2,11,-9)),(39,(0,10,-9)),(47,(0,10,-3)),(56,(0,6,0)),(65,(0,2,0)),(75,(0,8,0)),(86,(4,8,0)),(96,(0,2,0))),     sp2=F((0,SIT['sp2']),(14,(8,5,-3)),(23,(8,8,-6)),(32,(2,11,-9)),(39,(0,10,-9)),(47,(0,10,-3)),(56,(0,5,0)),(65,(0,2,0)),(75,(0,8,0)),(86,(4,5,0)),(96,(0,2,0))),     head=F((0,SIT['head']),(12,(28,8,0)),(20,(20,12,-4)),(26,(16,16,-6)),(32,(12,20,-6)),(39,(8,10,0)),(47,(6,4,0)),(56,(0,6,0)),(66,(-10,8,0)),(86,(6,12,0)),(96,(0,6,0))),     footL=F((0,REST_L),(18,REST_L),(23,(.52,.44,.40,4,-24)),(27,(.72,.50,.22,8,-14)),(31,(1.00,.42,.02,16,-4)),(37,(1.15,ANK,-.15,22,0)),(56,(1.15,ANK,-.15,14,0)),(61,(1.42,.20,-.34,-14,12)),(67,(1.68,ANK,-.46,-44,0)),(78,(1.68,ANK,-.46,-52,0)),(84,(1.60,.16,-.58,-74,10)),(89,(1.60,ANK,-.68,-84,0)),(96,(1.60,ANK,-.68,-80,0)),(101,(1.66,.17,-.76,-30,8)),(106,(1.64,ANK,-.80,2,0)),(114,(1.64,ANK,-.80,4,0))),
     footR=F((0,GAS),(30,GAS),(37,(.50,.46,.26,14,-14)),(43,(.80,.50,.02,22,-2)),(49,(1.04,ANK,-.30,24,0)),(60,(1.06,ANK,-.32,12,2)),(66,(1.38,.21,-.60,-24,14)),(73,(1.66,ANK,-.86,-54,0)),(88,(1.60,ANK,-.90,-80,0)),(103,(1.52,ANK,-.90,-60,0)),(108,(1.44,.16,-.86,-20,8)),(112,(1.41,ANK,-.81,-2,0)),(114,(1.41,ANK,-.81,-2,0))),     door=F((0,(0,)),(12,(0,)),(22,(48,)),(28,(OPEN,)),(62,(OPEN,)),(75,(50,)),(88,(0,)),(96,(0,))),
     handL=[(0,W10),(11,('in',)),(22,('in',)),(34,('body',(.34,.20,.30)),.02),(48,('body',(.32,.12,.22))),(60,HANGL),(68,HANGL),(76,('push',)),(88,('push',)),(98,HANGL)],
     handR=[(0,W2),(24,('wheel',46)),(36,('wheel',20)),(46,('roof',),.03),(54,('roof',)),(66,HANGR),(96,HANGR)])
def lean():
    """aiming the bow: up onto the door sill, upper body out of the window, legs stay inside; the last pose is held while he aims"""
    F=lambda *r:[(t,v) for t,v in r]
    return clip('Car_Lean',22,
     hip=F((0,SIT['hip']),(8,(.50,.70,-.15)),(16,(.75,1.03,-.14)),(22,(.79,1.05,-.14))),
     hipr=F((0,SIT['hipr']),(8,(-14,-4,-12)),(16,(-34,2,-17)),(22,(-36,2,-15))),
     sp1=F((0,SIT['sp1']),(8,(4,14,-14)),(16,(14,8,-6)),(22,(18,3,-4))),
     sp2=F((0,SIT['sp2']),(8,(4,12,-12)),(16,(14,6,-4)),(22,(18,2,-2))),
     head=F((0,SIT['head']),(8,(6,14,-6)),(16,(2,4,4)),(22,(0,0,6))),
     footL=F((0,REST_L),(22,(.47,.46,.30,-14,-20))),footR=F((0,GAS),(22,(.30,.45,.28,-8,-18))),
     handL=[(0,W10),(14,('body',(.30,.42,.34)),.04),(22,('body',(.30,.44,.36)))],handR=[(0,W2),(14,('body',(-.26,.40,.26)),.04),(22,('body',(-.24,.42,.28)))])
if __name__=='__main__':
    C={'Car_Enter':enter(),'Car_Lean':lean(),'Car_Drive':drive('Car_Drive',90,[(0,(0,))]),'Car_Turn':drive('Car_Turn',90,[(0,(-60,)),(45,(0,)),(90,(60,))],False,sp1=[(0,(4,8,3)),(45,SIT['sp1']),(90,(-4,8,-3))],head=[(0,(16,8,0)),(45,SIT['head']),(90,(-16,8,0))]),'Car_Back':drive('Car_Back',90,[(0,(0,))],sp2=[(0,(-14,6,0))],head=[(0,(-48,6,0))]),'Car_Left':drive('Car_Left',90,[(0,(-60,))],sp1=[(0,(4,8,3))],head=[(0,(16,8,0))]),'Car_Right':drive('Car_Right',90,[(0,(60,))],sp1=[(0,(-4,8,-3))],head=[(0,(-16,8,0))]),'Car_Exit':leave()}
    D={'names':A(NAMES),'par':A(PAR),'rest':REST,'seat':SEAT,'hinge':HINGE,'wheel':WHEEL,'axis':AXIS}
    D['root/Car_Exit']=OUT
    for n,(W,d,s) in C.items(): D['W/'+n]=W; D['door/'+n]=A(d); D['steer/'+n]=A(s)
    np.savez_compressed(H/'data/motions.npz',**D)
