"""every Zero Mission enemy, boss, item and object frame -> out/sprites/<name>/<animation>_<frame>.png and out/sprites/_sheets/<name>.png"""
from zmrom import *; from zmdraw import pal
from PIL import Image,ImageDraw
import os,collections
D={'8x8':(1,1),'16x8':(2,1),'32x8':(4,1),'32x16':(4,2),'8x16':(1,2),'8x32':(1,4),'16x32':(2,4),'16x16':(2,2),'32x32':(4,4),'64x64':(8,8),'64x32':(8,4),'32x64':(4,8)}
SHOW=lambda n:re.sub(r'(?<=[a-z0-9])(?=[A-Z])|_','_',n).lower().replace('__','_')
def frames(src):
    for n,b in re.findall(r'(s\w+)\[OAM_DATA_SIZE\([^)]*\)\] = \{(.*?)\n\};',src,re.S):
        e=[(int(x,0),int(y,0),*D[d],f,int(t,16),int(p,0)) for x,y,d,f,t,p in re.findall(r'OAM_ENTRY(?:_MODE)?\((-?\w+), (-?\w+), OAM_DIMS_(\w+), ([\w |]+), (0x[0-9a-fA-F]+), (\d+)',b)]
        yield n,e
def tiles(G,P):
    c={}
    def t(n,p):
        if (n,p) not in c:
            im=Image.new('RGBA',(8,8)); a=n*32
            if 0<=a and a+32<=len(G):
                px=im.load()
                for i in range(32):
                    b=G[a+i]
                    for k,v in ((0,b&15),(1,b>>4)):
                        if v and p*16+v<len(P): px[i%4*2+k,i//4]=P[p*16+v]+(255,)
            c[n,p]=im
        return c[n,p]
    return t
def compose(e,t,box,base=0x200,pb=8):
    im=Image.new('RGBA',(box[2]-box[0],box[3]-box[1]))
    for x,y,w,h,f,n,p in reversed(e):
        s=Image.new('RGBA',(w*8,h*8))
        for j in range(h):
            for i in range(w): s.paste(t(n-base+i+j*32,max(p-pb,0)),(i*8,j*8))
        if 'X' in f: s=s.transpose(Image.FLIP_LEFT_RIGHT)
        if 'Y' in f: s=s.transpose(Image.FLIP_TOP_BOTTOM)
        im.alpha_composite(s,(x-box[0],y-box[1]))
    return im
def bounds(es):
    es=[q for e in es for q in e]; return (min(q[0] for q in es),min(q[1] for q in es),max(q[0]+q[2]*8 for q in es),max(q[1]+q[3]*8 for q in es)) if es else (0,0,8,8)
def sheet(groups,path,W=1100):
    x=y=4; h=0; pos=[]
    for g,ims in groups:
        x=4; y+=h+4; pos.append((None,x,y,g)); y+=12; h=0
        for im in ims:
            if x+im.width>W: x=4; y+=h+3; h=0
            pos.append((im,x,y,None)); x+=im.width+3; h=max(h,im.height)
    o=Image.new('RGBA',(W,y+h+6),(44,44,64,255)); d=ImageDraw.Draw(o)
    for im,x,y,g in pos:
        if im: o.alpha_composite(im,(x,y))
        else: d.text((x,y),g,fill=(255,255,255,255))
    os.makedirs(os.path.dirname(path),exist_ok=True); o.convert('RGB').save(path)
if __name__=='__main__':
    n=0; log=[]
    for f in sorted(os.listdir(M+'src/data/sprites')):
        src=open(M+'src/data/sprites/'+f,encoding='utf8').read(); b=f[:-2]
        g=re.findall(r'extracted/data/(\S+\.gfx(?:\.lz)?)\.inc',src); p=re.findall(r'extracted/data/(\S+\.pal)\.inc',src); fr=[(a,e) for a,e in frames(src) if e]
        if not g or not p: log.append(f'{b}: no own graphics, {len(fr)} frames left out'); continue
        for k,gp in enumerate(g):
            if gp.endswith("lz") and ROM[addr(gp)]!=16: log.append(f"{b}: {gp} is not packed at its address, left out"); continue
            a=addr(gp); G=lz(a) if gp.endswith('lz') else ROM[a:a+int(DB[gp]['count'],0)*DB[gp].get('size',1)]
            P=pal(addr(p[min(k,len(p)-1)]),int(DB[p[min(k,len(p)-1)]]['count'],0)); t=tiles(G,P); an=collections.OrderedDict()
            for q,e in fr: an.setdefault(re.sub(r'_?Frame\d+\w*$','',q),[]).append((q,e))
            out=b if len(g)==1 else b+'/'+os.path.basename(gp).split('.')[0]; os.makedirs('R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/sprites/'+out,exist_ok=True); gr=[]
            for q,l in an.items():
                bx=bounds([e for _,e in l]); ims=[]
                for i,(z,e) in enumerate(l):
                    im=compose(e,t,bx); im.save(f'R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/sprites/{out}/{SHOW(q[1:])}_{i:02d}.png'); ims.append(im); n+=1
                gr.append((q[1:],ims))
            sheet(gr,f'R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/sprites/_sheets/{out.replace("/","-")}.png'); log.append(f'{out}: {len(fr)} frames, {len(P)//16} palettes, {len(G)//32} tiles')
    open('R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/sprites.log','w').write('\n'.join(log)); print(n,'frames'); print('\n'.join(l for l in log if 'left out' in l))
