from oracle import *
from harness import boot_to_play, fullcoords
from patches import *
import random, time, sys, collections
def make_script2(seed, total):
    rng=random.Random(seed); acts=[]; n=0
    def add(p,d): 
        nonlocal n; acts.append((p,d)); n+=d
    while n<total:
        k=rng.random()
        if k<0.25: add(RIGHT,rng.randint(10,50))
        elif k<0.45: add(RIGHT|B1,rng.randint(10,40))
        elif k<0.55:   # spin dash: crouch, charge taps, release
            add(DOWN,8)
            for _ in range(rng.randint(2,4)): add(DOWN|B1,3); add(DOWN,3)
            add(RIGHT,rng.randint(20,60))
        elif k<0.65: add(UP,rng.randint(5,25))
        elif k<0.75: add(LEFT,rng.randint(8,35))
        elif k<0.85: add(LEFT|B1,rng.randint(8,30))
        elif k<0.92: add(RIGHT|UP|B1,rng.randint(10,40))
        else: add(0,rng.randint(5,30))
    return acts
def fuzz(patches_fn, seeds, total=5000, strips=((24,48),(208,232)), settle=60):
    results=[]
    for seed in seeds:
        g=GG(ROM); patches_fn(g); L.gg_bg_only(0); boot_to_play(g)
        o=Oracle(); sc=make_script2(seed,total); n=0
        bad_frames=[]; tot=0; badpx=0
        for a,d in sc:
            for _ in range(d):
                g.frame(pad=a); n+=1; o.ingest(g)
                if n<settle: continue
                X,Y=fullcoords(g)
                if X is None or Y is None: continue
                px=0
                for (x0,x1) in strips:
                    c,b,m=o.check(g,X,Y,x0,x1); tot+=c; px+=b
                badpx+=px
                if px: bad_frames.append((g.frames(),X,Y,px))
        results.append((seed,tot,badpx,bad_frames))
    return results
if __name__=='__main__':
    which=sys.argv[1]
    def none(g): pass
    def pa(g): apply(g.romw(),all_patches())
    fn={'orig':none,'A':pa}[which]
    t=time.time()
    for seed,tot,bad,bf in fuzz(fn,range(1,7)):
        worst=sorted(bf,key=lambda e:-e[3])[:3]
        print(f'{which} seed {seed}: strip px compared={tot} mismatching={bad} ({100*bad/max(1,tot):.3f}%) bad frames={len(bf)}  worst(frame,X,Y,px)={worst}  [{time.time()-t:.0f}s]')
