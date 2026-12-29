"""Fusion's title, story pictures, lifts, endings, gallery: hand-made list of what the code loads for each screen (see fcode.log).
-> pulled/fusion/scenes/<name>/<map>.png + all layers together; screens.log"""
import mfrom,os,shutil,struct,pickle
from mfrom import ROM
import zmrom,numpy as np
from PIL import Image
from rip_fusion_scenes import rough
OUT='R:/GameDev/SuperMetroidRebirth/pulled/fusion/scenes/'; lz=zmrom.lz; B,refs=pickle.load(open('fz.pkl','rb')); USED=set(); USEDP=set(); LOG=[]
g=lambda *a:list(zip(a[::2],a[1::2]))
SC={ # name: (pictures at video memory, colours at, maps, picture banks to force or None)
'title':(g(0x605d08,0,0x593274,0x8000),g(0x596d0c,0,0x609120,0x100),[0x609220,0x5963b8]),
'title_far':(g(0x605d08,0),g(0x609020,0),[0x609220]),
'story_samus_flying':(g(0x60093c,0),g(0x605484,0),[0x605684]),
'story_bsl_ship':(g(0x60bca4,0),g(0x612e48,0x100),[0x60b148,0x60b670]),
'story_sr388_ground':(g(0x5a44cc,0),g(0x5a8e44,0),[0x5a83b8,0x5a86c8,0x5a9044]),
'story_vaccine':(g(0x5b113c,0),g(0x5b3ce4,0),[0x5b4240,0x5b408c,0x5b3ee4]),
'story_x_cells':(g(0x5ba254,0),g(0x5bee68,0),[0x5bf068,0x5bf62c,0x5bf728]),
'story_doctors':(g(0x5c4050,0,0x5bfe38,0x8000),g(0x5c8d1c,0),[0x5c8f1c,0x5c9520]),
'story_operation':(g(0x5c9b4c,0,0x5d1154,0x8000),g(0x5c8d1c,0),[0x5d08b8,0x5d4868]),
'story_fusion_suit':(g(0x5d4e6c,0,0x5db5cc,0x8000),g(0x5ded10,0),[0x5def10,0x5df7ac]),
'story_fusion_close_up':(g(0x5e8a10,0,0x5edf70,0x8000),g(0x5f5054,0),[0x5f5a58,0x5f6018]),
'story_fusion_close_up_2':(g(0x5eac18,0,0x5e8a10,0x8000),g(0x5f5054,0,0x663820,0x180,0x5f4ed4,0x80),[0x5f65d8,0x5f5454]),
'story_lab_window':(g(0x5f7190,0),g(0x5ff708,0),[0x60030c,0x5fff08]),
'story_ship_ai':(g(0x61b89c,0,0x6217a8,0x8000),g(0x6591e4,0),[0x658be0]),
'story_ship_ai_2':(g(0x61b89c,0,0x6217a8,0x8000),g(0x6599a4,0),[0x6593e4]),
'story_close_up_red':(g(0x6186a4,0x8000),g(0x636438,0,0x663820,0x180),[0x6377f8]),
'story_close_up_blue':(g(0x6131c8,0x8000),g(0x636438,0),[0x637238]),
'story_cockpit':(g(0x61b89c,0,0x6217a8,0x8000),g(0x636838,0),[0x638654,0x637db8]),
'story_explosion':(g(0x62b5f4,0),g(0x637038,0),[0x639bc4,0x638c14]),
'story_ship':(g(0x626738,0),g(0x636e38,0),[0x6395b8,0x63929c]),
'navigation_room':(g(0x675098,0x800),g(0x677874,0,0x677c10,0x1e0),[0x677914,0x677c90]),
'planet_view':(g(0x6724c0,0),g(0x674958,0,0x663820,0x180),[0x674ad8]),
'ending_station_falls':(g(0x679420,0),g(0x68259c,0),[0x6820a4,0x681a1c,0x6827a8,0x682bfc]),
'samus_sleeping':(g(0x72f2e0,0),g(0x72eee0,0),[0x7338c0,0x733d58]),
'title_grey':(g(0x72f2e0,0),g(0x72f0e0,0),[0x7338c0,0x733d58]),
'game_over':(g(0x73422c,0),g(0x73c2e4,0),[0x73cca8,0x73c6e4]),
'save_select':(g(0x742fb4,0),g(0x7476a0,0),[0x7470e0]),
'save_select_text':(g(0x742fb4,0,0x73dc20,0x2000),g(0x73db84,0),[0x73cfac,0x73d380,0x73d5ec]),
'ending_space':(g(0x74eb50,0),g(0x749600,0,0x7496c0,0xc0),[0x7535e0,0x753e80]),
'intro_pictures':(g(0x57c0c4,0),g(0x57bec4,0),[0x57fca0,0x580238,0x5807d0,0x580d68]),
'pause_picture_1':(g(0x56c868,0),g(0x5657a8,0,0x5659a8,0x60),[0x574d48]),
'pause_picture_2':(g(0x56de80,0),g(0x5657a8,0,0x5659a8,0x60),[0x5753e8]),
'pause_backdrop':(g(0x56a254,0),g(0x5657a8,0,0x565808,0x60),[0x573ea0,0x5742e8,0x5748ac,0x5740fc,0x5745a8]),
}
G=[0x761a88,0x767278,0x78fd10,0x7905ac],[0x76a454,0x770084,0x790b6c,0x791408],[0x772f2c,0x7788b8,0x7919c8,0x792264],[0x77bc2c,0x781f9c,0x792824,0x7930c0],[0x785b44,0x78c650,0x793684,0x793f20]
for i,(a,b,m,n) in enumerate(G): SC[f'ending_picture_{i+1}']=(g(a,0,b,0x8000),g(0x749d58+0x200*i,0),[m,n])
for i,(a,b,m) in enumerate(((0x65c468,0x65fc24,0x662cfc),(0x663eac,0x667c18,0x66ac88),(0x66b524,0x66ec18,0x671c24))):
    P=(0x6638c0,0x66aa68,0x671a04)[i]; SC[f'lift_{i+1}']=(g(a,0),g(P,0),[m])
