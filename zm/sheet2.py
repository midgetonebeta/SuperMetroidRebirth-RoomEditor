import glob,sys
from PIL import Image,ImageDraw
F=sorted(sum((glob.glob(a) for a in sys.argv[2:]),[])); F=[f.replace('\\','/') for f in F]; C=13; o=Image.new('RGB',(C*146,((len(F)+C-1)//C)*160),(70,0,70)); d=ImageDraw.Draw(o)
for i,f in enumerate(F):
    im=Image.open(f).convert('RGBA'); im.thumbnail((144,144)); x,y=i%C*146,i//C*160; o.paste(im,(x,y+12),im); d.text((x,y),'/'.join(f.split('/')[-2:])[-24:-4],fill='white')
o.save(sys.argv[1]); print(len(F),o.size)
