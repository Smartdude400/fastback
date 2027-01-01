"""strip_shapes.png -> speed_strip.png: the game's lit look: soft black shadow, blue (or orange) light around, the shape itself on top; the plate becomes see-through black"""
import numpy as np; from PIL import Image,ImageFilter; from pathlib import Path; H=Path(__file__).resolve().parent
a=np.asarray(Image.open(H/'strip_shapes.png').convert('RGBA'),float)/255; out=np.zeros_like(a); out[:48,:,3]=a[:48,:,3]*200/255          # the plate
def over(d,rgb,al): A=al+d[...,3]*(1-al); c=np.where(A[...,None]>0,(np.array(rgb)*al[...,None]+d[...,:3]*(d[...,3]*(1-al))[...,None])/np.maximum(A,1e-6)[...,None],0); return np.dstack([c,A])
for i in range(24):                  # every bar in its own cell, so that no light reaches the neighbour
    x,y=28*(i%18),56+44*(i//18); c=a[y:y+44,x:x+28]; al=c[...,3]; b=lambda r,k:np.clip(np.asarray(Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),float)/255*k,0,1); d=np.zeros((44,28,4)); d=over(d,(0,0,0),b(2.6,.9)*.7); d=over(d,(0,.565,1) if i<18 else (1,.36,0),b(3.,1.7)*.8); d=over(d,c[al>.9][0,:3],al); e=np.ones((44,28)); 
    for k in range(3): e[k,:]*=k/3; e[-1-k,:]*=k/3; e[:,k]*=k/3; e[:,-1-k]*=k/3
    d[...,3]*=e; out[y:y+44,x:x+28]=d
Image.fromarray((out*255).round().astype(np.uint8)).save(H/'speed_strip.png'); print('speed_strip.png ok')
