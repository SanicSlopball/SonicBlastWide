import numpy as np, random
from gg import *

NAV = [('start',6),('wait',120),('b1',6),('wait',120),('start',6),('wait',200),('b1',6),('wait',200),('start',6),('wait',300)]
def boot_to_play(g):
    g.frame(n=900)
    for k,n in NAV:
        if k=='start': g.frame(start=True,n=n)
        elif k=='b1': g.frame(pad=B1,n=n)
        else: g.frame(n=n)
    g.frame(start=True,n=6); g.frame(n=90)

def make_script(seed=1, total=6000):
    rng = random.Random(seed); acts=[]; n=0
    choices=[RIGHT,RIGHT,RIGHT|B1,RIGHT,LEFT,DOWN|RIGHT,UP|RIGHT,RIGHT|B1|B2,LEFT|B1,0]
    while n<total:
        a=rng.choice(choices); d=rng.randint(10,40); acts.append((a,d)); n+=d
    return acts

def w16(r,a): return int(r[a-0xC000])|int(r[a-0xC000+1])<<8

def fullcoords(g):
    """camera (X,Y) at frame start consistent with the VDP scroll regs; None if ambiguous"""
    r=g.ram(); R=g.regs(); hs=int(R[8]); vs=int(R[9])
    x0=w16(r,0xDC57); y0=w16(r,0xDC59)
    X=None
    for d in range(-12,13):
        c=x0+d
        if c>=0 and ((-c)&255)==hs: X=c; break
    Y=None
    for d in range(-12,13):
        c=y0+d
        if c>=0 and (c%224)==vs: Y=c; break
    return X,Y

def apply_patches(g, patches):
    rom=g.romw()
    for off,val in patches.items():
        rom[off]=val

def run(patches, script, canvas=None, record=True):
    """returns (frames_recorded, stats) ; in record mode fills canvas, else compares."""
    g=GG(ROM)
    apply_patches(g,patches)
    L.gg_bg_only(1)
    boot_to_play(g)
    stats=dict(frames=0,skipped=0,cmp=0,bad=0,badcols=np.zeros(256,int),badrows=np.zeros(192,int),first_bad=[])
    for a,d in script:
        for _ in range(d):
            X,Y=fullcoords(g)
            g.frame(pad=a)
            if X is None or Y is None: stats['skipped']+=1; continue
            fb=g.fb()
            stats['frames']+=1
            yield_ = (X,Y,fb)
            if record:
                # window region only: x 48..207, y 24..167
                H0=Y; W0=X
                win=fb[24:168,48:208]
                yy=slice(H0,H0+144); xx=slice(W0,W0+160)
                if H0+144<=canvas['img'].shape[0] and W0+160<=canvas['img'].shape[1]:
                    sub=canvas['img'][yy,xx]; seen=canvas['seen'][yy,xx]
                    w32=(win[:,:,0].astype(np.uint32)<<16)|(win[:,:,1].astype(np.uint32)<<8)|win[:,:,2]
                    diff=seen & (sub!=w32)
                    canvas['bad'][yy,xx]|=diff
                    sub[~seen]=w32[~seen]; canvas['seen'][yy,xx]=True
            else:
                x0,x1=canvas['view']
                for y in range(24,168):
                    pass
                H0=Y; W0=X
                # world coords of screen (x,y): (X+x-48, Y+y-24)
                ys=np.arange(24,168); xs=np.arange(x0,x1)
                wy=Y+ys-24; wx=X+xs-48
                if wy.min()<0 or wx.min()<0 or wy.max()>=canvas['img'].shape[0] or wx.max()>=canvas['img'].shape[1]: continue
                sub=canvas['img'][np.ix_(wy,wx)]; seen=canvas['seen'][np.ix_(wy,wx)]&~canvas['bad'][np.ix_(wy,wx)]
                v=fb[24:168,x0:x1]
                v32=(v[:,:,0].astype(np.uint32)<<16)|(v[:,:,1].astype(np.uint32)<<8)|v[:,:,2]
                diff=seen&(sub!=v32)
                stats['cmp']+=int(seen.sum()); stats['bad']+=int(diff.sum())
                stats['badcols']+= np.pad(diff.sum(0),(x0,256-x1))
                stats['badrows'][24:168]+=diff.sum(1)
                if diff.any() and len(stats['first_bad'])<5:
                    yy_,xx_=np.argwhere(diff)[0]; stats['first_bad'].append((g.frames(),X,Y,int(xs[xx_]),int(ys[yy_])))
    return stats,g

def new_canvas(view=(24,232)):
    H,W=700,3200
    return dict(img=np.zeros((H,W),np.uint32),seen=np.zeros((H,W),bool),bad=np.zeros((H,W),bool),view=view)
