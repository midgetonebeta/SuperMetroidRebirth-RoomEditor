"""The rest of Zero Mission: moving figures of menus and cutscenes, arm cannon, shots, explosions, HUD, fonts, tile sheets, palettes.
py -3.12 rip_rest.py -> pulled/zero_mission/{scene_figures,arm_cannon,shots,effects,hud,...}, rest.log"""
import rip_scenes as R; from rip_scenes import *; from rip_sprites import sheet,frames
Z='R:/GameDev/SuperMetroidRebirth/pulled/zero_mission/'; LOG=[]
def C(b): return colours(bytes(b))
FR={}
for k,s in ALLC.items():
    if k.startswith('data/'): FR[k]=[(n,e) for n,e in frames(s) if e]
def group(fr):
    an=collections.OrderedDict()
    for q,e in fr: an.setdefault(re.sub(r'_?Frame_?\d+\w*$','',q),[]).append((q,e))
    return an
def draw(an,pick,out,title=None,W=1100):
    """pick(name,[oam]) -> (tile bytes, colours)"""
    gr=[]; k=0; os.makedirs(Z+out,exist_ok=True)
    for q,l in an.items():
        r=pick(q,[e for _,e in l])
        if not r: LOG.append(f'{out}: {q} left out'); continue
        t=tiles(*r); bx=bounds([e for _,e in l]); ims=[]
        for i,(z,e) in enumerate(l):
            im=compose(e,t,bx,0,0)
            if not im.getbbox(): continue
            im.save(f'{Z}{out}/{SHOW(q[1:])}_{i:02d}.png'); ims.append(im); k+=1
        if ims: gr.append((q[1:],ims))
        else: LOG.append(f'{out}: {q} empty')
    if gr: sheet(gr,f'{Z}{out.split("/")[0]}/_sheets/{(out.split("/")+[out])[1].replace("/","-")}.png',W)
    LOG.append(f'{out}: {k} pictures, {len(gr)} animations'); return k
def common():
    v=bytearray(0x8000); p=bytearray(0x200); b=data('sCommonSpritesGfx',False); v[0x800:0x800+len(b)]=b; b=data('sCommonSpritesPal',False); p[0x40:0x40+len(b)]=b
    b=data('sPowerSuitPal_Default',False) if 'sPowerSuitPal_Default' in SY else ROM[addr('samus/palettes/power_suit_default.pal'):][:64]; p[:len(b[:64])]=b[:64]; return v,p
