"""Draws the Status (SAMUS) screen of a project with the editor's own code (screens.py), before and after the page fixes
(Darker, the game's list frames on top, see-through reserve tank box), and checks the result.
    py -3.12 menus_check.py three_games            uses the project's own Darker value, 50 if it has none
    py -3.12 menus_check.py three_games --dark 40
    py -3.12 menus_check.py three_games --file projects/older/three_games_1229_0250.json      an older copy the editor kept
Pictures: projects/pictures/menus_status_before.png and menus_status_after.png (2 times bigger, easier to look at).
The project file is not changed. It prints ALL CHECKS PASSED only when every check passed, otherwise what failed.
--root DIR stands in for R:/GameDev/SuperMetroidRebirth/ (for tests with stand-in pictures)."""
import argparse,copy,json,os,sys,tempfile,warnings
warnings.filterwarnings("ignore",category=DeprecationWarning)        # Pillow 13 calls getdata old, it still works
from PIL import Image,ImageChops,ImageFilter
import look,screens
ap=argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--dark',type=int); ap.add_argument('--root'); ap.add_argument('--file'); a=ap.parse_args()
ROOT=a.root.replace('\\','/').rstrip('/')+'/' if a.root else 'R:/GameDev/SuperMetroidRebirth/'
if a.root: screens.A=ROOT+'game/assets/'; screens.REB=ROOT+'source/Game/game/menus/rebirth.png'; look.ROOT=ROOT; look.PUL=ROOT+'pulled/'
PRJ=ROOT+'editor/projects/'; OUT=PRJ+'pictures/'; os.makedirs(OUT,exist_ok=True)
import glob
F=a.file or PRJ+a.project+'.json'; p=json.load(open(F,encoding='utf8')); m0=screens.tidy(p.get('menus')); c0=m0['parts'].get('base') or {}
if not c0.get('asset'):
    print(f'FAILED: in {F} the page (Page and boxes) of the Status screen has no picture of yours, so there is nothing to check.')
    own={k:c['asset'] for k,c in m0['parts'].items() if c.get('asset')}
    print('  Pictures of yours in its Menus tab: '+(', '.join(f'{screens.PARTS[k][0]} = {v}' for k,v in own.items()) if own else 'none, the Menus tab of this file holds no changes'))
    old=[]
    for f in sorted(glob.glob(PRJ+'older/'+a.project+'_*.json'),key=os.path.getmtime,reverse=True):
        try: b=((json.load(open(f,encoding='utf8')).get('menus') or {}).get('parts') or {}).get('base') or {}
        except (ValueError,OSError): continue
        if b.get('asset'): old.append((f,b['asset']))
    if old:
        print('  Older copies the editor kept that do have a page picture (newest first):')
        for f,v in old[:5]: print(f'    {os.path.relpath(f,ROOT+"editor")}  ({v})')
        print(f'  Check one with: py -3.12 menus_check.py {a.project} --file {os.path.relpath(old[0][0],ROOT+"editor")}')
    else: print('  No older copy in projects/older has a page picture either.')
    sys.exit(1)
