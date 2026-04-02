"""
Generate placeholder NATO symbol sprites for all MilSim units.
These are 32x32 PNG sprites with simple NATO military symbols.
They serve as placeholders until proper art assets are created.

Requires: pip install Pillow
"""

import os
from PIL import Image, ImageDraw, ImageFont

SPRITE_DIR = os.path.join(os.path.dirname(__file__), '..', 'mods', 'milsim', 'sequences', 'assets')
SIZE = 32
HALF = SIZE // 2

# Color schemes per faction side
COLORS = {
    'BLUFOR': {'bg': (60, 100, 180), 'fg': (255, 255, 255), 'outline': (30, 50, 90)},
    'OPFOR':  {'bg': (180, 50, 50),  'fg': (255, 255, 255), 'outline': (90, 25, 25)},
    'NEUTRAL': {'bg': (80, 150, 80), 'fg': (255, 255, 255), 'outline': (40, 75, 40)},
}

# Unit definitions: (name, side, symbol_type)
UNITS = [
    # US
    ('us_riflesquad', 'BLUFOR', 'infantry'),
    ('us_weaponssquad', 'BLUFOR', 'infantry'),
    ('us_javelinteam', 'BLUFOR', 'antitank'),
    ('us_sniper', 'BLUFOR', 'sniper'),
    ('us_m1a2', 'BLUFOR', 'armor'),
    ('us_m1a2_turret', 'BLUFOR', 'turret'),
    ('us_m2bradley', 'BLUFOR', 'mech'),
    ('us_m2bradley_turret', 'BLUFOR', 'turret'),
    ('us_stryker', 'BLUFOR', 'wheeled'),
    ('us_m109', 'BLUFOR', 'artillery'),
    ('us_m109_turret', 'BLUFOR', 'turret'),
    ('us_himars', 'BLUFOR', 'mlrs'),
    ('us_jltv', 'BLUFOR', 'wheeled'),
    # UK
    ('uk_riflesection', 'BLUFOR', 'infantry'),
    ('uk_nlaw_team', 'BLUFOR', 'antitank'),
    ('uk_challenger2', 'BLUFOR', 'armor'),
    ('uk_challenger2_turret', 'BLUFOR', 'turret'),
    ('uk_warrior', 'BLUFOR', 'mech'),
    ('uk_warrior_turret', 'BLUFOR', 'turret'),
    # Israel
    ('il_riflesquad', 'BLUFOR', 'infantry'),
    ('il_spiketeam', 'BLUFOR', 'antitank'),
    ('il_merkava4', 'BLUFOR', 'armor'),
    ('il_merkava4_turret', 'BLUFOR', 'turret'),
    ('il_namer', 'BLUFOR', 'mech'),
    # Russia
    ('ru_motorriflesquad', 'OPFOR', 'infantry'),
    ('ru_pkmteam', 'OPFOR', 'infantry'),
    ('ru_kornetteam', 'OPFOR', 'antitank'),
    ('ru_spetsnaz', 'OPFOR', 'specialforces'),
    ('ru_t90m', 'OPFOR', 'armor'),
    ('ru_t90m_turret', 'OPFOR', 'turret'),
    ('ru_t72b3m', 'OPFOR', 'armor'),
    ('ru_t72b3m_turret', 'OPFOR', 'turret'),
    ('ru_bmp3', 'OPFOR', 'mech'),
    ('ru_bmp3_turret', 'OPFOR', 'turret'),
    ('ru_btr82a', 'OPFOR', 'wheeled'),
    ('ru_btr82a_turret', 'OPFOR', 'turret'),
    ('ru_2s19', 'OPFOR', 'artillery'),
    ('ru_2s19_turret', 'OPFOR', 'turret'),
    ('ru_bm21', 'OPFOR', 'mlrs'),
    # China
    ('cn_riflesquad', 'OPFOR', 'infantry'),
    ('cn_hj12team', 'OPFOR', 'antitank'),
    ('cn_ztz99a', 'OPFOR', 'armor'),
    ('cn_ztz99a_turret', 'OPFOR', 'turret'),
    ('cn_zbd04a', 'OPFOR', 'mech'),
    ('cn_zbd04a_turret', 'OPFOR', 'turret'),
    # Iran
    ('ir_irgc_squad', 'OPFOR', 'infantry'),
    # Insurgent
    ('ins_cell', 'OPFOR', 'infantry'),
    ('ins_rpg', 'OPFOR', 'antitank'),
    ('ins_technical', 'OPFOR', 'wheeled'),
    ('ins_vbied', 'OPFOR', 'wheeled'),
    # System
    ('mpspawn', 'NEUTRAL', 'spawn'),
    ('mapeditor', 'NEUTRAL', 'spawn'),
]


