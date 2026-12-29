"""Makes the moving red letters of the Game Over screen (art/ui/game_over_screen_red.png) and of the title logo (art/ui/title_logo.png): five reds run through them, at the speed of the blue title bars of the Status screen.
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
OVER_WIDTH=220; OVER_TOP=16      # GAME OVER, in the game's pixels
PRESS_WIDTH=136; PRESS_TOP=114   # PRESS START
LOGO_WIDTH=216; LOGO_TOP=12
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
def make(out=OUT):
    shutil.rmtree(out,ignore_errors=True); os.makedirs(out); info={'frames':FRAMES,'hold':HOLD}
    if GAMEOVER:
        i=Image.open(UI+'game_over_screen_red.png').convert('RGBA'); a=np.asarray(small(cut(i,(0,60,i.width,250)),OVER_WIDTH)); b=np.asarray(small(cut(i,(0,360,i.width,470)),PRESS_WIDTH)); w=OVER_WIDTH; h=PRESS_TOP+b.shape[0]-OVER_TOP; bx=(w-PRESS_WIDTH)//2
        for k in range(FRAMES):
            o=np.zeros((h,w,4),'uint8'); o[:a.shape[0]]=lit(a,k); o[-b.shape[0]:,bx:bx+PRESS_WIDTH]=lit(b,k,bx,w); Image.fromarray(o).save(f'{out}over_{k:02d}.png')
        info['over']={'x':128-w//2,'y':OVER_TOP}
    if TITLE:
        i=np.asarray(small(cut(Image.open(UI+'title_logo.png').convert('RGBA'),(0,0,1151,462)),LOGO_WIDTH)); Image.fromarray(i).save(out+'logo.png'); Image.fromarray((reds(i)*255).round().astype('uint8')).save(out+'logo_red.png')
        for k in range(FRAMES): Image.fromarray(lit(i,k)).save(f'{out}logo_{k:02d}.png')
        info['title']={'x':128-LOGO_WIDTH//2,'y':LOGO_TOP}
    json.dump(info,open(out+'glow.json','w')); return info
if __name__=='__main__': print('Done:',make())
