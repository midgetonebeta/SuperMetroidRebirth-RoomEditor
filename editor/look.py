"""Claude's eyes for the room editor: draws every room of a project and says in words what is in it and what looks wrong.
py -3.12 look.py PROJECT   -> prints the report; writes projects/pictures/PROJECT_ROOM.png and projects/pictures/PROJECT.txt"""
import json,os,sys,re
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw
ROOT='R:/GameDev/SuperMetroidRebirth/'; PUL=ROOT+'pulled/'; PRJ=ROOT+'editor/projects/'; LAYERS=('behind','wall','front')
def asset_file(a):
    """the picture file of a piece, only ever inside pulled/"""
    f=os.path.realpath(PUL+a+'.png'); c=a.replace('/rooms/','/rooms_clear/')
    if c!=a and os.path.exists(PUL+c+'.png'): f=os.path.realpath(PUL+c+'.png')      # the same room with see-through openings
    if a.startswith('custom/') and not os.path.exists(f): f=os.path.realpath(PUL+a.replace('custom/','custom/deleted/',1)+'.png')      # rooms that use a deleted picture keep it
    b=os.path.realpath(PUL)
    if not f.startswith(b+os.sep): raise ValueError('bad picture name')
    return f
@lru_cache(400)
def asset(a): return Image.open(asset_file(a)).convert('RGBA')
BLACK=8      # this dark or darker counts as black (0 to 255); the page has the same number
CLEAR='0,100,100,100,100,0,1'
def tint(im,t,wrap=''):
    """hue (degrees), saturation, brightness and maybe contrast, level (percent) and blur (pixels) as "h,s,b,c,l,f", the same sums the page's canvas filter does"""
    if not t or t=='0,100,100': return im
    v=[float(n) for n in t.split(',')]; h,s,b,k,l,f,clear=v+[0,100,100,100,100,0,0][len(v):]; h=np.radians(h); c,z=np.cos(h),np.sin(h); L=np.array([.213,.715,.072]); I=np.eye(3)
    H=L+c*(I-L)+z*np.array([[-.213,-.715,.928],[.143,.140,-.283],[-.787,.715,.072]]); S=L+s/100*(I-L)
    a=np.asarray(im.convert('RGBA')).astype(float)
    if clear: a[a[...,:3].max(-1)<=BLACK]=0      # the 7th number: black is see-through, looked up before the colours change
    q=a[...,:3]/255
    for m in (H,S,I*b/100): q=np.clip(q@m.T,0,1)
    q=np.round(np.clip((q-.5)*k/100+.5,0,1)*255)
    if l!=100: q=np.round(255*(q/255)**(100/max(10,l)))
    a[...,:3]=q
    if f>0:                                 # soft edges: colour weighted by how solid it is, the border goes on past the edge
        f=min(f,12); m=int(np.ceil(f*3)); g=np.exp(-np.arange(-m,m+1)**2/(2*f*f)); g/=g.sum(); a=a.astype('float32'); a[...,:3]*=a[...,3:]/255
        for ax in (0,1):
            p=np.pad(a,[(m,m) if i==ax else (0,0) for i in range(3)],'wrap' if 'yx'[ax] in wrap else 'edge'); n=a.shape[ax]; a=sum(np.take(p,range(j,j+n),ax)*np.float32(w) for j,w in enumerate(g))
        a[...,:3]=np.where(a[...,3:]>0,a[...,:3]*255/np.maximum(a[...,3:],1e-6),0); a=np.round(np.clip(a,0,255))
    if clear: a[a[...,3]==0]=0
    return Image.fromarray(a.astype('uint8'),'RGBA')
@lru_cache(40)
def toned(a,t,wrap=''):
    """a whole picture in other colours; blocks are cut from it afterwards, so a blur runs on from block to block"""
    return tint(asset(a),t,wrap)
def stamp(p):
    """one piece as it looks: cut, flipped, sized, turned"""
    im=toned(p['asset'],p.get('tint'))
    if p.get('crop'): x,y,w,h=p['crop']; im=im.crop((x,y,x+w,y+h))
    if p.get('flipx'): im=im.transpose(Image.FLIP_LEFT_RIGHT)
    if p.get('flipy'): im=im.transpose(Image.FLIP_TOP_BOTTOM)
    s=max(.05,min(16,float(p.get('scale',1)))); w,h=max(1,round(im.width*s)),max(1,round(im.height*s))
    if (w,h)!=im.size: im=im.resize((min(w,4096),min(h,4096)),Image.NEAREST)
    a=float(p.get('angle',0))%360
    if a: im=im.rotate(-a,Image.NEAREST,expand=True)
    return im,round(p['x']-im.width/2),round(p['y']-im.height/2)
