"""The Menus tab: the game's Status, Map and Title screens, drawn from the game's own data, and the pictures and places Antonio changes in them.
A project keeps it in p['menus'] = {'parts':{id:{asset,crop,x,y,scale,keep,clear,dark,frames,reserve,nowords,hide}},'moves':{group:[dx,dy]}}
dark = own picture this many percent darker (0 to 90); frames and reserve are for the page ('base') only: the game's list frames go back on top of it,
the black box of the reserve tank (drawn when there is none) gets see-through black"""
import json,os,base64,io,copy
import numpy as np
from functools import lru_cache
from PIL import ImageChops,Image,ImageDraw,ImageFont
import look
A='R:/GameDev/SuperMetroidRebirth/game/assets/'
REB='R:/GameDev/SuperMetroidRebirth/source/Game/game/menus/rebirth.png'
W,H,OX,OY=426,240,85,8                     # what a wide window shows; the old 256 x 224 screen stands in its middle
@lru_cache(None)
def data(f): return json.load(open(A+f,encoding='utf8'))
def names(): return data('pictures.json')['pictures']
@lru_cache(None)
def game(n):
    e=names()[n]; w,h=e['size']; t=e['turn']&3; i=Image.open(f"{A}pictures/{e['id'][:2]}/{e['id']}.png").convert('RGBA').crop((0,0,w,h))
    if t&1: i=i.transpose(Image.FLIP_LEFT_RIGHT)
    if t&2: i=i.transpose(Image.FLIP_TOP_BOTTOM)
    return i
P='pause/pause_'; WIRE=[P+f'equipment_wireframe_{s}_suit_{b}_boots.png' for s in('power','varia') for b in('regular','hi_jump')]
PAGE=[0,33,256,167]                        # the rows between the energy row and the buttons
# id: name, pictures, where in the picture an own one goes, the screens it is seen on
PARTS={
 'base':('Page and boxes',[P+'equipment_base.png'],PAGE,['status']),
 'body':("Samus' body",WIRE,None,['status']),
 'item_on':('Item label, on',[P+'equipment_label_item_enabled.png'],None,['status']),
 'item_off':('Item label, off',[P+'equipment_label_item_disabled.png'],None,['status']),
 'beam_on':('Beam label, on',[P+'equipment_label_beam_enabled.png'],None,['status']),
 'beam_off':('Beam label, off',[P+'equipment_label_beam_disabled.png'],None,['status']),
 'backdrop':('Frame and grid',[P+'backdrop.png'],PAGE,['status','map']),
 'bar':('Button bar',[P+'button_rows.png'],None,['status','map']),
 'page_btn':('Map and Samus buttons',[P+'button_page_lit.png',P+'button_page_dim.png'],None,['status','map']),
 'exit_btn':('Exit button',[P+'button_exit_lit.png',P+'button_exit_dim.png'],None,['status','map']),
 'floor':('Background',['menus/title/floor.png'],[43,216,426,240],['title']),
 'logo':('Logo',['menus/title/logo.png'],None,['title']),
 'baby':('Baby Metroid',None,None,['title'])}
COVER={'floor'}; WORDS={'base','item_on','item_off','beam_on','beam_off','backdrop','bar','page_btn','exit_btn'}
MOVES={'body':"Samus' body",'beams':'Beams','suits':'Suits','misc':'Ball, bombs, screw attack','boots':'Boots'}
SCREENS={'status':'Status (Samus)','map':'Map','title':'Title'}
def paths(i): return PARTS[i][1] or sorted(n for n in names() if n.startswith('menus/title/baby_'))
def group(k,c): return 'beams' if c['beam'] else 'boots' if c['group']=='boots' else 'suits' if k.endswith('_suit') else 'misc'
def num(v,lo,hi,d=0):
    try: v=float(v)
    except (TypeError,ValueError): return d
    return max(lo,min(hi,v)) if v==v else d
