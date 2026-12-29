"""Super Metroid's rooms as Rebirth keeps them -> pulled/super_metroid/rooms/<area>/<name>.png and what each block does (.json)"""
import json,glob,os
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
R='R:/GameDev/SuperMetroidRebirth/'; O=R+'pulled/super_metroid/rooms/'
F={0:[],1:[Image.FLIP_LEFT_RIGHT],2:[Image.FLIP_TOP_BOTTOM],3:[Image.FLIP_LEFT_RIGHT,Image.FLIP_TOP_BOTTOM]}
P=None; C={}
def pic(n,turn):
    global P
    if P is None: P=json.load(open(R+'game/assets/pictures.json',encoding='utf8'))['pictures']
    if (n,turn) not in C:
        e=P.get(n); im=Image.new('RGBA',(16,16))
        if e:
            im=Image.open(f"{R}game/assets/pictures/{e['id'][:2]}/{e['id']}.png").convert('RGBA')
            for t in F[(e['turn']^turn)&3]+([Image.TRANSPOSE] if (e['turn']^turn)&4 else []): im=im.transpose(t)
            im=im.crop((0,0,16,16))
        C[n,turn]=im
    return C[n,turn]
def one(f):
    d=json.load(open(f,encoding='utf8')); T=d.get('tiles'); rows=d.get('rows')
    if not T or not rows: return 'no tiles '+f
    a,n=f.replace('\\','/').split('/')[-2:]; n=n[:-5]; W,H=len(rows[0]),len(rows); im=Image.new('RGBA',(W*16,H*16),(0,0,0,255)); tab=[]; ix={}; cell=[]
    for y,r in enumerate(rows):
        for x,c in enumerate(r):
            t=T[c]; p=t.get('picture') or (t.get('pictures') or [None])[0]
            if isinstance(p,str): q=pic(p,t.get('turn',0)); im.paste(q,(x*16,y*16),q)
            k={a:b for a,b in t.items() if a not in('picture','pictures','updates','turn','seen','width','height','continues')}
            if k['kind']=='block':
                b=k.get('block','')
                for s in ('2x2','2x1','1x2'): b=b.replace(s,'1x1')
                k={'kind':'block','block':b} if b!='blocks/hidden_item.json' and b else {'kind':'solid'}
            k=k['kind'] if len(k)==1 else json.dumps(k)
            if k not in ix: ix[k]=len(tab); tab.append(k)
            cell.append(ix[k])
    os.makedirs(O+a,exist_ok=True); im.convert('RGB').save(O+f'{a}/{n}.png'); json.dump(dict(w=W,h=H,kinds=tab,cells=cell),open(O+f'{a}/{n}.json','w')); return 'ok'
if __name__=='__main__':
    with ProcessPoolExecutor(3) as p: r=list(p.map(one,glob.glob(R+'game/assets/rooms/*/*.json'),chunksize=10))
    print(r.count('ok'),[x for x in r if x!='ok'][:5])
