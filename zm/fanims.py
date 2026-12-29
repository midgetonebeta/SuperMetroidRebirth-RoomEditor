"""all Fusion animations {oam, time}.. 0 0 that something points to, wider than the first scan -> fanims.pkl"""
import mfrom,struct,pickle
from mfrom import *
u=zmrom.u32; N=len(ROM); W=struct.unpack('<%dI'%(N//4),ROM); PT={v-0x8000000 for v in W if 0x8280000<=v<0x8000000+N}
def okf(p):
    if not 0x280000<=p<N-600 or p%2: return 0
    c=ROM[p]|ROM[p+1]<<8
    if not 0<c<=128: return 0
    for k in range(c):
        a0=ROM[p+3+6*k]; 
        if a0>>6==3 or a0&3==2: return 0
    return 1
def isanim(a):
    n=0
    while n<130 and a+8*n+8<=N:
        p,t=W[a//4+2*n],W[a//4+2*n+1]
        if p==0 and t==0: return n
        if not 0x8280000<=p<0x8000000+N or not 0<t<=0x3ff or not okf(p-0x8000000): return 0
        n+=1
    return 0
if __name__=='__main__':
    # start: pointed to, or right behind another animation's end
    S={}
    for a in sorted(PT):
        if a%4==0:
            n=isanim(a)
            if n: S[a]=n
    a=0x280000
    while a<N-16:
        n=isanim(a)
        if n: S.setdefault(a,n); a+=8*n+8
        else: a+=4
    # drop tails of longer ones that nobody points to
    old=dict(pickle.load(open('../pulled/fusion/anims.pkl','rb'))); L=sorted(S.items()); print(len(L),'new scan; old',len(old),'only old',len(set(old)-set(S)),'only new',len(set(S)-set(old)))
    pickle.dump(L,open('fanims.pkl','wb')); d=[a for a in S if a not in old]; import collections; print(sorted(collections.Counter(hex(a>>16) for a in d).items()))
