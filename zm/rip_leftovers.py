"""Last leftovers of Zero Mission: block sheets of all tilesets (glowing colours as gif), hatches, fonts, texts, debug menu, colour lists,
NES Metroid tiles; then counts which art files of the ROM are pulled. -> pulled/zero_mission/{tilesets,leftovers,palettes}, coverage.log"""
from rip_rest import *; import rip_scenes as R
from zmdraw import TSet,TS
import glob,shutil
us=lambda p:'us' in DB[p]['addr'] and size(p)>0
def raw(p):
    a=addr(p)
    try: return (lz(a),1) if ROM[a]==0x10 and p.endswith('.lz') else (ROM[a:a+size(p)],0)
    except Exception: return ROM[a:a+size(p)],0
def tsheet(b,P,path,W=32,sc=1):
    t=tiles(b,P); n=len(b)//32; o=Image.new('RGBA',(W*8,(n+W-1)//W*8))
    for i in range(n): o.paste(t(i,0),(i%W*8,i//W*8))
    os.makedirs(os.path.dirname(path),exist_ok=True); o.save(path); return n
if __name__=='__main__':
    LOG=[]; L=Z+'leftovers/'
    for d in ('tilesets','leftovers','palettes'):
        if os.path.isdir(Z+d): shutil.rmtree(Z+d)       # only this script's own folders
        os.makedirs(Z+d)
    # block sheets
    tms=sorted(addr(p) for p in DB if p.startswith('tilesets/') and p.endswith('.tm') and us(p)); num=1+max(int(re.search(r'\d+',p)[0]) for p in DB if re.match(r'tilesets/\d+\.pal',p)); cnt={addr(p):size(p) for p in DB if p.endswith('.tm')}
    ent=re.findall(r'\.numbersOfStates = ARRAY_SIZE\((\w+)\) / 16,\s*\.pPalette = (\w+)',ALLC['data/animated_graphics_data.c']); done=[]; bad=[]; seenp=set()
    k=0
    while 0<ptr(TS+k*20)<len(ROM) and k<200:
        try: t=TSet(k)
        except Exception as x: bad.append((k,str(x))); k+=1; break
        n=(cnt.get(t.tm,0x2002)-2)//8; n=min(max(n,1),1024); ap=ROM[TS+k*20+17]
        def draw_(t):
            o=Image.new('RGBA',(32*16,(n+31)//32*16))
            for i in range(1,n): o.paste(t.block(i),(i%32*16,i//32*16))
            return o
        im=draw_(t); im.save(f'{Z}tilesets/tileset_{k:02d}.png'); done.append(k)
        if ap and ap<len(ent):
            b=data(ent[ap][1],False); fr=[]; seenp.add(ent[ap][1])
            for r in range(len(b)//32): t.pal[0xF0:0x100]=C(b[r*32:r*32+32]); t.cache={}; fr.append(draw_(t))
            if len({f.tobytes() for f in fr})>1:
                bg=[Image.new('RGBA',f.size,(24,24,36,255)) for f in fr]; [a.alpha_composite(f) for a,f in zip(bg,fr)]; bg[0].save(f'{Z}tilesets/tileset_{k:02d}_glow.gif',save_all=True,append_images=bg[1:],duration=120,loop=0); LOG.append(f'tileset {k}: glow {ent[ap][1]} {len(fr)} steps')
        k+=1
    LOG.append(f'{len(done)} tilesets drawn, stopped at {k} {bad}')
    # common blocks (hatches, tanks...) normal and mother ship
    t=TSet(0); 
    for nm,g,p in (('common','common/common_tiles.gfx','common/common_tiles.pal'),('mother_ship','common/common_tiles_mother_ship.gfx','common/common_tiles_mother_ship.pal')):
        v=bytearray(t.v); b=raw(g)[0]; v[0x4800:0x4800+len(b)]=b; t.v=bytes(v); q=C(raw(p)[0]); t.pal=(q+t.pal[len(q):])[:256]; t.cache={}
        n=size('common/common_tilemap.tt')//8; o=Image.new('RGBA',(16*16,(n+15)//16*16)); [o.paste(t.block(0x400+i),(i%16*16,i//16*16)) for i in range(n)]; o.save(L+f'hatches_and_blocks_{nm}.png')
    # Samus' close up with every eye position
    base=dict(zip(range(1),range(1)))
    st=St(); b=data('sSamusCloseUpPal',False); st.p[7*32:7*32+len(b)]=b; b=data('sSamusCloseUpGfx',True); st.v[0x9000:0x9000+len(b)]=b; bm=data('sSamusCloseUpBackgroundMap',True); eyes=ROM[addr(SY['sSamusCloseUpEyesTiletable']):]
    et=lz(addr(SY['sSamusCloseUpEyesTiletable'])) if eyes[0]==16 else eyes[:0x800]; GE=[data(f'sSamusCloseUpEyesGfx_{i}',False) for i in (1,2,3)]; e0=addr(SY['sSamusCloseUpEyesGfx_1'])
    for i in range(3):
        q=St(); q.p=st.p; q.v=bytearray(st.v); m=bytearray(bm); a=addr(SY[f'sSamusCloseUpEyesGfx_{i+1}'])
        for r in range(6):
            q.v[0xB940+0x400*r:0xB940+0x400*r+0x140]=ROM[a+0x400*r:a+0x400*r+0x140]
            m[0x294+0x40*r:0x294+0x40*r+0x14]=et[(0,0x14,0x28)[i]+0x40*r:(0,0x14,0x28)[i]+0x40*r+0x14]
        q.v=q.v+m; mapimg(q,0x18000,len(m),2).save(f'{Z}scenes/close_up/samus_eyes_{i+1}.png')
    for i in (1,2,3): USED.add(SY[f'sSamusCloseUpEyesGfx_{i}'])
    # everything else that is a tile picture and was not used yet: sheet with the best matching colours
    PALS={'menus/language':'menus/language_select/background.pal','menus/boot_debug/b':'menus/boot_debug/background.pal','menus/boot_debug/o':'menus/boot_debug/objects.pal','sprites/mecha':'sprites/mecha_ridley.pal'}
    for d in ('menus/erase_sram','menus/title_screen','menus/file_select','menus/pause_screen','menus/game_over','ending'):
        PALS[d]=[p for n,p in SY.items() if p.startswith(d+'/') and p.endswith('.pal') and p in USED][:1]; PALS[d]=PALS[d][0] if PALS[d] else 'hud/common.pal'
    prev=set(json.load(open(Z+'rest_used.json')))|set(json.load(open(Z+'scenes/used.json')))|USED
    ART=('.gfx','.gfx.lz'); eu=[p for p in DB if not us(p)]
    for p in DB:
        if not us(p) or p in prev or not p.endswith(ART) or re.match(r'samus/graphics/(?!arm)|sprites/(?!mecha_ridley_(weap|dest))|rooms/|tilesets/|animated_tiles|common/',p): continue
        b,_=raw(p); pp=next((v for q,v in PALS.items() if p.startswith(q)),'hud/common.pal'); P=C(raw(pp)[0]); rows=[r for r in range(len(P)//16) if len(set(P[r*16:r*16+16]))>5] or [0]; r=max(rows,key=lambda r:len(set(P[r*16:r*16+16])))
        tsheet(b[:len(b)//32*32],P[r*16:r*16+16],L+p.split('.')[0].replace('/','__')+'.png'); prev.add(p); LOG.append(f'sheet {p} {len(b)//32} tiles')
    # letters: the text font
    s=ALLC['data/text_data.c']; m=re.search(r'extracted/data/(\S+?)\.inc"',s[s.index('sCharactersGfx['):]); 
    if m: b=raw(m[1])[0]; tsheet(b,[(0,0,0)]+[(v,v,v) for v in range(255,30,-16)],L+'letters_all_languages.png',32); prev.add(m[1])
    # colour lists of everything
    n=0
    for p in DB:
        if p.endswith('.pal') and us(p):
            c=C(raw(p)[0]); h=max(1,(len(c)+15)//16); o=Image.new('RGB',(16,h)); [o.putpixel((i%16,i//16),x) for i,x in enumerate(c)]
            f=Z+'palettes/'+p[:-4]+'.png'; os.makedirs(os.path.dirname(f),exist_ok=True); o.resize((256,h*16),0).save(f); prev.add(p); n+=1
    LOG.append(f'{n} colour lists')
    json.dump(sorted(prev),open(Z+'leftovers_used.json','w')); open(Z+'leftovers.log','w').write('\n'.join(LOG)); print('\n'.join(l for l in LOG if not l.startswith('tileset '))[-6000:])