def see(i):
    """black (look.BLACK or darker) becomes see-through"""
    i=i.copy(); m=Image.new('L',i.size); m.putdata([0 if r<=look.BLACK and g<=look.BLACK and b<=look.BLACK else a for r,g,b,a in i.getdata()]); i.putalpha(m); return i
def darker(i,v):
    """v percent darker; see-through stays as it is"""
    v=num(v,0,90)
    if not v: return i
    f=1-v/100; r,g,b,a=i.split(); return Image.merge('RGBA',[c.point(lambda q:round(q*f)) for c in(r,g,b)]+[a])
def art(c):
    i=look.asset(c['asset']); k=c.get('crop')
    if k: x,y,w,h=(int(num(n,0,8192)) for n in k); i=i.crop((min(x,i.width-1),min(y,i.height-1),min(x+max(1,w),i.width),min(y+max(1,h),i.height)))
    if c.get('clear'): i=see(i)
    return darker(i,c.get('dark'))          # after the black went: darkened colours must not turn see-through
def reserve():
    """the reserve tank box the game draws when there is none: its picture name and where it stands on the page picture"""
    e=data('pause/pause.json')['equipment']; q=e['reserve']['absent']; return q['picture'],(q['x']-e['base']['x'],q['y']-e['base']['y'])
def frames(n):
    """the game's own page as it looks without a reserve tank, black made see-through: its frames, title bars and lines"""
    i=game(n).copy(); r,(x,y)=reserve(); i.alpha_composite(game(r).crop((max(0,-x),max(0,-y),game(r).width,game(r).height)),(max(0,x),max(0,y))); return see(i)
def fit(i,c):
    """a picture that was just put in: its real size when that nearly fits, else as big as fits; in the middle"""
    if c.get('asset') and c.get('scale') is None:
        a=art(c); w,h=names()[paths(i)[0]]['size']
        if i=='base' and a.size==(w,h): c.update(scale=1,x=0,y=0); return c          # a picture drawn for the whole page goes on as it is
        x,y,aw,ah=PARTS[i][2] or [0,0,w,h]; l,t,r,b=(a.getbbox() if i not in COVER else None) or (0,0,*a.size); z=(max if i in COVER else min)(aw/(r-l),ah/(b-t))      # empty space around it does not count
        if i not in COVER and 1<=z<1.5: z=1
        c.update(scale=round(z,4),x=round(x+(aw-(r+l)*z)/2),y=round(y+(ah-(b+t)*z)/2))
    return c
def tidy(m):
    m=m if isinstance(m,dict) else {}; o={'parts':{},'moves':{}}
    for i,c in (m.get('parts') or {}).items():
        if i not in PARTS or not isinstance(c,dict): continue
        c={k:c[k] for k in('asset','crop','x','y','scale','keep','clear','dark','frames','reserve','noreserve','nowords','hide') if c.get(k) is not None and c[k] is not False}
        if 'dark' in c: c['dark']=int(num(c['dark'],0,90))
        if not c.get('dark'): c.pop('dark',None)
        if i!='base': c.pop('frames',None); c.pop('reserve',None); c.pop('noreserve',None)
        c=fit(i,c)
        if c: o['parts'][i]=c
    for g,v in (m.get('moves') or {}).items():
        if g in MOVES and isinstance(v,list) and len(v)==2 and any(v): o['moves'][g]=[int(num(v[0],-256,256)),int(num(v[1],-224,224))]
    return o
def picture(i,n,m):
    """picture n of part i as the mod will have it"""
    c=m['parts'].get(i) or {}; g=game(n)
    if c.get('hide'): return Image.new('RGBA',g.size)
    if not c.get('asset'): return g
    a=art(c); z=num(c.get('scale'),.02,16,1); s=(max(1,min(4096,round(a.width*z))),max(1,min(4096,round(a.height*z))))
    if s!=a.size: a=a.resize(s,Image.NEAREST if z>=1 else Image.BOX)
    o=Image.new('RGBA',g.size); o.paste(a,(int(num(c.get('x'),-4096,4096)),int(num(c.get('y'),-4096,4096))))
    if i=='base' and c.get('frames'): o.alpha_composite(frames(n))       # the game's list frames on top of the own picture
    if i=='base': o.paste((0,0,0,0),(0,200,256,256))          # it is drawn over the buttons, so it stops above them
    v=glow(m) if i=='base' else None
    if v: o.alpha_composite(Image.open(v[0]+'00.png').convert('RGBA'),(v[1]['x'],v[1]['y']))          # the first moving picture lies in the page itself, because the moving part shows nothing in that moment
    if c.get('keep'): u=g.copy(); u.alpha_composite(o); o=u
    return o
