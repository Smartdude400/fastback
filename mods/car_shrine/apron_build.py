"""blender -b -P apron_build.py     makes apron.blend: the stone forecourt of the shrine in Hyrule. x sideways, y (Blender: -z of the game) to the front; 0 = the land"""
import bpy,math,random; from pathlib import Path; from mathutils import Matrix,Vector; H=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; c1,c2=(bpy.data.collections.new(n) for n in('apron','collision')); [S.collection.children.link(c) for c in(c1,c2)]
B=lambda x,y,z:Vector((x,-z,y)); X,Z0,Z1,T,W,D=6.4,-3.4,13.2,.7,2.4,1.15          # half width, back, front, height, width of the slope, how far it goes down
m=bpy.data.materials.new('Apron'); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(str(H/'textures/Apron_Alb.png')); m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0])
cut=1.8; top=[(-X,Z0),(-X,Z1-cut),(-X+cut,Z1),(X-cut,Z1),(X,Z1-cut),(X,Z0)]; out=[(-X-W,Z0),(-X-W,Z1-cut+.7),(-X+cut-.7,Z1+W),(X-cut+.7,Z1+W),(X+W,Z1-cut+.7),(X+W,Z0)]
V=[];F=[];U=[]
def face(P,uv): i=len(V); V.extend(P); F.append(range(i,i+len(P))); U.extend(uv)
n,k=4,5
inside=lambda x,z:abs(x)<=X+.01 and z<=Z1+.01 and abs(x)+z<=X+Z1-cut+.01
for i in range(n):          # the top in tiles, corners cut off
    for j in range(k):
        x0,x1=-X+2*X*i/n,-X+2*X*(i+1)/n; z0,z1=Z0+(Z1-Z0)*j/k,Z0+(Z1-Z0)*(j+1)/k; P=[(x0,z1),(x1,z1),(x1,z0),(x0,z0)]
        if not inside(x0,z1): P=[(x0+cut,z1),(x1,z1),(x1,z0),(x0,z0),(x0,z1-cut)]
        if not inside(x1,z1): P=[(x0,z1),(x1-cut,z1),(x1,z1-cut),(x1,z0),(x0,z0)]
        face([B(x,T,z) for x,z in P],[(.02+.46*(x-x0)/(x1-x0),.98-.46*(z-z0)/(z1-z0)) for x,z in P])
for a in range(5):          # the slopes, a little uneven like old stone
    p,q,r,s=top[a],top[a+1],out[a+1],out[a]; L=math.dist(p,q); g=max(1,round(L/2.4)); mix=lambda u,v,f:(u[0]+(v[0]-u[0])*f,u[1]+(v[1]-u[1])*f)
    for i in range(g):
        A,E=i/g,(i+1)/g; P=[mix(s,r,A),mix(s,r,E),mix(p,q,E),mix(p,q,A)]; face([B(P[0][0],T-D,P[0][1]),B(P[1][0],T-D,P[1][1]),B(P[2][0],T,P[2][1]),B(P[3][0],T,P[3][1])],[(.52+.46*A*g%.46,.02),(.52+.46*min(1,(A*g%1)+1),.02),(.98,.48),(.52,.48)])
me=bpy.data.meshes.new('apron'); me.from_pydata(V,[],[list(f) for f in F]); u=me.uv_layers.new(name='UV'); [setattr(u.data[i],'uv',U[i]) for i in range(len(U))]; me.materials.append(m); me.validate(); o=bpy.data.objects.new('apron',me); c1.objects.link(o)
import bmesh; bm=bmesh.new(); bm.from_mesh(me); bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.z<0]; bm.to_mesh(me); bm.free()          # everything looks up
def box(n,c,s,rot=Matrix()): h=[v/2 for v in s]; q=bpy.data.meshes.new(n); q.from_pydata([(a*h[0],b*h[1],d*h[2]) for a in(-1,1) for b in(-1,1) for d in(-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); b=bpy.data.objects.new(n,q); b.matrix_world=Matrix.Translation(c)@rot; b.display_type='WIRE'; c2.objects.link(b)
box('top',B(0,T-.6,(Z0+Z1-cut)/2),(2*X,Z1-cut-Z0,1.2)); box('tip',B(0,T-.6,Z1-cut/2),(2*X-2*cut,cut,1.2)); an=math.atan2(D,W); ln=math.hypot(D,W); down=.3
for a in range(5):
    p,q,r,s=top[a],top[a+1],out[a+1],out[a]; mx,mz=(p[0]+q[0])/2,(p[1]+q[1])/2; ox,oz=(r[0]+s[0])/2,(r[1]+s[1])/2; d=Vector((ox-mx,-(oz-mz),0)); w=d.length; d.normalize(); fall=(d*w+Vector((0,0,-D))).normalized(); side=Vector((-d.y,d.x,0)); nn=side.cross(fall); nn=nn if nn.z>0 else -nn
    R=Matrix((side,fall,nn)).transposed().to_4x4(); R=R if R.determinant()>0 else Matrix((-side,fall,nn)).transposed().to_4x4(); c=(B(mx,T,mz)+B(ox,T-D,oz))/2-nn*down; box(f'slope{a}',c,(max(math.dist(p,q),math.dist(r,s)),math.hypot(w,D),2*down),R)
bpy.ops.wm.save_as_mainfile(filepath=str(H/'apron.blend')); print('faces',len(me.polygons))
