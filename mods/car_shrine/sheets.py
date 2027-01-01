"""puts the walk pictures on sheets with their names -> pictures/walk_sheet_N.jpg"""
from PIL import Image,ImageDraw; from pathlib import Path
F=sorted(Path('pictures/walk').glob('*.png')); N=12
for k in range(0,len(F),N):
    W=Image.new('RGB',(1920,1440))
    for i,f in enumerate(F[k:k+N]): im=Image.open(f).convert('RGB').resize((640,360)); ImageDraw.Draw(im).text((8,8),f.stem,fill='yellow'); W.paste(im,(640*(i%3),360*(i//3)))
    W.save(f'pictures/walk_sheet_{k//N}.jpg',quality=88)
print(len(F))
