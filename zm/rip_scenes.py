"""Zero Mission menus, cutscenes, intro, ending and gallery: follows the loading code of the mzm notes step by step
and draws what then stands in video memory. py -3.12 rip_scenes.py -> pulled/zero_mission/scenes/<file>/..., scenes.log"""
from zmrom import *; from zmdraw import pal
from rip_sprites import tiles,compose,bounds,SHOW,D
from PIL import Image
import os,collections,sys,json
OUT='R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/scenes/'
SY={}; ALLC={}
for r_,_,fs in os.walk(M+'src'):
    for f in fs:
        if f.endswith('.c'):
            s=open(os.path.join(r_,f),encoding='utf8').read(); ALLC[os.path.relpath(os.path.join(r_,f),M+'src').replace('\\','/')]=s
def usonly(s):
    """drop the parts for other regions / debug"""
    o=[]; st=[]
    for l in s.split('\n'):
        t=l.strip()
        if t.startswith('#if'):
            on=True
            if re.match(r'#ifdef (REGION_(?!US)|DEBUG|BUGFIX|NON_MATCHING)|#if defined\((REGION_(?!US)|DEBUG)',t): on=False
            if re.match(r'#ifndef REGION_US|#ifndef MODERN',t): on='MODERN' in t
            st.append(on)
        elif t.startswith('#else'): st[-1]=not st[-1]
        elif t.startswith('#elif'): st[-1]=not st[-1] and 'REGION_US' in t
        elif t.startswith('#endif'): st.pop()
        elif all(st): o.append(l)
    return '\n'.join(o)
for k in ALLC: ALLC[k]=usonly(ALLC[k])
for k,s in ALLC.items():
    if k.startswith('data/'):
        for t,n,p in re.findall(r'const (u8|u16|u32|s8|s16) (s\w+)\[[^=;]*?\]\s*=\s*\{\s*#include "extracted/data/(\S+?)\.inc"\s*\}',s): SY[n]=p
USED=set()
def size(p): e=DB[p]; return int(e['count'],16)*e.get('size',1) if isinstance(e['count'],str) else int((e['count'].get('us') or list(e['count'].values())[0]),16)*e.get('size',1)
def data(n,unpack):
    p=SY[n]; USED.add(p); a=addr(p); return lz(a) if unpack and ROM[a]==0x10 else ROM[a:a+size(p)]
PAGES={}
for s in ALLC.values():
    for n,b in re.findall(r'struct (?:CutscenePageData|TitleScreenPageData|\w*PageData) (s\w+)\[\w*\] = \{(.*?)\n\};',s,re.S):
        PAGES[n]=[dict(re.findall(r'\.(\w+) = ([^,\n]+)',e)) for e in re.findall(r'\{([^{}]*)\}',b)]
CONST=dict(VRAM_BASE=0x6000000,VRAM_OBJ=0x6010000,PALRAM_BASE=0x5000000,PALRAM_OBJ=0x5000200,PALRAM_SIZE=0x400,PAL_SIZE=0x200,PAL_ROW_SIZE=32,PAL_ROW=16,VRAM_SIZE=0x18000,BGCNT_VRAM_TILE_SIZE=0x800,BGCNT_VRAM_CHAR_SIZE=0x4000,EWRAM_BASE=0x2000000,VRAM_OBJ_SIZE=0x8000,VRAM_BG_SIZE=0x10000,BGCNT_SIZE_256x256=0,BGCNT_SIZE_512x256=1,BGCNT_SIZE_256x512=2,BGCNT_SIZE_512x512=3,BGCNT_HIGH_PRIORITY=0,BGCNT_HIGH_MID_PRIORITY=1,BGCNT_LOW_MID_PRIORITY=2,BGCNT_LOW_PRIORITY=3)
def ev(x):
    x=x.strip()
    x=re.sub(r'\((?:void|u8|u16|u32|vu16|const \w+)\s*\*?\)','',x)
    def sz(m):
        n=m[1].strip()
        if n in SY: return str(size(SY[n]))
        return {'u16':'2','u8':'1','u32':'4'}.get(n,'None')
    x=re.sub(r'sizeof\(([^()]*)\)',sz,x)
    x=re.sub(r'BGCNT_TO_VRAM_CHAR_BASE\(',r'(0x6000000+0x4000*',x); x=re.sub(r'BGCNT_TO_VRAM_TILE_BASE\(',r'(0x6000000+0x800*',x)
    x=re.sub(r'(s\w+)\[(\w+)\]\.(\w+)',lambda m:str(ev(PAGES[m[1]][int(m[2])][m[3]])) if m[1] in PAGES and m[2].isdigit() else 'None',x)
    x=re.sub(r'\b[A-Z][A-Z_0-9x]+\b',lambda m:str(CONST[m[0]]) if m[0] in CONST else m[0],x)
    if not re.fullmatch(r'[\d\sxa-fA-F+\-*/()|<>&]+',x): return None
    try: return int(eval(x))
    except Exception: return None
