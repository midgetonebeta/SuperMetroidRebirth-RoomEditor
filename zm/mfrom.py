"""points the Zero Mission reader at the Fusion (USA) ROM instead: import this FIRST"""
import zmrom,struct
zmrom.ROM=open('R:/GameDev/SuperMetroidRebirth/game/Metroid Fusion (USA).gba','rb').read()
zmrom.addr=lambda p:0
import zmdraw
from zmdraw import *
zmdraw.ROM=ROM=zmrom.ROM; TS=zmdraw.TS=0x3BF888; AH=0x79B8BC
AR=['main_deck','sector_1','sector_2','sector_3','sector_4','sector_5','sector_6','area_7','area_8','area_9','area_10']
P_=[zmrom.ptr(AH+4*i) for i in range(11)]
CNT=[(min([q for q in P_ if q>p]+[p+60*200])-p)//60 for p in P_]
def room(n,i):
    e=P_[AR.index(n)]+60*i; r=dict(tileset=ROM[e],props=list(ROM[e+1:e+5]),e=e,mapx=ROM[e+53],mapy=ROM[e+54]); r['ptr']=[zmrom.ptr(e+8+4*k) for k in range(5)]
    s=zmrom.ptr(e+32); r['sprites']=[]
    while ROM[s]!=255 and len(r['sprites'])<60: r['sprites'].append((ROM[s+1],ROM[s],ROM[s+2])); s+=3
    r['spriteset']=ROM[e+36]; return r
zmdraw.room=room; zmdraw.CG=0x3F28C8; zmdraw.CP=0x40801C
