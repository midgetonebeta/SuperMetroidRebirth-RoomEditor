"""Makes the moving red letters of the Game Over screen (art/ui/game_over_screen_red.png) and of the title logo (art/ui/title_logo.png): five reds run through them, at the speed of the blue title bars of the Status screen. Behind them stand the rooms of art/backgrounds, with moving lights, screens, sparks and the Metroid in its tank.
Double click "Samus Glow.bat", then press Play in the room editor. It never changes the pictures in art."""
import json,os,shutil
import numpy as np
from PIL import Image
# ---- the numbers to play with ----
REDS=[(240,120,96),(240,72,48),(192,24,24),(144,24,24),(120,24,24)]   # the five reds of the Game Over picture, light to dark; they run there and back
SHIFT=25        # how far the right end runs ahead of the left end, in percent of the whole run. 0 = all letters have one colour at a time
FRAMES=72       # pictures in one run
HOLD=3          # how long each picture stays, in sixtieths of a second (72 x 3 = 3.6 seconds)
GAMEOVER=True   # False = the game's own Game Over screen
TITLE=True      # False = the game's own title logo
OVER_WIDTH=220; OVER_TOP=4      # GAME OVER, in the game's pixels
PRESS_WIDTH=120; PRESS_TOP=186   # PRESS START
LOGO_WIDTH=216; LOGO_TOP=8
ROWS=164        # moves CONTINUE and QUIT TO TITLE: they stand halfway between this and the foot of the screen, and 18 lower
TANK=78         # how tall the Metroid's tank on the title is
# ----------------------------------
H=os.path.dirname(os.path.abspath(__file__)); UI=os.path.join(H,'..','art','ui',''); OUT=os.path.join(H,'..','pulled','custom','menus','red_glow','')
def small(i,w): return i.convert("RGBa").resize((w,round(i.height*w/i.width)),Image.LANCZOS).convert("RGBA")
def cut(i,box): i=i.crop(box); return i.crop(i.getchannel('A').point(lambda v:255 if v>127 else 0).getbbox())
def reds(p):
    """how red each pixel is, 0 to 1: silver, navy outlines and see-through give 0"""
    q=p[...,:3].astype(float); hi=q.max(2); lo=q.min(2); s=np.where(hi>0,(hi-lo)/np.maximum(hi,1),0); r=q[...,0]>=hi; blue=(q[...,2]-q[...,1])/np.maximum(hi-lo,1)
    return np.clip((s-.45)/.2,0,1)*np.clip((hi-80)/40,0,1)*r*np.clip((.45-blue)/.2,0,1)*(p[...,3]>200)
def lit(p,k,x0=0,width=None):
    """picture k of a run: the red of each pixel becomes the red that passes there, with the light and shade of the letter kept"""
    h,w=p.shape[:2]; ring=np.array(REDS+REDS[-2:0:-1],float); f=(k/FRAMES+(np.arange(w)+x0)/(width or w)*SHIFT/100)%1*len(ring); a=f.astype(int)%len(ring); t=(f%1); t=(t*t*(3-2*t))[:,None]; c=ring[a]*(1-t)+ring[(a+1)%len(ring)]*t
    q=p[...,:3].astype(float); v=np.clip(q.max(2)/200,.45,1.25)[...,None]; m=reds(p)[...,None]; o=p.copy(); o[...,:3]=np.clip(q*(1-m)+np.clip(c[None]*v,0,255)*m,0,255).round(); return o
def cover(name):
    """a background of art/backgrounds as large as the whole window: 426 x 240, its corner at -85, -8 of the old screen"""
    return np.asarray(Image.open(os.path.join(UI,'..','backgrounds',name)).convert('RGB').resize((426,240),Image.LANCZOS)).astype(float)
YY,XX=np.mgrid[0:240,0:426]; Z=426/1344                       # places below are in the pixels of the 1344 x 756 pictures
def near(x,y,r): return np.clip(1-np.hypot(XX-x*Z,YY-y*Z)/(r*Z),0,1)
def wave(k,rounds,at=0): return (1+np.cos(2*np.pi*(k/FRAMES*rounds-at)))/2
def sweep(o,k,box,colour,rounds):
    """a heartbeat line on a screen: a bright point runs over the pixels of its colour from left to right, and they fade behind it"""
    x0,y0,x1,y1=(round(v*Z) for v in box); q=o[y0:y1,x0:x1]; m=q[...,colour]-np.delete(q,colour,2).max(2) if colour==0 else q[...,1]-q[...,0]; m=np.clip((m-14)/30,0,1)
    behind=((k/FRAMES*rounds)-(np.arange(x1-x0)/(x1-x0)))%1; q*=1+m[...,None]*(1.0*np.exp(-behind*7)-.45*behind)[None,:,None]
