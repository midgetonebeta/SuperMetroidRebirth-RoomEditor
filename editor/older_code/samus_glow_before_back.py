"""Makes the moving Samus of the Status screen: her colours change in hue and saturation, the rest of the picture stays still.
Double click "Samus Glow.bat", then press Play in the room editor. Change the numbers below, or give them: samus_glow.py --hue 360 --frames 36
It reads pulled/custom/menus/fusion_status_full.png and never changes it."""
import argparse,colorsys,json,math,os,shutil
from PIL import Image
# ---- the numbers to play with ----
HUE=60          # how far the colour goes and comes back, in degrees (green to blue is about 80). 360 = all colours round and round
SATURATION=60   # the palest it gets, in percent of the real colour. 100 = never paler
BRIGHTNESS=115  # the brightest it gets, in percent. 100 = no change
FRAMES=24       # how many pictures
HOLD=3          # how long each picture stays, in sixtieths of a second (24 pictures x 3 = 1.2 seconds a round)
ON=True         # False = Samus stands still again
# ----------------------------------
M=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','pulled','custom','menus',''); NAME='fusion_status_full'
AREA=(80,74,164,192)                                                   # the panel she stands in
SAMUS={(0x10,0xff,0x83),(0x10,0xb4,0x5a),(0x08,0x6a,0x31),(0,0x39,0x39)}   # only these colours, only inside the panel
def turned(c,hue,sat,val):
    h,s,v=colorsys.rgb_to_hsv(*(q/255 for q in c)); return tuple(round(q*255) for q in colorsys.hsv_to_rgb((h+hue/360)%1,min(1,s*sat),min(1,v*val)))+(255,)
def make(hue=HUE,sat=SATURATION,bright=BRIGHTNESS,n=FRAMES,hold=HOLD,on=ON,out=M+'samus_glow/'):
    n=max(2,min(60,n)); hold=max(1,min(120,hold)); full=Image.open(M+NAME+'.png').convert('RGBA'); a=full.crop(AREA); px=[(x,y,a.getpixel((x,y))[:3]) for y in range(a.height) for x in range(a.width)]; px=[p for p in px if p[2] in SAMUS]
    if len(px)<500: raise SystemExit('Samus was not found: only %d pixels in her colours. Were her colours changed in %s.png?'%(len(px),NAME))
    x0,y0,x1,y1=min(p[0] for p in px),min(p[1] for p in px),max(p[0] for p in px)+1,max(p[1] for p in px)+1; F=[]
    for k in range(n):
        t=k/n; w=(1-math.cos(2*math.pi*t))/2; h=hue*t if abs(hue)>=360 else hue*w          # w goes 0, 1, 0: the round has no jump, and picture 0 is the real colours
        o=Image.new('RGBA',(x1-x0,y1-y0))
        for x,y,c in px: o.putpixel((x-x0,y-y0),turned(c,h,1+(sat/100-1)*w,1+(bright/100-1)*w))
        F.append(o)
    shutil.rmtree(out,ignore_errors=True); os.makedirs(out)
    for k,o in enumerate(F): o.save(f'{out}{k:02d}.png')
    json.dump({'on':on,'picture':'custom/menus/'+NAME,'x':AREA[0]+x0,'y':AREA[1]+y0,'frames':n,'hold':hold},open(out+'glow.json','w'))
    G=[]
    for o in F: q=a.copy(); q.alpha_composite(o,(x0,y0)); G.append(q.convert('RGB').resize((a.width*4,a.height*4),0))
    G[0].save(out+'preview.gif',save_all=True,append_images=G[1:],duration=round(hold*1000/60),loop=0); return len(px),n,out
if __name__=='__main__':
    p=argparse.ArgumentParser(); [p.add_argument('--'+k,type=int,default=v) for k,v in(('hue',HUE),('saturation',SATURATION),('brightness',BRIGHTNESS),('frames',FRAMES),('hold',HOLD))]; p.add_argument('--out',default=M+'samus_glow/'); q=p.parse_args()
    c,n,o=make(q.hue,q.saturation,q.brightness,q.frames,q.hold,out=os.path.join(q.out,'')); print(f'Done: {n} pictures, {c} pixels of Samus. Look at {os.path.normpath(o)}\\preview.gif, then press Play in the room editor.')
