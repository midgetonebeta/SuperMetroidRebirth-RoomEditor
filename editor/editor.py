"""Metroid Command Center, the room editor: py -3.12 editor.py  -> http://127.0.0.1:8778 (only reachable from this PC; when another program has 8778 it takes the next free port and says so)
Pieces are taken from the room pictures in pulled/, projects are saved in editor/projects, a mod is made in mods/."""
import unicodedata
import base64,http.server,json,os,re,sys,glob,subprocess,threading,io,time,zipfile,shutil,webbrowser
from urllib.parse import unquote,urlparse,parse_qs
from PIL import Image
import look,screens
ROOT='R:/GameDev/SuperMetroidRebirth/'; HERE=ROOT+'editor/'; PUL=ROOT+'pulled/'; PRJ=HERE+'projects/'; WORLD=ROOT+'source/Game/game/world/'; PORT=int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else 8778
os.makedirs(PRJ,exist_ok=True)
SAFE=re.compile(r'^[a-z0-9_]{1,40}$'); LOCK=threading.Lock()
def log(*a):
    with open(HERE+'editor.log','a',encoding='utf8') as f: f.write(time.strftime('%Y-%m-%d %H:%M:%S ')+' '.join(map(str,a))+'\n')
def rooms():
    o={}
    for g,t in (('zero_mission','Zero Mission'),('fusion','Fusion'),('super_metroid','Super Metroid')):
        o[g]={'title':t,'areas':{}}
        for a in sorted(os.listdir(PUL+g+'/rooms'),key=lambda a:(a.startswith('area'),a)):
            if os.path.isdir(PUL+g+'/rooms/'+a): o[g]['areas'][a]=sorted(f[:-4] for f in os.listdir(PUL+g+'/rooms/'+a) if f.endswith('.png'))
    if mine('blocks'): o['custom']={'title':'My own','areas':{'blocks':mine('blocks')}}
    return o
_a=None
GROUPS={'background_parts':'Cave and background parts','back_decor':'Plants, rocks, pipes','sprites':'Enemies and objects','samus':'Samus','sa_x':'SA-X','scene_figures':'Menu and story figures','scenes':'Story pictures and menus','backgrounds':'Far backgrounds','front_layers':'Front layers','tilesets':'Block sheets','shots':'Beams and bombs','effects':'Effects','arm_cannon':'Arm cannon','hud':'Meters and numbers','leftovers':'Letters and leftovers'}
def assets():
    """every pulled picture: game -> group -> folder -> [[name, frame endings]], frames of one movement are one entry"""
    global _a
    if _a is None:
        o={}
        for g,t in (('zero_mission','Zero Mission'),('fusion','Fusion')):
            o[g]={'title':t,'groups':{}}
            for d,dt in GROUPS.items():
                fo={}
                for w,_,fs in os.walk(PUL+g+'/'+d):
                    if '_sheets' in w: continue
                    e={}
                    for f in sorted(fs):
                        if not f.endswith('.png') or f=='together.png': continue
                        m=re.match(r'^(.*?)_?(\d\d)$',f[:-4]) if d not in('backgrounds','front_layers','tilesets','hud','leftovers','scenes') else None
                        a,b=(m[1],f[len(m[1]):-4]) if m else (f[:-4],''); e.setdefault(a,[]).append(b)
                    if e: fo[os.path.relpath(w,PUL+g+'/'+d).replace('\\','/')]=[[a,b] for a,b in e.items()]
                if fo: o[g]['groups'][d]={'title':dt,'folders':dict(sorted(fo.items()))}
        _a=json.dumps(o,separators=(',',':')).encode()
    return _a
ZM_BOSSES={'acid_worm':'Acid Worm','deorem':'Deorem','imago':'Imago','imago_cocoon':'Imago cocoon','imago_larva':'Imago larva','imago_larva_right_side':'Imago larva (right side)','kraid':'Kraid','ridley':'Ridley','mecha_ridley':'Mecha Ridley','mother_brain':'Mother Brain','crocomire':'Crocomire (left in the game files)'}
ZM_ENEMIES='atomic baristute dessgeega dragon gadora gamet geega geron geron_norfair geruta hive holtz mella metroid multiviola parasite polyp reo rinka ripper ripper2 searchlight_eye sidehopper skree skultera sova space_pirate space_pirate_carrying_power_bomb squeept tangle_vine viola waver worker_robot zeb zebbo zeela zoomer'.split()
SHOTS=re.compile('electric|explo|death|dying|dead|debris|particle|projectile|effect|spark|shot|laser|beam|fire|flame|smoke|dust|part_|spit|acid|nail|spike|egg|bullet|glow')   # its shots and sparks, not the enemy
_o=None
def others():
    """Zero Mission and Fusion enemies and bosses: only their pictures, the biggest pose of each, for loose pieces"""
    global _o
    if _o is None:
        o=[]
        def one(g,grp,f,name,kind,first=False):
            d=PUL+f'{g}/{grp}/{f}'
            fs=[x for x in os.listdir(d) if x.endswith('.png')] if os.path.isdir(d) else []
            if not fs and os.path.isdir(d):   # colours of it in folders of their own: geruta_green, geruta_red
                for v in sorted(os.listdir(d)):
                    if os.path.isdir(d+'/'+v): one(g,grp,f+'/'+v,name if v==f.split('/')[-1] else name+' ('+v[len(f)+1:].replace('_',' ')+')' if v.startswith(f+'_') else name+' ('+v.replace('_',' ')+')',kind)
                return
            b=sorted(fs)[0] if first else max([x for x in fs if not SHOTS.search(x)] or fs,key=lambda x:os.path.getsize(d+'/'+x))
            o.append({'game':g,'kind':kind,'name':name,'asset':f'{g}/{grp}/{f}/{b[:-4]}','folder':f'{g}/{grp}/{f}','poses':len(fs)})
        for f in ZM_ENEMIES: one('zero_mission','sprites',f,f.replace('_',' '),'enemy')
        for f,n in ZM_BOSSES.items(): one('zero_mission','sprites',f,n,'boss')
        if os.path.isdir(PUL+'fusion/sprites'):
            for f in sorted(os.listdir(PUL+'fusion/sprites')):
                if f.isdigit(): one('fusion','sprites',f,'Fusion '+f,'enemy')
        one('fusion','sa_x','normal','SA-X','boss',True)   # her biggest pictures are the melting ones
        _o=o
    return _o
_t={}
def eyes(n):
    """a little after the last change: pictures of the rooms and the report, to read"""
    def go():
        try: look.look(n)
        except Exception as e: log('look',n,repr(e))
    if n in _t: _t[n].cancel()
    _t[n]=threading.Timer(1.5,go); _t[n].daemon=True; _t[n].start()
