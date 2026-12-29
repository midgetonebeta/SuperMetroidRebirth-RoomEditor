# Stand-in game data for menus_check.py, for a test without the real game files: py -3.12 menus_standin.py FOLDER, then py -3.12 menus_check.py standin --root FOLDER
# NOT the real Super Metroid pictures: plain shapes at the same names and about the same places.
import json,os,hashlib,shutil,sys
from PIL import Image,ImageDraw
R=sys.argv[1].rstrip('/')+'/'; A=R+'game/assets/'; os.makedirs(A+'fonts',exist_ok=True)
shutil.copy(next(f for f in('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','C:/Windows/Fonts/arialbd.ttf','C:/Windows/Fonts/arial.ttf') if os.path.exists(f)),A+'fonts/f.ttf')      # only read
pics={}
def save(name,img):
    i=hashlib.md5(name.encode()).hexdigest()[:12]; os.makedirs(A+f'pictures/{i[:2]}',exist_ok=True); img.save(A+f'pictures/{i[:2]}/{i}.png'); pics[name]={'id':i,'size':list(img.size),'turn':0}
P='pause/pause_'
bd=Image.new('RGBA',(256,224),(0,0,0,255)); d=ImageDraw.Draw(bd)
for x in range(0,256,8): d.line((x,0,x,223),fill=(16,24,56))
for y in range(0,224,8): d.line((0,y,255,y),fill=(16,24,56))
save(P+'backdrop.png',bd)
top=Image.new('RGBA',(256,32),(0,0,0,0)); ImageDraw.Draw(top).rectangle((96,20,160,31),fill=(40,72,160)); save(P+'frame_top.png',top)
save(P+'button_rows.png',Image.new('RGBA',(256,24),(90,90,110,255)))
for k in('lit','dim'): save(P+f'button_page_{k}.png',Image.new('RGBA',(48,14),(200,200,80,255) if k=='lit' else (80,80,60,255))); save(P+f'button_exit_{k}.png',Image.new('RGBA',(48,14),(200,80,80,255) if k=='lit' else (80,50,50,255)))
base=Image.new('RGBA',(256,256),(0,0,0,0)); d=ImageDraw.Draw(base)
BOX={'supply':(8,40,108,96),'beam':(8,104,108,176),'suit':(148,40,248,80),'misc':(148,88,248,136),'boots':(148,144,248,184)}
for k,(x0,y0,x1,y1) in BOX.items():
    d.rectangle((x0,y0,x1,y1),fill=(0,0,0),outline=(88,136,200),width=2); d.rectangle((x0+4,y0-4,x0+48,y0+6),fill=(40,72,160))
d.rectangle((18,60,52,70),outline=(230,140,40))      # reserve gauge lines the game hides with the black box when there is no reserve tank
d.rectangle((0,204,255,214),fill=(120,120,120))      # something below row 200 (the real page lies over the button bar)
save(P+'equipment_base.png',base)
save('pause/pause_reserve_absent.png',Image.new('RGBA',(40,16),(0,0,0,255)))
for t,c in(('item','74,104,150'),('beam','74,104,150')):
    for s,v in(('enabled',1),('disabled',.5)): save(P+f'equipment_label_{t}_{s}.png',Image.new('RGBA',(64,9),tuple(int(int(n)*v) for n in c.split(','))+(255,)))
for s in('power','varia'):
    for b in('regular','hi_jump'):
        w=Image.new('RGBA',(32,64),(0,0,0,0)); ImageDraw.Draw(w).ellipse((4,2,28,62),outline=(240,200,40),width=2); save(P+f'equipment_wireframe_{s}_suit_{b}_boots.png',w)
L={'lettering':'pause/lettering_white.json'}
W=lambda t,x=6,y=-5:[{**L,'x':x,'y':y,'words':t}]
words=[{**L,'x':x0+6,'y':y0-5,'words':k} for k,(x0,y0,x1,y1) in BOX.items()]
def ctl(k,beam,group,x,y): return k,{'beam':beam,'group':group,'x':x,'y':y,'on':P+f"equipment_label_{'beam' if beam else 'item'}_enabled.png",'off':P+f"equipment_label_{'beam' if beam else 'item'}_disabled.png",'on_words':W(k+'_n',2,-1),'off_words':W(k+'_n',2,-1),'selector':{'x':x-8,'y':y}}
C=dict([ctl('charge_beam',True,'beams',22,118),ctl('plasma_beam',True,'beams',22,134),ctl('varia_suit',False,'suits',162,54),ctl('morph_ball',False,'misc',162,102),ctl('screw_attack',False,'misc',162,118),ctl('hi_jump_boots',False,'boots',162,158)])
pause={'backdrops':{'crateria':{'picture':P+'backdrop.png','x':0,'y':0,'words':[]}},
 'frame':[{'picture':P+'frame_top.png','x':0,'y':0,'words':W('samus',112,18)},{'picture':P+'button_rows.png','x':0,'y':200,'words':[]}],
 'buttons':{'map':{'x':8,'y':205,'lit':P+'button_page_lit.png','dim':P+'button_page_dim.png','lit_words':W('map',8,1)},'exit':{'x':104,'y':205,'lit':P+'button_exit_lit.png','dim':P+'button_exit_dim.png','lit_words':W('exit',8,1)},'samus':{'x':200,'y':205,'lit':P+'button_page_lit.png','dim':P+'button_page_dim.png','lit_words':W('samus',4,1)}},
 'equipment':{'base':{'picture':P+'equipment_base.png','x':0,'y':-1,'words':words},'reserve':{'absent':{'picture':'pause/pause_reserve_absent.png','x':16,'y':57}},'controls':C,'hyper':{'x':22,'y':150},'wireframes':{'varia':{'picture':P+'equipment_wireframe_varia_suit_regular_boots.png','x':112,'y':70}}}}
os.makedirs(A+'pause',exist_ok=True); os.makedirs(A+'languages',exist_ok=True)
json.dump(pause,open(A+'pause/pause.json','w')); json.dump({'font':'fonts/f.ttf','size':8,'colours':['ffffff']},open(A+'pause/lettering_white.json','w'))
T={k:k.upper() for k in BOX}; T.update(samus='SAMUS',map='MAP',exit='EXIT',misc='MISC.'); T.update({k+'_n':k.replace('_',' ').upper() for k in C})
json.dump(T,open(A+'languages/english.json','w')); json.dump({'pictures':pics},open(A+'pictures.json','w'))
# a light blue and gray picture like the Fusion status page, with one black patch
f=Image.new('RGBA',(240,160),(150,190,230,255)); d=ImageDraw.Draw(f)
for x0,y0,x1,y1 in((4,4,110,60),(130,4,236,50),(130,56,236,110),(4,70,110,150),(130,116,236,156)): d.rectangle((x0,y0,x1,y1),fill=(176,180,190))
d.rectangle((112,60,128,76),fill=(0,0,0)); d.rectangle((112,90,128,100),fill=(12,12,12))
os.makedirs(R+'pulled/custom/menus',exist_ok=True); f.save(R+'pulled/custom/menus/fusion_standin.png')
os.makedirs(R+'editor/projects',exist_ok=True); json.dump({'title':'stand-in','rooms':{},'menus':{'parts':{'base':{'asset':'custom/menus/fusion_standin'}}}},open(R+'editor/projects/standin.json','w'))
print('stand-in data in',R)