before=copy.deepcopy(m0); [before['parts']['base'].pop(k,None) for k in('dark','frames','reserve')]
after=copy.deepcopy(m0); after['parts']['base'].update(dark=a.dark if a.dark is not None else c0.get('dark') or 50,frames=True,reserve=True); after=screens.tidy(after)
bad=[]; lines=[]
def ok(t,good): lines.append(('ok   ' if good else 'FAIL ')+t); good or bad.append(t)
def note(t): lines.append('note '+t)
def lum(px): r,g,b=(((v/255)/12.92 if v/255<=.04045 else ((v/255+.055)/1.055)**2.4) for v in px[:3]); return .2126*r+.7152*g+.0722*b
def ratio(x,y): x,y=max(x,y),min(x,y); return (x+.05)/(y+.05)
def render(m): k={}; o=screens.draw('status',m,k)[0].convert('RGB'); return o,k.get('base',[])
pb,wb=render(before); pa,wa=render(after)
for n,i in(('before',pb),('after',pa)): i.resize((i.width*2,i.height*2),Image.NEAREST).save(OUT+f'menus_status_{n}.png')
e=screens.data('pause/pause.json')['equipment']; base=e['base']; BX,BY=base['x']+screens.OX,base['y']+screens.OY; d=after['parts']['base']['dark']
# 1 the titles on the page (SUPPLY, SUIT, ...) against what is right around them
allw=Image.new('L',pa.size)
for _,k in wa: allw=ImageChops.lighter(allw,k)
def words(img,W,tag):
    worst=99
    for t,k in W:
        ring=ImageChops.subtract(k.filter(ImageFilter.MaxFilter(5)),allw); tp=[img.getpixel(q) for q in zip(*_pts(k))]; rp=[img.getpixel(q) for q in zip(*_pts(ring))]
        if not tp or not rp: continue
        fg=sum(map(lum,tp))/len(tp); bg=sorted(map(lum,rp))[len(rp)//2]; r=ratio(fg,bg); worst=min(worst,r)
        if tag=='after': ok(f'title {t}: contrast {r:.1f} to 1 (was {words.was.get(t,0):.1f}), 3 or more reads well',r>=3)
        else: words.was[t]=r
    return worst
def _pts(k):
    w,h=k.size; px=k.load(); xs=[];ys=[]
    for y in range(h):
        for x in range(w):
            if px[x,y]: xs.append(x); ys.append(y)
    return xs,ys
words.was={}; words(pb,wb,'before'); words(pa,wa,'after')
if not wa: ok('the page has titles to check',False)
# 2 the list frames: the page picture as the mod writes it holds every frame pixel of the game's own page above the button bar
pic=screens.picture('base',base['picture'],after); F=screens.frames(base['picture'])
fp=[(x,y) for y in range(min(200,F.height)) for x in range(F.width) if F.getpixel((x,y))[3]]
same=sum(pic.getpixel(q)==F.getpixel(q) for q in fp)
ok(f'list frames: {same} of {len(fp)} frame pixels of the game page are in the new page picture',fp and same==len(fp))
vis=[(x+BX,y+BY) for x,y in fp if 0<=x+BX<pa.width and 0<=y+BY<pa.height]; seen=sum(pa.getpixel(q)==F.getpixel((q[0]-BX,q[1]-BY))[:3] for q in vis)
note(f'on the screen {seen} of {len(vis)} frame pixels show as they are; the rest lie under labels, Samus or the reserve box, which the game draws on top')
# 3 the black reserve tank box: where it was black, the screen shows what lies under it
rn,(rx,ry)=screens.reserve(); G=screens.game(rn); X,Y=rx+BX,ry+BY; blk=[(x,y) for y in range(G.height) for x in range(G.width) if G.getpixel((x,y))[3] and max(G.getpixel((x,y))[:3])<=look.BLACK]
real=screens.box; screens.box=lambda m:Image.new('RGBA',G.size) if m is after else real(m); pu,_=render(after); screens.box=real
inb=[(x+X,y+Y) for x,y in blk if 0<=x+X<pa.width and 0<=y+Y<pa.height]
ok(f'reserve tank box: {sum(pa.getpixel(q)==pu.getpixel(q) for q in inb)} of {len(inb)} of its black pixels now show the page under them (before: {sum(pb.getpixel(q)==pu.getpixel(q) for q in inb)})',bool(blk) and all(pa.getpixel(q)==pu.getpixel(q) for q in inb))
# 4 the page picture stops above the button bar (screen row 199 down stays see-through)
ok('nothing of the page picture lies over the button bar (its rows 200 and down are see-through)',all(pic.getpixel((x,y))[3]==0 for y in range(200,pic.height) for x in range(pic.width)))
# 5 Darker: the own picture is darker and no darkened colour turned see-through
c=after['parts']['base']; lo=screens.art(c); hi=screens.art({**c,'dark':0}); al=lambda i:sum(1 for v in i.getchannel('A').getdata() if v)
L=lambda i:sum(lum(q) for q in i.getdata() if q[3])/max(1,al(i))
ok(f'Darker {d}%: brightness of your picture {L(hi):.2f} -> {L(lo):.2f}, see-through pixels unchanged ({al(hi)} = {al(lo)})',L(lo)<L(hi) and al(lo)==al(hi))
# 6 the top edge of the own picture
q=Image.new('RGBA',pic.size); s=screens.art(c); z=screens.num(c.get('scale'),.02,16,1)
if z!=1: s=s.resize((max(1,round(s.width*z)),max(1,round(s.height*z))),Image.NEAREST if z>=1 else Image.BOX)
q.paste(s,(int(c.get('x',0)),int(c.get('y',0)))); b=q.getbbox()
if b:
    top=b[1]+base['y']; note(f'your picture covers screen rows {top} to {b[3]+base["y"]-1} and columns {b[0]} to {b[2]-1} (screen 256 x 224)')
    if top<33: note(f'it reaches {33-top} rows into the top 32, where the energy row and the SAMUS title are')
# 7 the mod gets the new pictures at the game's own names, the reserve box without black
with tempfile.TemporaryDirectory() as t:
    O=t+'/'; n=screens.build({'menus':after},O,lambda f,v:None)
    ok(f'mod: page picture written ({n} pictures in all)',os.path.exists(O+base['picture']))
    ok('mod: reserve tank box written with no black left',os.path.exists(O+rn) and not any(v[3] and max(v[:3])<=look.BLACK for v in Image.open(O+rn).convert('RGBA').getdata()))
print('\n'.join(lines)); print(f'Pictures: {OUT}menus_status_before.png and menus_status_after.png')
if bad: print(f'\n{len(bad)} CHECK(S) FAILED, see FAIL above.'); sys.exit(1)
print('\nALL CHECKS PASSED (on the drawn screen; the game itself is not checked by this)')