def box(m):
    """the reserve tank box as the mod has it, None when it stays the game's own"""
    c=m['parts'].get('base') or {}
    if c.get('noreserve') and not c.get('hide'): return Image.new('RGBA',game(reserve()[0]).size)
    return see(game(reserve()[0])) if c.get('asset') and c.get('reserve') and not c.get('hide') else None
def gone(q):
    """hidden words. The game takes the lettering of its options from the first word of the page and of the first label and crashes on an empty list (PauseScreen.DressOf, 2026-12-29), so one word stays, far above the screen"""
    return [{**q[0],'y':-4000}] if q else []
BY=80; TOP=32                              # how far a 16:9 window reaches past the old screen at each side; the row the top bar of Antonio's pictures starts at
WIDE={k:f'pause/room_editor_wide_{k}.png' for k in('sides','base','bar')}
def top(m):
    """the clickable bar goes up onto the labels at the top of the own pictures, when both pictures are own and the game's bar and buttons are hidden.
    The game puts the clicks where the bar's picture stands, and stops widening the backdrop at the bar (PauseScreen.ShowBar, ShowWide): so the two sides are drawn here, for a 16:9 window, as the picture of the hidden exit button.
    The backdrop itself must stay where it is: the game lays the map by its place (PauseScreen.ShowMap, plane).
    New names, because the game squeezes a picture at an old name to its old size (ContentLibrary.LoadTexture)"""
    p=m['parts']; return all((p.get(i) or {}).get('hide') for i in('bar','page_btn','exit_btn')) and all((p.get(i) or {}).get('asset') and not p[i].get('hide') for i in('backdrop','base'))
def wide(m):
    """the wide pictures by their names"""
    if not top(m): return {}
    b=picture('backdrop',P+'backdrop.png',m); h=b.height; o=Image.new('RGBA',(256+2*BY,h))
    def piece(x0,x1,at): o.paste(b.crop((x0,0,x1,200)),(at,0))
    piece(0,16,0); piece(240,256,240+2*BY)
    for q in range(0,BY,8): piece(16,24,16+q); piece(232,240,240+BY+q)
    a=Image.new('RGBA',(256+2*BY,h)); a.paste((0,0,0,255),(0,0,a.width,200)); a.paste(picture('base',P+'equipment_base.png',m),(BY,0))
    return {WIDE['sides']:o,WIDE['base']:a,WIDE['bar']:Image.new('RGBA',(256+2*BY,18))}
def glow(m):
    """the moving Samus made by samus_glow.py, when the page is the picture it was made from, at its real size and place: its folder and its numbers"""
    d=look.PUL+'custom/menus/samus_glow/'; c=m['parts'].get('base') or {}
    if not os.path.exists(d+'glow.json'): return None
    g=json.load(open(d+'glow.json')); ok=g['on'] and c.get('asset')==g['picture'] and not any(c.get(k) for k in('hide','crop','dark','x','y')) and num(c.get('scale'),.02,16,1)==1
    return (d,g) if ok else None
def words(m):
    """the moving CONFIG and STATUS of the Map screen, made by samus_glow.py: only for the Map picture they were made from, at its real size and place"""
    d=look.PUL+'custom/menus/samus_glow/'; c=m['parts'].get('backdrop') or {}
    if not os.path.exists(d+'glow.json'): return None
    g=json.load(open(d+'glow.json')); w=g.get('map'); ok=g['on'] and w and c.get('asset')==w['picture'] and not any(c.get(k) for k in('hide','crop','dark','x','y')) and num(c.get('scale'),.02,16,1)==1
    return (d,g,w) if ok else None
