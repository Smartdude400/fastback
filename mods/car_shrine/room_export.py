"""blender -b room.blend -P room_export.py      room.blend -> data/room.json: name and place of every block (the names of the blocks say which one it is: Box4x4x2Top_01, Road4x4_01 ...)"""
import bpy,json; from pathlib import Path; from mathutils import Matrix
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1))); L=[]
for c in('hall','blocks'):
    for o in bpy.data.collections[c].objects:
        if o.type!='MESH' or o.hide_render: continue
        m=C.inverted()@o.matrix_world@C; s=m.to_scale(); assert max(abs(v-1) for v in s)<.001,f'{o.name}: blocks must not be stretched'; L.append((o.data.name.split('.')[0],[[round(m[i][j],5) for j in range(4)] for i in range(3)]))
Path(bpy.path.abspath('//data/room.json')).write_text(json.dumps(L)); print('exported',len(L),'blocks')