def lamp(o,x,y,r,f): o*=1+(near(x,y,r)*np.clip((o[...,0]-o[...,1])/40,0,1)*(f-1))[...,None]
def spark(o,k,x,y,r,seed):
    f=np.random.default_rng(seed).random(FRAMES//2)[k//2]; hot=near(x,y,r)>0; m=hot*np.clip((o.min(2)*.3+o[...,0]*.7-90)/70,0,1); o*=1+(m*((1.35 if f>.55 else .3 if f<.35 else .8)-1))[...,None]
def on(o,i,x,y):
    """lays a see-through picture on the scene"""
    h,w=i.shape[:2]; a=i[...,3:]/255; o[y:y+h,x:x+w]=o[y:y+h,x:x+w]*(1-a)+i[...,:3]*a
# Antonio's moving pictures (art/sprites/lab): name, how many, where it stands in the 1344 x 756 room (left, top, right, bottom), pictures of the run each one stays, how bright, how much of it shows
TITLEART=[('tank_liquid',6,(362,394,409,486),6,.75,.8),('tank_liquid_wild',6,(928,384,979,490),6,.75,.8),('monitor_green',6,(577,354,769,508),4,1.15,1),('console_heart',3,(460,384,575,514),8,1.05,1),('console_radar',3,(769,382,886,514),6,1.05,1)]
OVERART=[('monitor_broken',6,(44,274,252,440),6,1,1)]
def art(L):
    """each as (its pictures at their size in the game, x, y, stay)"""
    out=[]
    for name,n,(l,t,r,b),stay,bright,shows in L:
        F=[Image.open(os.path.join(UI,'..','sprites','lab',f'{name}_{k+1}.png')).convert('RGBA') for k in range(n)]; box=F[0].getchannel('A').point(lambda v:255 if v>127 else 0).getbbox(); x,y=round(l*Z),round(t*Z); G=[]
        for i in F: q=np.asarray(i.crop(box).convert('RGBa').resize((round(r*Z)-x,round(b*Z)-y),Image.LANCZOS).convert('RGBA')).astype(float).copy(); q[...,:3]=(q[...,:3]*bright).clip(0,255); q[...,3]*=shows; G.append(q)
        out.append((G,x,y,stay))
    return out
def play(o,A,k):
    for G,x,y,stay in A: on(o,G[k//stay%len(G)],x,y)
def make(out=OUT):
    shutil.rmtree(out,ignore_errors=True); os.makedirs(out); info={'frames':FRAMES,'hold':HOLD}
    save=lambda o,f: Image.fromarray(o.clip(0,255).round().astype('uint8')).save(out+f)
    if GAMEOVER:
        i=Image.open(UI+'game_over_screen_red.png').convert('RGBA'); a=np.asarray(small(cut(i,(0,60,i.width,250)),OVER_WIDTH)); b=np.asarray(small(cut(i,(0,360,i.width,470)),PRESS_WIDTH)); room=cover('broken_tank_room.png'); A=art(OVERART)
        for k in range(FRAMES):
            o=room.copy(); play(o,A,k)
            for x in(210,1162): lamp(o,x,224,150,.45+.95*wave(k,3))
            for n,(x,y,r) in enumerate(((501,306,46),(1039,502,46),(112,643,40))): spark(o,k,x,y,r,n+5)
            on(o,lit(a,k),213-OVER_WIDTH//2,OVER_TOP+8); on(o,lit(b,k,(OVER_WIDTH-PRESS_WIDTH)//2,OVER_WIDTH),213-PRESS_WIDTH//2,PRESS_TOP+8); save(o,f'over_{k:02d}.png')
        info['over']={'baby':ROWS}
    if TITLE:
        i=np.asarray(small(cut(Image.open(UI+'title_logo.png').convert('RGBA'),(0,0,1151,462)),LOGO_WIDTH)); Image.fromarray(i).save(out+'logo.png'); Image.fromarray((reds(i)*255).round().astype('uint8')).save(out+'logo_red.png'); room=cover('lab_console_room.png'); save(room,'room.png'); A=art(TITLEART)
        tank=[np.asarray(Image.open(os.path.join(UI,'..','sprites','lab',f'metroid_tank_{n+1}.png')).convert('RGBa').resize((round(213*TANK/374),TANK),Image.LANCZOS).convert('RGBA')) for n in range(6)]
        for k in range(FRAMES):
            o=room.copy(); play(o,A[:2],k)
            for n,(x,y) in enumerate(((385,440),(953,450))): o*=1+(near(x,y,75)*np.clip((o[...,1]-o[...,0])/30,0,1)*(.5*wave(k,2,n/2)-.2))[...,None]
            for n,(x,y) in enumerate(((535,576),(810,576),(554,525))): lamp(o,x,y,16,(1.5 if (k//6+n)%4<2 else .4))
            play(o,A[2:],k)
            on(o,tank[k//4%6],round(1054*Z)-tank[0].shape[1]//2,round(548*Z)-TANK); on(o,lit(i,k),213-LOGO_WIDTH//2,LOGO_TOP+8); save(o,f'title_{k:02d}.png')
        info['title']={'x':128-LOGO_WIDTH//2,'y':LOGO_TOP}
    json.dump(info,open(out+'glow.json','w')); return info
if __name__=='__main__': print('Done:',make())
