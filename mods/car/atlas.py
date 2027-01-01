"""data/tex -> textures/Car_*.png (1024 x 1024): one shared sheet. TILE = where each picture sits (x,y,size), SWATCH = plain colours"""
import numpy as np; from pathlib import Path; H=Path(__file__).resolve().parent; T=H/'data/tex'; S=1024
TILE={'InteriorA':(0,0,512,512),'Wheel1A':(512,0,512,512),'LightA':(0,512,512,512),'Coloured':(512,512,256,256)}
FILE={'InteriorA':'back_1968InteriorA_Material1','Wheel1A':'68_Wheel1A_3D_3DWhe_f0ea95f1','LightA':'astback_1968LightA_Material1','Coloured':'tback_1968Coloured_Material1'}
# name: colour, metal/shine strength 0..255, sits at
SWATCH={'Paint':((52,60,68),110),'Black':((14,14,15),0),'Dark':((28,28,30),0),'Caliper':((22,22,24),150),'Plate':((214,214,208),60),'Grille':((24,24,26),90)}
AT={n:(784+80*(i%3),528+80*(i//3)) for i,n in enumerate(SWATCH)}
SHINE={'InteriorA':0,'Wheel1A':90,'LightA':90,'Coloured':25}
if __name__=='__main__':
    from PIL import Image
    alb=np.full((S,S,3),20,np.uint8); nrm=np.zeros((S,S,3),np.uint8); nrm[:]=(128,128,255); spm=np.zeros((S,S,2),np.uint8); emm=np.zeros((S,S,3),np.uint8)
    for n,(x,y,w,h) in TILE.items():
        im=Image.open(T/f'{FILE[n]}_a.png').convert('RGBA').resize((w,h),Image.LANCZOS); a=np.asarray(im,float); base=np.array([38,38,40.]); k=a[...,3:]/255; alb[y:y+h,x:x+w]=(a[...,:3]*k+base*(1-k)).round(); spm[y:y+h,x:x+w,0]=SHINE[n]
        for s,D in(('n',nrm),('e',emm)):
            f=T/f'{FILE[n]}_{s}.png'
            if f.exists(): D[y:y+h,x:x+w]=np.asarray(Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS))*(.35 if s=='e' else 1.)
    for n,(c,s) in SWATCH.items(): x,y=AT[n]; alb[y-8:y+72,x-8:x+72]=c; spm[y-8:y+72,x-8:x+72,0]=s
    for n,a in(('Alb',alb),('Nrm',nrm),('Emm',emm)): Image.fromarray(a).save(H/f'textures/Car_{n}.png')
    Image.fromarray(spm[...,0]).save(H/'textures/Car_Spm.png'); print('atlas ok')
