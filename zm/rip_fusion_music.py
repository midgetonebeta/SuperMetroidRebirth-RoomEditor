"""Fusion's songs and sounds -> out_fusion/"""
import mfrom,sys,os
import rip_music as m
m.ROM=mfrom.ROM; m.u16=mfrom.zmrom.u16; m.u32=mfrom.zmrom.u32; m.ptr=mfrom.zmrom.ptr
def header(h):
    R=m.ROM
    if h<=0 or h+8>len(R) or h%4: return False
    n=R[h]; return n<=16 and (n==0 or (m.isptr(h+4) and 0x80000<m.ptr(h+4)<0x300000 and all(m.isptr(h+8+4*k) for k in range(n)) and all(0x80<=R[m.ptr(h+8+4*k)]<=0xCF for k in range(n))))
m.header=header
def job(a):
    i,h=a
    try:
        if m.ROM[h]==0: return f'{i}: empty'
        o,lp=m.render(h,400); pk=float(abs(o).max()); s=len(o)/m.SR
        if pk<1e-4: return f'{i}: silent'
        big=i<97 and bool(lp and lp[1]>6*m.SR) or i<97 and s>7
        m.save(f'R:/GameDev/SuperMetroidRebirth/pulled/fusion/{"music" if big else "sounds"}/{i:03d}.wav',o,lp,min(.5,.98/pk) if big else .9/max(pk,.3)); return f'{i}: {"SONG" if big else "sound"} {s:.1f} s, {m.ROM[h]} tracks, loop {[round(x/m.SR,2) for x in lp] if lp else None}, peak {pk:.2f}'
    except Exception as e: return f'{i}: BAD {type(e).__name__} {e}'
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    t,c=m.table(); print('table',hex(t),c)
    with ProcessPoolExecutor(3) as p: R=list(p.map(job,[(i,m.ptr(t+8*i)) for i in range(c)]))
    open('R:/GameDev/SuperMetroidRebirth/pulled/fusion/music.log','w').write('\n'.join(R)); print('\n'.join(r for r in R if 'SONG' in r or 'BAD' in r)); print(len(R),sum('sound' in r for r in R),'sounds')
