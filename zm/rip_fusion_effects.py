"""Fusion's arm cannon, Samus' glow effects, HUD and beams' meters, small effects -> pulled/fusion/arm_cannon, effects, hud"""
import mfrom,os,struct
from mfrom import *
from rip_sprites import tiles,compose,bounds,sheet
from rip_fusion_sprites_lib import oam
from PIL import Image
u=zmrom.u32; Z='R:/GameDev/SuperMetroidRebirth/pulled/fusion/'; R=ROM; P=lambda v:0x8000000<v<0x8800000
SU={'fusion_suit':0x28DD7C,'varia_suit':0x28DD9C,'gravity_suit':0x28DDBC,'omega_suit':0x28DDDC}; LOG=[]
def mk(p): os.makedirs(os.path.dirname(p),exist_ok=True); return p
def gok(v): a=v-0x8000000; return P(v) and 0<R[a]<=32 and R[a+1]<=32
def fr(a): return gok(u(a)) and P(u(a+4)) and u(a+4)%2==0 and 0<zmrom.u16(u(a+4)-0x8000000)<=40 and 0<u(a+8)<256
def ok(a):
    e=oam(u(a+4)-0x8000000); return all(0x200<=x[5]<0x260 or 0x40<=x[5]<0x80 for x in e)
runs=[]; a=0x28b000
while a<0x2e6000:
    if fr(a) and ok(a):
        s=a
        while fr(a) and ok(a): a+=12
        if u(a)==u(a+4)==u(a+8)==0: runs.append((s,(a-s)//12))
    else: a+=4
if __name__=='__main__':
    import shutil
    for d in ('effects','arm_cannon','sa_x','hud'): shutil.rmtree(Z+d,ignore_errors=True)
    print(len(runs),'SA-X animations',[(hex(a),n) for a,n in runs[:6]])
    gl={'gold':0x28DD7C}
    for sn,c in SU.items():
        k=0
        # arm cannon
        T=sorted({u(b)-0x8000000 for b in range(0x28f93c,0x28fc8c,4)}); ga=[]
        for b in T:
            if not 0x2df7d0<=b<0x2e4250: continue
            w=4 if b<0x2dffd0 else 3; t=tiles(R[b:b+w*64],pal(c,16)); im=Image.new('RGBA',(w*8,16))
            for i in range(w*2): im.paste(t(i,0),(i%w*8,i//w*8))
            im.save(mk(f'{Z}arm_cannon/{sn}/{b:x}.png')); ga.append(im)
        sheet([('',ga)],f'{Z}arm_cannon/_sheets/{sn}.png',420); LOG.append(f'{sn}: {len(ga)} arm cannon pictures')
    # the SA-X: normal colours, the monster it turns into, frozen
    for sn,c in (('normal',0x2b4344),('monster_colours',0x2b43c4),('appearing_dark',0x2b41a4)):
        gr=[]; k=0
        for a,n in runs:
            l=[]
            for i in range(n):
                g=u(a+12*i)-0x8000000; x,y=R[g],R[g+1]; e=oam(u(a+12*i+4)-0x8000000); v=bytearray(0x8000); o=0x4000 if e[0][5]>=0x200 else 0x800
                v[o:o+x*32]=R[g+2:g+2+x*32]; v[o+0x400:o+0x400+y*32]=R[g+2+x*32:g+2+(x+y)*32]; l.append((bytes(v),e))
            bx=bounds([e for _,e in l]); ims=[compose(e,tiles(v,pal(c,16)*16),bx,0,0) for v,e in l]; gr.append((f'{a:x}',ims))
            for i,im in enumerate(ims): im.save(mk(f'{Z}sa_x/{sn}/{a:x}_{i:02d}.png')); k+=1
        sheet(gr,f'{Z}sa_x/_sheets/{sn}.png',900); LOG.append(f'SA-X {sn} {k} frames')
    def an(a):
        l=[]
        while u(a): l.append(oam(u(a)-0x8000000)); a+=8
        return l
    gr=[]
    for a,gf,cn in ((0x2e4754,[(0x2e4250,0x800,0x200),(0x2e4450,0xc00,0x200)],'outline_left'),(0x2e481c,[(0x2e4250,0x800,0x200),(0x2e4450,0xc00,0x200)],'outline_right'),(0x28bf98,[(0x2de9b0,0x800,0xc0),(0x2dea70,0xc00,0xc0)],'ring')):
        v=bytearray(0x8000)
        for q,o,n in gf: v[o:o+n]=R[q:q+n]
        l=an(a); bx=bounds(l); ims=[compose(e,tiles(bytes(v),pal(0x28dd9c,16)*16),bx,0,0) for e in l]; gr.append((cn,ims)); [im.save(mk(f'{Z}effects/samus_glow/{cn}_{i:02d}.png')) for i,im in enumerate(ims)]
    sheet(gr,f'{Z}effects/_sheets/samus_glow.png',900)
    def raw(a,n,p,path,W=32):
        t=tiles(R[a:a+n*32],p); o=Image.new('RGBA',(W*8,(n+W-1)//W*8)); [o.paste(t(i,0),(i%W*8,i//W*8)) for i in range(n)]; o.save(mk(path))
    raw(0x2dea70,102,pal(0x28dd7c,16),f'{Z}effects/samus_pieces.png',16)
    for k in range(6): raw(0x3e419c,0x1c0,pal(0x3e40dc+32*k,16),f'{Z}effects/common_sheet_colours_{k+1}.png')
    for k,a in enumerate((0x3e40fc,0x3e413c)): raw(0x3e799c,0xb6,pal(a,16),f'{Z}hud/meters_and_numbers_{k+1}.png')
    raw(0x3e90fc,64,pal(0x3e909c,16),f'{Z}hud/escape_timer.png'); raw(0x561fa8,0x1c0//1,pal(0x565b48,16),f'{Z}hud/map_blocks.png'); raw(0x613148,1,pal(0x6131a8,16),f'{Z}hud/text_arrow.png')
    print('\n'.join(LOG))
