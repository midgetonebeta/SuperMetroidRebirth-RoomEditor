"""every door of the rooms, cut out of rooms_clear -> pulled/<game>/doors/<area>/NNN_<room>.png   py -3.12 rip_doors.py zero_mission|fusion"""
import sys,os,json,shutil,hashlib,struct
from PIL import Image
import numpy as np
G=sys.argv[1]; P='R:/GameDev/SuperMetroidRebirth/'; OUT=P+f'pulled/{G}/'
Z=G=='zero_mission'
R=open(P+'game/'+('Metroid - Zero Mission (USA).gba' if Z else 'Metroid Fusion (USA).gba'),'rb').read(); T=0x75FAA8 if Z else 0x79B894
AR=['brinstar','kraid','norfair','ridley','tourian','crateria','chozodia'] if Z else ['main_deck','sector_1','sector_2','sector_3','sector_4','sector_5','sector_6','area_7','area_8','area_9']
def doors(n):
    p=struct.unpack_from('<I',R,T+4*AR.index(n))[0]-0x8000000; o=[]
    while len(o)<250 and (R[p] or R[p+1] or R[p+2]) and R[p+3]>=R[p+2] and R[p+5]>=R[p+4]: o.append(tuple(R[p:p+12])); p+=12
    return o
def cutout():
    """all different side doors as they look at a right wall: hatch 16 wide, then the tube 16 wide; [(picture, area, room)]"""
    seen={}
    for n in AR:
        for q in doors(n):
            f=OUT+f'rooms_clear/{n}/{q[1]:03d}.png'
            if q[5]-q[4]!=3 or q[2]!=q[3] or q[0]&15<3 or not os.path.exists(f): continue
            i=Image.open(f).convert('RGBA')
            for flip in (0,1):          # which side is the room on? the hatch is the round one
                b=((q[2]-1)*16,q[4]*16,(q[2]+1)*16,q[4]*16+64) if not flip else (q[2]*16,q[4]*16,(q[2]+2)*16,q[4]*16+64)
                c=i.crop(b); c=c.transpose(Image.FLIP_LEFT_RIGHT) if flip else c; a=np.array(c)[...,3]>0
                if a[:,16:].mean()>.9 and .4<a[:,:16].mean() and not a[0,0] and not a[63,0] and not a[2,0]: seen.setdefault(c.tobytes(),[c,n,q[1],0])[3]+=1
    return sorted(seen.values(),key=lambda v:-v[3])
if __name__=='__main__':
    os.makedirs(OUT+'doors',exist_ok=True); L=cutout()
    names=['blue','red','green','grey','yellow'] if Z else ['hatch','open','broken']
    pick=L[:5] if Z else L[:3]
    if not Z: pick+=[v for v in L if (v[1],v[2])==('main_deck',49)][:1]; names.append('vines')
    for n,v in zip(names,pick): v[0].save(OUT+f'doors/{n}.png'); print(G,n,v[1:])
    if Z:       # Super Metroid's own, put together from the game's files
        sys.path.insert(0,P+'editor'); import editor,io
        g=lambda n:Image.open(io.BytesIO(editor.thing_png(n))).convert('RGBA'); os.makedirs(P+'pulled/super_metroid/doors',exist_ok=True)
        for n,c in (('blue',''),('red','red_'),('green','green_'),('yellow','yellow_'),('grey','grey_')):
            o=g('objects/doorway/plain/doorway.png'); o.alpha_composite(g(f'objects/door_cap/plain/{c}closed.png')); o.save(P+f'pulled/super_metroid/doors/{n}.png')
