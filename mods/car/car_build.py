"""car_original.blend -> car.blend: the version for the game. One collection per moving part. blender -b car_original.blend -P car_build.py"""
import bpy,bmesh,sys,numpy as np; from pathlib import Path; from mathutils import Vector as V; H=Path(bpy.data.filepath).parent; sys.path.insert(0,str(H)); import atlas; S=bpy.context.scene
DROP=('Engine','WindowInside','Window_Geo','Grille8','Grille6','CallipersCallipe_189e056')
# triangles to keep per source part
KEEP={'Paint':10500,'Interior_Geo':8000,'Coloured':3600,'Light':900,'SeatBelt':500,'InteriorTill':300,'Grille5':420,'Grille4':260,'Wheel1A':1500,'Caliper':160,'Callipers':120}
DOOR=[(-.593,.853),(-.624,.72),(-.622,.66),(-.608,.5),(-.582,.32),(.554,.345),(.571,.46),(.615,.72),(.638,.888),(.62,.97),(-.45,.97),(-.56,.93)]       # y,z along the gap lines
def inside(y,z):
    r=False; n=len(DOOR)
    for i in range(n):
        (a,b),(c,d)=DOOR[i],DOOR[(i+1)%n]
        if (b>z)!=(d>z) and y<(c-a)*(z-b)/(d-b)+a: r=not r
    return r
HUB=dict(wheel_fl=V((.715,-1.405,.325)),wheel_fr=V((-.715,-1.405,.325)),wheel_rl=V((.67,1.31,.355)),wheel_rr=V((-.67,1.31,.355))); part={}
def kind(o):
    m=o.data.materials[0].name
    for k in('Wheel1A','LightA','InteriorA_','Coloured'):
        if k in m: return {'InteriorA_':'InteriorA'}.get(k,k)
    if 'Paint' in m: return 'Paint'
    if 'Caliper_Color' in m or 'Callipers' in m: return 'Caliper'
    if 'ManufacturerPlate' in m: return 'Plate'
    if 'InteriorTill' in m: return 'Dark'
    if 'Grille1' in m or 'Grille2' in m: return 'Grille'
    return 'Black'
