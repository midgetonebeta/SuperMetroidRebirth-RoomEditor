"""tiles of the original NES Metroid that sits inside Zero Mission (needs Antonio's own ROM) -> pulled/zero_mission/nes_metroid"""
import re,os
from zmrom import *
from PIL import Image
Z='R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/nes_metroid/'; os.makedirs(Z,exist_ok=True)
s=open(M+'nes_metroid/asm/data.s').read(); C=[(0,0,0,0),(216,40,0,255),(0,148,0,255),(252,152,56,255)]; n=t=0
for m in re.finditer(r'^_(08\w+):(.*?)(?=^_08|\Z)',s,re.S|re.M):
    f=re.findall(r'data/gfx/GFX_(\w+)',m[2])
    if not f: continue
    b=lz(int(m[1],16)-0x8000000); k=len(b)//16; o=Image.new('RGBA',(128,(k+15)//16*8)); px=o.load()
    for i in range(k):
        for y in range(8):
            for x in range(8): px[i%16*8+x,i//16*8+y]=C[(b[i*16+y]>>7-x&1)|(b[i*16+8+y]>>7-x&1)<<1]
    o.save(Z+re.sub(r'(?<=[a-z])(?=[A-Z])','_',f[0]).lower()+'.png'); n+=1; t+=k
print(n,'sheets',t,'tiles')
