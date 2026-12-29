"""plays Zero Mission's songs and sounds out of the ROM (the GBA's usual music format) into WAV files with a loop marker.
py -3.12 rip_music.py songs|sounds|N   -> out/music/*.wav, out/sounds/*.wav"""
import sys,os,re,struct,wave,numpy as np
from concurrent.futures import ProcessPoolExecutor
from zmrom import ROM,M,u16,u32,ptr
VG0=0x8CF70; VG1=0x90F70; SR=44100; FPS=59.7275; CLK=[*range(25),28,30,32,36,40,42,44,48,52,54,56,60,64,66,68,72,76,78,80,84,88,90,92,96]
isptr=lambda a:0x08000000<=u32(a)<0x08800000
def header(h):
    if h<=0 or h+8>len(ROM) or h%4: return False
    n=ROM[h]; return n<=16 and (n==0 or (isptr(h+4) and VG0<=ptr(h+4)<VG0+0x4000 and all(isptr(h+8+4*k) for k in range(n))))
def table():
    best=(0,0); a=0x80000
    A=np.frombuffer(ROM,dtype='<u4'); ok=((A>=0x08000000)&(A<0x08800000))
    i=0x80000//4
    while i<len(A)-2:
        if ok[i] and (A[i+1]&0xffff)<16 and (A[i+1]>>16)<16 and header(int(A[i])-0x8000000):
            j=i
            while j<len(A)-2 and ok[j] and (A[j+1]&0xffff)<16 and header(int(A[j])-0x8000000): j+=2
            if (j-i)//2>best[1]: best=(i*4,(j-i)//2)
            i=j
        else: i+=1
    return best
_s={}
def sample(a):
    if a not in _s:
        fl,fr,lp,n=u16(a+2),u32(a+4),u32(a+8),u32(a+12); d=np.frombuffer(ROM,dtype=np.int8,count=n,offset=a+16).astype(np.float32)/128
        _s[a]=(d,fr/1024,lp if fl&0x4000 else None)
    return _s[a]
def voice(vg,v,key):
    a=vg+v*12; t=ROM[a]; k=key; pan=None
    if t==0x40: a=ptr(a+4)+ROM[ptr(a+8)+key]*12; t=ROM[a]
    elif t==0x80:
        a=ptr(a+4)+key*12; t=ROM[a]; k=ROM[a+1]; pan=ROM[a+3]
        pan=(pan&0x7f)-64 if pan&0x80 else None
    return a,t,k,pan
