"""Makes speed_strip.blend: the shapes of the speed display. blender -b --factory-startup -P strip_build.py   (overwrites hand edits). After changing the .blend by hand, render it to strip_shapes.png and run strip_glow.py.
The picture is 512 x 144 and becomes the free part of the spawner's screen picture. 1.6 pixels = one unit on the screen."""
import bpy; from math import cos,sin,pi; from pathlib import Path; H=Path(__file__).resolve().parent; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; lin=lambda c:tuple(((v/255+.055)/1.055)**2.4 if v>10 else v/255/12.92 for v in c)
def mat(n,c):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*lin(c),1); t.links.new(e.outputs[0],o.inputs[0]); return m
PLATE,BLUE,ORANGE=mat('Plate (made see-through later)',(0,0,0)),mat('Lit blue',(157,230,255)),mat('Lit orange',(255,186,104))
def coll(n): c=bpy.data.collections.new(n); S.collection.children.link(c); return c
def shape(c,n,p,m): me=bpy.data.meshes.new(n); me.from_pydata([(x,144-y,0) for x,y in p],[],[range(len(p))]); me.materials.append(m); o=bpy.data.objects.new(n,me); c.objects.link(o)
K=1.6; c=coll('1 Plate: left end, middle, right end'); r=14*K; y=24
shape(c,'Left end',[(330+r+r*cos(pi/2+pi*i/32),y+r*sin(pi/2+pi*i/32)) for i in range(33)]+[(358,y-r),(358,y+r)],PLATE); shape(c,'Middle',[(362,y-r),(378,y-r),(378,y+r),(362,y+r)],PLATE); shape(c,'Right end',[(390+r*cos(-pi/2+pi*i/32),y+r*sin(-pi/2+pi*i/32)) for i in range(33)]+[(386,y+r),(386,y-r)],PLATE)
c=coll('2 Bars: slow to fast')
for i in range(24):
    x0,y0=28*(i%18),56+44*(i//18); h=(5+13*(i/23)**1.3)*K; w=3*K; foot=y0+44-4.7*K; x=x0+14-(w+18*K*.18)/2; s=.18; shape(c,f'Bar {i+1:02d}',[(x,foot),(x+w,foot),(x+w+h*s,foot-h),(x+h*s,foot-h)],BLUE if i<18 else ORANGE)
cam=bpy.data.cameras.new('Camera'); cam.type='ORTHO'; cam.ortho_scale=512; o=bpy.data.objects.new('Camera',cam); o.location=(256,72,100); cam.clip_end=500; S.collection.objects.link(o); S.camera=o
r=S.render; r.engine='BLENDER_EEVEE'; r.resolution_x,r.resolution_y=512,144; r.film_transparent=True; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; S.view_settings.view_transform='Standard'; S.eevee.taa_render_samples=64; r.filepath='//strip_shapes.png'
bpy.ops.wm.save_as_mainfile(filepath=str(H/'speed_strip.blend')); bpy.ops.render.render(write_still=True)
