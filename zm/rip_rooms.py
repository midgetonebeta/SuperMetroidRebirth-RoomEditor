"""every Zero Mission room as a picture: py -3.12 rip_rooms.py  -> out/rooms/<area>/<n>.png and out/rooms.log"""
import sys,os,traceback
from concurrent.futures import ProcessPoolExecutor
AR=dict(brinstar=42,kraid=42,norfair=57,ridley=33,tourian=20,crateria=22,chozodia=99)
def one(a):
    import zmdraw
    n,i=a
    try:
        r,t,im,cl,L=zmdraw.draw(n,i); os.makedirs('R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/rooms/'+n,exist_ok=True); im.convert('RGB').save(f'R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/rooms/{n}/{i:03d}.png')
        e=None
        for y,row in enumerate(cl): pass
        return f'ok {n} {i} {im.size} tileset {r["tileset"]}'
    except Exception as e: return f'BAD {n} {i} {type(e).__name__} {e}'
if __name__=='__main__':
    J=[(n,i) for n,c in AR.items() for i in range(c)]
    with ProcessPoolExecutor(3) as p: R=list(p.map(one,J,chunksize=8))
    open('R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/rooms.log','w').write('\n'.join(R)); print(sum(r[0]=='o' for r in R),'ok'); print('\n'.join(r for r in R if r[0]=='B')[:1500])
