"""every Fusion room -> out_fusion/rooms/<area>/<n>.png"""
import mfrom,os
from concurrent.futures import ProcessPoolExecutor
from mfrom import zmdraw,AR,CNT,ROM
import zmrom
CT=dict(zip(AR,CNT)); CT['area_10']=0
def one(a):
    n,i=a
    try:
        r,t,im,cl,L=zmdraw.draw(n,i); os.makedirs('R:/GameDev/SuperMetroidRebirth/pulled/fusion/rooms/'+n,exist_ok=True); im.convert('RGB').save(f'R:/GameDev/SuperMetroidRebirth/pulled/fusion/rooms/{n}/{i:03d}.png')
        an=sum(0x200<=zmrom.u16(t.tm+2+m*8+2*k)&0x3ff<0x240 for l in L.values() for row in l for m in row if 0<m<0x400 for k in range(4))
        return f'ok {n} {i} {im.size} tileset {r["tileset"]} animated tiles {an}'
    except Exception as e: return f'BAD {n} {i} {type(e).__name__} {e}'
if __name__=='__main__':
    with ProcessPoolExecutor(3) as p: R=list(p.map(one,[(n,i) for n in AR for i in range(CT[n])],chunksize=8))
    open('R:/GameDev/SuperMetroidRebirth/pulled/fusion/rooms.log','w').write('\n'.join(R)); print(sum(r[0]=='o' for r in R),'ok',sum('tiles 0' not in r for r in R),'with moving tiles'); print('\n'.join(r for r in R if r[0]=='B')[:1500])
