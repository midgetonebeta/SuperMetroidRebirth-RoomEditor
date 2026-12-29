"""which bytes of the Fusion ROM are pulled -> list of gaps"""
import mfrom,pickle,struct
from mfrom import *
import rip_fusion_sprites as S, rip_fusion_figures as F, rip_fusion_screens as C, rip_fusion_effects as E
from rip_samus_f import runs as SR
N=len(ROM); u=zmrom.u32; M=bytearray(N); B,_=pickle.load(open('fz.pkl','rb')); done=set()
def mark(a,n,k=1):
    if 0<=a<N: M[a:a+n]=bytes([k])*min(n,N-a)
def lzm(a):
    if a in B: mark(a,B[a][1],2); done.add(a); return 1
A=S.A
for a,n in A:
    mark(a,8*n+8,3)
    for k in range(n): p=u(a+8*k)-0x8000000; mark(p,2+6*(ROM[p]|ROM[p+1]<<8),3)
for g in S.K: mark(g,S.size[g],4); mark(S.B[g][0],32*max(1,(S.size[g]+0x7ff)//0x800),5)
def gf(v): 
    g=v-0x8000000; mark(g,2+32*(ROM[g]+ROM[g+1]),6)
for a,n in SR:
    mark(a,16*n+16,6)
    for k in range(n): gf(u(a+16*k)); gf(u(a+16*k+4)); p=u(a+16*k+8)-0x8000000; mark(p,2+6*zmrom.u16(p),3)
for a,n in E.runs:
    mark(a,12*n+12,6)
    for k in range(n): gf(u(a+12*k)); p=u(a+12*k+4)-0x8000000; mark(p,2+6*zmrom.u16(p),3)
mark(0x28dd7c,0x80,5); mark(0x2de9b0,0xd80); mark(0x2df7d0,0x2e4650-0x2df7d0); mark(0x3e40dc,0x3e94fc-0x3e40dc); mark(0x561fa8,0x3800); mark(0x565b48,0x200)
for n,(g,p,m) in C.SC.items():
    for a,_ in g: lzm(a)
    for a,_ in p: mark(a,0x200,5)
    for a in m: lzm(a)
for m in C.MM.values(): lzm(m)
lzm(0x598898)
for n,(lo,hi,g,p) in F.GR.items():
    for a,_ in g: lzm(a) or mark(a,0x280)
    for a,_ in p: mark(a,0x200,5)
for k in range(98):
    g,p,b,t=[ptr(TS+20*k+4*j) for j in range(4)]; lzm(g); mark(p,0x1c0,5); lzm(b); q=min([x for x in E_ if x>t]+[t+0x2002]) if 0 else t+0x1000; mark(t,q-t,7)
mark(TS,98*20); mark(0x3f28c8,0x1000); mark(0x40801c,0x60); mark(0x5594a8,0x561fa8-0x5594a8); mark(0x3c8d58,0x900)
from collections import Counter
for n,c in zip(mfrom.AR,mfrom.CNT):
    for i in range(c):
        try: r=room(n,i)
        except IndexError: break
        for q in r['ptr']:
            if 0<q<N: lzm(q+4) or mark(q,0x40,8)
        mark(r['e'],60,8)
if __name__=='__main__':
    print('packed blocks used',len(done),'of',len(B)); left=[a for a in sorted(B) if a not in done]; print('left',[(hex(a),hex(B[a][0])) for a in left])
    # gaps
    g=[];a=0xa9000
    while a<N:
        if not M[a]:
            s=a
            while a<N and not M[a]: a+=1
            if a-s>=0x300 and len(set(ROM[s:a]))>4: g.append((s,a-s))
        else: a+=1
    print('gaps',len(g),sum(n for _,n in g)); print(' '.join(f'{s:x}+{n:x}' for s,n in g)); pickle.dump((bytes(M),left,g),open('fcover.pkl','wb'))
