# Analysis tools

Development tools used to reverse-engineer Sonic Blast's tile streaming and to check the widescreen renderer.
They are not needed to build or play the port.

| File | Purpose |
|---|---|
| `gg.c` | Analysis build of the Game Gear emulator, compiled as a shared library for Python |
| `gg.py` | Python (ctypes) wrapper: frames, memory, VRAM, traces |
| `z80dis.py` | Z80 disassembler |
| `harness.py` | Boots to gameplay, scripted input, records or compares against ground truth |
| `make_canvas.py` | Records the ground-truth level picture (`canvas.npz`) |
| `oracle.py` | Independent nametable oracle |
| `patches.py` | Camera patch definition (can also write it as an IPS file) |
| `test_wide.py` | Measures widescreen strip accuracy against the ground truth |
| `test_all.py`, `fuzz.py` | Regression and fuzz tests |

## Setup

Needs Python 3 with `numpy` and `Pillow`.

```sh
cd tools
gcc -O2 -shared -fPIC gg.c -o libgg.so          # on Windows: -o libgg.dll, then set GG_LIB=libgg.dll
export SONICBLAST_ROM=/path/to/sonicblast.gg   # or put sonicblast.gg in the repository root
python3 make_canvas.py                         # writes canvas.npz
python3 test_wide.py
```

Environment variables: `GG_LIB` (library path), `SONICBLAST_ROM` (ROM path), `SB_CANVAS` (canvas file).