def arrows(m):
    """the map's four arrows as the mod has them: {way:[pictures]}. Up and down carry the words, because the game always moves the arrows. Down is drawn turned round by the game"""
    q=words(m)
    if not q: return {}
    d,g,w=q; a=data('pause/pause.json')['map']; H=a['highlight']['updates']; b=data('pause/pause.json')['backdrops']['crateria']; steps=[i for i,u in enumerate(H) for _ in range(u)]; o={'up':[],'down':[]}
    for k in range(g['frames']):
        t=Image.open(f"{d}map_{k:02d}.png").convert('RGBA'); s=steps[k*g['hold']%len(steps)]
        for way in o:
            r=a['arrows'][way]; i=game(r['pictures'][s]); i=i.transpose(Image.ROTATE_180) if way=='down' else i; T=b['y']+w['y']; p=Image.new('RGBA',(256,r['y']+i.height-T)); p.paste(t,(w['x'],0)); p.alpha_composite(i,(r['x'],r['y']-T)); o[way].append(p.transpose(Image.ROTATE_180) if way=='down' else p)
    return o
REDS=look.PUL+'custom/menus/red_glow/'; FAR=4000; KEEP=.5; LIGHT=1.55; FLOOR=2.2
def lights():
    """are LIGHTS switched on in the game's settings? With them off the title shows the pictures as they are (measured in the game, 2026-12-29); with them on, brighter and lit by the lab's own lights"""
    try: return str(json.load(open(look.PUL+'../game/options.json',encoding='utf8'))['Settings'].get('DisplaySettings:Lights','true')).lower()!='false'
    except (OSError,ValueError,KeyError,AttributeError): return True
def red(m):
    """what red_glow.py made (the red letters of the title logo and of Game Over), used together with the moving Status screen. The title's only while its logo and its baby are not changed in the Menus tab"""
    if not os.path.exists(REDS+'glow.json') or not glow(m): return {}
    g=json.load(open(REDS+'glow.json')); return {k:v for k,v in g.items() if k!='title' or not any(m['parts'].get(i) for i in('logo','baby','floor'))}
