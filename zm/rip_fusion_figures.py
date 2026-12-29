"""Fusion's moving figures of menus, story scenes, endings, and small in-game effects: animations drawn with the pictures the code loads for them.
-> pulled/fusion/scene_figures/<group>/ and _sheets"""
import mfrom,pickle,os,sys,shutil
from mfrom import *
from rip_sprites import tiles,compose,bounds,sheet
from rip_fusion_sprites_lib import oam
A=pickle.load(open('fanims.pkl','rb')); u=zmrom.u32; B,_=pickle.load(open('fz.pkl','rb')); USED=set()
E8=lambda a,n=8:[(ptr(a+4*i),0x1000*i) for i in range(n)]
CM=[(0x3e419c,0x800),(0x3e90fc,0x7800)]; CP_=[(0x3e40dc,0x40),(0x3e909c,0x1e0)]; SM=[(0x613148,0x7fe0)]; SMP=[(0x6131a8,0x1e0)]
GR={ # name: (address from, to, pictures, colours)
'pause_menu':(0x566800,0x56a254,[(0x56f71c,0)],[(0x565b48,0)]),
'erase_save':(0x582a00,0x582bbc,[(0x582bbc,0x2000)],[(0x5822f0,0)]),
'sound_and_options':(0x58d7a0,0x58ec00,[(0x582bbc,0x2000),(0x58c924,0x6000),(0x58cba4,0x6400),(0x58ce24,0x1000),(0x58d0a4,0x1400),(0x58d624,0x1380),(0x58d3a4,0x1780)],[(0x5822f0,0),(0x58b464,0x40),(0x58b504,0x180)]),
'title':(0x590900,0x590c9c,[(0x590c9c,0)],[(0x592b74,0)]),
'story_ship_flight':(0x597300,0x598190,E8(0x79c3fc)+SM,[(0x5980b0,0),(0x598150,0x100)]+SMP),
'story_sr388_fall':(0x59a000,0x59a1b8,[(0x59a1b8,0)]+SM,[(0x59d900,0)]+SMP),
'story_sr388_ground':(0x5a2a00,0x5a4470,[(0x59db08,0)]+SM,[(0x5a1d78,0)]+SMP),
'story_vaccine':(0x5b0900,0x5b0f00,[(0x5a965c,0)]+SM,[(0x5b0f3c,0)]+SMP),
'story_x_cells':(0x5b9000,0x5ba054,[(0x5b4580,0)]+SM,[(0x5ba054,0)]+SMP),
'story_fusion_suit':(0x5f1c00,0x5f4f00,[(0x5e116c,0)]+SM,[(0x5f5254,0)]+SMP),
'story_lab':(0x5fe300,0x5ff708,[(0x5fab54,0)],[(0x5ffd08,0)]),
'story_ship_ai':(0x60ac00,0x60b148,[(0x6101b8,0)]+SM,[(0x612f48,0)]+SMP),
'small_text_arrow':(0x613180,0x6131a8,SM,SMP),
'story_close_up':(0x633200,0x634000,[(0x6150e8,0)],[(0x636638,0)]),
'story_explosion':(0x636000,0x636410,[(0x6238f4,0)],[(0x636c38,0)]),
'story_navigation':(0x65bd00,0x65c268,E8(0x79c45c),[(0x65c268,0)]),
'lift_1':(0x663d00,0x663e60,[(0x65fc24,0x2000),(0x65fb5c,0x7c00)],[(0x663a20,0)]),
'lift_2':(0x66aa00,0x66aa60,[(0x667c18,0x2000),(0x65fb5c,0x7c00)],[(0x66abc8,0)]),
'lift_3':(0x671900,0x671a04,[(0x66ec18,0x2000),(0x65fb5c,0x7c00)],[(0x671b64,0)]),
'navigation_room':(0x679200,0x679420,[(0x67815c,0x4000)],[(0x6788a8,0x100)]),
'ending_station':(0x680d00,0x68101c,[(0x67d7cc,0)],[(0x68121c,0)]),
'game_over':(0x73c200,0x73c2e4,[(0x739a78,0)],[(0x73c4e4,0)]),
'file_select':(0x740600,0x740d08,[(0x73dc20,0)],[(0x740d08,0)]),
'ingame_effects':(0x3e9000,0x3ef000,CM,CP_)}
O='R:/GameDev/SuperMetroidRebirth/pulled/fusion/scene_figures/'
def vram(gf,ps):
    v=bytearray(0x8000); p=bytearray(0x200)
    for a,o in gf: b=lz(a) if a in B else ROM[a:a+(0x500 if 0x58b000<a<0x58e000 else 0x20 if a==0x613148 else 0x3800)]; USED.add(a); v[o:o+len(b)]=b; v=v[:0x8000]
    for a,o in ps: b=ROM[a:a+(0x20 if a in(0x6131a8,0x3e909c,0x28dd7c,0x28dd9c) else 0x200-o)]; p[o:o+len(b)]=b
    return bytes(v),[tuple(((x>>k&31)*255+15)//31 for k in(0,5,10)) for x in struct.unpack('<256H',bytes(p[:512]))]
import struct
def group(n,save=True,skip=()):
    lo,hi,gf,ps=GR[n]; G,P=vram(gf,ps+([(0x28dd7c,0),(0x28dd9c,0x20)] if n=='ingame_effects' else [])); t=tiles(G,P); gr=[]; k0=0
    for a,k in A:
        if not lo<=a<hi or a in skip: continue
        l=[oam(u(a+8*k_)-0x8000000) for k_ in range(k)]; bx=bounds(l)
        if bx[2]-bx[0]>512 or bx[3]-bx[1]>400: continue
        ims=[compose(e,t,bx,0,0) for e in l]
        if not any(i.getbbox() for i in ims): gr.append((f'{a:x} EMPTY',[])); continue
        gr.append((f'{a:x}',ims))
        if save:
            os.makedirs(O+n,exist_ok=True); [i.save(f'{O}{n}/{a:x}_{q:02d}.png') for q,i in enumerate(ims)]; k0+=len(ims)
    if gr: sheet(gr,f'{O}_sheets/{n}.png'); print(n,len(gr),'animations',k0,'frames',sum('EMPTY' in g for g,_ in gr),'empty')
if __name__=='__main__':
    shutil.rmtree(O,ignore_errors=True)
    for n in GR: group(n)
