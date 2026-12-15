"""Independent nametable oracle: expected tile entry for every visible pixel, from the level data."""
import numpy as np
from gg import *
from harness import boot_to_play, fullcoords, w16

SPECIAL=(0x4CBB,0x4D10)   # third tile writer (per-tile edits for items/objects): not streaming
class Oracle:
    def __init__(self):
        self.defs=None; self.age=999
        self.lastpc=np.zeros(0x380,np.uint32)      # per nametable entry: pc of last writer
        L.gg_log_enable(1); L.gg_log_reset()
    def ingest(self, g):
        lg=g.logs()
        if len(lg):
            nt=lg[(lg['type']==0)&(lg['addr']>=0x3800)&(lg['addr']<0x3F00)]
            if len(nt): self.lastpc[(nt['addr'].astype(np.int64)-0x3800)>>1]=nt['pc']
        L.gg_log_reset()
    def refresh_defs(self, g, bank2=29):
        rom=g.romw(); r=g.ram()
        rd=lambda a: int(rom[bank2*0x4000+(a-0x8000)]) if 0x8000<=a<0xC000 else 0
        base=w16(r,0xDC4C)
        defs=np.zeros((512,4),np.uint16)
        for i in range(512):
            p=rd(base+i*2)|rd(base+i*2+1)<<8
            if 0x8000<=p<0xBFF8:
                for k in range(4): defs[i,k]=rd(p+2*k)|rd(p+2*k+1)<<8
        self.defs=defs
    def check(self, g, X, Y, x0, x1, y0=24, y1=168):
        """returns (compared, mismatches, mismatch_mask over (y1-y0, x1-x0))"""
        self.age+=1
        if self.defs is None or self.age>30: self.refresh_defs(g); self.age=0
        r=g.ram(); R=g.regs(); hs=int(R[8]); vs=int(R[9])
        ntbase=(int(R[2])&0x0E)<<10
        vr=g.vram()
        nt=(vr[ntbase:ntbase+0x700:2].astype(np.uint16) | (vr[ntbase+1:ntbase+0x700:2].astype(np.uint16)<<8)).reshape(28,32)
        mp=r[0x0001:0x1001].reshape(32,128)        # rows C001.. stride 0x80 (row pointer table is C001+0x80*r)
        # NB the map rows start at C001 -> contiguous from index 1; use stride 128
        mp=np.frombuffer(bytes(r[1:1+32*128]),np.uint8).reshape(32,128)
        xs=np.arange(x0,x1); ys=np.arange(y0,y1)
        wx=X+xs-48; wy=Y+ys-24
        tx=wx>>3; ty=wy>>3
        n=((xs-hs)&255)>>3; m=((ys+vs)%224)>>3
        valid_x=(wx>=0)&(tx<256); valid_y=(wy>=0)&(ty<64)
        bx=np.clip(tx>>1,0,127); by=np.clip(ty>>1,0,31)
        ids=mp[np.ix_(by,bx)]                       # (rows, cols)
        sub=((ty&1)[:,None]*2+(tx&1)[None,:])
        exp=self.defs[ids, sub]
        act=nt[np.ix_(m,n)]
        valid=valid_y[:,None]&valid_x[None,:]
        mism=valid&(exp!=act)
        lp=self.lastpc[(m[:,None]*32+n[None,:])]
        mism&=~((lp>=SPECIAL[0])&(lp<SPECIAL[1]))
        return int(valid.sum()), int(mism.sum()), mism
