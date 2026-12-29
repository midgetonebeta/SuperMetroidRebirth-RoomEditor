"""Makes the moving Samus of the Status screen: her colours and the pink squares behind her change in hue and saturation, in step; the words ENERGY, MISSILE and P-BOMB fade through their own colours, the METROID logo (art/ui/metroid_logo.png) stands under her and shifts too, the title bars BEAM, MISSILE, BOMB, SUIT and MISC run through the blues of the screen, and so do CONFIG and STATUS on the Map screen; the rest of the picture stays still.
Double click "Samus Glow.bat", then press Play in the room editor. Change the numbers below, or give them: samus_glow.py --hue 360 --frames 36
It reads pulled/custom/menus/fusion_status_full.png and never changes it."""
import argparse,colorsys,json,math,os,shutil
from PIL import Image
# ---- the numbers to play with ----
HUE=60          # how far the colour goes and comes back, in degrees (green to blue is about 80). 360 = all colours round and round
SATURATION=60   # the palest it gets, in percent of the real colour. 100 = never paler
BRIGHTNESS=115  # the brightest it gets, in percent. 100 = no change
BACK=True       # a red wave runs over the pink squares behind her, from the top down and from the bottom up, at the same speed. False = they stand still
BACK_HUE=40     # how far the pink goes and comes back, in degrees (40 = to red, -40 = to purple)
BACK_SATURATION=90
BACK_BRIGHTNESS=130
WAVE=4          # how many rows of squares from one red crest to the next. Lower = more, narrower waves
WORDS=[(255,255,57),(255,74,74)]   # ENERGY, MISSILE and P-BOMB go from their green through these colours (yellow, red) and back. [] = they stand still
BLUES=[(16,255,255),(8,205,222),(41,98,213),(16,41,197),(8,8,164)]   # the title bars BEAM, MISSILE, BOMB, SUIT and MISC run through these blues of the screen and back. [] = they stand still
BLUE_SHIFT=25   # how far the right end of a bar runs ahead of its left end, in percent of the whole run. 0 = the whole bar has one colour
LOGO=True       # Antonio's METROID logo in place of the small word under Samus. False = the word
LOGO_WIDTH=104  # how wide it is, in the game's pixels
LOGO_HUE=15     # how far its colours go and come back, in degrees
LOGO_SATURATION=85
LOGO_BRIGHTNESS=108
MAPWORDS=True   # CONFIG and STATUS on the Map screen do the same as ENERGY. False = they stand still
FRAMES=24       # how many pictures in one round of Samus. The words take one round of hers for each colour, so 3 rounds
HOLD=3          # how long each picture stays, in sixtieths of a second (24 pictures x 3 = 1.2 seconds a round)
ON=True         # False = Samus stands still again
# ----------------------------------
M=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','pulled','custom','menus',''); NAME='fusion_status_full'
LOGOFILE=os.path.join(M,'..','..','..','art','ui','metroid_logo.png'); LOGOTOP=186; OLDWORD=(96,185,156,192)          # the logo's first row; where the small word is
PAGE=(8,33,248,231)                                                    # what the preview shows
MAP='fusion_map'; MAPBOXES=((24,42,46,49),(209,43,234,48)); NOTWORD={(209,46)}             # CONFIG and STATUS in the Map picture
WORDROWS=(51,56); LETTER=(0x10,0xff,0x83)
BARS=((22,74,75,81,56),(22,138,75,145,67),(166,74,239,81,200),(166,98,239,105,200),(166,130,239,137,200))     # each title bar: left, top, right, bottom, where its word ends
BARFILL={(0x83,255,255),(16,255,255),(8,0xcd,0xde),(0x20,0xc5,0xc5),(16,0xa4,0xa4)}; BARWORD={(0x20,0x20,0x4a),(16,0x29,0xc5)}; PALE=(0x83,255,255); LINES={(x,y) for y in(77,141) for x in(73,74)}          # the last: where the lines to Samus begin
AREA=(80,74,164,192)                                                   # the panel she stands in
SAMUS={(0x10,0xff,0x83),(0x10,0xb4,0x5a),(0x08,0x6a,0x31),(0,0x39,0x39)}   # only these colours, only inside the panel
PINK={(0xf6,0x18,0xb4),(0xde,0,0xde),(0xa4,0,0xb4),(0x52,0,0x62)}
def turned(c,hue,sat,val):
    h,s,v=colorsys.rgb_to_hsv(*(q/255 for q in c)); return tuple(round(q*255) for q in colorsys.hsv_to_rgb((h+hue/360)%1,min(1,s*sat),min(1,v*val)))+(255,)