def redfiles(m):
    """({picture name: picture}, title.json, game_over.json, words) for the two screens.
    Title: the logo cannot move by itself, but the baby Metroid does, and it is drawn under the logo. So the red parts of the logo are half see-through, and the baby's pictures carry the moving reds under them.
    The moving part begins after the baby's first cry, because until the title rests the game starts the baby again at every cry (TitleMode.StepBaby).
    The word REBIRTH, which the game draws 59 under the top of the logo, goes far above the screen with it: the logo's picture is FAR taller and stands FAR higher.
    Game Over: the egg's pictures carry the words. CONTINUE and QUIT are written by the game itself (ModernGameOverMode)."""
    g=red(m); F={}; T={}; G={}; L={}
    if not g: return F,T,G,L
    n,h=g['frames'],g['hold']; im=lambda f:Image.open(REDS+f).convert('RGBA')
    if 'over' in g:          # whole pictures of the window; the baby itself becomes see-through but keeps its cries, and its place moves the rows CONTINUE and QUIT
        d=data('menus/game_over.json'); y=g['over']['baby']; x=d['places']['baby']['x']; F['menus/game_over/room_editor_none.png']=Image.new('RGBA',(16,16)); L={k:' ' for k in('menus_game_over','game_over_game_over','game_over_find_the_metroid_larva')}
        for k in range(n): F[f'menus/game_over/room_editor_over_{k:02d}.png']=im(f'over_{k:02d}.png')
        c=d['timelines']['baby']; G={'places':{'baby':{'x':x,'y':y}},'timelines':{'egg':{'steps':[{'picture':f'menus/game_over/room_editor_over_{k:02d}.png','updates':h} for k in range(n)],'loops_to':0,'offset':{'x':-OX-x,'y':-OY-y}},'baby':{**c,'steps':[{**s,'picture':'menus/game_over/room_editor_none.png'} for s in c['steps']]}}}
    if 'title' in g:
        LIT,FLO=(LIGHT,FLOOR) if lights() else (1,1)
        d=data('menus/title.json'); q=g['title']; b=d['baby']; S=b['timeline']['steps']; logo=im('logo.png'); mask=Image.open(REDS+'logo_red.png').convert('L'); al=logo.getchannel('A')
        s=logo.copy(); s.putalpha(ImageChops.multiply(al,mask.point(lambda v:round(255-v*(1-KEEP))))); t=Image.new('RGBA',(logo.width,FAR+q['y']+logo.height)); t.paste(s,(0,FAR+q['y'])); F['menus/title/room_editor_logo.png']=t; T['opening']={'logo':{'x':q['x'],'y':-FAR,'picture':'menus/title/room_editor_logo.png'}}
        # The floor is lit by the game's own lights, which leave most of it nearly black (TitleEntranceLight), so it gets a brighter copy, for the opening. The title at rest shows the room on the baby's pictures, which those lights do not reach.
        e=data('menus/title.json')['floor_corner']; f=game(d['floor']).copy(); f.paste(im('room.png').point(lambda v:min(255,round(v*FLO))),(-e['x']-OX,-e['y']-OY)); F['menus/title/room_editor_floor.png']=f; T['floor']='menus/title/room_editor_floor.png'; T['screens']=[]
        over=Image.new('RGBA',(W,H)); over.paste(s,(q['x']+OX,q['y']+OY)); oa=np.asarray(over).astype(float); a=oa[...,3:]/255
        for k in range(n): v=np.asarray(im(f'title_{k:02d}.png').convert('RGB')).astype(float); F[f'menus/title/room_editor_title_{k:02d}.png']=Image.fromarray((np.where(a>.6,v,(v-oa[...,:3]*a)/np.maximum(1-a,.05))/LIT).clip(0,255).round().astype('uint8')).convert('RGBA')          # what must lie under the half see-through logo to give the wanted picture, and the logo itself where the logo hides it: while the opening zooms out, the logo is seen only here. LIGHT: at rest the game shows the baby about this much brighter (TitleMode.ShowLit)
        cry=next(i for i,c in enumerate(S) if c.get('cues')); new=[]; u=0
        for i in[*range(cry+1,len(S)),*range(cry+1)]:
            c=S[i]
            for j in range(c['updates']):
                p=f'menus/title/room_editor_title_{u//h%n:02d}.png'; cue=c.get('cues') if j==0 else None
                if new and new[-1]['picture']==p and not cue: new[-1]['updates']+=1
                else: new.append({'picture':p,'updates':1,'offset':{'x':-OX-b['x'],'y':-OY-b['y']},**({'cues':cue} if cue else {})})
                u+=1
        while u%(n*h):
            p=f'menus/title/room_editor_title_{u//h%n:02d}.png'
            if new[-1]['picture']==p: new[-1]['updates']+=1
            else: new.append({'picture':p,'updates':1,'offset':{'x':-OX-b['x'],'y':-OY-b['y']}})
            u+=1
        # The steps up to the first cry had the game's own small baby in front of the desk (Antonio saw it). With the lights off they show the room too; with them on nothing, so that the lit opening is seen.
        F['menus/title/room_editor_none.png']=Image.new('RGBA',(16,16)); first=[]; u=0
        for c in S[:cry+1]:
            for j in range(c['updates']):
                p='menus/title/room_editor_none.png' if LIT!=1 else f'menus/title/room_editor_title_{(u//h-sum(s["updates"] for s in S[:cry+1])//h)%n:02d}.png'; cue=c.get('cues') if j==0 else None; u+=1
                if first and first[-1]['picture']==p and not cue: first[-1]['updates']+=1
                else: first.append({'picture':p,'updates':1,'offset':{'x':-OX-b['x'],'y':-OY-b['y']},**({'cues':cue} if cue else {})})
        T['baby']={'timeline':{**b['timeline'],'steps':[*first,*new],'loops_to':len(first)}}
    return F,T,G,L
