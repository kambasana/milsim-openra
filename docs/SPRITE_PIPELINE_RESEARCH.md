# Sprite & Art Asset Pipeline for OpenRA Military Simulation Mod

> Comprehensive technical guide for creating, sourcing, and integrating sprite assets
> into an OpenRA-based military simulation platform.

---

## Table of Contents

1. [OpenRA Sprite Formats](#1-openra-sprite-formats)
2. [Open Asset Sources](#2-open-asset-sources)
3. [AI-Generated Sprites](#3-ai-generated-sprites)
4. [3D-to-Sprite Pipeline](#4-3d-to-sprite-pipeline)
5. [Faction Visual Identity](#5-faction-visual-identity)
6. [Infantry Sprites](#6-infantry-sprites)
7. [Vehicle Sprites](#7-vehicle-sprites)
8. [Tool Recommendations](#8-tool-recommendations)

---

## 1. OpenRA Sprite Formats

### 1.1 SHP Files (Westwood Format)

The SHP (SHaPe) format is Westwood Studios' original sprite container. OpenRA supports two variants:

**SHP(TD) — Tiberian Dawn / Red Alert Format:**
- **Header**: Starts with a `uint16` value of 0, followed by frame count and frame offset table.
- **Frame data**: Each frame is individually compressed. Frames can use:
  - **LCW (Format80)**: Lempel-Ziv variant compression. Single frame size limit of ~64KB (practical max ~580x580 pixels).
  - **XOR Delta (Format40)**: Delta encoding against a reference frame.
  - Frame-by-frame selection chooses between LCW, XOR against last LCW frame, or XOR against previous frame.
- **Frame headers** contain: 3-byte alignment padding, a `uint32` RGBA radar color (unused by OpenRA), and an additional unused `uint32`.
- **Palette indexed**: Each pixel is a single byte (0-255) referencing a 256-color palette.
- **Index 0** is always transparent.

**SHP(TS) — Tiberian Sun Format:**
- Completely different structure from SHP(TD).
- Each frame specifies a subregion rectangle within the total image area, avoiding padding with empty pixels.
- Used primarily by TS/RA2-based mods.

**Frame Organization for Directional Units:**
Frames are laid out sequentially in the SHP file. For an 8-direction infantry unit with a 6-frame walk cycle:
```
Frames 0-5:    Direction 0 (North) walk
Frames 6-11:   Direction 1 (NE) walk
Frames 12-17:  Direction 2 (East) walk
...
Frames 42-47:  Direction 7 (NW) walk
```
The sequence YAML then references these frame ranges with `Start`, `Length`, and `Facings` properties.

### 1.2 PNG Sprite Sheets (Modern Alternative)

OpenRA also reads **palette-indexed PNG sprite sheets** directly, which is the recommended approach for new mods:
- **Format**: 8-bit indexed color PNG (256 colors max).
- **Layout**: All frames arranged in a single horizontal strip (one row of frames), or as a grid.
- **Palette**: The PNG's embedded palette must match the mod's `.pal` file for correct rendering.
- **Transparency**: Index 0 or PNG alpha channel.
- **Advantage**: No proprietary tooling needed; any image editor can produce these.

### 1.3 VXL Voxel Format

Used for 3D units in Tiberian Sun and Red Alert 2 mods. OpenRA renders voxels via GPU fragment shader (`vxl.frag`), producing better visual results than original TS/RA2.

**VXL File Structure:**
- **Max dimensions**: 255x255x255 voxels (artifacts appear near max size).
- **Voxel data**: Each voxel stores 5 values — X, Y, Z position, color index (1 byte palette reference), and normal index (1 byte).
- **Sections (Limbs)**: A single `.vxl` file can contain multiple sections (e.g., Mammoth Mk.II has 13 sections for body, legs, feet).
- **Span storage**: Data organized as vertical columns (spans). Each span has: skip count (1 byte), voxel count (1 byte), then pairs of color + normal bytes.
- **Tailer**: Array of 92-byte records per section containing: span data offsets, 4x4 transformation matrix, scaling vector, X/Y/Z size (1 byte each).

**HVA Animation Files:**
- Every `.vxl` requires a corresponding `.hva` file.
- Defines the voxel's position and orientation in 3D space relative to the origin.
- Controls animation (e.g., walking legs, rotating turrets) through per-frame transformation matrices.

### 1.4 Sequence YAML Definitions

All sprite animations are defined in `sequences.yaml` files. Each top-level node is a unit/building name; sub-nodes are animation names.

**Example — Infantry Unit:**
```yaml
e1:                           # Unit identifier (matches rules.yaml)
  idle:
    Start: 0
    Length: 1
    Facings: 8                # 8 directional variants
  stand:
    Start: 0
    Length: 1
    Facings: 8
  run:
    Start: 8                  # After 8 idle frames (1 per facing)
    Length: 6                 # 6 frames of walk animation
    Facings: 8                # Total: 6 * 8 = 48 frames
    Tick: 80                  # 80ms per frame
  shoot:
    Start: 56
    Length: 8
    Facings: 8
  prone-shoot:
    Start: 120
    Length: 8
    Facings: 8
  die:
    Start: 184
    Length: 8
    Facings: 1                # Death often has 1 facing
```

**Key Sequence Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `Filename` | string | Override sprite file (default: unit name) |
| `Start` | int | First frame index in the sprite file |
| `Length` | int or `*` | Number of frames (`*` = all remaining) |
| `Facings` | int | Directional variants (8, 16, 32; negative = counter-clockwise) |
| `InterpolatedFacings` | int | Generate extra facings via rotation |
| `Tick` | int | Milliseconds per frame (default: 40) |
| `Stride` | int | Frame step between facings |
| `Transpose` | bool | If true, frames are grouped by direction first, then animation step |
| `Offset` | int3 | X, Y, Z pixel offset |
| `ZOffset` | int | Depth-sorting offset |
| `ZRamp` | int | Terrain-relative depth adjustment |
| `ShadowStart` | int | First shadow frame index |
| `ShadowZOffset` | int | Shadow depth offset |
| `Scale` | float | Size multiplier |
| `FlipX` / `FlipY` | bool | Mirror the sprite |
| `Reverses` | bool | Play animation forward then backward |
| `BlendMode` | enum | Alpha, Additive, Multiply, Screen, etc. |
| `Alpha` | float[] | Per-frame transparency values |
| `AlphaFade` | bool | Fade transparency over animation |
| `Frames` | int[] | Explicit non-sequential frame order |
| `Combine` | dict | Concatenate frames from multiple files |

**Sequence Types by Mod:**
- `DefaultSpriteSequence` — Generic, recommended for new mods.
- `ClassicSpriteSequence` — CNC module; compensates for rotational distortion in original Westwood art.
- `TilesetSpecificSpriteSequence` — Supports per-tileset sprite variants via `TilesetFilenames`.
- `D2kSpriteSequence` — Dune 2000 color remapping and shadow handling.

### 1.5 Palette System

OpenRA uses the **Westwood PAL format**: 256 RGB entries, 3 bytes each (768 bytes total per `.pal` file). Each byte ranges 0-63 (Westwood scale, multiplied by 4 for standard RGB).

**Reserved Palette Indices:**

| Index | Purpose |
|-------|---------|
| 0 | Transparent (always) |
| 3 | GPS minimap dots (OpenRA-specific) |
| 4 | Shadow color (engine-replaced at runtime) |

**Player Color Remap Ranges (vary by base game):**

| Game | Remap Range | Size |
|------|-------------|------|
| Red Alert | Index 80-95 | 16 colors, ascending ramp |
| Command & Conquer (TD) | Index 176-191 | Two 8-color ramps, alternating |
| Dune 2000 | Index 255-240 | 16 colors, descending (reversed) ramp |

**How Player Color Remapping Works:**
1. Sprites are authored with a specific color in the remap range (typically a base "gold" or "yellow" ramp).
2. At runtime, `PlayerColorPalette` trait creates a per-player palette by replacing the remap range with the player's chosen color, scaled into a 16-step ramp (highlight to shadow).
3. Each player receives a distinct named palette (e.g., `player0`, `player1`...).
4. `RenderSprites` uses the player palette by default. Override with `PlayerPalette` on the unit actor, or specify a static palette name to disable per-player coloring.

**Required Named Palettes for Any Mod:**

| Name | Purpose |
|------|---------|
| `terrain` | Base terrain rendering |
| `player` | Default player-colored unit palette |
| `chrome` | UI icons and interface elements |
| `effect` | Explosions, tracers, muzzle flashes |
| `shadow` | Semi-transparent grey overlay |
| `cloak` | Cloaked/invisible unit shimmer |
| `invuln` | Iron Curtain / invulnerability tint |
| `disabled` | Unpowered building greyscale |

---

## 2. Open Asset Sources

### 2.1 Existing OpenRA Mod Assets

**Can you reuse RA / TD / D2K art?**
- The OpenRA **engine** is GPLv3, but the original game **art assets are proprietary** (owned by EA/Westwood).
- OpenRA prompts players to download the original game files on first launch. These files remain EA's property.
- **For a standalone mod**: You cannot redistribute original RA/TD/D2K sprites. You need original or openly-licensed art.
- **For a mod that requires base game files**: You can reference the existing sprite files since players must own/download them.

**Community Mods with Original Art:**
- **Tiberian Dawn Apolyton** (ModDB) — Custom sprite modifications.
- **OpenRA Resource Center** (resource.openra.net) — Community-submitted maps and assets.
- **Project Perfect Mod SHP Packs** (ppmforums.com) — Community-created SHP files shared on forums. Check individual licenses.
- Mod data files (artwork, sound, YAML) are **not** required to be GPLv3, so modders can set their own license terms for custom art.

### 2.2 OpenGameArt.org

Best source for CC0 / CC-BY / CC-BY-SA military sprites:

| Asset Pack | License | Content |
|-----------|---------|---------|
| Topdown Tanks | CC0 | Top-down tank sprites with rotation frames |
| Pixel Art Top Down Soldiers | CC-BY | Infantry NPCs with walk cycles |
| Top Down Planes Sprites Pack | CC0 | 7 aircraft models (2 bombers, 5 fighters), 26 sprites total |
| Topdown Assets Collection | Various | General top-down game art collection |
| 4 Frame Walk Cycles | CC0 | Basic humanoid walk cycles, 4 frames per direction |
| Over Head Top Down Art Collection | CC0 | Varied top-down objects and units |
| 2D Effects (explosions) | CC0 | Animated explosion sprite sheets |

**Key URLs:**
- https://opengameart.org/content/topdown-tanks
- https://opengameart.org/content/pixel-art-top-down-soldiers
- https://opengameart.org/content/top-down-planes-sprites-pack

### 2.3 Itch.io Free Asset Packs

| Pack | Content |
|------|---------|
| Top Down Soldier Sprites (Free Game Assets) | Military infantry sprites, multiple animations |
| Free Animated Explosion Sprite Pack | Explosion effects for combat |
| Various tank/vehicle packs | Search: https://itch.io/game-assets/free/tag-tanks |
| Sprite Render Kit for Blender | Blender addon for automated sprite sheet rendering |

### 2.4 Kenney.nl (CC0)

All Kenney assets are CC0 (public domain):
- **Hexagon Pack** — Terrain tiles (already referenced in this project's `download-assets.sh`).
- **Top-Down Tanks** — Simplified tank sprites with rotation.
- **Shooting Gallery** — Weapon effects and projectiles.
- https://kenney.nl/assets

### 2.5 2D Game Art Guru

Free military-themed top-down assets:
- Army jeep (2 angles), barrels, sandbags, watchtowers.
- https://2dgameartguru.com/top-down-free-game-assets/

### 2.6 Adaptation Considerations

When adapting third-party assets for OpenRA compatibility:
1. **Convert to indexed color**: Reduce to 256-color palette matching your mod's `.pal` file.
2. **Resize**: Scale to match your mod's pixel scale (typically 24-48px for infantry, 32-64px for vehicles).
3. **Add remap colors**: Paint player-colored areas using palette indices in the remap range.
4. **Add transparency**: Ensure background uses index 0 or PNG alpha.
5. **Frame extraction**: Split sprite sheets into individual frames or horizontal strips for SHP conversion.

---

## 3. AI-Generated Sprites

### 3.1 Tools and Models

**Stable Diffusion (Local):**
- **Checkpoint models**: Use pixel-art-focused fine-tunes like "Pixel Art Sprite Diffusion" (available on CivitAI/HuggingFace).
- **LoRA models**: Apply pixel art LoRAs on top of SD 1.5 or SDXL for style consistency.
- **Best workflow**: Generate at higher resolution, then use img2img with a pixel art LoRA to downscale and stylize.

**PixelLab (pixellab.ai):**
- Dedicated AI tool specifically designed for pixel art game asset generation.
- Supports consistent style across multiple sprites.
- Outputs can be directly used as sprite sheets.

**Retro Diffusion (retrodiffusion.ai):**
- Specialized AI for retro game art generation.
- Better at maintaining pixel-art consistency than general-purpose models.

**DALL-E / Midjourney:**
- Good for concept art and reference images.
- Less suitable for final pixel art due to inconsistent pixel grids.
- Use as reference for manual or Stable Diffusion-based refinement.

### 3.2 Prompting Best Practices

**Effective prompt structure for military sprites:**
```
pixel art, top-down isometric view, military [unit type],
[faction style], game sprite, transparent background,
single unit centered, 32x32 pixel art style, clean lines,
limited color palette, no anti-aliasing
```

**Key prompt terms:**
- Include "pixel art" or specific bit-depth references ("16-bit", "32-bit style").
- Specify "transparent background" or "solid color background" for easy extraction.
- Add "sprite sheet" for multi-frame generation (inconsistent results — better to generate single frames).
- Include "top-down" or "isometric" for correct perspective.

### 3.3 ControlNet for Consistency

**Canny Edge Detection Workflow (3 stages):**
1. **Extract structure**: Run Canny edge detection on a reference sprite or 3D render to capture the silhouette.
2. **Generate**: Feed edges into ControlNet with a pixel art LoRA. Control weight of 0.6-0.8 retains shape while allowing style variation.
3. **Post-process**: Remove background, clean up edges, reduce to indexed palette.

**ControlNet Settings for Sprites:**
- **Control weight**: 0.6-0.8 (higher = more faithful to reference shape, lower = more creative freedom).
- **Preprocessor**: Canny edge detection with default thresholds for most sprites. Lower thresholds for soft-edged assets.
- **Steps**: 15-30 steps (too low or too high degrades pixel art quality).

**PixelNet (Experimental ControlNet for Pixel Art):**
- Specialized ControlNet model for pixel art.
- Do NOT add "pixel art" to prompts when using PixelNet (counterintuitively degrades output).
- Available on CivitAI as `v0.0-experimental`.

**Style Transfer Approach:**
1. Create one "hero" sprite manually or from 3D render.
2. Use it as ControlNet input + style reference for all subsequent units.
3. This ensures consistent proportions, palette usage, and visual style across the faction.

### 3.4 Post-Processing for Palette Compliance

After AI generation, sprites must be converted to comply with OpenRA's palette system:

**Step-by-step palette conversion:**
1. **Remove background**: Use background removal tool or magic wand selection.
2. **Downscale**: Resize to target dimensions (e.g., 30x30 for infantry) using nearest-neighbor interpolation (no anti-aliasing).
3. **Reduce colors**: Convert to indexed color mode with your mod's 256-color palette.
   - In GIMP: Image > Mode > Indexed > Use custom palette > import your `.pal` file.
   - In Aseprite: Sprite > Color Mode > Indexed, then load palette.
4. **Apply remap colors**: Paint player-colored regions (uniforms, vehicle markings) using colors from the remap range (e.g., indices 80-95 for RA-style).
5. **Set transparency**: Ensure index 0 is the transparent color.
6. **Export**: Save as 8-bit indexed PNG.

**Batch processing with ImageMagick:**
```bash
# Convert RGBA PNG to indexed color using a reference palette
convert input.png -remap palette.png -type Palette output.png

# Resize to target dimensions with nearest-neighbor
convert input.png -filter Point -resize 32x32 output.png
```

---

## 4. 3D-to-Sprite Pipeline

### 4.1 Overview

The most reliable method for consistent, high-quality sprites: model once in 3D, render to 2D from all required angles. This is the technique used by classic games like Diablo 2 and the original Command & Conquer.

### 4.2 Blender Camera Setup for Isometric View

OpenRA uses a **dimetric/isometric projection**. The exact camera angle depends on which C&C era you are matching:

**Game-Style Isometric (2:1 pixel ratio — recommended for OpenRA):**
```
Camera Type:    Orthographic
X Rotation:     60.0°
Y Rotation:     0.0°
Z Rotation:     45.0°
Orthographic Scale: Adjust to frame your unit (typically 2.0-5.0)
```
This produces the classic 2:1 diamond tile ratio (2 pixels horizontal per 1 pixel vertical on tile edges).

**True Mathematical Isometric:**
```
Camera Type:    Orthographic
X Rotation:     54.736°
Y Rotation:     0.0°
Z Rotation:     45.0°
```

**Matching Original C&C Art:**
The original C&C/RA games used approximately a 60-degree camera elevation (30 degrees from horizontal), which corresponds to X rotation of 60 degrees in Blender. Adjust +-5 degrees to match your specific reference sprites.

### 4.3 Rendering 8/16/32 Directions

**Method 1: Rotate the Model (Recommended)**
1. Parent your model to an Empty object at the world origin.
2. Set the animation timeline End Frame to N (where N = number of directions).
3. Keyframe the Empty's Z-rotation: frame 1 = 0°, frame N+1 = 360°.
4. Render the animation — each frame is a different facing direction.

**Method 2: Blender Isometric Renderer Addon**
- GitHub: https://github.com/GraesonB/Blender-Isometric-Renderer
- Automatically renders 4, 8, or 16 directions.
- Handles camera positioning and rotation.

**Direction mapping for 8 facings (OpenRA convention):**
```
Facing 0: North      (model rotation: 0°)
Facing 1: Northeast  (model rotation: 45°)
Facing 2: East       (model rotation: 90°)
Facing 3: Southeast  (model rotation: 135°)
Facing 4: South      (model rotation: 180°)
Facing 5: Southwest  (model rotation: 225°)
Facing 6: West       (model rotation: 270°)
Facing 7: Northwest  (model rotation: 315°)
```

For 32-direction vehicles, increment by 11.25° per facing.

### 4.4 Render Settings for Sprite Output

```
Render Engine:       Eevee (fast) or Cycles (quality)
Resolution:          128x128 or 256x256 (downscale after)
Film > Transparent:  ON (alpha background)
Output Format:       PNG (RGBA)
Color Management:    Standard (not Filmic — avoids unwanted tone mapping)
```

**For pixel art style:**
- Render at 4-8x target resolution.
- Downscale in Aseprite/GIMP using nearest-neighbor.
- Manually clean up at final pixel resolution.
- Apply palette reduction as described in Section 3.4.

**Lighting Setup:**
- Use 2-3 directional lights mimicking the original C&C lighting (sun from upper-left, slight fill from right).
- Avoid strong specular highlights — they don't palette-reduce well.
- Flat or cel-shaded materials produce cleaner sprite results.

### 4.5 Free 3D Military Vehicle Models

**Sketchfab (CC0 / CC-BY):**
- **Military Landvehicle Kit 1.2** — CC0, includes modular parts: smoke grenade launchers, sand boards, tool bins, bar armor, snorkels, wire steps, winches. URL: https://sketchfab.com/3d-models/military-landvehicle-kit-12-cc0-91f495435f624d8b97a768f692aa6ce9
- **Low-poly Military Vehicles Pack** — Includes tanks, APCs, trucks, light armored cars in stylized low-poly aesthetic.
- Search: https://sketchfab.com/tags/military-vehicle (filter by "Downloadable" + price "Free")

**BlenderKit:**
- Integrated Blender marketplace with free military models.
- Search for "tank", "military vehicle", "APC", "helicopter".
- https://www.blenderkit.com

**Open3dModel.com:**
- 787+ free military vehicle models in .blend, .obj, .3ds formats.
- https://open3dmodel.com/3d-models/military-vehicle

**Free3D.com:**
- https://free3d.com/3d-models/military-vehicles

**TurboSquid (Free Section):**
- Filter by "Free" + "Military" category.
- Many low-poly models suitable for sprite rendering.
- Check license terms — some "free" models restrict commercial use.

### 4.6 Automated Sprite Sheet Generation

**Blender Python script for 8-direction render:**
```python
import bpy
import math

# Configuration
NUM_DIRECTIONS = 8
OUTPUT_DIR = "/tmp/sprites/"
UNIT_NAME = "tank"

# Get the model's parent empty (or create one)
empty = bpy.data.objects.get("UnitPivot")
scene = bpy.context.scene

for i in range(NUM_DIRECTIONS):
    angle = (2 * math.pi * i) / NUM_DIRECTIONS
    empty.rotation_euler[2] = angle

    scene.render.filepath = f"{OUTPUT_DIR}{UNIT_NAME}_dir{i:02d}"
    bpy.ops.render.render(write_still=True)

print(f"Rendered {NUM_DIRECTIONS} directions to {OUTPUT_DIR}")
```

**Combining frames into a horizontal strip (ImageMagick):**
```bash
# Combine 8 direction renders into a single horizontal strip
convert tank_dir00.png tank_dir01.png tank_dir02.png tank_dir03.png \
        tank_dir04.png tank_dir05.png tank_dir06.png tank_dir07.png \
        +append tank_strip.png
```

---

## 5. Faction Visual Identity

### 5.1 Player Color Remapping Strategy

The primary faction differentiation mechanism in OpenRA is the **player color remap system**. Design sprites so that key identifying surfaces fall in the remap palette range.

**What to put in remap colors:**
- Infantry: Uniform torso, helmet, armband, or beret.
- Vehicles: Hull panels, turret top, identification markings, flag/insignia area.
- Buildings: Roof accent color, trim, banners.

**What to keep in fixed palette colors:**
- Skin tones, weapon metal, tire/track rubber, glass/windows.
- Camouflage base patterns (see below).
- Environmental elements (dust, shadows).

### 5.2 Faction Differentiation Beyond Color

Since player color handles team identification, additional faction identity comes from **silhouette and design language**:

| Faction Trait | BLUFOR (NATO-style) | OPFOR (Soviet-style) | Insurgent/Militia |
|--------------|---------------------|---------------------|-------------------|
| Vehicle shapes | Angular, modular, low profile | Rounded turrets, heavy, boxy | Improvised, asymmetric |
| Infantry gear | MOLLE vests, Kevlar helmets | Rounded helmets, heavy coats | Varied civilian + military mix |
| Camo pattern | Woodland/digital (fixed palette) | Solid olive/tan (fixed palette) | Desert tan/urban grey |
| Turret style | Flat, angular | Dome/hemisphere | Open-top, mounted weapons |
| Silhouette | Wide, low | Tall, heavy | Irregular |

### 5.3 Camouflage in Palette-Indexed Art

Camo patterns use **fixed** palette colors (NOT remap range) so they remain constant regardless of player color:
- Use 3-4 adjacent palette indices for camo spots.
- Keep spots 2-3 pixels in size at typical sprite scale.
- Different factions use different fixed-palette color groups for their camo.

### 5.4 Implementing Custom Palettes

**Creating a mod palette (.pal file):**
1. Start from an existing RA or TD palette as a base (768 bytes, 256 RGB entries).
2. Reserve indices 0-15 for system colors (transparency, shadow, GPS dots, UI).
3. Set your remap range (e.g., indices 80-95) to a neutral "base" ramp (typically gold/yellow).
4. Fill remaining indices with your game's color needs: terrain greens/browns, skin tones, metal greys, camo patterns, explosion oranges/reds.
5. Export as raw RGB data (3 bytes per color, 768 bytes total), values 0-63 per channel (Westwood scale).

**YAML palette configuration:**
```yaml
# In chrome.yaml or similar
Player:
  PaletteFromFile:
    Name: player
    Filename: mymod.pal
  PlayerColorPalette:
    BasePalette: player
    BaseName: player
    RemapIndex: 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95
```

---

## 6. Infantry Sprites

### 6.1 Animation Requirements

A complete infantry unit requires the following animation sequences:

| Sequence | Frames/Dir | Directions | Total Frames | Notes |
|----------|-----------|------------|-------------|-------|
| `idle` / `stand` | 1-2 | 8 | 8-16 | Standing still, optional breathing anim |
| `run` / `walk` | 6-8 | 8 | 48-64 | Full walk cycle |
| `shoot` / `attack` | 6-8 | 8 | 48-64 | Firing weapon |
| `prone` | 1 | 8 | 8 | Lying down (TakeCover) |
| `prone-shoot` | 6-8 | 8 | 48-64 | Firing while prone |
| `die` / `die1`-`die5` | 5-8 | 1-8 | 5-64 | Death animations (often just 1 facing) |
| `idle1` / `idle2` | 4-8 | 1 | 4-8 | Flavor idle animations |

**Total for a full infantry unit: approximately 200-350 frames.**

A minimal infantry unit (stand + walk + shoot + die) needs roughly **120 frames**.

### 6.2 Walk Cycle Specifics

**Standard 6-frame walk cycle per direction:**
```
Frame 0: Contact (right foot forward)
Frame 1: Recoil (weight shifts)
Frame 2: Passing (legs aligned)
Frame 3: High point (left foot forward)
Frame 4: Recoil (weight shifts back)
Frame 5: Passing (returning to start)
```

**8-direction layout conventions:**
- Directions typically start facing North (up-screen) and rotate clockwise.
- Some classic C&C art starts facing North-East. Check your sequence `Facings` parameter.
- OpenRA's `Facings: -8` (negative) indicates counter-clockwise ordering.

**Proportions for C&C-style infantry (at native resolution):**
- Sprite cell size: approximately 30x36 pixels to 50x50 pixels depending on mod scale.
- Head: ~25% of total height (exaggerated for readability at small size).
- Body proportion: "heroic" — slightly oversized upper body, visible weapon.
- Limbs must be distinct enough to read at zoom-out distances.

### 6.3 Firing Animation

- Muzzle flash frame(s) should align with the weapon's barrel position.
- Use `BlendMode: Additive` for muzzle flash overlays defined as separate sequences.
- The weapon should recoil slightly.
- In original C&C, infantry return to standing or prone pose between shots. OpenRA can replicate this with proper sequence configuration.

### 6.4 Death Animations

- Original C&C typically provided 5 death variants (`die1` through `die5`), selected randomly.
- Common death types: generic collapse, explosive (thrown), headshot, burned, melted.
- Death animations often use only 1 facing (the sprite falls in a non-directional way).
- `WithDeathAnimation` trait in OpenRA has a `Delay` field for timing control.

### 6.5 Frame Ordering in SHP/PNG

For an infantry unit with 8 facings, frames are stored in the SHP/PNG as:
```
[stand_N][stand_NE][stand_E][stand_SE][stand_S][stand_SW][stand_W][stand_NW]
[walk0_N][walk0_NE]...[walk0_NW]
[walk1_N][walk1_NE]...[walk1_NW]
...
[shoot0_N][shoot0_NE]...[shoot0_NW]
...
```

With `Transpose: true`, the layout changes to direction-first:
```
[stand_N][walk0_N][walk1_N]...[shoot0_N]...[die_N]
[stand_NE][walk0_NE][walk1_NE]...
...
```

---

## 7. Vehicle Sprites

### 7.1 Hull and Turret System

OpenRA vehicles typically consist of two sprite layers:
- **Hull/Body**: Rendered by `WithSpriteBody` — shows the vehicle chassis oriented in the movement direction.
- **Turret**: Rendered by `WithSpriteTurret` — independently rotatable, composited on top of the hull.

Some units use `WithEmbeddedTurretSpriteBody` where turret art is baked into the hull sprite (all facing combinations pre-rendered).

### 7.2 Vehicle Frame Requirements

**Hull sprite (separate turret):**

| Property | Infantry-scale | Vehicle-scale |
|----------|---------------|---------------|
| Facings | 8 or 16 | 32 (ideal for smooth rotation) |
| Frames per facing | 1 (static hull) | 1 |
| Total hull frames | 8-32 | 32 |
| Sprite cell size | N/A | 48x48 to 80x80 pixels |

**Turret sprite (separate file):**

| Property | Value |
|----------|-------|
| Facings | 32 (smooth rotation) |
| Frames per facing | 1 |
| Total turret frames | 32 |
| Registration point | Centered on turret pivot |
| Turret offset | Defined in `Turreted` trait via `Offset` |

**Combined hull+turret sprite (embedded turret):**
- Hull facings x turret facings total frames (e.g., 32 hull * 32 turret = 1024 frames).
- Impractical at high facing counts. Use separate sprites instead.

### 7.3 Additional Vehicle Sequences

| Sequence | Purpose | Frames |
|----------|---------|--------|
| `idle` | Default appearance | 1 per facing |
| `move` | Optional treads/wheels animation | 2-4 per facing |
| `damaged-idle` | Visual damage (smoke, dents) | 1 per facing |
| `damaged-move` | Damaged + moving | 2-4 per facing |
| `make` | Construction/deployment animation | Variable |
| `die` | Destruction sequence | 5-10 frames (often 1 facing) |

### 7.4 Destroyed States and Wrecks

- **Destruction animation**: 5-10 frames of the vehicle breaking apart, usually single-facing (explosion obscures direction).
- **Wreck sprite**: Separate static sprite placed on the ground after destruction.
- **Fire/smoke overlay**: Use `effect` palette sprites with `BlendMode: Additive`.

### 7.5 Firing Effects

- **Muzzle flash**: Separate sprite sequence, 2-4 frames, `BlendMode: Additive`, positioned at barrel tip via `Offset`.
- **Barrel recoil**: If using detailed turret sprites, include recoil frames in the turret sequence.
- **Shell casings / tracers**: Rendered as projectile actors with their own sprite sequences.

### 7.6 Vehicle Sprite Direction Layout

For a 32-facing vehicle hull (standard horizontal strip):
```
Frame 0:  North (0°)
Frame 1:  North + 11.25° (11.25°)
Frame 2:  North + 22.5° (22.5°)
...
Frame 8:  East (90°)
...
Frame 16: South (180°)
...
Frame 24: West (270°)
...
Frame 31: North - 11.25° (348.75°)
```

### 7.7 Scale Reference

Maintain consistent scale across all units:
- Infantry: ~24-36 pixels tall (standing).
- Light vehicle (jeep/humvee): ~40-50 pixels long.
- Main battle tank: ~50-64 pixels long.
- Heavy vehicle (MLRS/artillery): ~55-70 pixels long.
- Helicopter: ~50-60 pixels rotor-to-tail.

---

## 8. Tool Recommendations

### 8.1 Sprite Creation and Editing

**Aseprite** (Commercial, $20 — or compile from source for free)
- **Best for**: Pixel art creation, animation, palette management.
- Features: Onion skinning, frame tagging, indexed color mode with palette lock, sprite sheet export (PNG + JSON), layer-based animation, CLI batch processing.
- Sprite sheet export: File > Export Sprite Sheet (choose horizontal strip or grid).
- Palette import: Sprite > Color Mode > Indexed, then load `.pal` or `.gpl` palette.
- CLI export: `aseprite -b input.ase --sheet output.png --sheet-type horizontal`
- https://www.aseprite.org/
- GitHub (compile from source): https://github.com/aseprite/aseprite

**GIMP** (Free, open source)
- **Best for**: Palette conversion, batch processing, image manipulation.
- Indexed color: Image > Mode > Indexed > Use custom palette.
- Script-Fu / Python-Fu for batch palette conversion.
- Handles PNG import/export well.
- Less suited for pixel-level animation than Aseprite.

**LibreSprite** (Free, open source — Aseprite fork)
- Community fork of an older Aseprite version.
- Good free alternative with most core features.
- https://libresprite.github.io/

### 8.2 SHP File Tools

**OS SHP Builder** (Open Source)
- **Best for**: Direct SHP file creation and editing.
- GUI tool for importing PNG frames into SHP format.
- Import: File > Import, select first frame (requires `name0000.png` numbering).
- Cannot handle sprite sheets directly — needs individual frame files.
- Set frame size, apply palette, configure compression.
- https://www.ppmsite.com/shpbuilderinfo/

**OpenRA.Utility** (Built into OpenRA)
- **Best for**: Command-line SHP/PNG conversion integrated with the engine.
- Key commands:
  - `--shp`: Combine PNG images into an SHP file.
  - `--png`: Extract SHP frames to PNG.
  - `--sprite-to-png`: Export sprite sheet.
- Input PNGs must be 8-bit indexed color with palette matching the target mod.
- Usage: `OpenRA.Utility.exe modname --shp frame0.png frame1.png ... output.shp`
- https://github.com/OpenRA/OpenRA/wiki/Utility

**XCC Utilities** (Freeware)
- Classic C&C modding toolset.
- XCC Mixer: Browse and extract MIX archives.
- XCC Editor: View and edit SHP files.
- Useful for examining original game sprites as reference.

### 8.3 Voxel Tools

**Voxel Section Editor III (VXLSE III)** (Open Source)
- **Best for**: Creating and editing VXL files for TS/RA2-style mods.
- Real-time 3D preview via OpenGL.
- Supports multi-section voxels.
- https://www.ppmsite.com/vxlseinfo/

**Goxel** (Open Source)
- General-purpose voxel editor.
- Community has requested VXL export support (not yet native).
- Can export to other formats for conversion.
- https://github.com/guillaumechereau/goxel

**MagicaVoxel** (Free)
- Excellent voxel modeling tool.
- Export to OBJ, then convert to VXL via community tools.

### 8.4 3D Modeling and Rendering

**Blender** (Free, open source)
- **Best for**: 3D model to sprite sheet rendering pipeline.
- Isometric camera setup (see Section 4.2).
- Python scripting for automated multi-direction renders.
- Cel-shader / toon-shader materials for pixel-art-friendly output.
- Blender Isometric Renderer addon: https://github.com/GraesonB/Blender-Isometric-Renderer
- Sprite Render Kit: https://blurymind.itch.io/sprite-render-kit-for-blender-3d
- Pre Render Creator (PRC): https://viniguerrero.itch.io/pre-render-creator

### 8.5 Palette Tools

**mtPaint** (Free, open source)
- Lightweight indexed-color image editor.
- Good for palette manipulation and indexed PNG editing.

**Color Palette Editor** (various)
- Any hex editor can create `.pal` files (768 bytes of raw RGB, 0-63 per channel).
- JASC Paint Shop Pro palette format (`.pal`) can be converted.

**ImageMagick** (Free, CLI)
- Batch convert RGBA to indexed color.
- Remap images to target palette.
- Combine frames into strips.
```bash
# Key ImageMagick commands for sprite pipeline:
convert input.png -remap palette.png output.png          # Palette remap
convert input.png -filter Point -resize 32x32 output.png # Nearest-neighbor scale
convert frame*.png +append strip.png                     # Horizontal strip
convert frame*.png -append vertical.png                  # Vertical strip
```

### 8.6 AI Sprite Generation Tools

| Tool | Type | Best For |
|------|------|----------|
| Stable Diffusion + Pixel Art LoRA | Local | Bulk generation, full control |
| PixelLab (pixellab.ai) | Web | Quick pixel art assets |
| Retro Diffusion (retrodiffusion.ai) | Web | Retro game art style |
| ControlNet + Canny | SD Plugin | Consistent silhouettes across units |

### 8.7 Workflow Summary

**Recommended end-to-end pipeline for a new military unit:**

```
1. Concept         → Sketch or AI-generate reference art
2. 3D Model        → Blender (use free model or kitbash from CC0 sources)
3. Render          → Orthographic camera, 8/16/32 directions, transparent BG
4. Downscale       → Aseprite (nearest-neighbor to target pixel size)
5. Palette Convert → Indexed 256-color using mod palette
6. Remap Paint     → Apply player color remap to identifying surfaces
7. Animate         → Add walk/fire/death frames in Aseprite
8. Export          → Horizontal PNG strip or individual frames
9. SHP Convert     → OpenRA.Utility --shp (if using SHP format)
10. Sequence YAML  → Define Start/Length/Facings/Tick in sequences.yaml
11. Rules YAML     → Wire up actor traits (RenderSprites, WithSpriteBody, etc.)
12. Test           → Launch mod, verify in-game appearance
```

---

## Appendix A: Quick Reference — File Formats

| Format | Extension | Color Depth | Max Size | Compression | Used For |
|--------|-----------|------------|----------|-------------|----------|
| SHP (TD) | `.shp` | 8-bit indexed | ~580x580/frame | LCW / XOR Delta | TD/RA sprites |
| SHP (TS) | `.shp` | 8-bit indexed | Larger | Per-frame subregion | TS/RA2 sprites |
| PNG (indexed) | `.png` | 8-bit indexed | Unlimited | PNG deflate | Modern mods (recommended) |
| VXL | `.vxl` | 8-bit indexed | 255x255x255 | None | 3D voxel units |
| HVA | `.hva` | N/A | N/A | N/A | Voxel animation transforms |
| PAL | `.pal` | 6-bit per channel | 256 entries | None | Color palettes (768 bytes) |

## Appendix B: Quick Reference — Facing Counts

| Unit Type | Typical Facings | Degrees per Facing |
|-----------|----------------|-------------------|
| Infantry | 8 | 45° |
| Light Vehicle | 16 | 22.5° |
| Heavy Vehicle / Tank | 32 | 11.25° |
| Building | 1 | N/A |
| Turret (separate) | 32 | 11.25° |
| Aircraft | 16 or 32 | 22.5° or 11.25° |

## Appendix C: Essential YAML Traits for Sprites

```yaml
# Minimal actor with sprites
MyUnit:
  RenderSprites:
    Palette: player          # Uses player-colored palette
  WithSpriteBody:
    Sequence: idle           # Default visible sequence

  # For vehicles with turrets:
  WithSpriteTurret:
    Sequence: turret
    Offset: 0, -5, 0        # Turret pivot offset from center

  # For infantry animations:
  WithInfantryBody:
    IdleSequences: idle1, idle2
    StandSequences: stand
    MoveSequence: run
    AttackSequence: shoot

  # For death effects:
  WithDeathAnimation:
    DeathSequence: die
    DeathPaletteIsPlayerPalette: true
```