def sequence(h,maxs=400):
    """runs the song tick by tick: notes, the per-tick controls of each track, seconds per tick, loop start and end"""
    n=ROM[h]; vg=ptr(h+4); T=[]
    for k in range(n): T.append(dict(p=ptr(h+8+4*k),wait=0,run=0,key=60,vel=127,vol=100,pan=0,bend=0,br=2,ks=0,tune=0,voice=0,mod=0,modt=0,lfos=22,lfodl=0,lfoc=0,lfod=0,tri=0,st=[],on=1,open={},seen={},rep=0,loop=None))
    notes=[]; ctl=[[] for _ in T]; secs=[]; tempo=150; tick=0; t=0.; loops=0
    while any(x['on'] for x in T) and t<maxs and tick<60000:
        for i,x in enumerate(T):
            while x['on'] and x['wait']==0:
                p=x['p']; c=ROM[p]
                if c<0x80: c=x['run']
                else:
                    p+=1
                    if c>=0xBD: x['run']=c
                if 0x80<=c<=0xB0: x['wait']=CLK[c-0x80]; x['p']=p; continue
                if c==0xB1 or c==0xB6: x['on']=0
                elif c==0xB2:
                    q=ptr(p)
                    if q in x['seen'] and x['loop'] is None: x['loop']=(x['seen'][q],tick)
                    if x['loop'] is None and q not in x['seen']: x['loop']=(0,tick)
                    x['gotos']=x.get('gotos',0)+1; p=q
                elif c==0xB3: x['st'].append(p+4); p=ptr(p)
                elif c==0xB4: p=x['st'].pop() if x['st'] else p
                elif c==0xB5:
                    x['rep']+=1; k=ROM[p]
                    if k==0 or x['rep']<k: p=ptr(p+1)
                    else: x['rep']=0; p+=5
                elif c==0xB9: p+=3
                elif c in(0xBA,): p+=1
                elif c==0xBB: tempo=ROM[p]*2; p+=1
                elif c==0xBC: x['ks']=struct.unpack('b',ROM[p:p+1])[0]; p+=1
                elif c==0xBD: x['voice']=ROM[p]; p+=1
                elif c==0xBE: x['vol']=ROM[p]; p+=1
                elif c==0xBF: x['pan']=ROM[p]-64; p+=1
                elif c==0xC0: x['bend']=ROM[p]-64; p+=1
                elif c==0xC1: x['br']=ROM[p]; p+=1
                elif c==0xC2: x['lfos']=ROM[p]; p+=1
                elif c==0xC3: x['lfodl']=ROM[p]; p+=1
                elif c==0xC4: x['mod']=ROM[p]; p+=1
                elif c==0xC5: x['modt']=ROM[p]; p+=1
                elif c==0xC8: x['tune']=ROM[p]-64; p+=1
                elif c==0xCD: p+=2
                elif c==0xCE:
                    k=x['key']
                    if ROM[p]<0x80: k=ROM[p]; p+=1
                    x['key']=k; o=x['open'].pop(k,None)
                    if o: o['end']=tick
                elif c>=0xCF:
                    g=0 if c==0xCF else CLK[c-0xCF]
                    if ROM[p]<0x80:
                        x['key']=ROM[p]; p+=1
                        if ROM[p]<0x80:
                            x['vel']=ROM[p]; p+=1
                            if ROM[p]<0x80: g+=ROM[p]; p+=1
                    o=dict(tr=i,t=tick,end=tick+g if c!=0xCF else None,key=x['key'],vel=x['vel'],v=x['voice']); notes.append(o); x['lfoc']=0; x['tri']=0; x['lfod']=x['lfodl']
                    if c==0xCF: x['open'][x['key']]=o
                x['p']=p
            if x['on'] and x['p'] not in x['seen']: x['seen'][x['p']]=tick
        for i,x in enumerate(T):
            if x['wait']: x['wait']-=1
            if x['lfod']: x['lfod']-=1
            elif x['mod'] and x['lfos']:
                x['lfoc']=(x['lfoc']+x['lfos'])&255; c=x['lfoc']; x['tri']=c if c<64 else 128-c if c<192 else c-256
            m=x['mod']*x['tri']/64
            pt=x['ks']+(x['tune']+x['bend']*x['br'])/64+(m*16/256 if x['modt']==0 else 0); v=x['vol']/127*(1+m/128 if x['modt']==1 else 1); pn=x['pan']*2+(m if x['modt']==2 else 0)
            ctl[i].append((pt,v,pn))
        d=150/(tempo*FPS); secs.append(d); t+=d; tick+=1
        lp=[x['loop'] for x in T if x['loop']]
        if lp and len(lp)==sum(1 for x in T if x['on'] or x['loop']) :
            a=max(l[0] for l in lp); per=max(l[1]-l[0] for l in lp)
            if tick>=a+per: return vg,notes,ctl,secs,(a,a+per)
    return vg,notes,ctl,secs,None
NOISE=[(s,r) for s in range(13,-1,-1) for r in (7,6,5,4)]+[(0,3),(0,2),(0,1),(0,0)]
def lfsr(short):
    r=0x7f if short else 0x7fff; o=[]
    for _ in range(127 if short else 32767):
        b=(r^r>>1)&1; r=r>>1|(b<<(6 if short else 14)); o.append(1. if r&1 else -1.)
    return np.array(o,np.float32)
