"""Record the ground-truth level picture (canvas.npz) used by test_wide.py and test_all.py.

Plays a scripted run and stitches together what the original game shows in its own 160x144
window, in level coordinates.  Run once before the tests:
    python3 make_canvas.py            (writes canvas.npz, or the path in SB_CANVAS)
"""
import os
from harness import *

if __name__ == '__main__':
    cv = new_canvas()
    st, _ = run({}, make_script(seed=7, total=9000), cv, record=True)
    out = os.environ.get('SB_CANVAS', 'canvas.npz')
    np.savez_compressed(out, img=cv['img'], seen=cv['seen'], bad=cv['bad'])
    print('recorded %d frames (%d skipped) -> %s' % (st['frames'], st['skipped'], out))
