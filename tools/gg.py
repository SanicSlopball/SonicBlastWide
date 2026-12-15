import ctypes as C, numpy as np
from PIL import Image
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
# Build the library first:  gcc -O2 -shared -fPIC gg.c -o libgg.so   (or set GG_LIB)
L = C.CDLL(os.environ.get('GG_LIB', os.path.join(_HERE, 'libgg.so')))
# Your own ROM: set SONICBLAST_ROM, or put sonicblast.gg in the repository root
ROM = os.environ.get('SONICBLAST_ROM', os.path.join(_HERE, '..', 'sonicblast.gg'))
L.gg_fb.restype = C.POINTER(C.c_uint32); L.gg_vram.restype = C.POINTER(C.c_uint8)
L.gg_vregs.restype = C.POINTER(C.c_uint8); L.gg_ram.restype = C.POINTER(C.c_uint8)
L.gg_rom.restype = C.POINTER(C.c_uint8); L.gg_cram.restype = C.POINTER(C.c_uint16)
L.gg_log_ptr.restype = C.c_void_p
L.gg_ramw.restype = C.POINTER(C.c_uint32)
L.gg_ramr.restype = C.POINTER(C.c_uint32)
L.gg_ramwpc.restype = C.POINTER(C.c_uint16)
L.gg_trace_ptr.restype = C.POINTER(C.c_uint16)
UP,DOWN,LEFT,RIGHT,B1,B2 = 1,2,4,8,16,32

class GG:
    def __init__(self, rompath):
        self.rom = open(rompath,'rb').read()
        self.load(self.rom)
    def load(self, data):
        buf = (C.c_uint8*len(data)).from_buffer_copy(data)
        assert L.gg_load(buf, len(data)) == 0
    def frame(self, pad=0, start=False, n=1):
        L.gg_set_pad(pad, 1 if start else 0)
        for _ in range(n): L.gg_run_frame()
    def fb(self):
        return np.ctypeslib.as_array(L.gg_fb(), shape=(192,256)).view(np.uint8).reshape(192,256,4)[:,:,:3].copy()
    def png(self, path, scale=3, crop=None):
        a = self.fb()
        im = Image.fromarray(a)
        if crop: im = im.crop(crop)
        im = im.resize((im.width*scale, im.height*scale), Image.NEAREST); im.save(path)
    def vram(self): return np.ctypeslib.as_array(L.gg_vram(), shape=(16384,))
    def regs(self): return np.ctypeslib.as_array(L.gg_vregs(), shape=(16,))
    def ram(self): return np.ctypeslib.as_array(L.gg_ram(), shape=(8192,))
    def romw(self): return np.ctypeslib.as_array(L.gg_rom(), shape=(2*1024*1024,))
    def save(self):
        b = (C.c_uint8*L.gg_state_size())(); L.gg_save(b); return bytes(b)
    def restore(self, s):
        b = (C.c_uint8*len(s)).from_buffer_copy(s); L.gg_restore(b)
    def logs(self):
        n = L.gg_log_count(); sz = L.gg_logent_size()
        raw = (C.c_uint8*(n*sz)).from_address(L.gg_log_ptr())
        dt = np.dtype([('frame','<u4'),('line','<u2'),('type','u1'),('b0','u1'),('pc','<u2'),('addr','<u2'),('val','u1'),('b1','u1'),('b2','u1'),('pad','u1')])
        assert dt.itemsize == sz
        return np.frombuffer(bytes(raw), dtype=dt)
    def frames(self): return L.gg_frame_count()

def mem_reader(g):
    """read function using current mapper state"""
    rom = g.romw(); ram = g.ram()
    b = L.gg_banks(); b0=b&255; b1=(b>>8)&255; b2=(b>>16)&255
    mask = 0xFFFFF
    def rd(a):
        a &= 0xFFFF
        if a < 0x400: return int(rom[a])
        if a < 0x4000: return int(rom[(b0*0x4000+a)&mask])
        if a < 0x8000: return int(rom[(b1*0x4000+a-0x4000)&mask])
        if a < 0xC000: return int(rom[(b2*0x4000+a-0x8000)&mask])
        return int(ram[a&0x1FFF])
    return rd

def trace_frames(g, n=1, **kw):
    L.gg_trace(1)
    g.frame(n=n, **kw)
    k = L.gg_trace_count(); L.gg_trace(0)
    return np.ctypeslib.as_array(L.gg_trace_ptr(), shape=(k,)).copy()

def ramw(): return np.ctypeslib.as_array(L.gg_ramw(), shape=(8192,)).copy()

def ramr(): return np.ctypeslib.as_array(L.gg_ramr(), shape=(8192,)).copy()

def ramwpc(): return np.ctypeslib.as_array(L.gg_ramwpc(), shape=(8192,)).copy()

def audio(n=4096):
    buf=(C.c_int16*n)(); k=L.gg_audio_read(buf,n); return np.frombuffer(buf,dtype=np.int16)[:k].copy()