def places(m):
    """pause.json as the mod changes it, whole; and only the changed values"""
    d=copy.deepcopy(data('pause/pause.json')); e=d['equipment']; no={i for i,c in m['parts'].items() if (c.get('nowords') or c.get('hide')) and i in WORDS}; ch={}
    def put(path,v):
        a,b=d,ch
        for k in path[:-1]: a=a[k]; b=b.setdefault(k,{})
        a[path[-1]]=v; b[path[-1]]=v
    if 'base' in no: put(('equipment','base','words'),gone(e['base']['words']))
    c=m['parts'].get('base') or {}
    if c.get('noreserve') and not c.get('hide'):          # everything of the reserve tanks goes far above the screen, the arrow too, which the game draws even without a tank
        r=e['reserve']
        for k in('arrow_none','arrow','arrow_lit','arrow_pulse','tank','auto','manual','mode_selector','transfer_selector'): put(('equipment','reserve',k,'y'),-4000)
        put(('equipment','reserve','figure_places'),[{**q,'y':-4000} for q in r['figure_places']]); put(('equipment','reserve','bar','places'),[{**q,'y':-4000} for q in r['bar']['places']])
    if 'backdrop' in no:
        for k in d['backdrops']: put(('backdrops',k,'words'),[])
    if 'bar' in no: put(('frame',),[{**q,'words':[]} for q in d['frame']])
    for k in d['buttons']:
        if ('exit_btn' if k=='exit' else 'page_btn') in no: put(('buttons',k,'lit_words'),[])
    if (m['parts'].get('page_btn') or {}).get('hide'): put(('buttons','samus','y'),-4000); put(('buttons','map','y'),-4000)          # the game draws a grey plate under this button even when its picture is see-through (PauseScreen.PlacePlate), so the button goes far above the screen; pressing R does not depend on it
    if top(m):
        for a,v in(('x',-BY),('y',d['backdrops']['crateria']['y']),('lit',WIDE['sides'])): put(('buttons','exit',a),v)
        q=e['base']; W0=q['words']; x=q['x']
        for a,v in(('x',x-BY),('picture',WIDE['base']),('words',[{**w,'x':w['x']+BY} for w in W0])): put(('equipment','base',a),v)
        put(('frame',),[{'x':-BY,'y':TOP,'picture':WIDE['bar'],'words':[]}])
        put(('buttons','map','x'),14); put(('buttons','samus','x'),210)          # left of 14+40 is L, right of 210 is R (each a few pixels wider in the game), between them is the way out
    def go(path,q,v):
        put(path+('x',),q['x']+v[0]); put(path+('y',),q['y']+v[1])
    for k,c in e['controls'].items():
        t='beam' if c['beam'] else 'item'
        for s in('on','off'):
            if f'{t}_{s}' in no: put(('equipment','controls',k,s+'_words'),gone(c[s+'_words']))
        v=m['moves'].get(group(k,c))
        if v: go(('equipment','controls',k),c,v); go(('equipment','controls',k,'selector'),c['selector'],v)
    if 'beams' in m['moves']: go(('equipment','hyper'),e['hyper'],m['moves']['beams'])
    if 'body' in m['moves']:
        for k,q in e['wireframes'].items(): go(('equipment','wireframes',k),q,m['moves']['body'])
    g=glow(m)
    if g:          # the game's selector is the one thing on the page that always moves: its looks become Samus, and it stays on her whatever is selected
        g=g[1]; b=data('pause/pause.json')['equipment']['base']; q=e['selector']; at={'x':b['x']+g['x'],'y':b['y']+g['y'],'words':[]}; f=[{**at,'picture':f'pause/room_editor_samus_{k:02d}.png'} for k in range(g['frames'])]
        put(('equipment','selector','updates'),[g['hold']]*g['frames']); put(('equipment','selector','first_updates'),g['hold'])
        for k in q['looks']: put(('equipment','selector','looks',k),[{**f[0],'y':-4000} if k=='reserves' else f[0],*f[1:]])          # the first look is see-through: the game takes clicks where it shows something (LineArea), and a click on Samus must switch nothing
        for k in e['controls']: put(('equipment','controls',k,'selector','x'),0); put(('equipment','controls',k,'selector','y'),0)
        for k in('mode_selector','transfer_selector'): put(('equipment','reserve',k,'x'),0); put(('equipment','reserve',k,'y'),0)
    q=words(m)
    if q:
        g=q[1]; a=data('pause/pause.json')['map']; T=d['backdrops']['crateria']['y']+q[2]['y']; steps=[i for i,u in enumerate(a['highlight']['updates']) for _ in range(u)]
        put(('map','highlight','updates'),[g['hold']]*g['frames']); put(('map','highlight','first_updates'),g['hold'])
        for way,r in a['arrows'].items():
            if way in('up','down'): put(('map','arrows',way,'x'),0); put(('map','arrows',way,'y'),T); put(('map','arrows',way,'pictures'),[f'pause/room_editor_words_{way}_{k:02d}.png' for k in range(g['frames'])])
            else: put(('map','arrows',way,'pictures'),[r['pictures'][steps[k*g['hold']%len(steps)]] for k in range(g['frames'])])
        for k in('top_edge','bottom_edge'): put(('map',k),120)          # an arrow shows only while the map can move that way (ScrollingMap.CanScroll): with both edges in the middle, any map, however small, can move up or down, so the words always move
    return d,ch