def args(s,i):
    d=0; o=['']
    while True:
        c=s[i]
        if c=='(':
            d+=1
            if d>1: o[-1]+=c
        elif c==')':
            d-=1
            if not d: return o,i
            o[-1]+=c
        elif c==',' and d==1: o.append('')
        else: o[-1]+=c
        i+=1
class St:
    def __init__(s): s.v=bytearray(0x18000); s.p=bytearray(0x400); s.w={}; s.maps={}; s.cnt={}; s.log=[]; s.obj=[]
def colours(p): return [tuple(((v>>k&31)*255+15)//31 for k in(0,5,10)) for v in struct.unpack('<%dH'%(len(p)//2),p)]
def mapimg(st,off,n,char,big=False,wide=0):
    P=colours(bytes(st.p[:0x200])); ch={}; W=64 if wide else 32; H=max(1,(n//2+W-1)//W) if not wide else 32*((n//0x1000) or 1)
    im=Image.new('RGBA',(W*8,H*8)); hit=0
    for i in range(n//2):
        x=st.v[off+2*i]|st.v[off+2*i+1]<<8
        if x not in ch:
            q=Image.new('RGBA',(8,8)); px=q.load(); t=x&0x3FF; a=char*0x4000+t*(64 if big else 32)
            for y in range(8):
                for X in range(8):
                    if big: c=st.v[a+y*8+X] if a+y*8+X<0x10000 else 0; b=0
                    else: z=st.v[a+y*4+X//2] if a+y*4+X//2<0x10000 else 0; c=z>>4 if X&1 else z&15; b=(x>>12)*16
                    if c: px[7-X if x&0x400 else X,7-y if x&0x800 else y]=P[b+c]+(255,)
            ch[x]=q
        if wide: s,k=divmod(i,1024); cx,cy=(s%2)*32+k%32,(s//2)*32+k//32
        else: cx,cy=i%32,i//32
        im.paste(ch[x],(cx*8,cy*8))
    return im
CALL=re.compile(r'\b(CallLZ77UncompVram|LZ77UncompVram|LZ77UncompVRAM|CallLZ77UncompWram|LZ77UncompWram|DmaTransfer|DMA3_COPY_16|DMA3_COPY_32|SEND_TO_PALRAM|SEND_TO_VRAM|DMA_SET|BitFill|CREATE_BGCNT)\(')
ismap=lambda n:SY[n].endswith(('.tt','.tm')) or bool(re.search('TileTable|Tilemap|TileMap',n))
def functions(s):
    for m in re.finditer(r'^(?:static )?[\w\* ]+?\b(\w+)\(([^;{}]*)\)\s*\n\{(.*?)^\}',s,re.S|re.M): yield m[1],m[3]
def run(f,w=None):
    if w is None: OLD=run(f,{}) if f.startswith('cutscenes/kraid') else None; w=OLD[1].w if OLD else {}
    s=re.sub(r'//[^\n]*|/\*.*?\*/','',ALLC[f],flags=re.S); st=St(); st.w=dict(w); name=os.path.basename(f)[:-2]; out=[]; pend=[]; base=os.path.join(OUT,name); 
    glob=[tuple(ev(a) for a in args(s,m.end()-1)[0]) for m in CALL.finditer(s) if m[1]=='CREATE_BGCNT' and 'define' not in s[max(0,m.start()-10):m.start()]]
    loaded=[]     # gfx in place: (start,end)
    def chars(sb,loc):
        c=[x[0] for x in loc if x[1]==sb and x[0] is not None]
        for p in re.findall(r's\w*Pages?Data',s):
            for e in PAGES.get(p,[]):
                if ev(e.get('tiletablePage','x'))==sb: c.append(ev(e['graphicsPage']))
        c+=[x[0] for x in glob if x[1]==sb and x[0] is not None]
        return c or [0,2,1,3]
    def wide(sb,loc): return any(x[1]==sb and len(x)>3 and x[3] in(1,3) for x in loc+glob)
    def flush(fn,loc):
        nonlocal pend
        if not pend: return
        done=[]
        for n,off,ln in pend:
            sb=off//0x800; best=None
            for c in dict.fromkeys(chars(sb,loc)):
                im=mapimg(st,off,ln,c,False,wide(sb,loc) and ln>0x800); q=len(im.convert('RGB').getcolors(99999) or [])
                if best is None or q>best[0]+2: best=(q,im,c)
            q,im,c=best
            if q<2 or SHOW(n[1:]).startswith(DROP) and 'before_ruins_test_chozo_wall' not in SHOW(n[1:]) or (name=='chozodia_escape' and 'flash' in SHOW(n[1:])): continue
            if q<3 and False: continue
            p=f'{base}/{SHOW(n[1:])}.png'; k=2
            while os.path.exists(p) and p in seen: p=f'{base}/{SHOW(n[1:])}_{k}.png'; k+=1
            os.makedirs(base,exist_ok=True)
            b=im.tobytes()
            if b in same: continue
            same.add(b); seen.add(p); im.save(p); out.append(f'{name}/{os.path.basename(p)} {im.size} {fn} char {c} colours {q}'); done.append(im)
        pend=[]
    seen=set(); same=set(); palin=False; live=set()
    for fn,body in functions(s):
        loc=[tuple(ev(a) for a in args(body,m.end()-1)[0]) for m in CALL.finditer(body) if m[1]=='CREATE_BGCNT']; i=0
        for m in CALL.finditer(body):
            if m[1] in ('CREATE_BGCNT','BitFill') or m.start()<i: continue
            a,e=args(body,m.end()-1); 
            if m[1] in('DmaTransfer','DMA_SET'): a=a[1:]
            if len(a)<2: continue
            src,dst=a[0].strip(),a[1].strip()
            if m[1]=='SEND_TO_PALRAM': pass
            sm=re.match(r'^\(?&?\(?(s[A-Z]\w+)(?:\[(.*)\])?\)?$',re.sub(r'\((?:void|const \w+|u8|u16|u32)\s*\*?\)','',src)); d=ev(dst); n=None
            key=re.sub(r'\s|\(void\*\)','',dst)
            if sm and sm[1] in SY:
                n=sm[1]
                try: b=data(n,'LZ77' in m[1])
                except Exception as x: st.log.append(f'{n}: {type(x).__name__} {x}'); continue
                if sm[2]:
                    o=ev(sm[2]); el=2 if SY[n].endswith('.pal') else 1
                    if o is None: o=0
                    b=b[o*el:]
            else:
                kk=re.sub(r'\s|\(void\*\)','',src)
                if kk in st.w: n,b=st.w[kk]
                else: continue
            if d is None or d<0x5000000: st.w[key]=(n,b); continue
            if 'LZ77' not in m[1] and len(a)>2:
                z=ev(a[2])
                if z: b=b[:z*(2 if 'DMA3_COPY_16' in m[1] else 1)]
            if d<0x6000000:
                if d-0x5000000<0x200 and pend and palin: flush(fn,loc) if False else None
                if d-0x5000000<0x200: palin=True
                o=d-0x5000000; st.p[o:o+len(b)]=b; st.p=st.p[:0x400]; continue
            o=d-0x6000000
            if o<0x10000 and any(not(o+len(b)<=x or o>=y) for _,x,y in [(0,p[1],p[1]+p[2]) for p in pend]) : flush(fn,loc)
            elif o<0x10000 and not ismap(n) and pend and any(o<=y<o+len(b) for y in live): flush(fn,loc); live=set()
            if o<0x10000 and not ismap(n): live|={o}
            st.v[o:o+len(b)]=b; st.v=st.v[:0x18000]; st.palnew=False
            if o>=0x10000: st.obj.append((fn,n,o,len(b)))
            elif ismap(n): pend.append((n,o,len(b)))
        flush(fn,loc)
        if st.obj: snaps.setdefault(f,[]).append((fn,bytes(st.v[0x10000:]),bytes(st.p[0x200:]),[x[1] for x in st.obj])); st.obj=[]
    left=[v[0] for v in st.w.values() if ismap(v[0])]
    return out,st,left
snaps={}
St.palnew=True

def scene(name,pals,gfx,maps,big=False,comp=True):
    """pals: [(symbol,place)] in colours*2 bytes; gfx: [(symbol,address)]; maps: [(symbol,char block[,wide])] from the back to the front"""
    st=St(); base=OUT+name; os.makedirs(os.path.dirname(base),exist_ok=True); r=[]
    for n,o in pals: b=data(n,False); st.p[o:o+len(b)]=b; st.p=st.p[:0x400]
    for n,o in gfx: b=data(n,True); st.v[o:o+len(b)]=b; st.v=st.v[:0x18000]
    keep=bytes(st.v); top=None
    for m in maps:
        n,c=m[:2]; b=data(n,True); q=St(); q.p=st.p; q.v=bytearray(keep)+bytearray(b)
        im=mapimg(q,0x18000,len(b)//2*2,c,big,len(m)>2 and m[2]); im.save(f'{base}_{SHOW(n[1:])}.png' if len(maps)>1 else base+'.png'); r.append(im)
        if top is None: top=Image.new('RGBA',(max(im.width,256),max(im.height,256)))
        top.alpha_composite(im)
    if len(maps)>1 and comp: top.save(base+'.png')
    return top
def manual():
    R=32; k=0
    for i in range(8):
        P=[(f'sEndingImage_Palette_{i}',0)]; scene(f'ending/ending_{i}_a',P,[(f'sEndingImage_TopGfx_{i}',0)],[(f'sEndingImage_TopTileTable_{i}',0)]); scene(f'ending/ending_{i}_b',P,[(f'sEndingImage_BottomGfx_{i}',0x8000)],[(f'sEndingImage_BottomTileTable_{i}',2)]); k+=2
    for i in range(13):
        P=[(f'sFusionGallery_Palette_{i}',0)]; scene(f'fusion_gallery/fusion_{i:02d}_a',P,[(f'sFusionGallery_TopGfx_{i}',0)],[(f'sFusionGallery_TopTileTable_{i}',0)]); scene(f'fusion_gallery/fusion_{i:02d}_b',P,[(f'sFusionGallery_BottomGfx_{i}',0x8000)],[(f'sFusionGallery_BottomTileTable_{i}',2)])
    T='sTourianEscape'
    scene('title/title',[('sTitleScreenPal',0)],[('sTitleScreenTitleGfx',0xC000),('sTitleScreenSpaceBackgroundGfx',0x4000),('sTitleScreenSpaceBackgroundDecorationGfx',0xA400)],[('sTitleScreenSpaceBackgroundTileTable',1),('sTitleScreenTitleTileTable',3)])
    scene('title/title_ground',[('sTitleScreenPal',0)],[('sTitleScreenTitleGfx',0xC000),('sTitleScreenSpaceBackgroundGfx',0x4000),('sTitleScreenSpaceBackgroundDecorationGfx',0xA400),('sTitleScreenSpaceAndGroundBackgroundGfx',0x4000)],[('sTitleScreenSpaceBackgroundTileTable',1)])
    G=[('sGameOverTextAndBackgroundGfx',0x4000),('sGameOverTextPromptEnglishGfx',0xA800)]; scene('game_over/game_over',[('sGameOverMenuPal',0)],G,[('sGameOverBackgroundTileTable',1),('sGameOverTextTileTable',1),('sGameOver_454520',1)])
    F=[('sFileSelectCharactersGfx',0x400),('sFileSelectOptionsTextEnglishGfx',0xC00),('sFileSelectChozoBackgroundGfx',0x8000)]; FP=[('sFileSelectPal',0),('sFileSelect_4548f8',0x1C0)]
    scene('file_select/file_select',FP,F,[('sFileSelectChozoBackgroundTileTable',2),('sFileSelect3BigPanelsTileTable',0),('sFileSelectMenuTileTable',0)])
    scene('file_select/options',FP,F,[('sFileSelectChozoBackgroundTileTable',2),('sFileSelectOptionsTileTable',0)])
    for n in ('1Small2Big','2Big1Small'): scene('file_select/panels_'+n.lower(),FP,F,[(f'sFileSelect{n}PanelsTileTable',0)])
    PP=[('sMinimapTilesPal',0),('sPauseScreen_3fcef0',0xA0)]; PG=[('sMinimapTilesGfx',0x8000),('sMinimapTilesAreaNamesEnglishGfx',0xA800),('sMotifBehindWireframeSamusGfx',0),('sPauseScreenHudGfx',0x1000),('sMinimapLettersGfx',0x7400),('sEquipmentNamesEnglishGfx',0x6000),('sMenuNamesEnglishGfx',0xC00)]
    for n in ('MapScreenVisorOverlayTilemap','MapScreenOverlayTilemap','WorldMapOverlayTilemap','StatusScreenTilemap','StatusScreenBackgroundTilemap','EasySleepTilemap','MapScreenTextBg0TileTable'): scene('pause/'+SHOW(n),PP,PG,[('s'+n,0)])
    scene('pause/debug_menu_tile_parts',PP,PG,[('sDebugMenuTileParts',2)])
    for n in ('Brinstar','Kraid','Norfair','Ridley','Tourian','Crateria','Chozodia','Test'): scene('map/'+n.lower(),PP,PG,[(f's{n}Minimap',2)])
    scene('pause/chozo_hint',PP,[('sChozoHintBackgroundGfx',0),('sMinimapTilesGfx',0x8000)],[('sChozoHintBackgroundTileTable',0)])
    for i,e in enumerate((None,'sSamusCloseUpEyesGfx_1')):
        pass
    scene('close_up/samus',[('sSamusCloseUpPal',7*R)],[('sSamusCloseUpGfx',0x9000)],[('sSamusCloseUpBackgroundMap',2)])
    C=[('sCreditsChozoWallPal',0),('sCreditsCharactersPal',13*R)]
    scene('credits/chozo_wall',C,[('sCreditsChozoWallBackgroundGfx',0)],[('sCreditsChozoWallBackgroundTileTable',0)]); scene('credits/chozo_wall_bottom',C,[('sCreditsChozoWallBottomGfx',0x8000)],[('sCreditsChozoWallBottomTileTable',2)])
    B='sBeforeRuinsTest'; p=[(B+'ChozoWallPal',0)]
    scene('before_ruins_test/grey_voice',p,[(B+'ChozoWallBackgroundGfx',0),(B+'YoungSamusAndGreyVoiceGfx',0)],[(B+'YoungSamusAndGreyVoiceTileTable',0)])
    W=[(B+'ChozoWallSidesPal',0)]; scene('before_ruins_test/wall_right',W,[(B+'RightSideOfChozoWallGfx',0x8000)],[(B+'RightSideOfChozoWallTileTable',2)]); scene('before_ruins_test/wall_left',W,[(B+'LeftSideOfChozoWallGfx',0)],[(B+'LeftSideOfChozoWallTileTable',0)])
    q=[(B+'SamusCloseUpPal',0)]; g=[(B+'SamusCloseUpGfx',0),(B+'YoungSamusCloseUpGfx',0x8000)]
    for n,c in (('SamusCloseUpEyesClosed',0),('SamusCloseUpEyesOpened',0),('SamusCloseUpOutline',0),('YoungSamusCloseUp',2)): scene('before_ruins_test/'+SHOW(n),q,g,[(B+n+'TileTable',c)])
    scene('before_ruins_test/grey_voice_close_up',p,[(B+'YoungSamusAndGreyVoiceCloseUpGfx',0x8000)],[(B+'YoungSamusAndGreyVoiceCloseUpTileTable',2)])
    for n in ('Closed','BarelyOpened','ALittleOpened','Opened'): scene('kraid_rising/close_up_eyes_'+n.lower(),[('sKraidRisingCloseUpPal',0)],[('sKraidRisingKraidCloseUpGfx',0x8000)],[(f'sKraidRisingKraidCloseUpEyes{n}TileTable',2)])
    X='sRidleyInSpace'
    for n,c,P in (('RidleySuspiciousEyesOpen',2,'ShipInterior'),('RidleySuspiciousEyesSquinted',2,'ShipInterior')): pass
    for pn in ('ShipInteriorPal',): scene('ridley_in_space/ship_interior_2_'+SHOW(pn.strip('_')),[(X+pn,0)],[(X+'ShipInterior2Gfx',0)],[(X+'ShipInteriorTileTable2',0)])
    scene('ending_and_gallery/space_background',[('sEndingPosingPal',0)],[('sEndingSamusPosingSpaceBackgroundGfx',0x3000)],[('sEndingSamusPosingSpaceBackgroundTileTable',0)]); 
    for k in (1,2,3,4,5): c=2 if k in(2,4) else 0; scene(f'ending_and_gallery/posing_{k}',[('sEndingPosingPal',0)],[(f'sEndingSamusPosingGfx_{k}',c*0x4000)],[(f'sEndingSamusPosingTileTable_{k}',c)])
    for k in ('FullSuit','HelmetOff','Suitless'): scene('ending_and_gallery/posing_'+SHOW(k),[('sEndingPosingPal',0)],[(f'sEndingSamusPosing{k}Gfx',0x8000)],[(f'sEndingSamusPosing{k}TileTable',2)])

    scene('intro/space',[('sIntroTextAndShipPal',0)],[('sIntroSpaceBackgroundGfx',0)],[('sIntroSpaceBackgroundTileTable',0)])
    for n in ('Top','Bottom'): scene('tourian_escape/samus_looking_at_sky_'+n.lower(),[(T+'SamusLookingAtSkyPal',0)],[(T+'SamusLookingAtSkyGfx',0)],[(T+f'SamusLookingAtSky{n}TileTable',0)])
    scene('tourian_escape/ship_crashing',[(T+'SamusCrashingForegroundPal',0),(T+'_479f80',0)][:1],[(T+'ShipCrashingForegroundGfx',0),(T+'ShipCrashingExplosionGfx',0x8000)],[(T+'ShipCrashingExplosionTileTable',2),(T+'ShipCrashingForegroundTileTable',0)])
    for d,n in (('ending','ending_{}'),('fusion_gallery','fusion_{:02d}')):
        for i in range(8 if d=='ending' else 13):
            f=OUT+d+'/'+n.format(i); a,b=(Image.open(f+x) for x in ('_a.png','_b.png')); bb=b.getbbox(); o=Image.new('RGBA',(240,256+bb[3])); o.paste(a,(0,0)); o.paste(b,(0,256)); o.save(f+'.png')
            for x in ('_a.png','_b.png'): os.remove(f+x)
DROP=('credits_chozo_wall_bottom_tile','credits_chozo_wall_background','unlocked_options','ending_samus_posing','intro_space_background','tourian_escape_49fb70','tourian_escape_samus_looking_at_sky_top','tourian_escape_samus_looking_at_sky_bottom','before_ruins_test_','kraid_rising_kraid_close_up','ridley_in_space_ship_interior_tile_table2','ridley_in_space_ship_interior_tile_table_2')   # drawn in manual() instead, or not a picture
FILES=[f for f in ALLC if not f.startswith('data/') and re.match(r'(cutscenes/|menus/erase|chozodia_escape|ending|intro|tourian)',f)]
if __name__=='__main__':
    import shutil
    L=[]
    if os.path.isdir(OUT): [shutil.rmtree(OUT+d) for d in os.listdir(OUT) if os.path.isdir(OUT+d)]      # only this script's own pictures
    manual()
    for f in FILES:
        o,st,left=run(f); L+=o; print(f,len(o),'pictures; not drawn:',left,st.log)
    open(OUT+'../scenes.log','w').write('\n'.join(L)); json.dump(sorted(USED),open(OUT+'used.json','w'))
