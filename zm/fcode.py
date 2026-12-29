"""small reader for the Fusion code: which data is loaded to which place in video memory, function by function. -> fcode.log, fcode.pkl"""
import mfrom,struct,pickle,collections
R=mfrom.ROM; H=lambda a:R[a]|R[a+1]<<8; W=lambda a:struct.unpack_from('<I',R,a)[0]
B,refs=pickle.load(open('fz.pkl','rb'))
def scan(lo=0xC0,hi=0xA9000):
    reg=[None]*8; sp={}; fn=lo; out=[]; dma={}
    a=lo
    while a<hi:
        x=H(a); op=x>>11
        if x&0xFF00==0xB500: fn=a; reg=[None]*8; dma={}
        if op==9:
            t=(a+4&~3)+(x&255)*4; reg[x>>8&7]=W(t) if t+4<=len(R) else None
        elif op==4: reg[x>>8&7]=x&255
        elif op==5: pass
        elif op in(6,7):
            r=x>>8&7
            if reg[r] is not None: reg[r]=(reg[r]+((x&255) if op==6 else -(x&255)))&0xFFFFFFFF
        elif op==0:
            s=reg[x>>3&7]; reg[x&7]=None if s is None else (s<<(x>>6&31))&0xFFFFFFFF
        elif op==1:
            s=reg[x>>3&7]; reg[x&7]=None if s is None else s>>(x>>6&31)
        elif op==3:
            s=reg[x>>3&7]; q=x>>6&7; v=q if x&0x400 else reg[q]
            reg[x&7]=None if s is None or v is None else (s-v if x&0x200 else s+v)&0xFFFFFFFF
        elif x&0xFC00==0x4000:
            r=x&7; s=reg[x>>3&7]; k=x>>6&15
            if k==12 and s is not None and reg[r] is not None: reg[r]|=s
            elif k not in(8,10,11): reg[r]=None
        elif x&0xFC00==0x4400:
            d=(x&7)|(x>>4&8); s=x>>3&15
            if x>>8&3==2 and d<8: reg[d]=reg[s] if s<8 else sp.get(s)
            elif x>>8&3==2: sp[d]=reg[s] if s<8 else None
        elif op==0xC:    # str word
            d=reg[x>>3&7]; v=reg[x&7]; o=(x>>6&31)*4
            if d is not None and 0x40000B0<=d+o<=0x40000DC:
                dma[d+o]=v
                if d+o in(0x40000DC,): 
                    s,t=dma.get(0x40000D4),dma.get(0x40000D8); out.append((fn,a,'dma',s,t,v))
        elif op==0xD: reg[x&7]=None; 
        elif x&0xF000 in(0x5000,0x7000,0x8000,0x9000,0x6000):
            if x&0x0800 or x&0xF000==0x5000 and x>>9&7>=3: 
                reg[(x>>8&7) if x&0xF000==0x9000 else x&7]=None
        elif op==0x1E and H(a+2)>>11==0x1F:
            o=(x&0x7FF)<<12|(H(a+2)&0x7FF)<<1; o-=0x800000 if o&0x400000 else 0; t=a+4+o
            stk=None; out.append((fn,a,t,*reg[:4])); reg[:4]=[None]*4; a+=2
        a+=2
    return out
if __name__=='__main__':
    o=scan(); c=collections.Counter(x[2] for x in o if x[3] and x[3]-0x8000000 in B); print(c.most_common(8)); d=collections.Counter(x[2] for x in o if x[4] and 0x5000000<=x[4]<0x7000400); print(d.most_common(8))
    pickle.dump(o,open('fcode.pkl','wb'))