@lru_cache(None)
def font(f): l=data(f); return ImageFont.truetype(A+l['font'],l['size']),'#'+l['colours'][-1]
def draw(s,m,marks=None):
    """the screen as the game shows it, and where each part stands: {id:[[x,y,w,h]]}. marks, a dict, gets the words drawn on each part as (text, mask), for checks"""
    o=Image.new('RGBA',(W,H),'black'); boxes={}; mv={}; T=data('languages/english.json'); own={n:i for i in PARTS for n in paths(i)}; big=wide(m) if s!='title' else {}; own.update({WIDE['sides']:'backdrop',WIDE['base']:'base',WIDE['bar']:'bar'})
    def put(q,pic=None,words=None,at=None,img=None):
        x,y=at or (q['x'],q['y']); n=pic or q['picture']; i=img if img is not None else big[n] if n in big else picture(own[n],n,m) if n in own else game(n); X,Y=x+OX,y+OY; -X<i.width and -Y<i.height and o.alpha_composite(i.crop((max(0,-X),max(0,-Y),i.width,i.height)),(max(0,X),max(0,Y)))
        if n in own: boxes.setdefault(own[n],[]).append([X,Y,i.width,i.height])
        for w in (q.get('words') if words is None else words) or []:
            f,c=font(w['lettering']); k=Image.new('L',o.size); r=ImageDraw.Draw(k); r.fontmode='1'; r.text((X+w['x'],Y+w['y']),T.get(w['words'],''),font=f,fill=255); o.paste(c,(0,0),k)
            if marks is not None and n in own: marks.setdefault(own[n],[]).append((T.get(w['words'],''),k))
        return [X,Y,i.width,i.height]
    if s=='title':
        if red(m).get('title'): q=red(m)['title']; i=Image.open(REDS+'logo.png'); o.paste(Image.open(REDS+'title_00.png').convert('RGBA')); boxes['logo']=[[q['x']+OX,q['y']+OY,i.width,i.height]]; f,c=font('menus/lettering/small_0.json'); ImageDraw.Draw(o).text((128+OX,196+OY),'PRESS START',font=f,fill='#ffffff',anchor='ma'); return o,boxes,mv
        t=data('menus/title.json'); put({'picture':t['floor'],**t['floor_corner']}); b=t['baby']; put({'picture':b['timeline']['steps'][0]['picture'],'x':b['x'],'y':b['y']}); l=t['opening']['logo']; put(l)
        i=Image.open(REB).convert('RGBA'); o.alpha_composite(i,(l['x']+20+OX,l['y']+59+OY))
        f,c=font('menus/lettering/small_0.json'); ImageDraw.Draw(o).text((128+OX,196+OY),'PRESS START',font=f,fill='#ffffff',anchor='ma')      # the game's code draws these two over it
        return o,boxes,mv
    d,_=places(m); e=d['equipment']; put(d['backdrops']['crateria']); [put(q) for q in d['frame']]
    for k,b in d['buttons'].items():
        lit=k=='exit' or k==('map' if s=='status' else 'samus'); put(b,b['lit'] if lit else b['dim'],b['lit_words'] if lit else [])
    if s=='map': return o,boxes,mv
    put(e['base']); put(e['reserve']['absent'],img=box(m)); put(e['reserve']['arrow_none'])
    for n,(k,c) in enumerate(e['controls'].items()):
        off=k in('plasma_beam','screw_attack'); mv.setdefault(group(k,c),[]).append(put(c,c['off' if off else 'on'],c['off_words' if off else 'on_words']))
    mv['body']=[put(e['wireframes']['varia'])]
    return o,boxes,mv