SC['lift_haze']=(g(0x65c468,0),g(0x6636a0,0),[0x663598])
# Samus in the ending: her pictures sit at 8000/9000 like the code does
for n,a,b,m,p in (('ending_samus_helmet',0x753ff8,0x754d4c,0x75db50,0x7496c0),('ending_samus_suitless',0x75ce48,0x75d960,0x75eb94,0x749940)): SC[n]=(g(a,0x8000)+([(b,0x9000)] if B[b][0]==0x1000 else []),g(0x749600,0,p,0xc0),[m])
for i in range(4):
    a=[0x755720,0x7571c0,0x758db4,0x75a828][i]; b=[0x756470,0x757f00,0x759c00,0x75b694][i]; m=[0x75de04,0x75e100,0x75e414,0x75e6fc][i]
    SC[f'ending_samus_{i+1}']=(g(a,0x8000+0x2800*(i%2==0),b,0x9000+0x2800*(i%2==0)),g(0x749600,0,0x7496c0,0xc0),[m])
SC['ending_samus_5']=(g(0x75be54,0x8000,0x75cc58,0x9000),g(0x749600,0,0x7496c0,0xc0),[0x75e990])
T8=lambda a,n:[mfrom.ptr(a+4*i) for i in range(n)]       # these pictures are cut in 4 KB pieces
P8=lambda a,n,o=0:[(x,o+0x1000*i) for i,x in enumerate(T8(a,n))]
SC['story_sr388_fall']=(P8(0x79c3c8,8)+P8(0x79c3e8,5,0x8000),g(0x598b2c,0),[0x598d2c,0x5995c8,0x5999ec])
SC['story_infected']=(P8(0x79c430,8),g(0x598818,0),[0x598190])
SC['story_ship_ai']=(P8(0x79c41c,5,0x8000),g(0x6591e4,0),[0x658be0]); SC['story_ship_ai_2']=(P8(0x79c448,5),g(0x6599a4,0),[0x6593e4])
SC['erase_save']=(g(0x58340c,0x1000),g(0x5823d0,0),[0x58abe4,0x58adf0])
MM=dict(zip(('test_area','main_deck','sector_1','sector_2','sector_3','sector_4','sector_5','sector_6','a','b','c'),(0x572c4c,0x572d48,0x572f9c,0x573748,0x57317c,0x573538,0x57395c,0x573364,0x573b54)))
BANK={0x5963b8:2,0x73cca8:0,0x5fff08:0,0x681a1c:0,0x5995c8:2,0x5999ec:2}
JOIN={'title':(0x609220,0x5963b8),'game_over':(0x73c6e4,0x73cca8),'erase_save':(0x58adf0,0x58abe4),'story_ship':(0x6395b8,0x63929c),'story_vaccine':(0x5b4240,0x5b408c,0x5b3ee4),'story_lab_window':(0x5fff08,0x60030c),'navigation_room':(0x677c90,0x677914),'story_sr388_fall':(0x5995c8,0x5999ec)}
def pic(v,p,m,char,big=False):
    m=np.frombuffer(m,'<u2'); n=len(m)//32*32; m=m[:n]
    if n>1024: s=m.reshape(-1,32,32); m=np.concatenate(s,1 if len(s)==2 else 0)
    else: m=m.reshape(-1,32)
    d=np.frombuffer(bytes(v[char*0x4000:0x10000])+bytes(0x10000),np.uint8)[:0x8000]; T=np.stack([d&15,d>>4],1).reshape(-1,8,8).astype(int)
    q=T[m&0x3FF]; q=np.where(((m&0x400)>0)[...,None,None],q[...,::-1],q); q=np.where(((m&0x800)>0)[...,None,None],q[...,::-1,:],q); r=((m>>12).astype(int)*16)[...,None,None]; I=np.where(q>0,q+r,-1).transpose(0,2,1,3).reshape(m.shape[0]*8,-1)
    c=np.frombuffer(bytes(p[:512]),'<u2').astype(int); P=np.stack([(c>>k&31)*255//31 for k in(0,5,10)],1); o=np.where(I[...,None]>=0,P[np.maximum(I,0)],0).astype(np.uint8); return Image.fromarray(np.dstack([o,((I>=0)*255).astype(np.uint8)]),'RGBA')
def load(gf,ps):
    v=bytearray(0x10000); p=bytearray(0x400)
    for a,o in gf: b=lz(a); USED.add(a); v[o:o+len(b)]=b
    for a,o in ps: b=ROM[a:a+0x200]; USEDP.add(a); p[o:o+len(b)]=b
    return v[:0x10000],p[:0x200]
if __name__=='__main__':
    shutil.rmtree(OUT,ignore_errors=True)      # this script's and its first draft's own folder
    for n,(gf,ps,ms) in SC.items():
        v,p=load(gf,ps); os.makedirs(OUT+n); L=[]; K=[]
        for m in ms:
            b=lz(m); USED.add(m); r=[]
            for c in ((BANK[m],) if m in BANK else range(4)):
                im=pic(v,p,b,c); A=np.asarray(im)[...,3]; f=(A>0).mean()
                if f>.004: r.append((rough(im) if f>.02 else 3,c,im))
            if not r: LOG.append(f'{n} {m:x}: empty'); continue
            mf=max((np.asarray(x[2])[...,3]>0).mean() for x in r); q,c,im=min(r,key=lambda x:x[0]+4*(mf-(np.asarray(x[2])[...,3]>0).mean())); im.save(f'{OUT}{n}/{m:06x}.png'); L.append(im); K.append(m); LOG.append(f'{n} {m:06x} bank {c} rough {q:.2f} '+' '.join(f'{x[1]}:{x[0]:.2f}' for x in r))
        D=dict(zip(K,L))
        if n in JOIN: o=Image.new('RGBA',(256,256),(0,0,0,255)); [o.alpha_composite(D[m].crop((0,0,256,256))) for m in JOIN[n]]; o.save(f'{OUT}{n}/together.png')
        elif 'ending_picture' in n or n=='story_fusion_suit': o=Image.new('RGBA',(256,416)); o.paste(L[0],(0,0)); o.paste(L[1].crop((0,0,256,160)),(0,256)); o.save(f'{OUT}{n}/together.png')
    from collections import Counter
    for n,m in MM.items():        # area maps of the pause screen
        v=bytearray(0x10000); v[:0x3000]=ROM[0x561fa8:0x564fa8]; os.makedirs(OUT+'maps',exist_ok=True); im=pic(v,ROM[0x565b48:0x565d48],lz(m),0); USED.add(m); USEDP.add(0x565b48); im.save(f'{OUT}maps/{n}.png'); x=np.frombuffer(lz(m),'<u2'); LOG.append(f'maps {n} tiles {(x&0x3FF).max()} rows {sorted(set((x>>12).tolist()))} rough {rough(im):.2f}')
    open(OUT+'../screens.log','w').write('\n'.join(LOG)); pickle.dump((USED,USEDP),open('fscreens.pkl','wb')); print(len(LOG),'maps'); print('\n'.join(l for l in LOG if 'empty' in l or float(l.split('rough ')[1].split()[0])>1.5))
