import mfrom
from mfrom import *
DM={(0,0):(1,1),(0,1):(2,2),(0,2):(4,4),(0,3):(8,8),(1,0):(2,1),(1,1):(4,1),(1,2):(4,2),(1,3):(8,4),(2,0):(1,2),(2,1):(1,4),(2,2):(2,4),(2,3):(4,8)}
def oam(a):
    e=[]
    for k in range(zmrom.u16(a)):
        x0,x1,x2=[zmrom.u16(a+2+6*k+2*j) for j in range(3)]; y=(x0&255)-(256 if x0&128 else 0); x=(x1&511)-(512 if x1&256 else 0)
        e.append((x,y,*DM[x0>>14,x1>>14],('X' if x1&0x1000 else '')+('Y' if x1&0x2000 else ''),x2&1023,x2>>12))
    return e
