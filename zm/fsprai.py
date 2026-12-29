import mfrom,pickle,bisect,collections,struct
from mfrom import *
u=zmrom.u32; n=len(ROM); W=struct.unpack('<%dI'%(n//4),ROM)
th=lambda v:0x8000000<v<0x80A9000 and v&1
# pointer tables of code
T=[];i=0
while i<len(W):
    j=i
    while j<len(W) and th(W[j]): j+=1
    if j-i>=40: T.append((i*4,j-i))
    i=max(j,i+1)
print([(hex(a),k) for a,k in T])
A=pickle.load(open('../pulled/fusion/anims.pkl','rb')); S={a+0x8000000:n for a,n in A}
use=collections.defaultdict(list)
for i,v in enumerate(W[:0xA9000//4]):
    if v in S: use[v-0x8000000].append(i*4)
print(len(A),'animations; in code',len(use)); 
gl=sorted({zmrom.ptr(0x79A5D8+4*i) for i in range(191)}); pickle.dump((T,dict(use)),open('fsprai.pkl','wb'))
log=open('../pulled/fusion/sprites.log').read()
import re
