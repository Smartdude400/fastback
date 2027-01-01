"""the arrangement of the blocks, from plan.py: list of (block, (x,y,z), quarter turns or (rx,ry,rz)). Used once, to make room.blend"""
from plan import *
import random,math
DEEP=-40
def layout():
    R=random.Random(11); L=[]; put=lambda n,x,y,z,t=0: L.append((n,(float(x),float(y),float(z)),t)); q=lambda: R.randrange(4)
    floor={}
    for n,(x0,x1,z0,z1,h) in FLOORS.items():
        for x in range(x0,x1+1,4):
            for z in range(z0,z1+1,4): floor[x,z]=(h,n)
    road={**{c:0 for c in ROAD0},**{c:2 for c in ROAD2},**{c:4 for c in ROAD4}}
    def stack(x,z,top,down,plain='Center_01'):
        """a pillar from its cap down into the deep"""
        y=top
        while y>down: k=12 if y-12>=down else 6; put(f'Box4x4x{k}{"Center_01" if k==12 else plain}',x,y-k,z,q()); y-=k
    def wall(x,z,top,foot=None,door=None,clay=False):
        """a wall pillar from the deep up to its cap; foot: height of the floor in front; door: (from, to) stays open"""
        cap=(2,4,6)[R.randrange(3)]; y=top-cap; put(f'Box4x4x{cap}Top_01',x,y,z,q()); lo=door[1] if door else DEEP
        def fill(a,b):
            y=b
            while y>a+1e-6:
                k=next((k for k in(12,6,4,2) if k<=y-a+1e-6),None)
                if k is None: break
                put('Box4x4x6Center_02' if clay and k>=6 and y-6>=a else f'Box4x4x{k}Center_01',x,y-(6 if clay and k>=6 else k),z,q()); y-=6 if clay and k>=6 else k
        fill(lo,y)
        if door: fill(DEEP,door[0])
    # ---- floors
    near=lambda x,z,h: [(a,b) for a,b in((0,4),(4,0),(0,-4),(-4,0)) if (floor.get((x+a,z+b),(None,))[0]!=h)]
    free={c for c,(h,n) in floor.items()}; edge={c for c in free if near(*c,floor[c][0])}
    for c in edge: h=floor[c][0]; k=(2,4)[R.randrange(2)]; put(f'Box4x4x{k}Top_01',c[0],h-k,c[1],q()); stack(*c,h-k,DEEP+R.choice((0,6,12)))
    free-=edge
    for x,z in sorted(free):
        h=floor[x,z][0]
        if all((x+a,z+b) in free and floor[x+a,z+b][0]==h for a in(0,4) for b in(0,4)): put('BoxCover8x8_01',x+2,h,z+2,q()); free-={(x+a,z+b) for a in(0,4) for b in(0,4)}
    for x,z in sorted(free): put('BoxCover4x4_01',x,floor[x,z][0],z,q())
    # ---- roads: a slab with the carpet on it
    for i,((x,z),h) in enumerate(road.items()):
        put('Box4x4x2Top_01',x,h-2,z); along=1 if z==-64 else 0; put('Road4x4_01',x,h,z,along)
        if i%4==1 and z not in(56,12,-32,40): [put('Box2x2x6Center_01',x,h-2-6*k,z) for k in range(1,7)]
    for (x,z),h,yaw in SLOPES: put('Slope4x4x2_01',x,h,z,{0:0,1:3,2:2,3:1}[yaw]); put('Box4x4x2Top_01',x,h-2,z)
    for x,z0,z1,h in BEAMS:                                     # 2 m and 1 m blocks side by side: 3 m wide
        for z in range(z0+1,z1,2): put('Box2x2x2Top_01',x-.5,h-2,z); put('Box1x1x4Top_01',x+1,h-4,z-.5); put('Box1x1x4Top_01',x+1,h-4,z+.5)
        for z in range(z0+3,z1,10): [put('Box2x2x6Center_01',x-.5,h-2-6*k,z) for k in range(1,7)]
    # ---- carpets
    for z in(72,68,64,60): put('Road4x4_01',8,0,z)
    put('RoadEnd4x4_01',8,0,76); put('RoadEnd4x4_01',-10,4,70.5,2)
    for x,z in((-12,44),): put('RoadEnd4x4_01',x,4,z,2)
    # ---- the long walls: right of the right lane, between the lanes, left of the left lane
    for z in range(92,-77,-4):
        k=(92-z)//4; wall(20,z,R.choice((20,22,24,26)),clay=k%7==3); wall(-20,z,R.choice((20,22,24,26)),clay=k%7==5)
        if z==-64: wall(0,z,18,door=(0,8)); continue            # the way through to the other lane, with the slope in it
        wall(0,z,R.choice((18,20,22)),clay=k%7==1)
    for x in(4,8,12,16,-4,-8,-12,-16): wall(x,92,R.choice((18,20,22)),clay=x in(4,16)); wall(x,-76,R.choice((18,20,22,24)),clay=x in(-8,12))
    # ---- walls across with the doors
    for z,lane,door,h in DOORS:
        for i in range(4):
            x=lane*(4+4*i); wall(x,z,(16,18,20,18)[i] if z!=12 else (14,18,20,16)[i],door=(h-2,h+6) if x==door else None)
        for s in(0,2):                                          # eye sign above the door, on both sides
            put('WallMarkC_02',door,h+7.2,z+(2.02 if s==0 else -2.02),s)
    z,lane,cells,h=WINDOW
    for i in range(4):
        x=lane*(4+4*i); wall(x,z,(18,20,20,16)[i],door=(h-2,h+12) if x in cells else None)
    # feet of the walls where there is a floor
    def foot(x,z,y,t): put('Box4x4Wainscot_01',x,y,z,t)
    for z in range(88,59,-4): foot(20,z,0,3); foot(0,z,0,1)
    for z in range(88,43,-4): foot(0,z,4,3); foot(-20,z,4,1)
    for x in(4,8,12,16): foot(x,92,0,2)
    for x in(-4,-8,-12,-16): foot(x,92,4,2)
    for x in(4,12,16): foot(x,56,0,0)
    for x in(-4,-8,-16): foot(x,40,4,0)
    # ---- the low ceiling of the arrival room, 7 m above the floor: the rune stand hangs from it, like in the game's own shrines
    for x in(4,8,12,16):
        for z in(60,64,68,72):
            put('Box4x4x4Center_01',x,7,z,q()); put('Box4x4x1Top_01',x,11,z,q())
    put('WallMarkC_01',8,7.15,74.02); put('WallMarkB_06',12.6,9.3,74.02); put('WallMarkB_07',4.2,8.9,74.02)
    # ---- above the lift and above the monk: the game's own pillars up to the ceiling
    lx,ly,lz=LIFT; [put(n,lx,ly+y,lz,t) for n,y,t in(('CeilingPillarA_01',5.5,0),('CeilingPillarA_03',14.5,0),('CeilingPillarA_03Short',22.5,0),('CeilingPillarA_02',25.,0))]
    sx,sy,sz=STAGE; put('GoalSystemCenter_02',sx,20.5,sz); put('GoalSystemTop_01',sx,25.5,sz)
    # ---- the gate in front of the monk
    gx,gy,gz=GATE
    for s in(-1,1): put('Box2x2x6Under_01',gx+s*7,gy,gz); put('Box2x2x2Center_01',gx+s*7,gy+6,gz)
    for x in(-16,-12,-8,-4): put('Box4x4x2Center_01',x,gy+4+4,gz); put('Box4x4x4Top_01',x,gy+10,gz)
    for x in(-14,-10,-6): put('Box4x4x4Center_01',x,gy+4,gz)
    put('WallMarkC_01',gx,gy+8.6,gz-2.02,2)
    # ---- stars, never evenly
    for n,x,y,z,t in(('WallMarkB_02',17.97,4,46,(0,-math.pi/2,0)),('WallMarkB_06',2.03,5,40,(0,math.pi/2,0)),('WallMarkB_03',2.03,3,26,(0,math.pi/2,0)),('WallMarkB_07',17.97,7,2,(0,-math.pi/2,0)),('WallMarkB_01',2.03,2,-20,(0,math.pi/2,0)),
      ('WallMarkB_05',17.97,3,-50,(0,-math.pi/2,0)),('WallMarkB_06',10,7,-73.97,0),('WallMarkB_02',-15,6,-73.97,0),('WallMarkB_03',-2.03,7,-50,(0,-math.pi/2,0)),('WallMarkB_07',-17.97,9,-14,(0,math.pi/2,0)),('WallMarkB_01',-17.97,5,10,(0,math.pi/2,0)),('WallMarkB_06',-2.03,8,28,(0,-math.pi/2,0)),
      ('WallMarkB_02',-17.97,7,54,(0,math.pi/2,0)),('WallMarkB_03',-2.03,7,74,(0,-math.pi/2,0)),('WallMarkB_06',15.5,4.2,58.03,0)): put(n,x,y,z,t)
    L.append(('BaseRoom60x180x20_B_01',(0.,0.,0.),0)); return L
if __name__=='__main__':
    import collections; from parts_lib import PART; L=layout(); print(len(L),collections.Counter(l[0] for l in L).most_common(12)); print('unknown',{l[0] for l in L}-set(PART)); print('triangles before hiding',sum(len(PART[l[0]]['p']) for l in L if l[0] in PART))