_n={}
def render(h,maxs=400):
    vg,notes,ctl,secs,loop=sequence(h,maxs)
    T=np.concatenate([[0],np.cumsum(secs)]); total=T[-1]; tail=0 if loop else 3.; N=int((total+tail)*SR)+1; out=np.zeros((N,2),np.float32)
    C=[np.array(c,np.float32).reshape(-1,3) for c in ctl]; tk=T[:-1]
    for o in notes:
        a,t,k,rp=voice(vg,o['v'],min(max(o['key'],0),127)); t0=T[o['t']]; e=o['end']; t1=T[min(e,len(T)-1)] if e is not None else total
        A,D,S,R=ROM[a+8:a+12]; cg=t&7
        if cg and cg<=4: A&=7; D&=7; S&=15; R&=7
        # the volume curve, one step a frame
        fr=max(1,int(round((t1-t0)*FPS))); ev=[]
        if not cg:
            e_=0; ph=0
            for f in range(fr):
                if ph==0:
                    e_=min(255,e_+A); ph=1 if e_>=255 else 0
                elif ph==1:
                    e_=e_*D>>8
                    if e_<=S: e_=S; ph=2
                ev.append(e_/255)
                if e_==0 and ph==2: break
            while e_>0 and len(ev)<fr+600: e_=e_*R>>8; ev.append(e_/255)
        else:
            u=lambda n:n*FPS/64     # one step every n/64 s
            for f in range(fr):
                l=min(15,f/u(A)) if A and f<15*u(A) else None
                if l is None:
                    g=f-15*u(A) if A else f; l=max(S,15-g/u(D)) if D else S
                ev.append(int(l+.5)/15)
            e_=ev[-1]*15
            if R and e_>0:
                for f in range(1,int(e_*u(R))+1): ev.append(max(0,e_-f/u(R))/15)
        ev.append(0); ne=len(ev); i0=int(t0*SR); n=min(int(ne/FPS*SR),N-i0)
        if n<=8: continue
        s=np.arange(n)/SR; env=np.interp(s*FPS,np.arange(ne),ev).astype(np.float32); c=C[o['tr']]; ix=np.clip(np.searchsorted(tk,t0+s[::64],side='right')-1,0,len(c)-1)
        w=np.arange(n)//64; pt=c[ix,0]; vl=np.interp(np.arange(n),np.arange(len(ix))*64,c[ix,1]); pn=c[ix,2]+(rp*2 if rp is not None else 0); pn=np.clip(pn,-128,127)
        hz=2**((k+pt-60)/12)
        if not cg:
            d,f0,lp=sample(ptr(a+4)); 
            if len(d)<2: continue
            f=np.full(len(ix),13379.) if t&8 else f0*hz; pos=np.concatenate([[0],np.cumsum(np.repeat(f/SR,64)[:n])[:-1]])
            if lp is not None and lp<len(d): L=len(d); pos=np.where(pos>=L,lp+(pos-lp)%(L-lp),pos); nx=np.where(pos.astype(int)+1>=L,lp,pos.astype(int)+1)
            else:
                n2=int(np.searchsorted(pos,len(d)-1)); pos=pos[:n2]; nx=pos.astype(int)+1
            j=pos.astype(int); x=d[j]+(d[nx]-d[j])*(pos-j); g=1.
        elif cg in(1,2):
            du=[.125,.25,.5,.75][ROM[a+4]&3]; f=440*2**((k+pt-69)/12); q=np.cumsum(np.repeat(f/SR,64)[:n]); st=np.repeat(f/SR,64)[:n]
            def bl(q):   # softens the jumps, so high notes do not hiss
                q=q%1; r=np.zeros_like(q); m=q<st; z=q[m]/st[m]; r[m]=z+z-z*z-1; m=q>1-st; z=(q[m]-1)/st[m]; r[m]=z*z+z+z+1; return r
            x=np.where(q%1<du,1.,-1.)+bl(q)-bl(q+1-du); x=x-(2*du-1); g=.25
        elif cg==3:
            b=ROM[ptr(a+4):ptr(a+4)+16]; wv=np.array([z for y in b for z in(y>>4,y&15)],np.float32)/7.5-1; f=440*2**((k+pt-69)/12); q=np.cumsum(np.repeat(f/SR,64)[:n]); x=wv[(q*32).astype(int)%32]; g=.25
        elif cg==4:
            kk=int(min(max(k+c[ix[0],0]-21,0),59)); sh,r=NOISE[kk]; f=524288/(r or .5)/2**(sh+1); b=ROM[a+4]&1
            if b not in _n: _n[b]=np.concatenate([[0],np.cumsum(np.tile(lfsr(b),2))])
            cs=_n[b]; L=len(cs)//2; q=(np.arange(n+1)*(f/SR)); per=q%L; e2=per[:-1]+f/SR; I=lambda z:np.interp(z,np.arange(len(cs)),cs)
            x=(I(e2)-I(per[:-1]))/(f/SR) if f/SR<L else np.zeros(n); g=.25
        else: continue
        m=len(x); w=w[:m]; amp=(x*env[:m]*vl[:m]*(o['vel']/127)*g).astype(np.float32); P=pn[w]
        out[i0:i0+m,0]+=amp*((127-P)/256*1.4).astype(np.float32); out[i0:i0+m,1]+=amp*((128+P)/256*1.4).astype(np.float32)
    lps=(int(T[loop[0]]*SR),int(T[loop[1]]*SR)) if loop else None
    return out,lps