def pieces(bm):
    """loose pieces; corners at the same place count as joined"""
    key={}; par={}
    def f(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for v in bm.verts: k=tuple(round(c*5000) for c in v.co); key[v.index]=k; par.setdefault(k,k)
    for e in bm.edges: a,b=(f(key[v.index]) for v in e.verts); par[a]=b
    R={}
    for fc in bm.faces: R.setdefault(f(key[fc.verts[0].index]),[]).append(fc)
    return list(R.values())
def span(F): P=[v.co for f in F for v in f.verts]; return [min(p[i] for p in P) for i in range(3)],[max(p[i] for p in P) for i in range(3)]
for o in [o for o in bpy.data.objects if o.type=='MESH']:
    if any(k in o.name or k in o.data.materials[0].name for k in DROP): bpy.data.objects.remove(o); continue
    k=kind(o); me=o.data; bm=bmesh.new(); bm.from_mesh(me); bm.verts.index_update(); uv=bm.loops.layers.uv.active or bm.loops.layers.uv.new('u')
    for f in bm.faces:                                        # onto the shared sheet
        if k in atlas.TILE:
            x,y,w,h=atlas.TILE[k]; c=sum((l[uv].uv for l in f.loops),V((0,0)))/len(f.loops); du,dv=(np.floor(c.x),np.floor(c.y))
            for l in f.loops: u=min(max(l[uv].uv.x-du,.002),.998); v=min(max(l[uv].uv.y-dv,.002),.998); l[uv].uv=((x+u*w)/1024,1-(y+(1-v)*h)/1024)
        else:
            x,y=atlas.AT[k]
            n=[abs(q) for q in f.normal]; i,j=((1,2),(0,2),(0,1))[n.index(max(n))]             # spread flat over the patch: the light needs a direction on every surface
            for l in f.loops: l[uv].uv=((x+32+l.vert.co[i]*10)/1024,1-(y+32-l.vert.co[j]*10)/1024)
    if k in('InteriorA','Black','Coloured','Dark'):               # slice along the gap lines, so that no triangle belongs to both the door and the body
        for i in range(len(DOOR)):
            (y0,z0),(y1,z1)=DOOR[i],DOOR[(i+1)%len(DOOR)]; no=V((0,z1-z0,y0-y1)).normalized()
            F=[f for f in bm.faces if (lambda P:max(p.x for p in P)>.60 and min(p.y for p in P)<max(y0,y1)+.02 and max(p.y for p in P)>min(y0,y1)-.02 and min(p.z for p in P)<max(z0,z1)+.02 and max(p.z for p in P)>min(z0,z1)-.02)([v.co for v in f.verts])]
            if F: bmesh.ops.bisect_plane(bm,geom=list({e for f in F for e in f.edges}|{v for f in F for v in f.verts}|set(F)),dist=1e-5,plane_co=V((0,y0,z0)),plane_no=no)
        bm.verts.index_update(); bm.faces.index_update()
    layer=bm.faces.layers.int.new('part'); G=['body','door','steer','wheel_fl','wheel_fr','wheel_rl','wheel_rr']
    if k=='Wheel1A':
        lo,hi=span(bm.faces); q=min(HUB,key=lambda n:(HUB[n]-V([(a+b)/2 for a,b in zip(lo,hi)])).length)
        for f in bm.faces: f[layer]=G.index(q)
    else:
        for F in pieces(bm):
            lo,hi=span(F)
            if k=='InteriorA' and lo[0]>.16 and hi[0]<.57 and lo[1]>-.40 and hi[1]<-.155 and lo[2]>.66 and hi[2]<1.0 and hi[2]-lo[2]>.02:
                for f in F: f[layer]=2
            elif lo[0]>.55 and k!='Paint' and lo[1]>-.60 and hi[1]<.66 and hi[2]<1.0 and lo[2]>.33 and hi[0]>.64 and k!='Caliper':
                for f in F: f[layer]=1
            else:
                for f in F:
                    c=f.calc_center_median()
                    if c.x>(.68 if k=='Paint' else .625) and k in('Paint','InteriorA') and inside(c.y,c.z): f[layer]=1
    seen=[]
    for i,g in enumerate(G):
        if not any(f[layer]==i for f in bm.faces): continue
        b2=bm.copy(); l2=b2.faces.layers.int['part']; bmesh.ops.delete(b2,geom=[f for f in b2.faces if f[l2]!=i],context='FACES'); m2=bpy.data.meshes.new(f'{g}_{k}'); b2.to_mesh(m2); b2.free(); seen.append((g,m2,len(m2.polygons)))
    tot=sum(n for _,_,n in seen); keep=next((v for q,v in KEEP.items() if q in o.name or q in me.materials[0].name),10**6)
    for g,m2,n in seen:
        c=bpy.data.collections.get(g) or bpy.data.collections.new(g)
        if c.name not in S.collection.children: S.collection.children.link(c)
        q=bpy.data.objects.new(m2.name,m2); c.objects.link(q); r=min(1,keep/tot)
        if r<1:
            w=q.modifiers.new('weld','WELD'); w.merge_threshold=.0002; d=q.modifiers.new('less','DECIMATE'); d.ratio=r; d.use_collapse_triangulate=True
            hi=bpy.data.objects.new(m2.name+'_hi',m2.copy()); hi.data.polygons.foreach_set('use_smooth',[True]*len(hi.data.polygons)); src=bpy.data.collections.get('SRC') or bpy.data.collections.new('SRC')
            if src.name not in S.collection.children: S.collection.children.link(src)
            src.objects.link(hi); t=q.modifiers.new('shade','DATA_TRANSFER'); t.object=hi; t.use_loop_data=True; t.data_types_loops={'CUSTOM_NORMAL'}; t.loop_mapping='POLYINTERP_NEAREST'      # the light of the detailed car
    bm.free(); bpy.data.objects.remove(o)
mt=bpy.data.materials.new('Car'); mt.use_nodes=True; nt=mt.node_tree; b=nt.nodes['Principled BSDF']
def img(n,data=False): x=nt.nodes.new('ShaderNodeTexImage'); x.image=bpy.data.images.load(str(H/f'textures/Car_{n}.png')); x.image.colorspace_settings.name='Non-Color' if data else 'sRGB'; return x
nt.links.new(img('Alb').outputs[0],b.inputs['Base Color']); nt.links.new(img('Emm').outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1; mm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(img('Nrm',True).outputs[0],mm.inputs['Color']); nt.links.new(mm.outputs[0],b.inputs['Normal']); b.inputs['Metallic'].default_value=.35; b.inputs['Roughness'].default_value=.35
dg=bpy.context.evaluated_depsgraph_get(); tot=0
for c in list(S.collection.children):
    if c.name=='SRC': continue
    if not c.objects: bpy.data.collections.remove(c); continue
    n=0
    for o in list(c.objects):
        m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=m; m.materials.clear(); m.materials.append(mt)
        m.polygons.foreach_set('use_smooth',[True]*len(m.polygons)); 
        if not m.has_custom_normals: m.set_sharp_from_angle(angle=.7)
        n+=len(m.polygons)
    P=[v.co for o in c.objects for v in o.data.vertices]; print('PART',c.name,n,[round(min(p[i] for p in P),2) for i in range(3)],[round(max(p[i] for p in P),2) for i in range(3)]); tot+=n

for o in list(bpy.data.collections['SRC'].objects): bpy.data.objects.remove(o)
bpy.data.collections.remove(bpy.data.collections['SRC']); print('TOTAL',tot); bpy.ops.wm.save_as_mainfile(filepath=str(H/'car.blend'))
