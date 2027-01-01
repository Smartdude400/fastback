"""textures/rune.png: the Fastback from the side as a rune sign, drawn from the real car model; then coloured like the game's own rune pictures"""
import numpy as np; from pathlib import Path; from PIL import Image,ImageDraw,ImageFilter; H=Path(__file__).resolve().parent
Z=np.load(H.parent/'car/data/car.npz'); S=1400; k=S*.9/4.8; X=lambda z:S/2+z*k; Y=lambda y:S*.62-(y-.55)*k
body=Image.new('L',(S,S)); d=ImageDraw.Draw(body)
for p in('body','door'):
    P,I=Z[f'{p}/0/p'],Z[f'{p}/0/i']
    for t in I: d.polygon([(X(-P[i][2]),Y(P[i][1])) for i in t],fill=255)
body=body.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9)); d=ImageDraw.Draw(body)
out=np.asarray(body); print('car rows',np.where(out.any(1))[0][[0,-1]],'cols',np.where(out.any(0))[0][[0,-1]])
for z in(1.405,-1.31): c=(X(-z),Y(.34)); d.ellipse((c[0]-.43*k,c[1]-.43*k,c[0]+.43*k,c[1]+.43*k),fill=0); d.ellipse((c[0]-.34*k,c[1]-.34*k,c[0]+.34*k,c[1]+.34*k),fill=255); d.ellipse((c[0]-.13*k,c[1]-.13*k,c[0]+.13*k,c[1]+.13*k),fill=0)
W=lambda L:d.polygon([(X(-z),Y(y)) for z,y in L],fill=0)
W([(.52,.93),(.10,1.21),(-.42,1.25),(-.42,.95)]); W([(-.52,.95),(-.52,1.24),(-.80,1.21),(-1.06,1.0)])
d.line([(X(-2.2),Y(.62)),(X(2.0),Y(.66))],fill=0,width=16)
a=body.resize((288,288),Image.LANCZOS); im=Image.new('RGBA',(288,288),(255,162,0,0)); im.putalpha(a); g=np.asarray(im).copy(); y=np.linspace(0,1,288)[:,None]; g[...,0]=255; g[...,1]=(205-70*y).clip(0,255); g[...,2]=40*(1-y); im=Image.fromarray(g); im=im.crop(im.getchannel('A').getbbox()); im=im.resize((im.width,int(im.height*1.22)),Image.LANCZOS); im.save(H/'textures/rune.png')          # a little taller, so that it reads well when small
q=Image.new('RGB',(320,320),(30,34,38)); q.paste(im,((320-im.width)//2,(320-im.height)//2),im); q.save(H/'pictures/rune_sign.png')