def draw_nato_symbol(draw, symbol_type, colors):
    """Draw a simple NATO-style military symbol."""
    bg = colors['bg']
    fg = colors['fg']
    outline = colors['outline']

    # Base rectangle (NATO symbol frame)
    draw.rectangle([4, 8, 27, 24], fill=bg, outline=outline, width=1)

    if symbol_type == 'infantry':
        # X in the frame
        draw.line([4, 8, 27, 24], fill=fg, width=2)
        draw.line([27, 8, 4, 24], fill=fg, width=2)

    elif symbol_type == 'armor':
        # Ellipse in frame
        draw.ellipse([7, 10, 24, 22], outline=fg, width=2)

    elif symbol_type == 'mech':
        # X + ellipse (mechanized infantry)
        draw.line([4, 8, 27, 24], fill=fg, width=1)
        draw.line([27, 8, 4, 24], fill=fg, width=1)
        draw.ellipse([9, 24, 22, 30], outline=fg, width=1)

    elif symbol_type == 'antitank':
        # X with vertical line through it
        draw.line([4, 8, 27, 24], fill=fg, width=2)
        draw.line([27, 8, 4, 24], fill=fg, width=2)
        draw.line([HALF, 4, HALF, 8], fill=fg, width=2)

    elif symbol_type == 'artillery':
        # Filled circle
        draw.ellipse([10, 11, 21, 21], fill=fg)

    elif symbol_type == 'mlrs':
        # Three dots (multiple launch)
        for cx in [10, 16, 22]:
            draw.ellipse([cx-2, 14, cx+2, 18], fill=fg)

    elif symbol_type == 'wheeled':
        # Circle on bottom (wheeled vehicle)
        draw.rectangle([4, 8, 27, 22], fill=bg, outline=outline, width=1)
        draw.ellipse([8, 22, 14, 28], outline=fg, width=1)
        draw.ellipse([17, 22, 23, 28], outline=fg, width=1)

    elif symbol_type == 'sniper':
        # Crosshair
        draw.line([HALF, 8, HALF, 24], fill=fg, width=1)
        draw.line([4, 16, 27, 16], fill=fg, width=1)
        draw.ellipse([9, 11, 22, 21], outline=fg, width=1)

    elif symbol_type == 'specialforces':
        # X with arrow
        draw.line([4, 8, 27, 24], fill=fg, width=2)
        draw.line([27, 8, 4, 24], fill=fg, width=2)
        draw.line([HALF, 2, HALF, 8], fill=fg, width=2)
        draw.line([HALF-3, 5, HALF, 2], fill=fg, width=1)
        draw.line([HALF+3, 5, HALF, 2], fill=fg, width=1)

    elif symbol_type == 'turret':
        # Simple turret circle with barrel line
        draw.ellipse([8, 8, 24, 24], fill=bg, outline=outline, width=1)
        draw.line([HALF, 8, HALF, 0], fill=outline, width=3)

    elif symbol_type == 'spawn':
        # Star marker
        draw.polygon([
            (HALF, 4), (HALF+4, 12), (HALF+10, 12),
            (HALF+5, 18), (HALF+7, 26), (HALF, 21),
            (HALF-7, 26), (HALF-5, 18), (HALF-10, 12),
            (HALF-4, 12)
        ], fill=fg, outline=outline)


def generate_sprite(name, side, symbol_type):
    """Generate a single placeholder sprite."""
    img = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    colors = COLORS.get(side, COLORS['NEUTRAL'])
    draw_nato_symbol(draw, symbol_type, colors)
    filepath = os.path.join(SPRITE_DIR, f'{name}.png')
    img.save(filepath, 'PNG')
    print(f'  Generated: {name}.png ({symbol_type})')


def generate_tileset_sprite(name, color):
    """Generate a simple colored tile."""
    img = Image.new('RGBA', (SIZE, SIZE), color + (255,))
    tileset_dir = os.path.join(os.path.dirname(__file__), '..', 'mods', 'milsim', 'tilesets', 'temperate')
    os.makedirs(tileset_dir, exist_ok=True)
    filepath = os.path.join(tileset_dir, f'{name}.png')
    img.save(filepath, 'PNG')
    print(f'  Generated tileset: {name}.png')


def main():
    os.makedirs(SPRITE_DIR, exist_ok=True)

    print('Generating placeholder NATO symbol sprites...')
    for name, side, symbol_type in UNITS:
        generate_sprite(name, side, symbol_type)

    print('\nGenerating tileset tiles...')
    tiles = {
        'clear': (123, 139, 78),
        'road': (140, 140, 122),
        'forest': (61, 92, 46),
        'urban': (122, 122, 110),
        'water': (58, 92, 140),
        'mountain': (110, 110, 92),
    }
    for name, color in tiles.items():
        generate_tileset_sprite(name, color)

    print(f'\nDone! Generated {len(UNITS)} unit sprites + {len(tiles)} terrain tiles.')


if __name__ == '__main__':
    main()