def layer(r,l):
    """all pieces of one layer on a clear picture as big as the room; None when there are none"""
    P=[p for p in r.get('pieces',[]) if p.get('layer','wall')==l]
    if not P: return None
    o=Image.new('RGBA',(r['w']*16,r['h']*16))
    for p in P:
        try: im,x,y=stamp(p)
        except (OSError,ValueError,KeyError): continue      # words() names the missing picture
        q=Image.new('RGBA',o.size); q.paste(im,(x,y)); o.alpha_composite(q)
    return o
def bg_pic(b):
    """the background picture in its colours; it repeats, so a blur runs on from one side to the other"""
    return toned(b['asset'],b.get('tint'),'x' if b.get('sky') else 'xy')
def ground(r):
    """the far background as it fills the room; None when the room has none"""
    b=r.get('bg')
    if not b: return None
    im=bg_pic(b); W,H=r['w']*16,r['h']*16; o=Image.new('RGBA',(W,H)); w,h=im.size
    if b.get('sky'):
        if H>h: o.paste(im.crop((0,0,1,1)).resize((W,H-h)),(0,0))
        for x in range(0,W,w): o.paste(im,(x,H-h))
    else:
        for y in range(0,H,h):
            for x in range(0,W,w): o.paste(im,(x,y))
    return o
DOOR='super_metroid/doors/blue'
OPP={'left':'right','right':'left','top':'bottom','bottom':'top'}
upright=lambda t:t.get('side') in('top','bottom')      # a door in a floor or a ceiling
def door_art(t): return toned(t.get('look') or DOOR,CLEAR if t.get('clear') else None)      # clear: its black is see-through
def door_pic(t):
    """a door as it stands: 32 x 64, the hatch towards the room"""
    im=door_art(t)
    if upright(t):              # in a floor or a ceiling: 64 x 48, the tube one block longer
        im=im.rotate(-90,expand=True); o=Image.new('RGBA',(64,48)); o.paste(im,(0,0)); o.paste(im.crop((0,16,64,32)).transpose(Image.FLIP_TOP_BOTTOM),(0,32))
        return o if t['side']=='bottom' else o.transpose(Image.FLIP_TOP_BOTTOM)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if t.get('side')=='left' else im
def door_at(t):
    """the top left corner of its picture"""
    return t['x']-16*(t.get('side')=='right'),t['y']-32*(t.get('side')=='bottom')
