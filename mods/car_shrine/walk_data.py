"""what walk.py needs: the finished triangles and where to stand"""
import json,numpy as np; from assemble import *; import plan
L=read('data/room.json'); O=room(L); V=[]
add=lambda n,a,b=None: V.append({'name':n,'at':a,**({'look':b} if b else {})})
for n,a,b in [('start_front',(8,1.9,81),(8,1.6,60)),('start_back',(8,1.9,76),(8,2.4,92)),('start_back_left',(13,1.9,78),(2,3,92)),('start_back_right',(4,1.9,78),(18,3,92)),('start_up',(8,1.7,77),(8,9,84)),('start_rune',(8,1.9,74),(15,2.5,67)),('start_left',(16,1.9,76),(2,4,66)),('start_right',(5,1.9,76),(18,4,68)),('start_ceiling',(10,1.7,75),(9,7.5,64))]: add(n,a,b)
W=plan.WAY
for i in range(len(W)-1):
    a,b=np.array(W[i],float),np.array(W[i+1],float); d=b-a; l=np.linalg.norm(d); d/=l
    for k in range(0,max(1,int(l//11))+0 or 1): p=a+d*min(l,k*11+1); q=p+d*10; add(f'way{i}_{k}',(p+[0,1.9,0]).tolist(),(q+[0,1.2,0]).tolist()); add(f'way{i}_{k}_back',(p+[0,1.9,0]).tolist(),(p-d*10+[0,1.5,0]).tolist())
for n,a,b in [('goal',(-10,5.9,46),(-10,6,70)),('goal_left',(-6,5.9,52),(-18,6,46)),('goal_right',(-14,5.9,52),(-2,6,46)),('monk_left',(-6,5.9,66),(-18,7,84)),('monk_right',(-14,5.9,66),(-2,7,84)),('monk_back',(-10,5.9,74),(-10,6,56))]: add(n,a,b)
np.savez('data/walk.npz',p=O['p'].astype('f4'),uv=O['uv'].astype('f4'),m=O['m'],kind=(O['i']<0).astype(int),views=json.dumps(V)); print(len(V),'places')
