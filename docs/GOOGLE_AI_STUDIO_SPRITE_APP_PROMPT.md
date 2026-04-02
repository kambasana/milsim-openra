# Google AI Studio App Prompt — OpenRA MilSim Sprite Generator

Paste this entire prompt into Google AI Studio to create an app that generates all sprites for the MilSim OpenRA mod.

---

## PROMPT START

You are building a web app that generates military unit sprite sheets for the OpenRA game engine (a modern RTS engine). The app must generate PNG sprite sheets that conform exactly to OpenRA's sprite system requirements.

### CRITICAL: OpenRA Sprite Sheet Format

OpenRA uses **sprite sheets** — single PNG images containing ALL frames for a unit arranged in a grid. The engine reads frames sequentially left-to-right, top-to-bottom. Each frame must be the same size (64x64 pixels for infantry, 96x96 pixels for vehicles).

**IMPORTANT RULES:**
- All frames in a sprite sheet must be the SAME dimensions
- Frames are read LEFT-TO-RIGHT, then TOP-TO-BOTTOM (row by row)
- Transparent background (RGBA PNG with alpha channel)
- Pixel art style, top-down/isometric perspective (same as classic Command & Conquer / Red Alert)
- The "camera" is at roughly 45-degree angle looking down (3/4 top-down view)

---

### INFANTRY SPRITE SHEETS

Each infantry unit requires a SINGLE sprite sheet PNG containing **exactly 342 frames** at **64x64 pixels each**.

