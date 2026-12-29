"""the ball launcher's pictures, put together from the ROM"""
from zmdraw import *
SRC=open(M+'src/data/sprites/morph_ball_launcher.c').read()
G=lz(addr('sprites/morph_ball_launcher.gfx.lz')); PL=pal(addr('sprites/morph_ball_launcher.pal'),16)
D={'8x8':(1,1),'16x8':(2,1),'8x16':(1,2),'16x16':(2,2),'32x16':(4,2),'16x32':(2,4),'32x32':(4,4)}
def tile(n):
    im=Image.new('RGBA',(8,8)); a=n*32
    for y in range(8):
        for x in range(8):
            b=G[a+y*4+x//2] if 0<=a+y*4+x//2<len(G) else 0; c=b>>4 if x&1 else b&15
            if c: im.putpixel((x,y),PL[c]+(255,))
    return im
def frame(name,W=64,H=48,cx=32,cy=16,im=None):
    im=im or Image.new('RGBA',(W,H)); b=re.search(name+r'\[OAM_DATA_SIZE\(\d+\)\] = \{(.*?)\};',SRC,re.S)[1]
    for x,y,d,f,t in reversed(re.findall(r'OAM_ENTRY\((-?\d+), (-?\d+), OAM_DIMS_(\w+), (\w+), (0x[0-9a-f]+)',b)):
        w,h=D[d]; s=Image.new('RGBA',(w*8,h*8)); t=int(t,16)-0x200
        for j in range(h):
            for i in range(w): s.paste(tile(t+i+j*32),(i*8,j*8))
        if 'X' in f: s=s.transpose(Image.FLIP_LEFT_RIGHT)
        if 'Y' in f: s=s.transpose(Image.FLIP_TOP_BOTTOM)
        im.alpha_composite(s,(cx+int(x),cy+int(y)))
    return im
if __name__=='__main__':
    import sys
    N=['Oam_Idle_Frame0','Oam_Idle_Frame1','Oam_Idle_Frame2']+['Oam_Launching_Frame%d'%k for k in range(8)]
    N=[n for n in N if 'sMorphBallLauncher'+n in SRC]; o=Image.new('RGBA',(64*len(N),48),(40,40,60,255))
    for k,n in enumerate(N):
        i=frame('sMorphBallLauncherPartOam_Back_Frame0'); i=frame('sMorphBallLauncher'+n,im=i); o.alpha_composite(i,(64*k,0))
    o.resize((o.width*2,96),0).save(sys.argv[1]); print(N)
