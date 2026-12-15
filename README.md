[README.md](https://github.com/user-attachments/files/36358332/README.md)
# Sonic Blast — Widescreen PC Port (Game Gear)

A native Windows/Linux port of **Sonic Blast** (Sega Game Gear, 1996) that plays in true **16:9 widescreen**. In levels you see the full 256×144 picture, edge to edge, instead of the Game Gear's 160×144. The extra width shows the real level, drawn straight from the game's own level data. The port runs on its own Game Gear engine (Z80, video chip and sound chip) with an SDL2 frontend, and adds an in-game menu with cheats and a zone select.

**No ROM is included.** You need your own copy of the game.

---

## Features

### True widescreen
- **256×144 (16:9) in levels:** 96 extra pixels of playfield, 60% more than the original.
- **Side areas drawn from the level map.** The console's background map is only 256 pixels wide and wraps around, and the game refreshes it one column at a time right at the edge of its 160-pixel window. A wider picture made from that map would show stale or late tiles at the sides. This port instead decodes the game's level format (block map, block tables, tile graphics and palette) and draws the side areas directly from it, so they're always complete. Nothing is stretched or mirrored.
- **Middle stays the game's own picture.** The centre 160 pixels come from the game's own background, exactly as on a Game Gear. Sprites already cover the full width.
- **Works throughout each act.** It reads each act's own map size (for example 128×32 blocks in Green Hill Act 1 and 80×48 in Act 2), and follows section changes and vertical shafts.
- **The world stays in sync.** Collected rings and broken items update the level map, so they stay gone in the side areas too.
- **Menus stay native.** The title, menus, cutscenes and act title cards show the original 160×144 picture, centred.
- **Optional camera patch** (`--wspatch`): moves the camera limits in by 48 pixels so each level's ends line up with the screen edges. It's off by default because it stops you reaching the pipe at the end of Green Hill Act 2. The patch is only ever applied in memory, and every byte is checked against the expected ROM first.

### Cheats and options (F1 menu, game pauses while open)
- **Zone select:** all 15 acts (Green Hill, Yellow Desert, Red Volcano, Blue Marine and Silver Castle, Acts 1–3). "Go to zone" starts a new game at the chosen act. Collected emeralds are kept.
- **Unlimited rings:** keeps the ring counter at 98.
- **Unlimited lives:** keeps lives at 9.
- **All emeralds:** gives all five Chaos Emeralds with one press.
- **Widescreen on/off:** off shows the plain 160×144 Game Gear picture.
- **Vsync** toggle.

### Accuracy
Checked against ground truth recorded from the original game's own window over 5,800 frames of scripted play (jumps, spin dashes, loops):

| | Pixels wrong |
|---|---|
| Original game, areas outside its window | 3–13% |
| This port, full 256-pixel width | 0.10% |
| Original game's own window, compared with itself (measurement noise) | 0.09% |

All 15 acts have been checked: each reaches gameplay through the zone select, with level graphics across the full width.

### PC features
- **Plug and play:** drop the ROM in the folder and run `play.bat`. The game is recognised automatically.
- **Controller support** through SDL (Xbox/XInput, PlayStation, Switch and more), with hot-plug. Add a `gamecontrollerdb.txt` next to the exe for extra pad mappings.
- **Display options:** fullscreen, sharp or smooth filtering, integer scaling, stretch, black or mirrored side bars, and a resizable window.
- **Accurate timing:** paced at the Game Gear's 59.92 Hz, with SN76489 sound at 44.1 kHz.
- **IPS patch support** (`--patch FILE.ips`), applied in memory. Your ROM file is never modified.
- **Bug-report helpers:** F12 saves a dump of the current frame (`ggdump_N_*`). Setting `SB_WIDELOG=1` writes a widescreen diagnostics log (`widelog.txt`).
- **Libretro fallback** through a core such as Genesis Plus GX (not included).

---

## Getting started (Windows)

1. Download the latest release zip and extract it.
2. Put your **Sonic Blast** Game Gear ROM (`.gg`) in the folder. Any file name works.
3. Double-click `play.bat`.

## Controls

| Action | Keyboard | Gamepad |
|---|---|---|
| D-pad | Arrow keys | D-pad / left stick |
| Button 1 | Z | A / X |
| Button 2 | X | B / Y |
| Start | Enter | Start |
| Menu | F1 | — |
| Cycle view (wide / native / 4:3) | V | — |
| Fullscreen | F11 | — |
| Filter / Integer scale / Stretch | F / I / S | — |
| Side bars (black / mirrored) | B | — |
| Debug dump | F12 | — |
| Quit | Esc | — |

In the F1 menu, use Up/Down to select, Left/Right to change, Enter or Z to toggle or go, and F1 or Esc to close.

## Command line

```
ggfrontend [options] game.gg
  --scale N              initial window scale (default 4)
  --view MODE            wide (default), native, 4:3
  --fullscreen --linear --integer --stretch
  --bars black|mirror    fill for the side bars
  --wspatch              turn on the camera patch (see above)
  --patch FILE.ips       apply an extra IPS patch in memory
  --engine auto|builtin|libretro, --core PATH   use a libretro core instead
```

If the built-in engine misbehaves somewhere, the original game can be run through a libretro core at the native picture size:
```
ggfrontend --engine libretro --core genesis_plus_gx_libretro.dll sonicblast.gg
```

---

## Building from source

**Linux** (needs `libsdl2-dev`):
```sh
make
./ggfrontend sonicblast.gg
```

**Windows (MSYS2 MinGW64 shell):**
```sh
pacman -S mingw-w64-x86_64-gcc mingw-w64-x86_64-SDL2 make
make
```

**Cross-compiling for Windows from Linux** (mingw-w64 plus the SDL2 `-mingw` dev package):
```sh
x86_64-w64-mingw32-gcc -O2 -I$SDL/include/SDL2 -Dmain=SDL_main frontend.c ggcore.c \
  -o ggfrontend.exe -L$SDL/lib -lmingw32 -lSDL2main -lSDL2 -static-libgcc
```
Ship `SDL2.dll` next to the exe.

ROM files, third-party DLLs and tool outputs are listed in `.gitignore` so they can't be committed by accident.

### Analysis tools

`tools/` holds the development tools used to work out the game's tile streaming and to measure the accuracy figures above: an analysis build of the emulator for Python, a Z80 disassembler, and the test harness. See [`tools/README.md`](tools/README.md). They aren't needed to build or play.

---

## Known limits

- **Level ends:** with the camera patch off (the default), the space past the very start or end of a level, including the edge of some Act 3 boss arenas, shows black.
- **No save states.** Sound is mono: the Game Gear's stereo headphone output isn't emulated.
- **Own emulator:** the built-in engine is this project's own Game Gear emulator, so if something misbehaves, the libretro fallback above runs the game at its native picture size. Please report the zone and act along with an F12 dump.

## Licence

The source code is released under the **MIT License** (see [`LICENSE`](LICENSE)). Windows releases ship with SDL2, which is under the zlib licence.

## Legal

Sonic Blast and Sonic the Hedgehog are trademarks of SEGA. This project is not affiliated with or endorsed by SEGA, and it contains no game data.
