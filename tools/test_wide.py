from harness import *
from patches import *
import time, os
d=np.load(os.environ.get('SB_CANVAS', 'canvas.npz')); cv=dict(img=d['img'],seen=d['seen'],bad=d['bad'])
def run_wide(script, wide=True, patched=True, x0=0, x1=256):
    g=GG(ROM)
    if patched: apply(g.romw(),all_patches())
    L.gg_set_wide(1 if wide else 0); L.gg_bg_only(1); boot_to_play(g)
    st=dict(frames=0,wide=0,cmp=0,bad=0,badcols=np.zeros(256,int),first=[])
    n=0
    for a,dd in script:
        for _ in range(dd):
            X,Y=fullcoords(g); g.frame(pad=a); n+=1
            if n>5800: break
            if X is None or Y is None: continue
            st['frames']+=1
            on=L.gg_wide_on(); st['wide']+=on
            lo,hi=(x0,x1) if on else (48,208)
            fb=g.fb(); ys=np.arange(24,168); xs=np.arange(lo,hi)
            wy=Y+ys-24; wx=X+xs-48
            if wy.min()<0 or wx.min()<0 or wy.max()>=cv['img'].shape[0] or wx.max()>=cv['img'].shape[1]: continue
            sub=cv['img'][np.ix_(wy,wx)]; seen=cv['seen'][np.ix_(wy,wx)]&~cv['bad'][np.ix_(wy,wx)]
            v=fb[24:168,lo:hi]; v32=(v[:,:,0].astype(np.uint32)<<16)|(v[:,:,1].astype(np.uint32)<<8)|v[:,:,2]
            diff=seen&(sub!=v32)
            st['cmp']+=int(seen.sum()); st['bad']+=int(diff.sum()); st['badcols'][lo:hi]+=diff.sum(0)
            if diff.any() and len(st['first'])<4: st['first'].append((g.frames(),X,Y,int(np.argwhere(diff)[0][1])+lo))
    return st
if __name__=='__main__':
    sc=make_script(seed=7,total=9000); t=time.time()
    for name,kw in (('NO widescreen (patch only, strips from stale nametable)',dict(wide=False)),('WIDE: strips drawn from level map',dict(wide=True))):
        st=run_wide(sc,**kw)
        bc=st['badcols']
        print(f'{name}: frames={st["frames"]} (wide active on {st["wide"]}) compared={st["cmp"]} mismatching={st["bad"]} ({100*st["bad"]/max(1,st["cmp"]):.4f}%)  [{time.time()-t:.0f}s]')
        print('   bad px by x region: [0,32)=%d  [32,216)=%d  [216,256)=%d   first=%s'%(bc[:32].sum(),bc[32:216].sum(),bc[216:].sum(),st['first']))