def cells(b,P,w,h,out,name,cols=8,row=False):
    """little pictures of w x h tiles one after another (each stored line by line)"""
    n=len(b)//32//(w*h) or 1; t=tiles(b,P); os.makedirs(Z+out,exist_ok=True); o=Image.new('RGBA',(min(n,cols)*(w*8+2),((n-1)//cols+1)*(h*8+2)))
    for i in range(n):
        for j in range(w*h): o.paste(t(i*w*h+j,0),(i%cols*(w*8+2)+j%w*8,i//cols*(h*8+2)+j//w*8))
    o.save(f'{Z}{out}/{name}.png')
# which loading step an animation belongs to, where the code picks it by number
FORCE=[('ChozodiaEscapeOam_47(b[9a-f]|c[0-7]|c80)|TourianEscapeOam_HugeShip','TourianEscapeInit'),('IntroShipFlyingTowards','IntroInit'),('IntroViewOfZebes','IntroViewOfZebes'),('IntroFuzz','IntroMotherBrain'),('RidleySpawnOam_Ridley(Screaming|Flying$)','RidleySpawnRidleyFlyingIn'),('RidleySpawnOam','RidleySpawnInit'),('RidleyInSpaceOam_(MotherShipLeaving|ShipLeaving)','RidleyInSpaceShipLeaving'),('RidleyInSpaceOam','RidleyInSpaceInit'),
 ('RidleyLandingOam_(Ridley|Rocks)','RidleyLandingRidleyFlying'),('RidleyLandingOam_Smoke','RidleyLandingShipLanding'),('RidleyLandingOam_ShipInSpace','RidleyLandingInit'),('RidleyLandingOam','RidleyLandingShipLanding'),('ChozodiaEscapeOam_(ShipExterior|BlueShipAngled|MotherShipDoor|BlueShipFar)','ChozodiaEscapeInit'),('TourianEscape_47a(6[89a-f]|7)','TourianEscapeSamusChasedByPirates')]
if __name__=='__main__':
    import shutil
    for d in ('scene_figures','arm_cannon','shots','effects','hud'):
        if os.path.isdir(Z+d): shutil.rmtree(Z+d)          # only this script's own folders
    # moving figures of menus and cutscenes
    CODE=[f for f in ALLC if not f.startswith('data/') and re.match(r'(cutscenes/|menus/|chozodia_escape|ending|intro|tourian)',f)]
    R.OUT='R:/GameDev/SuperMetroidRebirth/scratch/rip_rest_dry/'      # a dry run: these pictures are thrown away
    for f in CODE:
        try: run(f)
        except Exception as x: LOG.append(f'{f}: {type(x).__name__} {x}')
    tot=0
    for k,fr in FR.items():
        m=re.match(r'data/((?:cutscenes/|menus/)?\w+?)_data\.c',k)
        if not fr or not m or not re.match(r'(cutscenes/|menus/|chozodia_escape|ending|intro|tourian)',m[1]): continue
        sn=[s for f,l in snaps.items() if f[:-2]==m[1] for s in l]
        if not sn: LOG.append(f'{k}: no object graphics found, {len(fr)} frames left out'); continue
        code=re.sub(r'//[^\n]*|/\*.*?\*/','',ALLC[[f for f in snaps if f[:-2]==m[1]][0]],flags=re.S); dat=ALLC[k]; fb=dict(functions(code)); arrays=re.findall(r'(s\w+)\[[^=;]*\] = \{(.*?)\n\};',dat,re.S)
        def users(q):
            names={q}
            for _ in range(2): names|={a for a,b in arrays if 'OAM_ENTRY' not in b and any(re.search(r'\b'+re.escape(n)+r'(_?Frame_?\d+)?\b',b) for n in names)}
            return [f for f,b in fb.items() if any(re.search(r'\b'+re.escape(n)+r'(_?Frame_?\d+)?\b',b) for n in names)]
        def pick(q,es):
            best=None; want=[w for r_,w in FORCE if re.search(r_,q)][:1] or users(q); u=[i for i,x in enumerate(sn) if x[0] in want]
            if u: LOG.append(f'  {q}: loaded by {sn[u[0]][0]}'); return sn[u[0]][1],C(sn[u[0]][2])
            for i,(fn,v,p,names) in enumerate(sn):
                ns=[n+a+b*32 for e in es for x,y,w,h,f,n,pp in e for a in range(w) for b in range(h)]; ps={x[6] for e in es for x in e}
                full=sum(any(v[n*32:n*32+32]) for n in ns)/max(1,len(ns)); pf=sum(any(p[c*32:c*32+32]) for c in ps)/max(1,len(ps))
                stem=re.sub('Oam.*','',q); nm=max(len(os.path.commonprefix([stem,x])) for x in names)/max(1,len(stem))
                sc=full+pf+nm*.5
                if best is None or sc>best[0]+.001: best=(sc,v,p,fn)
            LOG.append(f'  {q}: {best[3]} {best[0]:.2f}'); return best[1],C(best[2])
        if m[1]=='menus/pause_screen':
            fn,v,p,nn=sn[0]; v=bytearray(v)
            for n,o in (('sTankIconsGfx',0x3000),('sMapScreenAreaNamesEnglishGfx',0x800),('sMapScreenUnknownItemsNamesEnglishGfx',0x1400),('sMapScreenChozoStatueAreaNamesEnglishGfx',0x1800)): g=data(n,True); v[o:o+len(g)]=g
            sn=[(fn,bytes(v[:0x8000]),p,nn)]
        tot+=draw(group(fr),pick,'scene_figures/'+os.path.basename(m[1]))
    # arm cannon: upper half + lower half
    G=collections.defaultdict(dict)
    for n in SY:
        m=re.match(r'sArmCannonGfx_(Upper|Lower)_(\w+)',n)
        if m: G[m[2]][m[1]]=n
    for suit in ('power_suit','varia_suit','full_suit','gravity_suit','suitless'):
        gr=collections.OrderedDict(); P=pal(addr(f'samus/palettes/{suit}_default.pal'),32) if f'samus/palettes/{suit}_default.pal' in DB else None
        if not P: LOG.append('arm cannon: no palette '+suit); continue
        os.makedirs(Z+'arm_cannon/'+suit,exist_ok=True)
        for q,h in G.items():
            im=Image.new('RGBA',(16,16))
            for y,s in ((0,'Upper'),(8,'Lower')):
                if s in h:
                    t=tiles(data(h[s],False),P)
                    for x in range(len(data(h[s],False))//32): im.paste(t(x,0),(x*8,y))
            im.save(f'{Z}arm_cannon/{suit}/{SHOW(q)}.png'); gr.setdefault(q.split('_')[0],[]).append(im); tot+=1
        sheet(list(gr.items()),f'{Z}arm_cannon/_sheets/{suit}.png',500)
    # shots
    BEAMS=('Normal','Long','Ice','Wave','Plasma','Pistol'); v0,p0=common(); BN=lambda b:b if b=='Pistol' else b+'Beam'
    ORDER={'Normal':0,'Long':1,'Ice':2,'Wave':3,'Plasma':4,'Pistol':5}
    def shotpick(q,es,force=None):
        v,p=bytearray(v0),bytearray(p0); b=force or next((b for b in BEAMS if BN(b) in q),None)
        if b:
            for i,s in enumerate(('Top','Bottom','Charged_Top','Charged_Bottom')):
                n=f's{b}{"" if b=="Pistol" else "Beam"}Gfx_{s}'; g=data(n,False); v[0x1000+0x400*i:0x1000+0x400*i+len(g)]=g
            o=ORDER[b]*32; g=data('sBeamPal',False)[o:o+12]; p[0x40:0x40+len(g)]=g
        return bytes(v),C(p)
    an=group(FR['data/projectile_data.c'])
    for b in BEAMS: tot+=draw({q:l for q,l in an.items() if BN(b) in q},shotpick,'shots/'+b.lower())
    tot+=draw({q:l for q,l in an.items() if not any(BN(b) in q for b in BEAMS)},shotpick,'shots/bombs_missiles')
    tot+=draw(group(FR['data/particle_data.c']),lambda q,es:shotpick(q,es,next((b for b in BEAMS if BN(b) in q),'Long')),'effects/particles')
    # screen effects: escape timer etc.
    def vis(q,es):
        v,p=bytearray(v0),bytearray(p0); g=data('sEscapeTimerDigitsGfx',False); v[0x7800:0x7800+0x800]=g[:0x800]; return bytes(v),C(p)
    tot+=draw(group(FR['data/visual_effects_data.c']),vis,'effects/visual')
    # HUD
    P=C(p0); H={}
    for n in SY:
        if SY[n].startswith('hud/') and n.endswith('Pal') is False and not n.startswith('sCommon'):
            b=data(n,False); w=5 if 'EnergyTanks' in n else 2 if 'Hud' in n and 'Suitless' not in n else 8 if 'Suitless' in n else 1
            for pr in (5,): cells(b,P[pr*16:pr*16+16],w,1,'hud',SHOW(n[1:]).replace('_gfx',''),1 if w>1 else 10); tot+=1
    for pr in range(2,8): cells(data('sCommonSpritesGfx',False),P[pr*16:pr*16+16],32,1,'hud',f'common_sprites_colours_{pr}',1); tot+=1
    json.dump(sorted(USED),open(Z+'rest_used.json','w')); open(Z+'rest.log','w').write('\n'.join(LOG)); print(tot); print('\n'.join(l for l in LOG if not l.startswith('  ')))