def fade(a,b,t):
    """from colour a to b the short way round the colour circle, so it never turns grey on the way"""
    t=t*t*(3-2*t); (h,s,v),(i,u,w)=(colorsys.rgb_to_hsv(*(q/255 for q in c)) for c in(a,b)); d=(i-h+.5)%1-.5; return tuple(round(q*255) for q in colorsys.hsv_to_rgb((h+d*t)%1,s+(u-s)*t,v+(w-v)*t))+(255,)
def make(hue=HUE,sat=SATURATION,bright=BRIGHTNESS,n=FRAMES,hold=HOLD,on=ON,out=M+'samus_glow/',back=BACK,words=WORDS,mapwords=MAPWORDS,logo=LOGO,blues=BLUES):
    n=max(2,min(60,n)); hold=max(1,min(120,hold)); a=Image.open(M+NAME+'.png').convert('RGBA'); at=lambda box,want,k:[(x,y,c,k) for y in range(box[1],box[3]) for x in range(box[0],box[2]) if (c:=a.getpixel((x,y))[:3]) in want]
    her=at(AREA,SAMUS,0); pink=at(AREA,PINK,1) if back else []; text=at((PAGE[0],WORDROWS[0],PAGE[2],WORDROWS[1]),{LETTER},2) if words else []; px=her+pink+text; mark=[]; bars=[]
    for l,u,r,d,e in BARS if blues else ():
        for y in range(u,d):
            for x in range(l,r):
                c=a.getpixel((x,y))[:3]; word=c in BARWORD and x<e
                if (x,y) not in LINES and (word or c in BARFILL): bars.append((x,y,c,word,(x-l)/(r-l)))
    if blues and len(bars)<1500: raise SystemExit('The title bars were not found in %s.png. Were they moved? Then change BARS.'%NAME)
    if logo:          # laid on what is behind it, so its soft edges are right in every picture
        i=Image.open(LOGOFILE).convert('RGBA'); i=i.resize((LOGO_WIDTH,round(i.height*LOGO_WIDTH/i.width)),Image.LANCZOS); X=round((AREA[0]+AREA[2])/2-LOGO_WIDTH/2); under=a.convert('RGB'); blue=under.getpixel((AREA[0]+10,192)); under.paste(blue,OLDWORD)
        if LOGOTOP+i.height>231: raise SystemExit('The logo is too tall: LOGO_WIDTH can be %d at most.'%int(LOGO_WIDTH*(231-LOGOTOP)/i.height))
        seen={(X+x,LOGOTOP+y):i.getpixel((x,y)) for y in range(i.height) for x in range(i.width) if i.getpixel((x,y))[3]>7}
        mark=[(x,y,seen.get((x,y),(0,0,0,0)),under.getpixel((x,y))) for x,y in {*seen,*((x,y) for y in range(OLDWORD[1],OLDWORD[3]) for x in range(OLDWORD[0],OLDWORD[2]))}]; px=px+[(x,y,None,3) for x,y,_,_ in mark]
    if len(her)<500: raise SystemExit('Samus was not found: only %d pixels in her colours. Were her colours changed in %s.png?'%(len(her),NAME))
    px=px+[(x,y,None,4) for x,y,*_ in bars]; there=[*blues,*blues[-2:0:-1]]
    x0,y0,x1,y1=min(p[0] for p in px),min(p[1] for p in px),max(p[0] for p in px)+1,max(p[1] for p in px)+1; F=[]; ring=[LETTER,*words,LETTER]; rounds=len(ring)-1 if text else 1
    rows=sorted({p[1] for p in pink}); band={}; b=-1          # rows of squares: the blue grid lines between them hold no pink
    for y in rows: b+=y-1 not in band; band[y]=b
    mid=(AREA[1]+AREA[3])/2; top=sum(1 for i in set(band.values()) if min(y for y in band if band[y]==i)<mid); far={y:(i if i<top else b-i) for y,i in band.items()}          # how many rows from the edge it starts at, top or bottom
    for k in range(n*rounds):
        t=k%n/n; w=(1-math.cos(2*math.pi*t))/2          # w goes 0, 1, 0: the round has no jump, and picture 0 is the real colours
        def turn(q,u,v,w): return (q*t if abs(q)>=360 else q*w,1+(u/100-1)*w,1+(v/100-1)*w)
        body=turn(hue,sat,bright,w); wave={i:turn(BACK_HUE,BACK_SATURATION,BACK_BRIGHTNESS,((1+math.cos(2*math.pi*(t-i/max(1,WAVE))))/2)**1.5) for i in set(far.values())}
        o=Image.new('RGBA',(x1-x0,y1-y0))
        for x,y,c,i in px[:len(px)-len(mark)-len(bars)]: o.putpixel((x-x0,y-y0),turned(c,*(wave[far[y]] if i else body)) if i<2 else fade(ring[k//n],ring[k//n+1],t))
        l=turn(LOGO_HUE,LOGO_SATURATION,LOGO_BRIGHTNESS,w)
        for x,y,c,u in mark: v=turned(c[:3],*l); o.putpixel((x-x0,y-y0),tuple(round(p*c[3]/255+q*(1-c[3]/255)) for p,q in zip(v,u))+(255,))
        for x,y,c,word,f in bars:
            p=(k/(n*rounds)+f*BLUE_SHIFT/100)%1*len(there); b=fade(there[int(p)],there[(int(p)+1)%len(there)],p%1)[:3]; dark=.3*b[0]+.59*b[1]+.11*b[2]<105
            o.putpixel((x-x0,y-y0),((PALE if dark else c) if word else tuple((v+255)//2 for v in b) if c==PALE else b)+(255,))          # the word turns pale where the bar is dark, so it can always be read
        F.append(o)
    shutil.rmtree(out,ignore_errors=True); os.makedirs(out)
    for k,o in enumerate(F): o.save(f'{out}{k:02d}.png')
    info={}
    if words and mapwords and rounds==len(ring)-1:
        e=Image.open(M+MAP+'.png').convert('RGBA'); L={(0x10,0xff,0x83):1,(0x10,0xf8,0x80):1,(0x10,0xb4,0x5a):.7}; X=min(b[0] for b in MAPBOXES); Y=min(b[1] for b in MAPBOXES); X1=max(b[2] for b in MAPBOXES); Y1=max(b[3] for b in MAPBOXES)
        q=[(x,y,L[c]) for b in MAPBOXES for y in range(b[1],b[3]) for x in range(b[0],b[2]) if (x,y) not in NOTWORD and (c:=e.getpixel((x,y))[:3]) in L]
        if len(q)<60: raise SystemExit('CONFIG and STATUS were not found in %s.png. Were they moved? Then change MAPBOXES.'%MAP)
        for k in range(n*rounds):
            o=Image.new('RGBA',(X1-X,Y1-Y)); c=fade(ring[k//n],ring[k//n+1],k%n/n)
            for x,y,z in q: o.putpixel((x-X,y-Y),tuple(round(v*z) for v in c[:3])+(255,))
            o.save(f'{out}map_{k:02d}.png')
        info={'map':{'picture':'custom/menus/'+MAP,'x':X,'y':Y}}
    json.dump({**info,'on':on,'picture':'custom/menus/'+NAME,'x':x0,'y':y0,'frames':len(F),'hold':hold},open(out+'glow.json','w'))
    G=[]
    for o in F: q=a.copy(); q.alpha_composite(o,(x0,y0)); q=q.crop(PAGE); G.append(q.convert('RGB').resize((q.width*3,q.height*3),0))
    G[0].save(out+'preview.gif',save_all=True,append_images=G[1:],duration=round(hold*1000/60),loop=0); return len(her),len(pink),len(text),len(F),out
if __name__=='__main__':
    p=argparse.ArgumentParser(); [p.add_argument('--'+k,type=int,default=v) for k,v in(('hue',HUE),('saturation',SATURATION),('brightness',BRIGHTNESS),('frames',FRAMES),('hold',HOLD))]; p.add_argument('--out',default=M+'samus_glow/'); q=p.parse_args()
    c,b,w,n,o=make(q.hue,q.saturation,q.brightness,q.frames,q.hold,out=os.path.join(q.out,'')); print(f'Done: {n} pictures, {c} pixels of Samus and {b} of the pink squares, {w} of the words. Look at {os.path.normpath(o)}\\preview.gif, then press Play in the room editor.')