The frames must be laid out in this exact order (this matches OpenRA's `e1.shp` format):

| Sequence | Start Frame | Frame Count | Description |
|---|---|---|---|
| `stand` | 0 | 8 | Standing idle, 1 frame × 8 facings |
| `stand2` | 8 | 8 | Standing idle variant, 1 frame × 8 facings |
| `run` | 16 | 48 | Running animation, 6 frames × 8 facings |
| `shoot` | 64 | 64 | Shooting animation, 8 frames × 8 facings |
| `liedown` | 128 | 16 | Transition to prone, 2 frames × 8 facings |
| `prone-stand` | 144 | 32 | Prone idle/crawl, 4 frames × 8 facings |
| `standup` | 176 | 16 | Transition from prone to standing, 2 frames × 8 facings |
| `prone-shoot` | 192 | 64 | Shooting while prone, 8 frames × 8 facings |
| `idle1` | 256 | 16 | Idle fidget animation 1, 16 frames (no facings) |
| `idle2` | 272 | 16 | Idle fidget animation 2, 16 frames (no facings) |
| `die1` | 288 | 8 | Death animation 1, 8 frames (no facings) |
| `die2` | 296 | 8 | Death animation 2, 8 frames (no facings) |
| `die3` | 304 | 8 | Death animation 3, 8 frames (no facings) |
| `die4` | 312 | 12 | Death animation 4, 12 frames (no facings) |
| `die5` | 324 | 18 | Death animation 5, 18 frames (no facings) |
| **TOTAL** | | **342** | |

**THE 8 FACINGS (in order):**
OpenRA's 8 infantry facings go in this clockwise order:
1. **North** (facing up/away from camera)
2. **NorthEast**
3. **East** (facing right)
4. **SouthEast**
5. **South** (facing down/toward camera)
6. **SouthWest**
7. **West** (facing left)
8. **NorthWest**

For sequences with facings, the frames are organized as:
- First all frames for facing 0 (North), then all frames for facing 1 (NE), etc.
- Example for `run` (6 frames × 8 facings = 48 frames):
  - Frames 16-21: Run frames 1-6 facing North
  - Frames 22-27: Run frames 1-6 facing NorthEast
  - Frames 28-33: Run frames 1-6 facing East
  - Frames 34-39: Run frames 1-6 facing SouthEast
  - Frames 40-45: Run frames 1-6 facing South
  - Frames 46-51: Run frames 1-6 facing SouthWest
  - Frames 52-57: Run frames 1-6 facing West
  - Frames 58-63: Run frames 1-6 facing NorthWest

**SPRITE SHEET LAYOUT:**
- Arrange frames in a grid that is **16 columns wide**
- 64x64 pixels per frame
- Total sheet size: **1024 x 1408 pixels** (16 columns × ~22 rows, with last row partially filled)
- Row 0 (frames 0-15): stand + stand2
- Row 1 (frames 16-31): run facings N, NE, E (partial)
- Row 2 (frames 32-47): run facings E (partial), SE, S, SW (partial)
- Row 3 (frames 48-63): run facings SW (partial), W, NW
- Row 4-7 (frames 64-127): shoot all 8 facings
- Row 8 (frames 128-143): liedown
- Row 9-10 (frames 144-175): prone-stand
- Row 11 (frames 176-191): standup
- Row 12-15 (frames 192-255): prone-shoot
- Row 16-17 (frames 256-287): idle1 + idle2
- Row 18-21 (frames 288-341): die1 through die5

---

### VEHICLE SPRITE SHEETS

Each vehicle HULL requires a sprite sheet with **32 frames** at **96x96 pixels each**.
Each vehicle TURRET requires a separate sprite sheet with **32 frames** at **96x96 pixels each**.

Vehicles use **32 facings** (every 11.25 degrees):
- Frame 0: North (0°)
- Frame 1: North-by-NorthEast (11.25°)
- Frame 2: NorthNorthEast (22.5°)
- ... continuing clockwise ...
- Frame 8: East (90°)
- Frame 16: South (180°)
- Frame 24: West (270°)
- Frame 31: North-by-NorthWest (348.75°)

**HULL sprite sheet:** 32 frames of the vehicle body from each facing angle, no turret visible.
**TURRET sprite sheet:** 32 frames of JUST the turret from each facing angle, centered on the rotation point. The turret is rendered separately and overlaid on the hull by the engine.

**VEHICLE SPRITE SHEET LAYOUT:**
- **8 columns wide**, 4 rows
- 96x96 pixels per frame
- Total sheet size: **768 x 384 pixels**

---

### UNIT LIST

Generate sprite sheets for ALL of the following units:

#### INFANTRY (64x64, 342 frames each, 16-column grid):

**United States (BLUFOR - Blue/OCP camo):**
1. `us_riflesquad` — US Army rifle squad in OCP/Multicam, M4A1 carbines, modern helmets with NVG mounts
2. `us_weaponssquad` — US weapons squad with M240B machine gun, OCP camo
3. `us_javelinteam` — Javelin ATGM team, soldier carrying CLU + missile tube on shoulder
4. `us_sniper` — US sniper in ghillie suit with M110 SASS rifle and scope

**Russia (OPFOR - Red/Flora or Ratnik camo):**
5. `ru_motorriflesquad` — Russian motor rifle squad in Ratnik gear, AK-12 rifles, 6B47 helmets
6. `ru_pkmteam` — Russian PKM machine gun team
7. `ru_kornetteam` — Kornet ATGM team with tripod-mounted launcher
8. `ru_spetsnaz` — Russian Spetsnaz special forces in dark gear, suppressed weapons

**China (OPFOR - Green/Type 07 camo):**
9. `cn_riflesquad` — PLA rifle squad in Type 07 universal camo, QBZ-191 rifles
10. `cn_hj12team` — HJ-12 ATGM team with shoulder-launched missile

**United Kingdom (BLUFOR - MTP camo):**
11. `uk_riflesection` — British Army rifle section in MTP camo, SA80/L85A3 rifles, Mk7 helmets
12. `uk_nlaw_team` — NLAW anti-tank team with shoulder-launched disposable tube

**Israel (BLUFOR - Olive/IDF green):**
13. `il_riflesquad` — IDF infantry in olive drab, Tavor/X95 rifles, Mitznefet helmet covers
14. `il_spiketeam` — Spike ATGM team with tripod launcher

**Iran (OPFOR - DPM style camo):**
15. `ir_irgc_squad` — IRGC infantry in Iranian DPM camo, G3/KL-7.62 rifles

**Insurgent (OPFOR - Civilian/mixed clothing):**
16. `ins_cell` — Insurgent fighters in mixed civilian clothes, AK-47s, scarves/masks
17. `ins_rpg` — Insurgent with RPG-7 on shoulder, civilian clothes

#### VEHICLES — HULLS (96x96, 32 frames each, 8-column grid):

**US Vehicles:**
18. `us_m1a2` — M1A2 Abrams tank hull (no turret), tan/desert or woodland camo
19. `us_m2bradley` — M2 Bradley IFV hull, boxy armored body
20. `us_stryker` — Stryker 8-wheeled APC, slat armor
21. `us_m109` — M109A7 Paladin SPG hull
22. `us_himars` — HIMARS rocket launcher truck (hull only, launcher pod separate)
23. `us_jltv` — Joint Light Tactical Vehicle, angular armored shape

**Russian Vehicles:**
24. `ru_t90m` — T-90M tank hull, low profile, ERA blocks visible
25. `ru_t72b3m` — T-72B3M tank hull, reactive armor blocks
26. `ru_bmp3` — BMP-3 IFV hull, amphibious shape
27. `ru_btr82a` — BTR-82A 8-wheeled APC hull
28. `ru_2s19` — 2S19 Msta-S SPG hull
29. `ru_bm21` — BM-21 Grad MLRS truck hull

**Other Vehicles:**
30. `cn_ztz99a` — ZTZ-99A tank hull
31. `cn_zbd04a` — ZBD-04A IFV hull
32. `uk_challenger2` — Challenger 2 tank hull, distinctive flat frontal armor
33. `uk_warrior` — Warrior IFV hull
34. `il_merkava4` — Merkava IV tank hull, distinctive V-shaped hull
35. `il_namer` — Namer heavy APC hull (based on Merkava chassis)
36. `ins_technical` — Toyota-style pickup truck with mounted weapon
37. `ins_vbied` — Armored civilian vehicle (car bomb)

#### VEHICLES — TURRETS (96x96, 32 frames each, 8-column grid):

38. `us_m1a2_turret` — M1A2 Abrams turret with 120mm gun barrel
39. `us_m2bradley_turret` — Bradley turret with 25mm chain gun + TOW launcher
40. `us_m109_turret` — Paladin turret with long 155mm howitzer barrel
41. `ru_t90m_turret` — T-90M turret with 125mm smoothbore
42. `ru_t72b3m_turret` — T-72B3M turret
43. `ru_bmp3_turret` — BMP-3 turret with 100mm gun + 30mm coaxial
44. `ru_btr82a_turret` — BTR-82A small turret with 30mm autocannon
45. `ru_2s19_turret` — 2S19 turret with 152mm howitzer
46. `cn_ztz99a_turret` — ZTZ-99A turret
47. `cn_zbd04a_turret` — ZBD-04A turret with 100mm gun
48. `uk_challenger2_turret` — Challenger 2 turret with 120mm rifled gun
49. `uk_warrior_turret` — Warrior turret with 30mm RARDEN cannon
50. `il_merkava4_turret` — Merkava IV turret with 120mm smoothbore

#### SYSTEM SPRITES (64x64, single frame):
51. `mpspawn` — Multiplayer spawn point marker (bright green star/diamond)
52. `mapeditor` — Map editor marker (yellow gear icon)

---

### ART STYLE REQUIREMENTS

- **Pixel art** in the style of classic Command & Conquer / Red Alert (1995-2000 era aesthetic)
- **Top-down isometric** perspective (3/4 view, camera looking down at ~45 degrees)
- Clear silhouettes — each unit must be instantly distinguishable at 64x64 or 96x96
- **Faction color coding**: BLUFOR units use blue/tan tones, OPFOR uses red/green tones
- Consistent lighting: light source from upper-left
- Drop shadows on all sprites for depth
- Clean anti-aliasing on edges against the transparent background
- Each facing must be a consistent rotation of the SAME character/vehicle — not a different drawing
- Animation frames must flow smoothly — no jarring jumps between frames
- Infantry should have visible weapons appropriate to their type
- Vehicles must look mechanically accurate — correct proportions, track/wheel placement

### APP FEATURES

Build a web app with:

1. **Unit selector** — dropdown or grid to pick which unit to generate
2. **Preview panel** — shows the generated sprite sheet with a grid overlay, and an animated preview cycling through facings/animations
3. **Generate button** — calls Gemini API to generate the sprite sheet
4. **Download button** — saves the PNG sprite sheet with the correct filename
5. **Batch generate** — button to generate ALL units sequentially
6. **Progress tracker** — shows which units are done/pending
7. **Settings panel** — frame size (64/96), number of facings (8/32), grid columns (16/8)

### GENERATION APPROACH

For each unit, generate the sprite sheet by:
1. First generate a single reference frame (standing, facing South/toward camera) to establish the character design
2. Then generate all 8 (or 32) facing rotations of that reference design
3. Then generate animation sequences (run cycle, shoot, etc.) maintaining consistency
4. Composite all frames into the final sprite sheet grid
5. Ensure transparent PNG output with alpha channel

Use the Gemini image generation model. For each frame, provide a detailed prompt like:
"Pixel art, top-down isometric RTS game sprite, 64x64 pixels, transparent background, [unit description], facing [direction], [animation state], Command & Conquer Red Alert style"

### OUTPUT FILE NAMING

Files must be named exactly as listed (e.g., `us_riflesquad.png`, `ru_t90m.png`, `ru_t90m_turret.png`).

Save all files to a downloadable ZIP archive named `milsim_sprites.zip`.

---

### OPENRA SEQUENCE YAML (for reference)

The app should also generate the matching OpenRA sequence YAML file. Example for infantry:

```yaml
us_riflesquad:
  Defaults:
    Filename: sequences/assets/us_riflesquad.png
  stand:
    Facings: 8
  stand2:
    Start: 8
    Facings: 8
  run:
    Start: 16
    Length: 6
    Facings: 8
    Tick: 100
  shoot:
    Start: 64
    Length: 8
    Facings: 8
  prone-stand:
    Start: 144
    Stride: 4
    Facings: 8
  prone-run:
    Start: 144
    Length: 4
    Facings: 8
    Tick: 100
  liedown:
    Start: 128
    Length: 2
    Facings: 8
  standup:
    Start: 176
    Length: 2
    Facings: 8
  prone-shoot:
    Start: 192
    Length: 8
    Facings: 8
  idle1:
    Start: 256
    Length: 16
    Tick: 120
  idle2:
    Start: 272
    Length: 16
    Tick: 120
  die1:
    Start: 288
    Length: 8
    Tick: 80
  die2:
    Start: 296
    Length: 8
    Tick: 80
  die3:
    Start: 304
    Length: 8
    Tick: 80
  die4:
    Start: 312
    Length: 12
    Tick: 80
  die5:
    Start: 324
    Length: 18
    Tick: 80
```

Example for vehicles:

```yaml
us_m1a2:
  Defaults:
    Filename: sequences/assets/us_m1a2.png
  idle:
    Facings: 32
  turret:
    Filename: sequences/assets/us_m1a2_turret.png
    Facings: 32
```

The app should output a complete `infantry.yaml` and `vehicles.yaml` matching all generated units.

## PROMPT END
