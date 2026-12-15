from harness import *
from patches import *
import time, sys, os
d=np.load(os.environ.get('SB_CANVAS', 'canvas.npz')); cv=dict(img=d['img'],seen=d['seen'],bad=d['bad'],view=(24,232))
script=make_script(seed=7,total=9000)
def patch_dict():
    g=GG(ROM); rom=g.romw()
    before=bytes(rom[:0x5000]); apply(rom,all_patches()); after=bytes(rom[:0x5000])
    return {i:after[i] for i in range(len(after)) if after[i]!=before[i]}
PD=patch_dict()
def evaluate(name,patches,view):
    cv['view']=view; t=time.time(); st,g=run(patches,script,cv,record=False)
    print(f'{name}: frames={st["frames"]} compared={st["cmp"]} mismatching={st["bad"]} ({100*st["bad"]/max(1,st["cmp"]):.4f}%) {time.time()-t:.0f}s')
    bc=st['badcols']; print('   worst cols:',[(int(x),int(bc[x])) for x in np.argsort(-bc)[:5] if bc[x]],' first:',st['first_bad'][:2])
    return st
if __name__=='__main__':
    print('patched bytes:',len(PD))
    evaluate('ALL patches, original window [48,208)',PD,(48,208))
    evaluate('ALL patches, wide view [24,232)',PD,(24,232))
