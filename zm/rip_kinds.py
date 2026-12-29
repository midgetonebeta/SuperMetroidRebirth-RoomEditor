"""what each block of the GBA rooms does -> next to the room pictures as .json. py -3.12 rip_kinds.py zm|fusion"""
import sys,json,os,re,glob
if sys.argv[1]=='fusion': import mfrom; from mfrom import room; D='fusion'
else: from zmrom import room; D='zero_mission'
import zmrom
R='R:/GameDev/SuperMetroidRebirth/'
SL={0x11:[*range(16)],0x12:[*range(15,-1,-1)],0x13:[k//2 for k in range(16)],0x14:[8+k//2 for k in range(16)],0x15:[15-k//2 for k in range(16)],0x16:[7-k//2 for k in range(16)]}
sh='{"kind": "block", "block": "blocks/%s.json"}'
def names():
    s=open(R+'zm/mzm/include/constants/clipdata.h').read(); r={}; i=0
    s=s[s.index('CLIPDATA_AIR'):]
    for l in s.splitlines():
        m=re.match(r'\s*(CLIPDATA_\w+)(?:\s*=\s*(\w+))?,?',l)
        if m:
            if m[2] and re.match(r'^\d|0x',m[2]): i=int(m[2],0)
            if 'COUNT' in m[1]: break
            r[i]=m[1][9:]; i+=1
    return r
N=names()
def kind(c):
    if c in SL: return json.dumps({'kind':'slope','solid':SL[c],'share':192 if c<0x13 else 216,'holds':'middle'})
    if c==0: return 'empty'
    if c>=0x400: return 'solid' if c==0x401 else 'empty'
    n=N.get(c,'')
    if 'TANK' in n: return 'empty'
    if D=='zero_mission':
        for w,b in (('POWER_BOMB','shot_block_permanent_power_bomb_block'),('MISSILE_BLOCK','shot_block_permanent_super_missile_block'),('SPEEDBOOST','special_permanent_speed_block'),('CRUMBLE','special_respawning_crumble1x1'),('BOMB','bomb_block_permanent_break1x1'),('SHOT','shot_block_permanent_break1x1')):
            if w in n: return sh%b
    elif 0x50<=c<0x6C: return sh%'shot_block_permanent_break1x1'
    if c in (2,9,0x10,0x18,0x19,0x1a,0x1c,0x1d,0x1e,0x29,0x2a,0x2c,0x2d) or 'SOLID' in n or 'DOOR' in n and 'TRANSITION' not in n: return 'solid'
    return 'empty'
if __name__=='__main__':
    print({hex(k):v for k,v in N.items() if k<0x60}); n=0
    for f in glob.glob(R+f'pulled/{D}/rooms/*/*.png'):
        a,i=f.replace('\\','/').split('/')[-2:]; W,H,g=zmrom.rle(room(a,int(i[:-4]))['ptr'][3]); t=[]; c=[]
        for r in g:
            for v in r:
                k=kind(v)
                if k not in t: t.append(k)
                c.append(t.index(k))
        json.dump(dict(w=W,h=H,kinds=t,cells=c),open(f[:-4]+'.json','w')); n+=1
    print(D,n)
