"""The Menus tab: the game's Status, Map and Title screens, drawn from the game's own data, and the pictures and places Antonio changes in them.
A project keeps it in p['menus'] = {'parts':{id:{asset,crop,x,y,scale,keep,clear,nowords,hide}},'moves':{group:[dx,dy]}}"""
import json,os,base64,io,copy
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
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
def art(c):
    i=look.asset(c['asset']); k=c.get('crop')
    if k: x,y,w,h=(int(num(n,0,8192)) for n in k); i=i.crop((min(x,i.width-1),min(y,i.height-1),min(x+max(1,w),i.width),min(y+max(1,h),i.height)))
    if c.get('clear'):
        i=i.copy(); m=Image.new('L',i.size); m.putdata([0 if r<=look.BLACK and g<=look.BLACK and b<=look.BLACK else a for r,g,b,a in i.getdata()]); i.putalpha(m)
    return i
def fit(i,c):
    """a picture that was just put in: its real size when that nearly fits, else as big as fits; in the middle"""
    if c.get('asset') and c.get('scale') is None:
        a=art(c); w,h=names()[paths(i)[0]]['size']; x,y,aw,ah=PARTS[i][2] or [0,0,w,h]; l,t,r,b=(a.getbbox() if i not in COVER else None) or (0,0,*a.size); z=(max if i in COVER else min)(aw/(r-l),ah/(b-t))      # empty space around it does not count
        if i not in COVER and 1<=z<1.5: z=1
        c.update(scale=round(z,4),x=round(x+(aw-(r+l)*z)/2),y=round(y+(ah-(b+t)*z)/2))
    return c
def tidy(m):
    m=m if isinstance(m,dict) else {}; o={'parts':{},'moves':{}}
    for i,c in (m.get('parts') or {}).items():
        if i not in PARTS or not isinstance(c,dict): continue
        c=fit(i,{k:c[k] for k in('asset','crop','x','y','scale','keep','clear','nowords','hide') if c.get(k) is not None and c[k] is not False})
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
    if i=='base': o.paste((0,0,0,0),(0,200,256,256))          # it is drawn over the buttons, so it stops above them
    if c.get('keep'): u=g.copy(); u.alpha_composite(o); o=u
    return o
def places(m):
    """pause.json as the mod changes it, whole; and only the changed values"""
    d=copy.deepcopy(data('pause/pause.json')); e=d['equipment']; no={i for i,c in m['parts'].items() if (c.get('nowords') or c.get('hide')) and i in WORDS}; ch={}
    def put(path,v):
        a,b=d,ch
        for k in path[:-1]: a=a[k]; b=b.setdefault(k,{})
        a[path[-1]]=v; b[path[-1]]=v
    if 'base' in no: put(('equipment','base','words'),[])
    if 'backdrop' in no:
        for k in d['backdrops']: put(('backdrops',k,'words'),[])
    if 'bar' in no: put(('frame',),[{**q,'words':[]} for q in d['frame']])
    for k in d['buttons']:
        if ('exit_btn' if k=='exit' else 'page_btn') in no: put(('buttons',k,'lit_words'),[])
    def go(path,q,v):
        put(path+('x',),q['x']+v[0]); put(path+('y',),q['y']+v[1])
    for k,c in e['controls'].items():
        t='beam' if c['beam'] else 'item'
        for s in('on','off'):
            if f'{t}_{s}' in no: put(('equipment','controls',k,s+'_words'),[])
        v=m['moves'].get(group(k,c))
        if v: go(('equipment','controls',k),c,v); go(('equipment','controls',k,'selector'),c['selector'],v)
    if 'beams' in m['moves']: go(('equipment','hyper'),e['hyper'],m['moves']['beams'])
    if 'body' in m['moves']:
        for k,q in e['wireframes'].items(): go(('equipment','wireframes',k),q,m['moves']['body'])
    return d,ch
@lru_cache(None)
def font(f): l=data(f); return ImageFont.truetype(A+l['font'],l['size']),'#'+l['colours'][-1]
def draw(s,m):
    """the screen as the game shows it, and where each part stands: {id:[[x,y,w,h]]}"""
    o=Image.new('RGBA',(W,H),'black'); boxes={}; mv={}; T=data('languages/english.json'); own={n:i for i in PARTS for n in paths(i)}
    def put(q,pic=None,words=None,at=None):
        x,y=at or (q['x'],q['y']); n=pic or q['picture']; i=picture(own[n],n,m) if n in own else game(n); X,Y=x+OX,y+OY; o.alpha_composite(i.crop((max(0,-X),max(0,-Y),i.width,i.height)),(max(0,X),max(0,Y)))
        if n in own: boxes.setdefault(own[n],[]).append([X,Y,i.width,i.height])
        for w in (q.get('words') if words is None else words) or []:
            f,c=font(w['lettering']); k=Image.new('L',o.size); r=ImageDraw.Draw(k); r.fontmode='1'; r.text((X+w['x'],Y+w['y']),T.get(w['words'],''),font=f,fill=255); o.paste(c,(0,0),k)
        return [X,Y,i.width,i.height]
    if s=='title':
        t=data('menus/title.json'); put({'picture':t['floor'],**t['floor_corner']}); b=t['baby']; put({'picture':b['timeline']['steps'][0]['picture'],'x':b['x'],'y':b['y']}); l=t['opening']['logo']; put(l)
        i=Image.open(REB).convert('RGBA'); o.alpha_composite(i,(l['x']+20+OX,l['y']+59+OY)); f,c=font('menus/lettering/small_0.json'); ImageDraw.Draw(o).text((128+OX,196+OY),'PRESS START',font=f,fill='#ffffff',anchor='ma')      # the game's code draws these two over it
        return o,boxes,mv
    d,_=places(m); e=d['equipment']; put(d['backdrops']['crateria']); [put(q) for q in d['frame']]
    for k,b in d['buttons'].items():
        lit=k=='exit' or k==('map' if s=='status' else 'samus'); put(b,b['lit'] if lit else b['dim'],b['lit_words'] if lit else [])
    if s=='map': return o,boxes,mv
    put(e['base']); put(e['reserve']['absent'])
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
    ch=places(m)[1]
    if ch: w('pause/pause.json',ch)
    f=m['parts'].get('floor') or {}
    if (f.get('asset') or f.get('hide')) and not f.get('keep'): w('menus/title.json',{'screens':[]})        # no glow where the lab's green screens were
    return n
