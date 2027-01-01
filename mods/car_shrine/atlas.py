"""the forecourt's picture (textures/Apron_*.png), made from a paving picture of the game's own shrines: from your copy of the game, private"""
import sys; from pathlib import Path; H=Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent.parent/'modkit/lib')); import files,bntx,numpy as np; from PIL import Image
D='Pack/Dungeon047.pack//Model/DgnMrgPrt_Dungeon047.Tex.sbfres'
def apron():
    """the forecourt outside: old paving, moss in the joints, grass towards the edge of the slopes (right half, lower part)"""
    b=files.get(D); T=bntx.read(b,b.index(b'BNTX')); g=lambda q:Image.fromarray(bntx.picture(b,T[f'Wall_BoxPartsTileRoad_A_{q}'])).convert('RGB').resize((512,512),Image.LANCZOS); a,n=(Image.new('RGB',(1024,1024)) for _ in(0,1)); rng=np.random.default_rng(3)
    for x in(0,512):
        for y in(0,512): a.paste(g('Alb'),(x,y)); n.paste(g('Nrm'),(x,y))
    q=np.asarray(a).astype(float)*1.12+8; o=np.asarray(Image.fromarray((rng.random((24,24))*255).astype('u1')).resize((1024,1024),Image.BICUBIC)).astype(float)[...,None]/255; e=np.zeros((1024,1024,1)); e[512:,512:]=np.linspace(0,.8,512)[:,None,None]; m=np.maximum(((o-.55)*1.6).clip(0,.55)*.7,e); q=q*(1-m)+np.array([86,98,44])*m*(.8+.4*o)
    Image.fromarray(q.clip(0,255).astype('u1')).save(H/'textures/Apron_Alb.png'); n.save(H/'textures/Apron_Nrm.png')
if __name__=='__main__': apron()