def save(p,o,lp,gain):
    if lp: o=o[:lp[1]]
    else:
        z=np.nonzero(np.abs(o).max(1)>1e-4)[0]; o=o[:(z[-1]+200 if len(z) else 1)]
    d=(np.clip(o*gain,-1,1)*32767).astype('<i2').tobytes(); fm=struct.pack('<HHIIHH',1,2,SR,SR*4,4,16); ch=b'fmt '+struct.pack('<I',16)+fm+b'data'+struct.pack('<I',len(d))+d
    if lp: ch+=b'smpl'+struct.pack('<I',60)+struct.pack('<9I',0,0,1000000000//SR,60,0,0,0,1,0)+struct.pack('<6I',0,0,lp[0],lp[1]-1,0,0)
    open(p,'wb').write(b'RIFF'+struct.pack('<I',len(ch)+4)+b'WAVE'+ch)
def names():
    s=open(M+'include/constants/audio.h').read(); r={}; i=0
    for l in s.splitlines():
        m=re.match(r'\s+(MUSIC|SOUND)_(\w+)\s*(?:=\s*(\w+))?,',l)
        if m:
            if m[3]: 
                try: i=int(m[3],0)
                except ValueError: pass
            r.setdefault(i,(m[1]+'_'+m[2]).lower()); i+=1
    return r
def job(a):
    i,h,nm,song=a
    try:
        if ROM[h]==0: return f'{i} {nm}: empty'
        o,lp=render(h,400 if song else 12); pk=float(np.abs(o).max())
        if pk<1e-4: return f'{i} {nm}: silent'
        save(f'R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/{"music" if song else "sounds"}/{i:03d}_{nm}.wav',o,lp,min(.5,.98/pk) if song else .9/max(pk,.3)); return f'{i} {nm}: {len(o)/SR:.1f} s, {ROM[h]} tracks, loop {[round(x/SR,2) for x in lp] if lp else None}, peak {pk:.2f}'
    except Exception as e: return f'{i} {nm}: BAD {type(e).__name__} {e}'
if __name__=='__main__':
    t,c=table(); nm=names(); a=sys.argv[1]; os.makedirs('R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/sounds',exist_ok=True); print('table',hex(t),c)
    J=[(i,ptr(t+8*i),re.sub('^music_','',nm.get(i,'x')),i<96) for i in range(c)]
    J=[j for j in J if (j[3] if a=='songs' else not j[3] if a=='sounds' else j[0]==int(a))]
    with ProcessPoolExecutor(3) as p: R=list(p.map(job,J))
    open(f'R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/{a}.log','w').write('\n'.join(R)); print('\n'.join(R) if len(R)<120 else '\n'.join(r for r in R if 'BAD' in r)[:2000]+f'\n{len(R)} done')
