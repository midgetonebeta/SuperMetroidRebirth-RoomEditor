"""all packed (LZ77) blocks of the Fusion ROM that something points to -> pickle"""
import mfrom,zmrom,struct,pickle,collections
ROM=mfrom.ROM; n=len(ROM); W=struct.unpack('<%dI'%(n//4),ROM)
refs=collections.defaultdict(list)
for i,v in enumerate(W):
    if 0x8000000<=v<0x8000000+n: refs[v-0x8000000].append(i*4)
def lz2(a):
    if ROM[a]!=0x10: return None
    m=W[a//4]>>8 if a%4==0 else 0
    if not 32<=m<=0x20000: return None
    b=a+4; o=bytearray()
    try:
        while len(o)<m:
            f=ROM[b]; b+=1
            for k in range(7,-1,-1):
                if len(o)>=m: break
                if f>>k&1:
                    v=ROM[b]<<8|ROM[b+1]; b+=2; d=(v&0xFFF)+1
                    if d>len(o): return None
                    for _ in range((v>>12)+3): o.append(o[-d])
                else: o.append(ROM[b]); b+=1
    except IndexError: return None
    return bytes(o[:m]),b
B={}
for a in sorted(refs):
    if a%4==0 and ROM[a]==0x10:
        r=lz2(a)
        if r: B[a]=(len(r[0]),r[1]-a)
if __name__=='__main__':
    print(len(B),'blocks',sum(v[1] for v in B.values()),'bytes packed of',n); c=collections.Counter(v[0] for v in B.values()); print(c.most_common(20))
    a0=None; l=sorted(B); 
    for a in l: print(hex(a),hex(B[a][0]),[hex(x) for x in refs[a][:3]]) if B[a][0] not in () and 0 else None
    pickle.dump((B,{a:refs[a] for a in B}),open('fz.pkl','wb'))