MY=PUL+'custom/'; KINDS={'backgrounds':'backgrounds','doors':'doors','art':'rooms/art','blocks':'rooms/blocks','menus':'menus','beams':'beams'}       # pictures Antonio brings in: pulled/custom
def mine(k): d=MY+KINDS[k]; return sorted(f[:-4] for f in os.listdir(d) if f.endswith('.png')) if os.path.isdir(d) else []
def drop(k,n):
    """takes an own picture off the list; the file is kept in pulled/custom/deleted"""
    if not SAFE.match(str(n)) or n not in mine(k): return {'error':'That is not one of your own pictures.'}
    d=MY+'deleted/'+KINDS[k]+'/'; os.makedirs(d,exist_ok=True)
    with LOCK:
        for e in ('.png','.json'):
            if os.path.exists(f'{MY}{KINDS[k]}/{n}{e}'): os.replace(f'{MY}{KINDS[k]}/{n}{e}',f'{d}{n}{e}')
    log('delete',k,n); return {'ok':True}
def bring(k,b):
    """saves an imported picture. same name again: 'exists', unless replace (the old one goes to pulled/custom/older) or another is asked for"""
    n=re.sub(r'_+','_',re.sub(r'[^a-z0-9]+','_',unicodedata.normalize('NFKD',str(b['name'])).encode('ascii','ignore').decode().lower())).strip('_')[:30] or 'picture'
    im=Image.open(io.BytesIO(base64.b64decode(b['data'])))
    if max(im.size)>4096: raise ValueError('the picture is too big')
    im=im.convert('RGBA')
    if k in('art','blocks') and (im.width%16 or im.height%16): q=Image.new('RGBA',(-(-im.width//16)*16,-(-im.height//16)*16)); q.paste(im,(0,0)); im=q
    d=MY+KINDS[k]+'/'; os.makedirs(d,exist_ok=True)
    old=MY+'deleted/'+KINDS[k]+'/'                   # a deleted picture keeps its name, rooms may still use it
    if os.path.exists(d+n+'.png') and not b.get('replace') or os.path.exists(old+n+'.png') and not os.path.exists(d+n+'.png'):
        if os.path.exists(d+n+'.png') and not b.get('another'): return {'exists':n}
        i=2
        while os.path.exists(f'{d}{n}_{i}.png') or os.path.exists(f'{old}{n}_{i}.png'): i+=1
        n=f'{n}_{i}'
    with LOCK:
        if os.path.exists(d+n+'.png'): os.makedirs(MY+'older',exist_ok=True); shutil.copy(d+n+'.png',f'{MY}older/{k}_{n}_{time.strftime("%Y%m%d_%H%M%S")}.png')
        if k=='blocks':          # what each block does, as the pulled rooms have it: mostly filled = solid
            a=im.getchannel('A').point(lambda v:255*(v>20)); W,H=im.width//16,im.height//16
            json.dump({'w':W,'h':H,'kinds':['solid','empty'],'cells':[0 if b.get('solid') and a.crop((x*16,y*16,x*16+16,y*16+16)).histogram()[255]>=64 else 1 for y in range(H) for x in range(W)]},open(d+n+'.json','w'))
        im.save(d+n+'.new','PNG'); os.replace(d+n+'.new',d+n+'.png')
    look.asset.cache_clear(); look.toned.cache_clear(); log('import',k,n,im.size); return {'ok':True,'name':n,'w':im.width,'h':im.height}
def backs():
    """all far backgrounds and which one each room of the games has"""
    o={'all':[{'asset':'custom/backgrounds/'+n,'sky':False} for n in mine('backgrounds')],'rooms':{}}
    for g in ('zero_mission','fusion'):
        m=json.load(open(PUL+g+'/rooms_bg.json')); sky={v['asset'] for v in m.values() if v['sky']}; o['rooms'].update({g+'/'+k:v for k,v in m.items()})
        o['all']+=[{'asset':f'{g}/backgrounds/{f[:-4]}','sky':f'{g}/backgrounds/{f[:-4]}' in sky} for f in sorted(os.listdir(PUL+g+'/backgrounds')) if f.endswith('.png')]
    return o
def doors():
    """the door pieces of the Doors tab: picture, name, and what opens it"""
    o=[{'asset':'custom/doors/'+n,'game':'My own','name':n.replace('_',' '),'colour':'blue'} for n in mine('doors')]
    for g,t in (('super_metroid','Super Metroid'),('zero_mission','Zero Mission'),('fusion','Fusion')):
        for n in ('blue','red','green','yellow','hatch','open','broken','vines'):
            if os.path.exists(f'{PUL}{g}/doors/{n}.png'): o.append({'asset':f'{g}/doors/{n}','game':t,'name':n,'colour':n if n in('blue','red','green','yellow') else 'open' if n in('open','vines') else 'blue'})
    return o
_p=None
def pictures():
    global _p
    if _p is None: _p=json.load(open(ROOT+'game/assets/pictures.json',encoding='utf8'))['pictures']
    return _p
LEFT_OUT=re.compile('chozo_statue|rinka|face_block|eye_door|turtle|zebetite|_flames?\\.json')   # they need the room the game made for them, or come with another one
PAIRS={'enemies/geruta.json':'enemies/geruta_flames.json','enemies/holtz.json':'enemies/holtz_flames.json','enemies/squeept.json':'enemies/squeept_flame.json'}   # comes with its flames, one group
EVENT=('present_when','group','tells','tells_what','ball_when','darkens','listed_at','listed_after','records_fact','wakes_when')   # tie it to the story or to other things of the game's own room
RELATIVE=('patrol_left','patrol_right')   # spots in the room: kept as distances from where it is put
BOSS_NOTE={'mother_brain':'Her glass, turrets and tanks are left out, so she may not work alone.','draygon':'Her wall cannons are left out.','crocomire':'His fight needs the bridge and the acid of his own room.','kraid':'His fight was made for a room 2 screens wide and 2 high.','botwoon':'He comes out of the walls of his own room.','phantoon':'The fight was made for his own room.'}
CATV=2
NOT_IT=re.compile(r'projectile|effect|emission|explosion|death|dust|breakup|bridge|emitter|\.front|\.regions|\.glow|_health')   # pictures of its shots, sparks and dust
def catalog():
    """enemies, items and bosses as the game's own rooms place them, without what ties them to the story or to that room"""
    c=HERE+'catalog.json'
    if os.path.exists(c):
        o=json.load(open(c))
        if isinstance(o,dict) and o.get('v')==CATV: return o['things']
    ex={}
    for f in glob.glob(WORLD+'rooms/*/*.room'):
        for t in json.load(open(f,encoding='utf8'))['things'].values():
            q=t.get('definition','')
            if not q.startswith(('enemies/','items/','bosses/')) or LEFT_OUT.search(q): continue
            boss=q.startswith('bosses/')
            if boss and (q[7:-5] not in BOSS_NOTE and q[7:-5] not in('kraid','spore_spawn','ceres_ridley','bomb_torizo','golden_torizo','ridley') or any(k in t for k in('sunk','husk','corpse'))): continue
            s={a:b for a,b in t.items() if a not in('definition','at','remembered_as')+EVENT+RELATIVE and not(boss and (isinstance(b,(list,dict)) or a=='arena_view'))}
            r={a:t[a]-t['at'][0] for a in RELATIVE if a in t}
            clean=not any(k in t for k in EVENT+RELATIVE) and not boss and not re.search('corpse|dead|shutter|shaktool|fake_kraid|powamp',q)
            e={'extra':s,'rel':r,'tried':clean}
            if q not in ex or (clean,-len(json.dumps(s)))>(ex[q]['tried'],-len(json.dumps(ex[q]['extra']))): ex[q]=e
    P=pictures(); o=[]
    for q,e in sorted(ex.items()):
        n=q.split('/')[1][:-5]; k=[p for p in P if p.startswith(q[:-5]+'/') or p.startswith(q[:-5]+'_') or p.startswith(q[:-5]+'.')] or [p for p in P if p.startswith(q.split('/')[0]+'/') and '/'+n in p]
        b=q[:-5]
        while not k and '_' in b: b=b.rsplit('_',1)[0]; k=[p for p in P if p.startswith(b+'/')]   # shutter_growing: enemies/shutter
        g=[p for p in k if not NOT_IT.search(p)] or k
        if k and (k[0] not in g or not e['tried']): k=[max(g,key=shows)]   # the body, not a shot or a spark
        d={'def':q,'name':n.replace('_',' '),'extra':e['extra'],'pic':k[0] if k else None,'size':P[k[0]]['size'] if k else [16,16]}
        if e['rel']: d['rel']=e['rel']
        if q in PAIRS: d['with']=PAIRS[q]
        if not e['tried']: d['note']=BOSS_NOTE.get(n,'')+(' ' if n in BOSS_NOTE else '')+'Not tried in a mod of yours yet.'
        o.append(d)
    json.dump({'v':CATV,'things':o},open(c,'w'),indent=1); return o
def shows(p):
    """how much of a picture is not see-through: its box"""
    b=Image.open(io.BytesIO(thing_png(p))).getbbox()
    return (b[2]-b[0])*(b[3]-b[1]) if b else 0
WEAPONS={'beam':'Beam','missile':'Missile','super_missile':'Super missile','bomb':'Bomb','power_bomb':'Power bomb'}
WFIELDS={'damage':'Damage','speed':'Speed','cooldown':'Wait between shots (60 = 1 second)','max_live':'Most shots on screen','charged_damage_times':'Charged shot: times the damage','charge_updates':'Charge time (60 = 1 second)'}
ESTATS={'health':'Health','contact_damage':'Touch damage'}
def weapons():
    """the numbers of Samus's weapons that the editor can change: [file, place in the file, name, the game's value]"""
    o=[]
    for f,t in WEAPONS.items():
        d=json.load(open(f'{ROOT}game/assets/samus/weapons/{f}.json',encoding='utf8'))
        for k,n in WFIELDS.items():
            if isinstance(d.get(k),(int,float)) and not isinstance(d[k],bool): o.append([f,k,t+': '+n,d[k]])
        for v,vd in d.get('variants',{}).items():
            for k in('damage','cooldown'):
                if isinstance(vd.get(k),(int,float)): o.append([f,f'variants.{v}.{k}',t+' '+v.replace('_',' + ')+': '+WFIELDS[k],vd[k]])
    return o
def set_in(d,path,v):
    *a,b=path.split('.')
    for k in a: d=d[k]
    d[b]=v
def own_stats(p,w,W):
    """the numbers changed in the editor go into the mod as the game's files with those numbers"""
    ok={(f,k) for f,k,_,_ in weapons()}
    for f,ch in (p.get('weapons') or {}).items():
        ch={k:v for k,v in ch.items() if (f,k) in ok and isinstance(v,(int,float))}
        if not ch: continue
        d=json.load(open(f'{ROOT}game/assets/samus/weapons/{f}.json',encoding='utf8'))
        for k,v in ch.items(): set_in(d,k,v)
        w(f'samus/weapons/{f}.json',d)
    known={c['def'] for c in catalog()}
    for q,ch in (p.get('stats') or {}).items():
        ch={k:v for k,v in ch.items() if k in ESTATS and isinstance(v,(int,float))}
        if q not in known or not q.startswith(('enemies/','bosses/')) or not ch: continue
        d=json.load(open(ROOT+'game/assets/'+q,encoding='utf8')); d.update(ch); w(q,d)
COMPANION=re.compile(r'\.(regions|emission|front|glow|eye|gold)\.png$')
def beam_pictures():
    """the pictures of Samus's shots, by the folder of the beam: {folder: [[picture name, size]]}"""
    o={}
    for n,e in pictures().items():
        if n.startswith('samus/shots/') and n.endswith('.png') and not COMPANION.search(n): o.setdefault(n.split('/')[2],[]).append([n,e['size']])
    return {k:sorted(v) for k,v in sorted(o.items())}
def own_beams(p,O,W):
    """an own picture for a shot goes into the mod at the game's name, the size of the game's picture, its middle on the middle"""
    P=pictures()
    for name,a in (p.get('beams') or {}).items():
        if not name.startswith('samus/shots/') or name not in P or not isinstance(a,str): continue
        try: im=Image.open(look.asset_file(a)).convert('RGBA')
        except (OSError,ValueError): W.append(f'The picture for the shot {name.split("/")[-1]} is missing, the game\'s own is kept.'); continue
        if im.getbbox(): im=im.crop(im.getbbox())
        gw,gh=P[name]['size']
        if im.width>gw or im.height>gh:
            z=min(gw/im.width,gh/im.height); im=im.resize((max(1,round(im.width*z)),max(1,round(im.height*z))),Image.NEAREST)
            W.append(f'Shot picture {name.split("/")[-1]}: yours is bigger than the game\'s {gw} x {gh}, so the mod has it smaller.')
        c=Image.new('RGBA',(gw,gh)); c.paste(im,((gw-im.width)//2,(gh-im.height)//2),im)
        os.makedirs(os.path.dirname(O+name),exist_ok=True); c.save(O+name)
_st={}
def stats(q):
    """what the game's own file of an enemy or item says: health, contact damage, what it drops, and every plain value as words for the search"""
    if q in _st: return _st[q]
    o={}
    try: d=json.load(open(ROOT+'game/assets/'+q,encoding='utf8'))
    except (OSError,ValueError): d={}
    for k in('health','contact_damage','death_drops'):
        if isinstance(d.get(k),(int,float)): o[k]=d[k]
    dr=d.get('drops')
    if isinstance(dr,dict):
        a=[['nothing',dr['nothing']]] if isinstance(dr.get('nothing'),(int,float)) else []
        for g in('minor','major'):
            for f,n in (dr.get(g) or {}).items():
                if isinstance(n,(int,float)) and n: a.append([f.split('/')[-1][:-5].replace('_',' '),n])
        o['drops']=a; o['out_of']=dr.get('out_of',255)
    o['words']=' '.join(f'{k} {k.replace("_"," ")} {v}' for k,v in d.items() if isinstance(v,(int,float,str)) and not isinstance(v,bool))+' '+' '.join(f'drops {n}' for n,_ in o.get('drops',[]))
    _st[q]=o; return o
IMGED=HERE+'image_editors.json'; IMGEDS={'photoshop':'Photoshop','aseprite':'Aseprite'}      # the .exe of each, as Antonio picked it: only on this PC, kept out of git
def imged(): return json.load(open(IMGED,encoding='utf8')) if os.path.exists(IMGED) else {}
def pick_imged(k):
    """a Windows file box to find the .exe of the image editor; the path is kept in image_editors.json"""
    c=("Add-Type -AssemblyName System.Windows.Forms; $d=New-Object System.Windows.Forms.OpenFileDialog; $d.Title='Where is %s? Pick its .exe'; "
       "$d.Filter='Programs (*.exe)|*.exe'; $d.InitialDirectory='C:\\Program Files'; $f=New-Object System.Windows.Forms.Form -Property @{TopMost=$true}; "
       "if($d.ShowDialog($f) -eq 'OK'){$d.FileName}")%IMGEDS[k]
    f=subprocess.run(['powershell','-NoProfile','-STA','-Command',c],capture_output=True,text=True).stdout.strip()
    if not f: return {'ok':False,'error':'Nothing picked.'}
    if not(f.lower().endswith('.exe') and os.path.isfile(f)): return {'ok':False,'error':'That is not a program (.exe).'}
    with LOCK: o=imged(); o[k]=f; open(IMGED,'w',encoding='utf8').write(json.dumps(o,indent=1))
    log('image editor',k,f); return {'ok':True,'path':f}
def edit_in(k,a):
    """opens a picture of pulled/ in Photoshop or Aseprite; a copy of it as it was goes to pulled/custom/older/edited first, once a day"""
    e=imged().get(k)
    if not e or not os.path.isfile(e): return {'ok':False,'pick':True,'error':f'{IMGEDS[k]} is not linked yet. Press Select editor and pick its .exe.'}
    f=look.asset_file(str(a)); o=MY+'older/edited/'; os.makedirs(o,exist_ok=True)
    b=o+os.path.relpath(f,PUL).replace('\\','__').replace('/','__')[:-4]+time.strftime('_%Y%m%d')+'.png'
    if not os.path.exists(b): shutil.copy2(f,b)
    subprocess.Popen([e,f]); log('edit in',k,f); return {'ok':True,'file':f,'time':os.path.getmtime(f)}
def changed_at(a):
    """when the picture file was last saved; a newer time empties the editor's own picture store"""
    t=os.path.getmtime(look.asset_file(str(a)))
    if _seen_at.get(a,t)!=t: look.asset.cache_clear(); look.toned.cache_clear()
    _seen_at[a]=t; return {'time':t}
_seen_at={}
def branch():
    """the git branch the editor's code is on, for the status bar"""
    try: return subprocess.run(['git','-C',ROOT,'rev-parse','--abbrev-ref','HEAD'],capture_output=True,text=True,timeout=5).stdout.strip()
    except Exception: return ''
def thing_png(p,crop=False):
    e=pictures()[p]; im=Image.open(f"{ROOT}game/assets/pictures/{e['id'][:2]}/{e['id']}.png").convert('RGBA'); w,h=e['size']; t=e['turn']&3
    im=im.crop((0,0,w,h))
    if t&1: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    if t&2: im=im.transpose(Image.FLIP_TOP_BOTTOM)
    if crop and im.getbbox(): im=im.crop(im.getbbox())   # only what shows, for the buttons
    b=io.BytesIO(); im.save(b,'PNG'); return b.getvalue()
MUSIC=['lower_crateria','green_brinstar','red_brinstar','upper_norfair','lower_norfair','east_maridia:maridia','west_maridia:maridia','tourian','wrecked_ship_powered_up:wrecked_ship','wrecked_ship_powered_down:wrecked_ship','samus_theme:upper_crateria','boss_room_tension:kraid_and_phantoon_battles','mini_boss_battle:mini_boss_fight','ridley_and_draygon_battle:ridley_and_draygon_battles','elevator:lower_crateria']
def check(p):
    """what is wrong in plain words; errors stop the mod, warnings do not"""
    E,W=[],[]; R=p['rooms']; starts=[(i,t) for i,r in R.items() for t in r['things'] if t['type']=='start']
    if not starts: E.append('Place a Samus start in one room.')
    if len(starts)>1: E.append('There are %d Samus starts, keep only one.'%len(starts))
    for i,r in R.items():
        if r['w']%16 or r['h']%16: E.append(f'{r["name"]}: the size must be whole screens of 16 blocks.')
        if r['w']*r['h']//256>50: E.append(f'{r["name"]}: {r["w"]*r["h"]//256} screens are too many, the game takes 50 at most.')
        for t in r['things']:
            if t['type'] in('door','lift'):
                q=partner(p,t)
                if not q: W.append(f'{r["name"]}: a {t["type"]} leads nowhere, it is left out.')
                elif t['type']=='door' and q[1]['side']!=look.OPP[t['side']]: E.append(f'{r["name"]}: a {t["side"]} door must lead to a {look.OPP[t["side"]]} door.')
                elif t['type']=='door' and look.upright(t) and t['x']%256!=q[1]['x']%256: E.append(f'{r["name"]}: its door to {p["rooms"][q[0]]["name"]} must stand as far across its screen as the door there.')
                elif t['type']=='door' and not look.upright(t) and t['y']%256!=q[1]['y']%256: E.append(f'{r["name"]}: its door to {p["rooms"][q[0]]["name"]} must stand at the same height in its screen as the door there.')
                elif t['type']=='lift' and q[0]==i: E.append(f'{r["name"]}: a lift must lead to a lift in another room. Use Duplicate room for the other end.')
                elif t['type']=='lift' and t.get('goes')==q[1].get('goes'): E.append(f'{r["name"]}: a lift going {t.get("goes")} must lead to a lift going the other way.')
                elif t['type']=='lift' and t['x']%256!=q[1]['x']%256: W.append(f'{r["name"]}: its lift to {p["rooms"][q[0]]["name"]} does not stand as far across its screen as the lift there, so she hops sideways on the way.')
            if t['type']=='door' and look.upright(t) and (t['y']%256!=(0 if t['side']=='top' else 240) or t['x']%256>192): E.append(f'{r["name"]}: a door up or down must stand at the top or bottom of a screen.')
            if t['type']=='door' and not look.upright(t) and (t['x']%256!=(0 if t['side']=='left' else 240) or t['y']%256>192): E.append(f'{r["name"]}: a door must stand on the side of a screen.')
            if t['type']=='pass' and not(0<=t['x']<=r['w']*16-64 and 0<=t['y']<=r['h']*16-64 and t['x']%16==t['y']%16==0): E.append(f'{r["name"]}: a passage must lie whole inside the room.')
            if not(0<=t['x']<r['w']*16 and 0<=t['y']<r['h']*16): W.append(f'{r["name"]}: a {t["type"]} lies outside the room.')
    for r in R.values():
        for t in r['things']:
            if t['type']=='thing' and str(t.get('def','')).startswith('bosses/'): W.append(f'{r["name"]}: {t["def"][7:-5].replace("_"," ")} is a boss fight made for its own room. It is not tried in rooms of yours yet.')
    for f,ch in (p.get('weapons') or {}).items():
        for k,v in ch.items():
            if not isinstance(v,(int,float)) or v<0 or ('cooldown' in k or k=='max_live') and v!=int(v): E.append(f'{WEAPONS.get(f,f)}: {k.split(".")[-1].replace("_"," ")} must be a whole number of 0 or more, not {v}.')
            elif k.endswith('max_live') and v<1: E.append(f'{WEAPONS.get(f,f)}: most shots on screen must be 1 or more.')
    for q,ch in (p.get('stats') or {}).items():
        for k,v in ch.items():
            if not isinstance(v,(int,float)) or v<0 or v!=int(v) or k=='health' and v<1: E.append(f'{q.split("/")[-1][:-5].replace("_"," ")}: {ESTATS.get(k,k).lower()} must be a whole number{" of 1 or more" if k=="health" else " of 0 or more"}, not {v}.')
    ids=[t['id'] for r in R.values() for t in r['things'] if t.get('id')]
    for d in sorted({n for n in ids if ids.count(n)>1}): E.append('Two things share the name '+d+' ('+', '.join(f'{r["name"]}: {t["type"]}' for r in R.values() for t in r['things'] if t.get('id')==d)+'). Delete one and place it again.')
    return E,W
def entries(d,at=None):
    """names of the places play can begin at in a room file: entry points, and those lifts, ships and save stations lay themselves"""
    o=[]
    if isinstance(d,dict):
        if d.get('kind')=='entry_point' and at: o.append(at)
        o+=[d[k] for k in ('begins_at','resumes_at','saves_at') if isinstance(d.get(k),str) and d[k]]
        for k,v in d.items(): o+=entries(v,k)
    elif isinstance(d,list):
        for v in d: o+=entries(v)
    return o
_own=None
def twice(O):
    """the game's own rule for a built mod: no two rooms, its own rooms among them, may have an entry point of the same name"""
    global _own
    read=lambda f:entries(json.load(open(f,encoding='utf8')).get('things',{}))
    if _own is None: _own={n:os.path.basename(f) for f in glob.glob(WORLD+'rooms/*/*.room') for n in read(f)}
    seen=dict(_own); E=[]
    for f in sorted(glob.glob(O+'rooms/*/*.room')):
        b=os.path.basename(f)
        for n in read(f):
            if n in seen: E.append(f'{seen[n]} and {b} both have an entry point named {n}. The game would stop.')
            else: seen[n]=b
    return E
def saves_to_start(name):
    """saved games of this project that begin at a Start: point them to the start room of now; the old file is kept in game_saves_backup"""
    n=0; to=f'rooms/crateria/ed_{name}_start.room'
    for f in glob.glob(ROOT+'game/saves/slot*.json'):
        try: d=json.load(open(f,encoding='utf8'))
        except ValueError: continue
        if d.get('EntryPoint')!='Start' or d.get('Room')==to or not re.fullmatch(rf'rooms/crateria/ed_{name}_(r\d+|start)(_room)?\.room',d.get('Room') or ''): continue
        b=ROOT+'game_saves_backup/'; os.makedirs(b,exist_ok=True); shutil.copy2(f,b+time.strftime('%Y%m%d_%H%M%S_')+os.path.basename(f))
        d['Room']=to; open(f+'.new','w',encoding='utf8').write(json.dumps(d,separators=(',',':'))); os.replace(f+'.new',f); n+=1
    if n: log('saves pointed to the start of now',name,n)
def partner(p,t):
    a=t.get('to')
    if not a: return None
    for i,r in p['rooms'].items():
        for q in r['things']:
            if q['id']==a and q['type']==t['type']: return i,q
SIGNS=[chr(n) for n in range(0xC0,0x3000) if unicodedata.category(chr(n)) in('Lu','Ll','Lo') and unicodedata.bidirectional(chr(n))=='L' and unicodedata.normalize('NFKC',chr(n))==chr(n)]   # one plain letter for each kind of block
def build(name,p):
    E,W=check(p)
    if E: return {'ok':False,'errors':E,'warnings':W}
    mid='room-editor-'+name.replace('_','-'); O=ROOT+'mods/'+mid+'/'
    if os.path.isdir(O): shutil.rmtree(O)
    def w(f,s):
        os.makedirs(os.path.dirname(O+f) or O,exist_ok=True)
        open(O+f,'w',encoding='utf8',newline='\n').write(s if isinstance(s,str) else json.dumps(s,indent=1,ensure_ascii=False))
    pics={}; imgs={}; speeds=set(); start=next(i for i,r in p['rooms'].items() if any(t['type']=='start' for t in r['things']))
    key=lambda i:f'rooms/crateria/ed_{name}_'+('start' if i==start else i+'_room')+'.room'      # a saved game names the room it began in: the start room always has the same name
    seen={}
    def shown(a):
        if a not in seen: seen[a]=Image.open(O+a).convert('RGBA')
        return seen[a]
    def cut(src,x,y,o=0,t=None):
        if src not in imgs:
            if not re.match(r'^[a-z_0-9]+/[a-z_0-9]+/[a-z_0-9]+$',src): raise ValueError('bad room name')
            g,a,n=src.split('/'); imgs[src]=f'{g}/rooms/{a}/{n}'
        im=look.turned(look.toned(imgs[src],t).crop((x*16,y*16,x*16+16,y*16+16)),o); b=im.tobytes()
        if not im.getbbox(): return None      # an opening, nothing to draw
        if b not in pics:
            pics[b]=f'tiles/ed_{name}/{len(pics)}.png'; os.makedirs(O+f'tiles/ed_{name}',exist_ok=True); im.save(O+pics[b])
        return pics[b]
    for num,(i,r) in enumerate(p['rooms'].items()):
        W_,H_=r['w'],r['h']; openc=set(); keep=set(); th={}
        for t in r['things']:
            if t['type']=='door' and partner(p,t):
                openc|=look.door_cells(t)
            if t['type']=='pass': openc|={(x,y) for x in range(t['x']//16,t['x']//16+4) for y in range(t['y']//16,t['y']//16+4)}
            if t['type']=='lift' and partner(p,t):
                f=t['y']//16; way={(x,y) for x in look.lift_cols(t) for y in (range(0,f) if t['goes']=='up' else range(f+1,H_))}; openc|=way; keep|={(x,y) for x,y in way if (lambda c:c and c[0]>=0)(r['cells'][y*W_+x])}      # she rides through every block of the shaft, all their pictures stay
        solid={(x,t['y']//16) for t in r['things'] if t['type']=='lift' and partner(p,t) for x in look.lift_cols(t)}   # what she stands on to call the lift
        for t in r['things']:
            if t['type']=='launcher': x,y=t['x']//16,t['y']//16; solid|={(x-1,y),(x+1,y),(x-1,y+1),(x,y+1),(x+1,y+1)}; openc|={(x,y)}
        wall=look.layer(r,'wall')
        # what lies behind the blocks is drawn into the block pictures, so the game moves it with the walls as one layer (the vents beside walls flickered as a layer of their own)
        bg=r.get('bg'); far=bool(bg and bg.get('far') and not bg.get('sky')); be,fr=look.behind(r,not far,{t['id'] for t in r['things'] if t['type']=='door' and partner(p,t)}),look.layer(r,'front')
        def tile(c,x,y):
            """the picture of a block with the loose pieces that lie on it drawn in"""
            a=cut(p['src'][c[0]],c[1],c[2],c[4] if len(c)>4 else 0,c[5] if len(c)>5 else None) if c and c[0]>=0 else None
            if c and c[0]<0 and p['kinds'][c[3]]!='empty':          # a wall of the editor's own: black, so the background does not shine through
                k=Image.new('RGBA',(16,16),(0,0,0,255)).tobytes()
                if k not in pics: pics[k]=f'tiles/ed_{name}/{len(pics)}.png'; os.makedirs(O+f'tiles/ed_{name}',exist_ok=True); Image.new('RGBA',(16,16),(0,0,0,255)).save(O+pics[k])
                a=pics[k]
            X=(x*16,y*16,x*16+16,y*16+16); q=wall.crop(X) if wall else None; b=be.crop(X) if be else Image.new('RGBA',(16,16))
            if not(q and q.getbbox()) and not b.getbbox(): return a
            if a: b.alpha_composite(shown(a))
            if q: b.alpha_composite(q)
            k=b.tobytes()
            if k not in pics: pics[k]=f'tiles/ed_{name}/{len(pics)}.png'; os.makedirs(O+f'tiles/ed_{name}',exist_ok=True); b.save(O+pics[k])
            return pics[k]
        tiles={}; ky={}; rows=[]
        for y in range(H_):
            s=''
            for x in range(W_):
                c=r['cells'][y*W_+x]; k=p['kinds'][c[3]] if c else 'empty'; d=json.loads(k) if k[0]=='{' else {'kind':k}
                if (x,y) in openc: d={'kind':'empty'}
                if (x,y) in solid: d={'kind':'solid'}
                t=tile(c if (x,y) not in openc or (x,y) in keep or (x,y) in solid else 0,x,y)
                if t: d['picture']=t
                j=json.dumps(d)
                if j not in ky: ky[j]=SIGNS[len(ky)]; tiles[ky[j]]=d
                s+=ky[j]
            rows.append(s)
        lay=f'rooms/crateria/ed_{name}_{i}.json'; w(lay,{'tile_size':16,'tiles':tiles,'rows':rows,'backdrop':'000000','graphics':'lower_crateria'})
        m=(r.get('music') or 'lower_crateria').split(':'); th['Terrain']={'kind':'terrain','layout_file':lay}
        if far:            # drawn by the game itself: fills the room and moves slower than it, as in its own rooms
            b=f'backdrops/ed_{name}/{i}_far.png'; os.makedirs(O+f'backdrops/ed_{name}',exist_ok=True); look.bg_pic(bg).save(O+b); th['Far']={'kind':'backdrop','picture':b,'scroll_share':[.75,.75],'repeats':True}
        if fr:             # x.front.png is drawn over everything standing in the room, x.png behind it has to be there too
            b=f'backdrops/ed_{name}/{i}'; os.makedirs(O+f'backdrops/ed_{name}',exist_ok=True); Image.new('RGBA',(W_*16,H_*16)).save(O+b+'.png'); fr.save(O+b+'.front.png')
            th['Backdrop']={'kind':'backdrop','picture':b+'.png','scroll_share':[1,1],'repeats':False}
        for n,t in enumerate(r['things']):
            ty=t['type']; x,y=t['x'],t['y']; q=partner(p,t) if ty in('door','lift') else None
            if ty=='start': th['Start']={'kind':'entry_point','at':[x+8,y+16-24],'places_view':True,'view_at':[min(max(0,x+8-128),W_*16-256),min(max(0,y+16-24-112),H_*16-224)]}      # her middle 24 above the floor as at a save station; the view 112 above her, where the camera rests: nothing moves as she loads in
            elif ty=='door' and q:
                L=t['side']=='left'; X=x//16*16; Y=y//16*16
                if (t.get('look') or look.DOOR).startswith('super_metroid') and not look.upright(t) and not t.get('clear'): th['Doorway'+t['id']]={'definition':'objects/doorway_right.json' if L else 'objects/doorway_left.json','at':[X+32 if L else X-16,Y],'doorway_of':'Way'+t['id']}
                d={'kind':'standard_door','at':[X,Y],'way_out':'Way'+t['id'],'leads_to_room':key(q[0]),'leads_to_exit':'Way'+q[1]['id'],'parts':{'Cap'+t['id']:{'kind':'door_cap'}}}; c=t.get('colour','blue')
                if c=='open': del d['parts']; d['no_cap']=True
                elif c in('red','green','yellow'): d['parts']['Cap'+t['id']].update(colour=c,remembered_as=f'ed_{name}_{t["id"]}'.lower())
                if not L: d['facing']={'right':'left','top':'down','bottom':'up'}[t['side']]
                th['Door'+t['id']]=d
            elif ty=='pass':       # two of the game's own hatches back to back, the tube between them is in the backdrop
                for s,X,Y,c in ((('up',x,y,t.get('colour','blue')),('down',x,y+48,t.get('colour2') or t.get('colour','blue'))) if t.get('dir')=='v' else (('left',x,y,t.get('colour','blue')),('right',x+48,y,t.get('colour2') or t.get('colour','blue')))):
                    if c not in('blue','red','green','yellow'): continue
                    d={'definition':f'objects/door_cap_{c}_{s}.json','at':[X,Y]}
                    if c!='blue': d.update(remembered_as=f'ed_{name}_{t["id"]}_{s}'.lower(),remembered='plain')
                    th['Pass'+t['id']+s.title()]=d
            elif ty=='lift' and q:
                Y=y//16*16; cs=look.lift_cols(t); d={'definition':'objects/elevator.json','at':[x+16,Y+2],'way_out':'Way'+t['id'],'leads_to_room':key(q[0]),'leads_to_exit':'Way'+q[1]['id'],'begins_at':'AtLift'+t['id'],'arrives_at_y':24 if t['goes']=='up' else H_*16+64,'rests_on':[cs[0]*16,Y,len(cs)*16,16]}
                if t['goes']=='down': d['goes_down']=True
                th['Lift'+t['id']]=d
            elif ty=='launcher': v=max(2,min(15,float(t.get('speed',7)))); v=int(v) if v==int(v) else v; speeds.add(v); th['Launcher'+t['id']]={'definition':f'objects/ed_launcher_{str(v).replace(".","_")}.json','at':[x//16*16+8,y//16*16+8]}
            elif ty=='thing':
                c=next((c for c in catalog() if c['def']==t['def']),None)
                if not c: W.append('unknown thing '+str(t.get('def'))); continue
                d={'definition':c['def'],'at':[x+8,y+8],**c['extra'],**{a:max(0,x+8+v) for a,v in c.get('rel',{}).items()}}
                if c['def'].startswith('items/'): d['remembered_as']=f'ed_{name}_{t["id"]}'.lower()
                if c.get('with'): d['group']='Group'+t['id']
                th['Thing'+t['id']]=d
                if c.get('with'): th['Thing'+t['id']+'With']={'definition':c['with'],'at':[x+8,y+8],'group':d['group']}   # its flames
        # screens: 0 closed, 1 shown down to its last row, 2 the view stops 2 rows above it (ScreenScroll in the engine)
        w(key(i),{'area':'crateria','map_cell':[40+num%8,14],'map_cells':[],'versions':{'otherwise':{'layout_file':lay,'music':m[0],'music_set':m[-1],'screens':[1]*(W_//16*(H_//16))}},'player_in_view':[96,160],'view_above_while_rising':160,'things':th})
    if speeds:
        import importlib.util
        L=ROOT+'mods/zm-test/'
        for n in glob.glob(L+'objects/zm_launcher/*.png'): os.makedirs(O+'objects/zm_launcher',exist_ok=True); shutil.copy(n,O+'objects/zm_launcher/')
        os.makedirs(O+'code',exist_ok=True); shutil.copy(L+'code/zm_launcher.luau',O+'code/'); base=json.load(open(L+'objects/zm_launcher.json'))
        for v in speeds: base['numbers']['speed']=v; w(f'objects/ed_launcher_{str(v).replace(".","_")}.json',base)
    own_stats(p,w,W)
    own_beams(p,O,W)
    screens.build(p,O,w)
    W+=[b for b in look.look(name,p)[1] if b not in W and 'leads nowhere' not in b]
    title=re.sub(r'[^A-Za-z0-9 ]','',p.get('title') or name)[:24] or 'My rooms'
    w('mod.json',{'id':mid,'name':title,'author':'Antonio','description':'Made in the room editor. Private.','api':1})
    w('modes/ed_mode.json',{'name':title,'description':'Made in the room editor.','code':'code/ed_mode.luau'})
    gr=''.join(f'\t\tself:grant("{g}")\n' for g in p.get('gear',['morph_ball','bombs']) if SAFE.match(g))
    w('code/ed_mode.luau','--!strict\nlocal Mode = {}\n\nfunction Mode.enter(self)\n\tself:write("heading", "'+title.upper()+'", 64, 64)\n\tself:write("go", "CONFIRM TO BEGIN", 64, 168)\n\tself:write("back", "CANCEL TO LEAVE", 64, 180)\nend\n\nfunction Mode.step(self)\n\tif self:pressed("cancel") then\n\t\tself:go_to_title()\n\telseif self:pressed("confirm") then\n'+gr+f'\t\tself:begin_game("{key(start)}", "Start")\n\tend\nend\n\nreturn Mode\n')
    E=twice(O)
    if E: log('entry points twice',mid,E); return {'ok':False,'errors':E,'warnings':W}
    with zipfile.ZipFile(O[:-1]+'.zip','w',zipfile.ZIP_DEFLATED) as z:
        for d,_,fs in os.walk(O):
            for f in fs: q=os.path.join(d,f); z.write(q,os.path.relpath(q,O))
    log('mod',mid,len(p['rooms']),'rooms',len(pics),'pictures'); return {'ok':True,'errors':[],'warnings':W,'zip':O[:-1]+'.zip','folder':O,'pictures':len(pics)}
def load(n):
    f=PRJ+n+'.json'; return json.load(open(f,encoding='utf8')) if os.path.exists(f) else None
def save(n,p):
    f=PRJ+n+'.json'; s=json.dumps(p,separators=(',',':'))
    with LOCK:
        open(f+'.new','w',encoding='utf8').write(s)
        if os.path.exists(f):      # keeps one older copy for every ten minutes of work, the newest 20
            o=PRJ+'older/'; os.makedirs(o,exist_ok=True); b=o+n+time.strftime('_%m%d_%H%M')[:-1]+'0.json'
            if not os.path.exists(b): shutil.copy(f,b)
            for x in sorted(glob.glob(o+n+'_*.json'),key=os.path.getmtime)[:-20]: os.remove(x)
        os.replace(f+'.new',f)
class S(http.server.ThreadingHTTPServer): request_queue_size=128; daemon_threads=True
class H(http.server.BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(s,*a): pass
    def out(s,b,t='application/json',c=200,cache=False):
        if not isinstance(b,bytes): b=json.dumps(b).encode()
        s.send_response(c); s.send_header('Content-Type',t); s.send_header('Content-Length',str(len(b))); s.send_header('Cache-Control','max-age=3600' if cache else 'no-store'); s.end_headers(); s.wfile.write(b)
    def ok(s): return s.headers.get('Host','').split(':')[0] in('localhost','127.0.0.1')
    def do_GET(s):
        if not s.ok(): return s.out({},c=403)
        u=urlparse(s.path); q={k:v[0] for k,v in parse_qs(u.query).items()}; p=unquote(u.path)
        try:
            if p=='/hello': return s.out(HELLO)          # how a second start knows the editor itself is on this port, and not another program
            if p=='/': return s.out(open(HERE+'page.html','rb').read(),'text/html; charset=utf-8')
            if p=='/rooms': return s.out(rooms())
            if p=='/backs': return s.out(backs())
            if p=='/doors': return s.out(doors())
            if p=='/screens': return s.out({**screens.info(),'mine':mine('menus')})
            if p=='/assets': return s.out(assets())
            if p=='/others': return s.out(others())
            if p=='/beam_pictures': return s.out(beam_pictures())
            if p=='/weapons': return s.out({'rows':weapons(),'enemy':ESTATS})
            if p.startswith('/asset/') and p.endswith('.png'): return s.out(open(look.asset_file(p[7:-4]),'rb').read(),'image/png',cache=not p.startswith('/asset/custom/'))
            m=re.match(r'^/report/([a-z0-9_]{1,40})$',p)
            if m and load(m[1]): t,b=look.look(m[1]); return s.out({'wrong':b,'text':t})
            if p=='/catalog': return s.out({'things':[{**c,'stats':stats(c['def'])} for c in catalog()],'music':MUSIC})
            if p=='/info': return s.out({'branch':branch(),'name':'Metroid Command Center'})
            m=re.match(r'^/problems/([a-z0-9_]{1,40})$',p)
            if m: pr=load(m[1]); E,W=check(pr) if pr else ([],[]); return s.out({'errors':E,'warnings':W})
            if p=='/image_editors': return s.out({k:imged().get(k) for k in IMGEDS})
            if p=='/changed_at': return s.out(changed_at(q['a']))
            if p=='/thing.png':return s.out(thing_png(q['p'],q.get('c')=='1'),'image/png',cache=True)
            if p=='/launcher.png': return s.out(open(ROOT+'mods/zm-test/objects/zm_launcher/idle_1.png','rb').read(),'image/png',cache=True)
            if p=='/samus.png': return s.out(open(glob.glob(PUL+'zero_mission/samus/power_suit/*right_standing_00.png')[0],'rb').read(),'image/png',cache=True)
            if p=='/projects': return s.out(sorted(os.path.basename(f)[:-5] for f in glob.glob(PRJ+'*.json')))
            m=re.match(r'^/project/([a-z0-9_]{1,40})$',p)
            if m: return s.out(load(m[1]))
            m=re.match(r'^/room/([a-z0-9_]+)/([a-z0-9_]+)/([a-z0-9_]+)\.(png|json)$',p)
            if m: return s.out(open(look.asset_file(f'{m[1]}/rooms/{m[2]}/{m[3]}') if m[4]=='png' else f'{PUL}{m[1]}/rooms/{m[2]}/{m[3]}.json','rb').read(),'image/png' if m[4]=='png' else 'application/json',cache=m[1]!='custom')
            s.out({},c=404)
        except (OSError,KeyError,IndexError,ValueError) as e: s.out({'error':str(e)},c=404)
    def do_POST(s):
        if not s.ok() or s.headers.get('X-Editor')!='1': return s.out({},c=403)       # only the editor's own page may change anything
        n=int(s.headers.get('Content-Length',0)); 
        if n>60_000_000: return s.out({},c=413)
        b=json.loads(s.rfile.read(n) or b'{}'); a=s.path.strip('/').split('/')
        if len(a)!=2 or not SAFE.match(a[1]): return s.out({'error':'name'},c=400)
        try:
            if a[0]=='import' and a[1] in KINDS: return s.out(bring(a[1],b))
            if a[0]=='delete' and a[1] in('backgrounds','doors','blocks'): return s.out(drop(a[1],b.get('name')))
            if a[0]=='screen' and a[1] in screens.SCREENS: return s.out(screens.show(a[1],b))
            if a[0]=='pick_editor' and a[1] in IMGEDS: return s.out(pick_imged(a[1]))
            if a[0]=='edit_in' and a[1] in IMGEDS: return s.out(edit_in(a[1],b.get('asset')))
            if a[0]=='save':save(a[1],b); eyes(a[1]); return s.out({'ok':True})
            if a[0] in('build','play'):
              with ONE:          # one at a time: two presses at once deleted each other's files, and the game got half a mod (2026-12-29)
                if GAME and GAME[-1].poll() is None: return s.out({'ok':False,'errors':['The game is already open. Close it first, then press the button again.'],'warnings':[]})
                save(a[1],b); r=build(a[1],b)
                if a[0]=='play' and r['ok']: saves_to_start(a[1]); GAME[:]=[subprocess.Popen([ROOT+'game/SuperMetroidRebirth.exe','--mod='+r['folder'][:-1].replace('/','\\')],cwd=ROOT+'game')]; log('play',a[1])
                return s.out(r)
        except Exception as e: log('ERROR',a,repr(e)); return s.out({'ok':False,'errors':[f'Something went wrong: {e}'],'warnings':[]})
        s.out({},c=404)
ONE=threading.Lock(); GAME=[]          # GAME: the game this editor started last
HELLO={'app':'room-editor','root':ROOT}
def window(port):
    ed=[e for e in (r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',r'C:\Program Files\Microsoft\Edge\Application\msedge.exe') if os.path.exists(e)]
    u=f'http://127.0.0.1:{port}/'          # 127.0.0.1, not localhost: localhost can lead to another program that listens on ::1 at the same port
    subprocess.Popen([ed[0],f'--app={u}','--window-size=1700,950']) if ed else webbrowser.open(u)
def answers(port):
    """'free', 'editor' (this room editor runs there) or 'other' (another program has the port)"""
    import socket,urllib.request
    used=False
    for fam,host in ((socket.AF_INET,'127.0.0.1'),(socket.AF_INET6,'::1')):
        try:
            with socket.socket(fam) as q: q.settimeout(1); used|=q.connect_ex((host,port))==0
        except OSError: pass
    if not used: return 'free'
    try:
        o=urllib.request.build_opener(urllib.request.ProxyHandler({}))          # straight to this PC, never through a proxy
        d=json.loads(o.open(f'http://127.0.0.1:{port}/hello',timeout=2).read(2000))
        if d.get('app')=='room-editor' and d.get('root')==ROOT: return 'editor'
    except Exception: pass
    try:          # a room editor from before /hello was there: its page has this title
        t=o.open(f'http://127.0.0.1:{port}/',timeout=2).read(400)
        if b'<title>Room editor</title>' in t or b'<title>Metroid Command Center</title>' in t: return 'editor'
    except Exception: pass
    return 'other'
def listener(text,port):
    """the process id that listens on the port, from the text of netstat -ano"""
    for l in text.splitlines():
        c=l.split()
        if len(c)>=5 and c[0].upper().startswith('TCP') and c[1].endswith(f':{port}') and c[3].upper()=='LISTENING' and c[4].isdigit(): return int(c[4])
def owner(port):
    """which program has the port, in words; Windows only, elsewhere it cannot say"""
    try:
        n=listener(subprocess.run(['netstat','-ano'],capture_output=True,text=True,timeout=10).stdout,port)
        if n is None: return 'another program'
        t=subprocess.run(['tasklist','/fi',f'PID eq {n}','/fo','csv','/nh'],capture_output=True,text=True,timeout=10).stdout.strip()
        name=t.split('","')[0].strip('"') if t.startswith('"') else ''
        return f'{name} (process {n})' if name else f'process {n}'
    except Exception: return 'another program'
def stop_old(port):
    """True when the room editor that already runs on the port is older than its code and was stopped: it would go on building mods with the old code"""
    c=("$c=Get-NetTCPConnection -LocalPort %d -State Listen -EA 0|select -First 1; if($c){$p=Get-CimInstance Win32_Process -Filter ('ProcessId='+$c.OwningProcess); "
       "$p.ProcessId; ([DateTimeOffset]$p.CreationDate).ToUnixTimeSeconds(); $p.CommandLine}")%port
    a=subprocess.run(['powershell','-NoProfile','-Command',c],capture_output=True,text=True).stdout.split('\n',2)
    if len(a)<3 or 'editor.py' not in a[2] or 'python' not in a[2].lower(): return False
    if int(a[1])>=max(os.path.getmtime(HERE+x) for x in('editor.py','screens.py','look.py')): return False
    subprocess.run(['taskkill','/F','/PID',a[0].strip()],capture_output=True); time.sleep(1); log('stopped the older editor',a[0].strip()); return True
if __name__=='__main__':
    port=PORT
    for port in range(PORT,PORT+20):
        a=answers(port)
        if a=='editor' and stop_old(port): break          # an older editor ran there: it was stopped, start on its port
        if a=='editor':          # already running with the code of now: only show its window
            print(f'The room editor already runs on http://127.0.0.1:{port}',flush=True)
            if '--open' in sys.argv: window(port)
            sys.exit()
        if a=='free': break
        w=owner(port); print(f'Port {port} is used by {w}, not by the room editor. Trying {port+1}.',flush=True); log('port taken',port,w)
    else:
        print(f'Ports {PORT} to {PORT+19} are all used by other programs, the editor cannot start.',flush=True); log('no free port'); sys.exit(1)
    v=S(('127.0.0.1',port),H); print(f'Metroid Command Center on http://127.0.0.1:{port}  (close this window to stop it)',flush=True); log('start',port)
    if '--open' in sys.argv: window(port)
    v.serve_forever()