def lift_cols(t): return list(range(t['x']//16,(t['x']+31)//16+1))      # the columns a lift stands in
def door_cells(t):
    """the blocks a door clears"""
    x,y=t['x']//16,t['y']//16; s=t['side']
    if upright(t): return {(a,b) for a in range(x,x+4) for b in (range(y,y+3) if s=='top' else range(y-2,y+1))}
    return {(a,b) for a in ((x,x+1,x+2) if s=='left' else (x-2,x-1,x)) for b in range(y,y+4)}
def pass_pic(t,hatches=True):
    """a passage inside a room, 64 x 64: a hatch at each end and the tube between; without the hatches it is what stands behind them"""
    im=door_art(t); o=Image.new('RGBA',(64,64))
    for c,q,x in ((t.get('colour','blue'),im,0),(t.get('colour2') or t.get('colour','blue'),im.transpose(Image.FLIP_LEFT_RIGHT),32)):
        if not hatches and c!='open': q=q.copy(); q.paste((0,0,0,0),(0,0,16,64) if x==0 else (16,0,32,64))
        o.paste(q,(x,0))
    return o.rotate(-90) if t.get('dir')=='v' else o      # up and down: the first hatch on top
def tubes(r,ids):
    """for the mod: the tubes of the doors that look like another game's; the game draws its own hatch in front of them"""
    o=None
    for t in r['things']:
        if t['type']=='pass': o=o or Image.new('RGBA',(r['w']*16,r['h']*16)); o.alpha_composite(pass_pic(t,False),(t['x'],t['y'])); continue
        if t['type']!='door' or t['id'] not in ids or (t.get('look') or DOOR).startswith('super_metroid') and not upright(t) and not t.get('clear'): continue
        im=door_pic(t); o=o or Image.new('RGBA',(r['w']*16,r['h']*16))
        if t.get('colour')!='open': im=im.copy(); im.paste((0,0,0,0),{'left':(16,0,32,64),'right':(0,0,16,64),'top':(0,32,64,48),'bottom':(0,0,64,16)}[t['side']])
        o.alpha_composite(im,door_at(t))
    return o
def behind(r,far=True,ids=()):
    """background, the pieces behind the blocks and door tubes as one picture; None when there is nothing"""
    a=ground(r) if far else None
    for b in (layer(r,'behind'),tubes(r,ids)):
        if a and b: a.alpha_composite(b)
        a=a or b
    return a
def turned(im,o):
    """a block's picture as it is turned: +4 mirrored first, then quarter turns to the right"""
    if o&4: im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return im.transpose([None,Image.Transpose.ROTATE_270,Image.Transpose.ROTATE_180,Image.Transpose.ROTATE_90][o&3]) if o&3 else im
def blocks(p,r):
    """only the blocks, on a clear picture"""
    W,H=r['w'],r['h']; o=Image.new('RGBA',(W*16,H*16))
    for i,c in enumerate(r['cells']):
        if not c: continue
        x,y=i%W*16,i//W*16
        if c[0]>=0: g,a,n=p['src'][c[0]].split('/'); o.paste(turned(toned(f'{g}/rooms/{a}/{n}',c[5] if len(c)>5 else None).crop((c[1]*16,c[2]*16,c[1]*16+16,c[2]*16+16)),c[4] if len(c)>4 else 0),(x,y))
        else: o.paste((74,74,96,255),(x,y,x+16,y+16))
    return o
def draw(p,r):
    W,H=r['w'],r['h']; o=Image.new('RGBA',(W*16,H*16),(0,0,0,255)); L=behind(r)
    if L: o.alpha_composite(L)
    B=blocks(p,r)
    for t in r['things']:      # the mod clears the blocks a door stands on
        if t.get('clear') and t['type'] in('door','pass'): X,Y=door_at(t) if t['type']=='door' else (t['x'],t['y']); B.paste((0,0,0,0),(X,Y,X+(64 if t['type']=='pass' or upright(t) else 32),Y+(48 if t['type']=='door' and upright(t) else 64)))
    o.alpha_composite(B)
    L=layer(r,'wall')
    if L: o.alpha_composite(L)
    d=ImageDraw.Draw(o); C={'start':(80,255,120),'door':(80,160,255),'lift':(255,170,40),'launcher':(255,120,60),'thing':(255,80,200),'pass':(80,160,255)}
    for t in r['things']:
        x,y=t['x'],t['y']; b={'start':(x,y-24,x+16,y+16),'door':(*door_at(t),door_at(t)[0]+(64 if upright(t) else 32),door_at(t)[1]+(48 if upright(t) else 64)),'lift':(x,y,x+32,y+16),'launcher':(x-24,y-8,x+40,y+40),'pass':(x,y,x+64,y+64)}.get(t['type'],(x,y,x+16,y+16))
        if t['type']=='door':
            try: im=door_pic(t); t.get('clear') or o.paste((0,0,0,255),b); o.alpha_composite(im,b[:2])
            except (OSError,ValueError): pass
        if t['type']=='pass':
            try: im=pass_pic(t); t.get('clear') or o.paste((0,0,0,255),(x,y,x+64,y+64)); o.alpha_composite(im,(x,y))
            except (OSError,ValueError): pass
        d.rectangle((b[0],b[1],b[2]-1,b[3]-1),outline=C[t['type']]); d.text((b[0]+2,b[1]+1),label(t)[:9],fill=C[t['type']])
    L=layer(r,'front')
    if L: o.alpha_composite(L)
    return o.convert('RGB')
label=lambda t:{'start':'START','launcher':'BALL','door':'DOOR','lift':'LIFT','pass':'PASSAGE'}.get(t['type']) or t.get('def','?').split('/')[-1][:-5]
def sign(k):
    if k=='empty': return '.'
    if k=='solid': return '#'
    if 'slope' in k: return '/'
    if 'spike' in k: return '^'
    return 'b' if '"block"' in k else '?'
def grid(p,r):
    """one letter a block: . air  # solid  / slope  b breaks  ^ spikes  ? something else"""
    W=r['w']; S=[sign(k) for k in p['kinds']]; g=[S[c[3]] if c else '.' for c in r['cells']]
    for t in r['things']:                      # doors, lifts and launchers clear their own way when the mod is made
        x,y=t['x']//16,t['y']//16
        if t['type']=='door': o=door_cells(t)
        elif t['type']=='lift': o=[(a,b) for a in lift_cols(t) for b in (range(0,y) if t.get('goes')=='up' else range(y+1,r['h']))]
        elif t['type']=='pass': o=[(a,b) for a in range(x,x+4) for b in range(y,y+4)]
        elif t['type']=='launcher': o=[(x,y)]; [g.__setitem__(b*W+a,'#') for a,b in ((x-1,y),(x+1,y),(x-1,y+1),(x,y+1),(x+1,y+1)) if 0<=a<W and 0<=b<r['h']]
        else: continue
        for a,b in o:
            if 0<=a<W and 0<=b<r['h']: g[b*W+a]='.'
    return g
JUMP=6      # blocks Samus rises with a plain jump, about
def reach(r,g,start,jump=JUMP,breaks=True):
    """blocks her feet can come to from a place: walking, jumping about JUMP blocks, falling, and as a ball through gaps one block high"""
    W,H=r['w'],r['h']; stop='#/^?' if breaks else '#/^?b'
    free=lambda x,y:0<=x<W and 0<=y<H and g[y*W+x] not in stop
    best={}; q=[(*start,jump)]
    while q:
        x,y,u=q.pop()
        if not free(x,y): continue
        if y+1>=H or not free(x,y+1): u=jump
        if best.get((x,y),-1)>=u: continue
        best[(x,y)]=u
        ground=y+1>=H or not free(x,y+1)
        for d in (-1,0,1):
            if u>0 and free(x,y-1): q.append((x+d,y-1,u-1))
            if free(x,y+1): q.append((x+d,y+1,0))
            if d and (ground or u>0): q.append((x+d,y,u if ground else u-1))
            if d and ground and free(x,y-1): q.append((x+d,y-1,jump))
    return best
def words(p,r,name,rooms):
    """(facts, what looks wrong) of one room"""
    F,B=[],[]; W,H=r['w'],r['h']; g=grid(p,r); at=lambda x,y:g[y*W+x] if 0<=x<W and 0<=y<H else ' '; T=r['things']
    where={t['id']:n for n,q in rooms.items() for t in q['things']}
    for t in T:
        x,y=t['x']//16,t['y']//16; e=''
        if t['type'] in('door','lift'):
            to=where.get(t.get('to')); e=f' leads to {rooms[to]["name"]}' if to else ' leads nowhere'
            if not to: B.append(f'{label(t)} at block {x},{y} leads nowhere')
        for c in ([t.get('colour')] if t['type']=='door' else [t.get('colour','blue'),t.get('colour2') or t.get('colour','blue')] if t['type']=='pass' else []):
            need={'red':('missile','missiles'),'green':('super_missile','super missiles'),'yellow':('power_bomb','power bombs')}.get(c)
            if c: e+=f', {c}'
            if t.get('look') and 'looks like' not in e:
                e+=f', looks like {t["look"]}'
                try: asset(t['look'])
                except (OSError,ValueError): B.append(f'{label(t)} at block {x},{y}: picture {t["look"]} not found')
            if need and not any(need[0] in q.get('def','') for v in rooms.values() for q in v['things']): B.append(f'{c} door at block {x},{y} needs {need[1]}, and none lie in any room')
        F.append(f'{label(t)} [{t["id"]}] block {x},{y}'+(f' {t.get("side") or t.get("goes") or ""}').rstrip()+e+(f' speed {t["speed"]}' if 'speed' in t else ''))
        if t['type']=='start':
            if any(at(x,y-k) in '#/^?' for k in range(3)): B.append(f'Samus starts inside a wall at block {x},{y}')
            elif at(x,y+1) not in '#/b': B.append(f'Samus starts in the air at block {x},{y}')
        if t['type']=='pass' and t.get('dir')=='v':
            if any(at(x+k,y+q) not in '#/b' for k in (-1,4) for q in (1,2)): B.append(f'PASSAGE at block {x},{y} has a gap in the wall beside its tube')
        elif t['type']=='pass':
            if any(at(x+k,y+4) not in '#/b' for k in (-1,0,1,2,3,4)): B.append(f'PASSAGE at block {x},{y} has a gap in the floor under it or right beside it')
            if any(at(x+k,y-1) not in '#/b' for k in (1,2)): B.append(f'PASSAGE at block {x},{y} has no wall above it, Samus can go over it')
        if t['type']=='thing' and at(x,y) in '#?': B.append(f'{label(t)} at block {x},{y} is stuck in a wall')
    # ways through the room
    pts=[]
    for t in T:
        x,y=t['x']//16,t['y']//16
        if t['type']=='start': pts.append((f'start',(x,y)))
        if t['type']=='door': pts.append((f'{t["side"]} door at {x},{y}',(x+1,y) if upright(t) else (x+1 if t['side']=='left' else x-1,y+3)))
        if t['type']=='lift': pts.append((f'lift at {x},{y}',(min(x,W-1),max(0,y-1))))
    for n,a in pts:
        s=reach(r,g,a); far=[m for m,b in pts if b!=a and b not in s]
        if far:
            s2=reach(r,g,a,H)
            for m in far: 
                b=dict(pts)[m]
                B.append(f'from {n} to {m}: '+('a plain jump is not enough, it needs a launcher, wall jumps or more gear' if b in s2 else 'no way through, the walls close it off'))
        else:
            s3=reach(r,g,a,JUMP,False); [F.append(f'from {n} to {m}: only by breaking blocks') for m,b in pts if b!=a and b not in s3]
    # loose pieces
    if r.get('bg'):
        F.append(f'background {r["bg"]["asset"]}'+(', hangs at the bottom' if r['bg'].get('sky') else '')+(', moves slower' if r['bg'].get('far') else ''))
        try: asset(r['bg']['asset'])
        except (OSError,ValueError): B.append(f'background {r["bg"]["asset"]}: picture not found')
    cover=blocks(p,r).getchannel('A') if r.get('pieces') else None; starts=[t for t in T if t['type']=='start']
    for z,q in enumerate(r.get('pieces',[])):
        l=q.get('layer','wall'); n=f'{q["asset"]} [{q["id"]}]'
        try: im,x,y=stamp(q)
        except (OSError,ValueError,KeyError) as e: B.append(f'piece {n}: picture not found'); continue
        b=im.getbbox() or (0,0,1,1); x0,y0,x1,y1=x+b[0],y+b[1],x+b[2],y+b[3]
        F.append(f'piece z{z} {l}: {n} centre {q["x"]:g},{q["y"]:g} angle {q.get("angle",0):g} size {q.get("scale",1):g}'+(' flipped sideways' if q.get('flipx') else '')+(' upside down' if q.get('flipy') else '')+(f' cut {q["crop"]}' if q.get('crop') else '')+f' covers x {x0}-{x1} y {y0}-{y1}')
        if x1<=0 or y1<=0 or x0>=W*16 or y0>=H*16: B.append(f'piece {n} lies outside the room')
        elif l=='behind' and cover.crop((max(0,x0),max(0,y0),min(W*16,x1),min(H*16,y1))).getextrema()[0]==255: B.append(f'piece {n} is hidden: it lies behind blocks on every side')
        if l=='front' and any(x0<=t['x'] and x1>=t['x']+16 and y0<=t['y']-24 and y1>=t['y']+16 for t in starts): B.append(f'piece {n} hides Samus where she starts')
    return F,B,g
def look(name,p=None,pictures=True):
    p=p or json.load(open(PRJ+name+'.json',encoding='utf8')); R=p['rooms']; O=[f'PROJECT {name}: {p.get("title","")}, {len(R)} rooms. Coordinates of pieces are pixels from the top left, a block is 16. z is the order, higher is nearer.']; bad=[]
    os.makedirs(PRJ+'pictures',exist_ok=True)
    if sum(t['type']=='start' for r in R.values() for t in r['things'])!=1: bad.append('there must be exactly one Samus start')
    for i,r in R.items():
        F,B,g=words(p,r,i,R); bad+=[f'{r["name"]}: {b}' for b in B]
        O+=['',f'ROOM {i} "{r["name"]}" {r["w"]}x{r["h"]} blocks, picture pictures/{name}_{i}.png']+['  '+f for f in F]+['  map:']+[f'  {y:3d} '+''.join(g[y*r['w']:(y+1)*r['w']]) for y in range(r['h'])]
        if pictures: draw(p,r).save(PRJ+f'pictures/{name}_{i}.png')
    O[1:1]=['LOOKS WRONG:' if bad else 'NOTHING LOOKS WRONG.']+['  - '+b for b in bad]
    s='\n'.join(O); open(PRJ+f'pictures/{name}.txt','w',encoding='utf8').write(s); return s,bad
if __name__=='__main__': print(look(sys.argv[1])[0])