def png(i): b=io.BytesIO(); i.save(b,'PNG'); return base64.b64encode(b.getvalue()).decode()
def show(s,m): m=tidy(m); o,b,v=draw(s,m); return {'png':png(o),'boxes':b,'moves':v,'menus':m}
def info():
    return {'screens':SCREENS,'size':[W,H],'moves':MOVES,'parts':{i:{'name':p[0],'pic':paths(i)[0],'n':len(paths(i)),'size':names()[paths(i)[0]]['size'],'on':p[3],'words':i in WORDS} for i,p in PARTS.items()}}
def build(p,O,w):
    """the changed pictures at the game's own names, and the changed places and words"""
    m=tidy(p.get('menus')); n=0
    for i,c in m['parts'].items():
        if not c.get('asset') and not c.get('hide'): continue
        for f in paths(i): os.makedirs(os.path.dirname(O+f),exist_ok=True); picture(i,f,m).save(O+f); n+=1
    g=glow(m)
    if g:
        for k in range(g[1]['frames']):
            i=Image.open(f"{g[0]}{k:02d}.png").convert('RGBA'); f=f'pause/room_editor_samus_{k:02d}.png'; os.makedirs(os.path.dirname(O+f),exist_ok=True); (i if k else Image.new('RGBA',i.size)).save(O+f); n+=1
    for way,L in arrows(m).items():
        for k,i in enumerate(L): f=f'pause/room_editor_words_{way}_{k:02d}.png'; os.makedirs(os.path.dirname(O+f),exist_ok=True); i.save(O+f); n+=1
    for f,i in wide(m).items(): os.makedirs(os.path.dirname(O+f),exist_ok=True); i.save(O+f); n+=1
    b=box(m)
    if b is not None: f=reserve()[0]; os.makedirs(os.path.dirname(O+f),exist_ok=True); b.save(O+f); n+=1
    U=look.PUL+'custom/menu_over/'                       # any menu picture of the game, replaced by the file at its own name
    for d,_,fs in os.walk(U):
        for f in fs:
            r=os.path.relpath(os.path.join(d,f),U).replace(chr(92),'/')
            if r in names(): os.makedirs(os.path.dirname(O+r),exist_ok=True); Image.open(U+r).convert('RGBA').save(O+r); n+=1
    ch=places(m)[1]
    if ch: w('pause/pause.json',ch)
    F,T,G,L=redfiles(m)
    for r,i in F.items(): os.makedirs(os.path.dirname(O+r),exist_ok=True); i.save(O+r); n+=1
    if G: w('menus/game_over.json',G)
    if L: w('languages/english.json',L)
    f=m['parts'].get('floor') or {}
    if (f.get('asset') or f.get('hide')) and not f.get('keep'): T['screens']=[]        # no glow where the lab's green screens were
    if T: w('menus/title.json',T)
    return n
