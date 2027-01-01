import bpy,numpy as np; from pathlib import Path; H=Path(bpy.data.filepath).parent; (H/'data/tex').mkdir(parents=True,exist_ok=True); done=set()
for o in bpy.data.objects:
    if o.type!='MESH': continue
    me=o.data; mt=me.materials[0]; n=len(me.loops); U=np.empty(n*2,np.float32)
    if me.uv_layers: me.uv_layers.active.data.foreach_get('uv',U)
    U=U.reshape(-1,2); b=next(x for x in mt.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    def tex(s):
        L=b.inputs[s].links
        if not L: return None
        q=[L[0].from_node]
        while q:
            x=q.pop()
            if x.type=='TEX_IMAGE': return x.image
            q+= [l.from_node for i in x.inputs for l in i.links]
    im=tex('Base Color'); nr=tex('Normal'); em=tex('Emission Color'); print('UV',o.name[:26],mt.name[-24:],len(me.uv_layers),'range',np.percentile(U,[0,2,98,100],axis=0).round(2).tolist(),'img',im and (im.name,tuple(im.size)),'nrm',nr and tuple(nr.size),'emi',em and tuple(em.size))
    for i,k in((im,'a'),(nr,'n'),(em,'e')):
        if i and (mt.name,k) not in done: done.add((mt.name,k)); i.filepath_raw=str(H/'data/tex'/f'{mt.name.replace(":","_")[-28:]}_{k}.png'); i.file_format='PNG'; i.save()
