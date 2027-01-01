"""Makes spawner_ui.blend: the artwork of the menu. One unit = one pixel of the picture (512 x 256). blender -b --factory-startup -P ui_build.py   (overwrites hand edits)"""
import bpy,math; from pathlib import Path; H=Path(__file__).resolve().parent; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; lin=lambda c:tuple(((v/255+.055)/1.055)**2.4 if v>10 else v/255/12.92 for v in c)
def mat(n,c,a=1.):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*lin(c),1); x=t.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=a; t.links.new(t.nodes.new('ShaderNodeBsdfTransparent').outputs[0],x.inputs[1]); t.links.new(e.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'; return m
CREAM=(255,252,198); dark=mat('Plate',(8,10,8),.74); line=mat('Line',CREAM,.42); strong=mat('Mark',CREAM,.95); glow=mat('Row',(0,120,205),.55); rowline=mat('RowLine',(150,222,255),.95)
def coll(n): c=bpy.data.collections.new(n); S.collection.children.link(c); return c
def shape(c,n,polys,m,z=0):
    V=[];F=[]
    for p in polys: F.append(range(len(V),len(V)+len(p))); V+=[(x,256-y,z) for x,y in p]
    me=bpy.data.meshes.new(n); me.from_pydata(V,[],F); me.materials.append(m); o=bpy.data.objects.new(n,me); c.objects.link(o); return o
def rnd(x0,y0,x1,y1,r,k=8): return [(cx+r*math.cos(a),cy-r*math.sin(a)) for cx,cy,s in((x1-r,y0+r,0),(x0+r,y0+r,1),(x0+r,y1-r,2),(x1-r,y1-r,3)) for a in(math.pi/2*(s+i/k) for i in range(k+1))]
q=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; dia=lambda x,y,r:[(x,y-r),(x+r,y),(x,y+r),(x-r,y)]
def ring(x,y,r,w): return [[(x,y-r),(x+r,y),(x+r-w,y),(x,y-r+w)],[(x+r,y),(x,y+r),(x,y+r-w),(x+r-w,y)],[(x,y+r),(x-r,y),(x-r+w,y),(x,y+r-w)],[(x-r,y),(x,y-r),(x,y-r+w),(x-r+w,y)]]
# the plate, cut in three: top 0-72, middle 72-88 (stretched), bottom 88-160
c=coll('1 Plate'); shape(c,'Plate',[rnd(2,2,318,158,7)],dark)
br=[]; L=26
for x,s in((9,1),(311,-1)):
    for y,t in((9,1),(151,-1)): br+=[q(min(x,x+s*L),min(y,y+t*1.6),max(x,x+s*L),max(y,y+t*1.6)),q(min(x,x+s*1.6),min(y,y+t*L),max(x,x+s*1.6),max(y,y+t*L))]
shape(c,'Corners',br,line,1)
shape(c,'Line_top',[q(24,60,146,61.4),q(174,60,296,61.4)],line,1); shape(c,'Line_low',[q(24,98,296,99.2)],line,1)
shape(c,'Diamond',[dia(160,60.7,3)]+ring(160,60.7,9,1.8),strong,2); shape(c,'Dots',[dia(x,60.7,2.2) for x in(24,296)],strong,2)
# the chosen row
c=coll('2 Row'); shape(c,'Row',[rnd(328,4,508,34,4)],glow); a,b=rnd(328,4,508,34,4),rnd(329.6,5.6,506.4,32.4,2.6); n=len(a); shape(c,'Row_line',[[a[i],a[(i+1)%n],b[(i+1)%n],b[i]] for i in range(n)],rowline,1)
# marks: arrows left and right
c=coll('3 Marks'); shape(c,'Left',[[(350,44),(350,64),(334,54)]],strong); shape(c,'Right',[[(364,44),(380,54),(364,64)]],strong)
cam=bpy.data.cameras.new('Camera'); cam.type='ORTHO'; cam.ortho_scale=512; o=bpy.data.objects.new('Camera',cam); o.location=(256,128,100); cam.clip_end=500; S.collection.objects.link(o); S.camera=o
r=S.render; r.engine='BLENDER_EEVEE'; r.resolution_x,r.resolution_y=512,256; r.film_transparent=True; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; S.view_settings.view_transform='Standard'; S.eevee.taa_render_samples=64; r.filepath='//spawner_ui.png'
bpy.ops.wm.save_as_mainfile(filepath=str(H/'spawner_ui.blend')); bpy.ops.render.render(write_still=True)
