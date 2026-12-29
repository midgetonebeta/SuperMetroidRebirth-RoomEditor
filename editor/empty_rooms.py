"""Takes the painted tanks and monitors OUT of the two room pictures, so Antonio's moving art stands in an empty place and not on top of old art.
py -3.12 empty_rooms.py -> art/backgrounds/lab_console_room_empty.png, broken_tank_room_empty.png. The originals are never changed."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
BG=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','art','backgrounds','')
def rebuild(a,hole,look,no=(),R=5):
    """fills hole (l,t,r,b) with pieces of the room around it (look), at half size; the pieces are then copied from the full picture"""
    X0,Y0,X1,Y1=[v//2 for v in look]; h=np.asarray(Image.fromarray(a.astype('uint8')).resize((a.shape[1]//2,a.shape[0]//2),Image.BOX)).astype(np.float32)[Y0:Y1,X0:X1].copy()
    H,W=h.shape[:2]; m=np.zeros((H,W),bool); l,t,r,b=hole; m[t//2-Y0:(b+1)//2-Y0,l//2-X0:(r+1)//2-X0]=True; bad=m.copy()
    for l,t,r,b in no: bad[max(0,t//2-Y0):max(0,b//2-Y0),max(0,l//2-X0):max(0,r//2-X0)]=True
    todo=m.copy(); sy,sx=np.mgrid[:H,:W]; conf=(~m).astype(np.float32); D=2*R+1
    from numpy.lib.stride_tricks import sliding_window_view as V
    ok=~V(bad,(D,D)).any((2,3)); src=V(h.copy(),(D,D),axis=(0,1)); cy,cx=np.nonzero(ok); P=src[cy,cx].reshape(len(cy),3,-1)      # every clean piece
    while todo.any():
        n=np.zeros_like(todo); n[1:]|=~todo[:-1]; n[:-1]|=~todo[1:]; n[:,1:]|=~todo[:,:-1]; n[:,:-1]|=~todo[:,1:]; E=np.argwhere(todo&n)
        g=h.mean(2); gy,gx=np.gradient(g); best=None
        for y,x in E:
            s=np.s_[max(0,y-R):y+R+1,max(0,x-R):x+R+1]; k=~todo[s]; p=conf[s].sum()/D**2*(3+np.where(k,np.hypot(gy[s],gx[s]),0).max())
            if best is None or p>best[0]: best=(p,y,x)
        _,y,x=best; y=min(max(y,R),H-R-1); x=min(max(x,R),W-R-1); s=np.s_[y-R:y+R+1,x-R:x+R+1]; k=~todo[s]; q=h[s].transpose(2,0,1).reshape(3,-1); kk=np.nonzero(k.ravel())[0]
        d=((P[:,:,kk]-q[None][:,:,kk])**2).sum((1,2))/len(kk)+.02*((cy+R-y)**2+(cx+R-x)**2)**.5*4; j=int(d.argmin()); fy,fx=np.nonzero(~k); c=conf[s].sum()/D**2
        ty,tx=fy+y-R,fx+x-R; oy,ox=fy+cy[j],fx+cx[j]; h[ty,tx]=h[oy,ox]; sy[ty,tx]=sy[oy,ox]; sx[ty,tx]=sx[oy,ox]; conf[ty,tx]=c; todo[ty,tx]=False
    ys,xs=np.nonzero(m); out=[]
    for dy in(0,1):
        for dx in(0,1): out.append(((ys+Y0)*2+dy,(xs+X0)*2+dx,a[(sy[ys,xs]+Y0)*2+dy,(sx[ys,xs]+X0)*2+dx]))
    return out
def plain(a,box,left,right,tint=(0,0,0),grain=1.5):
    """fills box with the dark wall seen at its left and right, softly from one to the other"""
    l,t,r,b=box; q=lambda c:np.median(a[t:b,c[0]:c[1]],1); soft=lambda v:np.stack([np.convolve(np.pad(v[:,i],12,'edge'),np.ones(25)/25,'valid') for i in range(3)],1)
    L,R=soft(q(left)),soft(q(right)); w=np.linspace(0,1,r-l)[None,:,None]; a[t:b,l:r]=(L[:,None]*(1-w)+R[:,None]*w+np.array(tint)+np.random.default_rng(1).normal(0,grain,(b-t,r-l,1))).clip(0,255)
def work(j): return rebuild(*j)
if __name__=='__main__':
    lab,over=[np.asarray(Image.open(BG+n+'.png').convert('RGB')).astype(float).copy() for n in('lab_console_room','broken_tank_room')]
    jobs=[(lab.copy(),(988,318,1104,542),(912,250,1220,640),[(912,330,992,516)]),(over.copy(),(34,270,258,444),(0,150,420,600),[(80,440,260,600)])]
    with ProcessPoolExecutor(2) as ex: A,B=ex.map(work,jobs)
    for a,o in((lab,A),(over,B)):
        for y,x,v in o: a[y,x]=v
    plain(lab,(931,394,976,484),(984,990),(984,990),(4,14,14)); plain(lab,(367,404,406,481),(340,358),(414,430),(4,14,14))       # the two far tanks: empty glass
    for box in((460,384,574,514),(772,384,886,514),(572,338,774,514)): plain(lab,box,(425,450) if box[1]==384 else (535,550),(895,920) if box[1]==384 else (794,809))      # the desk without its old screens; the cables above the side screens stay
    for a,n in((lab,'lab_console_room'),(over,'broken_tank_room')): Image.fromarray(a.round().astype('uint8')).save(BG+n+'_empty.png'); print('Done:',n+'_empty.png')
