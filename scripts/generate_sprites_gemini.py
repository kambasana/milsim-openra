"""
Generate military unit sprites using Google Gemini Imagen API.
Creates isometric pixel art sprites for all MilSim units.

Usage: python generate_sprites_gemini.py
Requires: pip install requests Pillow
"""

import os
import sys
import time
import json
import base64
import requests
from pathlib import Path
from PIL import Image
from io import BytesIO

API_KEY = os.environ.get("GEMINI_API_KEY", "")
SPRITE_DIR = Path(__file__).parent.parent / "mods" / "milsim" / "sequences" / "assets"
TILESET_DIR = Path(__file__).parent.parent / "mods" / "milsim" / "tilesets" / "temperate"

# Target sprite size
SPRITE_SIZE = 64  # Larger sprites for detail, we can downscale later

# Try multiple model endpoints in order of preference
ENDPOINTS = [
    # Imagen 4
    ("imagen-4.0-generate-001", "predict", True),
    # Imagen 4 fast
    ("imagen-4.0-fast-generate-001", "predict", True),
    # Gemini native image gen
    ("gemini-2.5-flash-image", "generateContent", False),
]

active_endpoint = None  # Will be set after probing


def try_imagen(prompt, model, retries=2):
    """Try Imagen predict endpoint."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:predict"
    headers = {"Content-Type": "application/json", "x-goog-api-key": API_KEY}
    payload = {
        "instances": [{"prompt": prompt}],
        "parameters": {"sampleCount": 1}
    }
    for attempt in range(retries):
        try:
            resp = requests.post(url, json=payload, headers=headers, timeout=90)
            if resp.status_code == 200:
                data = resp.json()
                preds = data.get("predictions", [])
                if preds:
                    img_b64 = preds[0].get("bytesBase64Encoded", "")
                    if img_b64:
                        return base64.b64decode(img_b64)
            elif resp.status_code == 429:
                time.sleep(10 * (attempt + 1))
                continue
            else:
                err = resp.text[:300]
                if attempt == 0:
                    print(f"    [{model}] {resp.status_code}: {err}")
                if attempt < retries - 1:
                    time.sleep(3)
        except Exception as e:
            if attempt == 0:
                print(f"    [{model}] Error: {e}")
            time.sleep(3)
    return None


def try_gemini_image(prompt, model, retries=2):
    """Try Gemini generateContent endpoint with image response."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    headers = {"Content-Type": "application/json", "x-goog-api-key": API_KEY}
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}
    }
    for attempt in range(retries):
        try:
            resp = requests.post(url, json=payload, headers=headers, timeout=90)
            if resp.status_code == 200:
                data = resp.json()
                candidates = data.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    for part in parts:
                        inline = part.get("inlineData", {})
                        if inline.get("mimeType", "").startswith("image/"):
                            return base64.b64decode(inline["data"])
            elif resp.status_code == 429:
                time.sleep(10 * (attempt + 1))
                continue
            else:
                err = resp.text[:300]
                if attempt == 0:
                    print(f"    [{model}] {resp.status_code}: {err}")
                if attempt < retries - 1:
                    time.sleep(3)
        except Exception as e:
            if attempt == 0:
                print(f"    [{model}] Error: {e}")
            time.sleep(3)
    return None


def probe_endpoints():
    """Find the first working endpoint."""
    global active_endpoint
    print("Probing API endpoints...")
    test_prompt = "a simple green square, pixel art, 32x32"

    for model, method, is_imagen in ENDPOINTS:
        print(f"  Trying {model} ({method})...")
        if is_imagen:
            result = try_imagen(test_prompt, model, retries=1)
        else:
            result = try_gemini_image(test_prompt, model, retries=1)
        if result:
            print(f"  >>> Using {model} ({method})")
            active_endpoint = (model, method, is_imagen)
            return True

    print("  No working endpoint found!")
    return False


def generate_image(prompt, filename, size=SPRITE_SIZE, retries=3):
    """Generate an image using the active endpoint."""
    global active_endpoint
    filepath = SPRITE_DIR / filename
    model, method, is_imagen = active_endpoint

    for attempt in range(retries):
        if is_imagen:
            img_bytes = try_imagen(prompt, model, retries=1)
        else:
            img_bytes = try_gemini_image(prompt, model, retries=1)

        if img_bytes:
            try:
                img = Image.open(BytesIO(img_bytes))
                img = img.resize((size, size), Image.LANCZOS)
                img.save(filepath, "PNG")
                print(f"  OK: {filename}")
                return True
            except Exception as e:
                print(f"  ERR decoding {filename}: {e}")

        if attempt < retries - 1:
            time.sleep(5)

    print(f"  FAIL: {filename}")
    return False


# Style prefix for consistency
STYLE = "isometric pixel art military unit sprite, 32x32 game sprite on transparent background, top-down isometric view, clean sharp pixel art style, muted military colors"
VEHICLE_STYLE = "isometric pixel art military vehicle sprite, game sprite on transparent background, top-down isometric view at 45 degree angle, clean detailed pixel art, muted military camouflage colors"
TURRET_STYLE = "isometric pixel art, isolated gun turret viewed from above, game sprite on transparent background, military"
TERRAIN_STYLE = "seamless tileable terrain texture for strategy game, top-down view, 32x32 pixel tile, flat muted colors"

# All units to generate
INFANTRY_UNITS = [
    # (filename, prompt_detail)
    ("us_riflesquad.png", f"{STYLE}, US Army rifle squad, 4 soldiers in OCP multicam tan-green camouflage, carrying M4 carbines, walking formation"),
    ("us_weaponssquad.png", f"{STYLE}, US Army weapons squad, 3 soldiers with M240B machine gun on bipod, OCP camouflage, suppressive fire position"),
    ("us_javelinteam.png", f"{STYLE}, US Army Javelin ATGM team, 2 soldiers, one carrying Javelin missile launcher on shoulder, OCP camouflage"),
    ("us_sniper.png", f"{STYLE}, US Army sniper team, 2 soldiers prone with long rifle and spotter scope, ghillie suit, camouflaged"),
    ("ru_motorriflesquad.png", f"{STYLE}, Russian motor rifle squad, 4 soldiers in EMR digital green camouflage, carrying AK-74M rifles, walking"),
    ("ru_pkmteam.png", f"{STYLE}, Russian PKM machine gun team, 3 soldiers in digital green camo, PKM medium machine gun on bipod"),
    ("ru_kornetteam.png", f"{STYLE}, Russian Kornet ATGM team, 3 soldiers with tripod-mounted Kornet missile launcher, EMR green camo"),
    ("ru_spetsnaz.png", f"{STYLE}, Russian Spetsnaz special forces, 4 soldiers in dark tactical gear, night vision goggles, suppressed weapons"),
    ("cn_riflesquad.png", f"{STYLE}, Chinese PLA rifle squad, 4 soldiers in Type 07 blue-grey digital camouflage, QBZ-191 rifles"),
    ("cn_hj12team.png", f"{STYLE}, Chinese PLA anti-tank team, 2 soldiers with HJ-12 missile launcher, Type 07 camouflage"),
    ("uk_riflesection.png", f"{STYLE}, British Army rifle section, 4 soldiers in MTP multicam, L85A3 rifles, patrol formation"),
    ("uk_nlaw_team.png", f"{STYLE}, British Army NLAW team, 2 soldiers with NLAW anti-tank weapon on shoulder, MTP camo"),
    ("il_riflesquad.png", f"{STYLE}, Israeli IDF infantry squad, 4 soldiers in olive green uniform, Tavor TAR-21 rifles"),
    ("il_spiketeam.png", f"{STYLE}, Israeli IDF Spike missile team, 2 soldiers with Spike ATGM launcher, olive green"),
    ("ir_irgc_squad.png", f"{STYLE}, Iranian IRGC infantry squad, 4 soldiers in green-tan camouflage, AK-47 rifles, headbands"),
    ("ins_cell.png", f"{STYLE}, insurgent fighters, 3 men in mixed civilian clothes and military gear, AK-47 rifles, keffiyeh scarves"),
    ("ins_rpg.png", f"{STYLE}, insurgent RPG team, 2 fighters with RPG-7 rocket launcher, civilian clothing, tactical vest"),
]

VEHICLE_UNITS = [
    ("us_m1a2.png", f"{VEHICLE_STYLE}, M1A2 Abrams main battle tank, US Army tan desert camouflage, 120mm gun, flat angular turret, wide hull"),
    ("us_m1a2_turret.png", f"{TURRET_STYLE}, M1A2 Abrams turret from above, flat angular shape with long 120mm barrel, tan color"),
    ("us_m2bradley.png", f"{VEHICLE_STYLE}, M2 Bradley IFV, tracked infantry fighting vehicle, US Army green-tan, 25mm chain gun turret, boxy hull"),
    ("us_m2bradley_turret.png", f"{TURRET_STYLE}, M2 Bradley small turret from above with 25mm cannon and TOW launcher, green"),
    ("us_stryker.png", f"{VEHICLE_STYLE}, Stryker 8x8 wheeled armored vehicle, US Army tan-green, 8 wheels visible, sloped armor"),
    ("us_m109.png", f"{VEHICLE_STYLE}, M109 Paladin self-propelled howitzer, tracked vehicle with long 155mm barrel, US Army green"),
    ("us_m109_turret.png", f"{TURRET_STYLE}, M109 Paladin large turret from above with very long 155mm howitzer barrel, green"),
    ("us_himars.png", f"{VEHICLE_STYLE}, M142 HIMARS rocket launcher truck, 6-wheel military truck with rocket pod on back, tan camouflage"),
    ("us_jltv.png", f"{VEHICLE_STYLE}, JLTV Joint Light Tactical Vehicle, armored military truck, 4 wheels, tan paint, roof turret"),
    ("ru_t90m.png", f"{VEHICLE_STYLE}, T-90M Proryv Russian main battle tank, dark olive green, round dome turret, ERA reactive armor bricks"),
    ("ru_t90m_turret.png", f"{TURRET_STYLE}, T-90M tank turret from above, rounded dome shape with 125mm barrel, olive green with ERA blocks"),
    ("ru_t72b3m.png", f"{VEHICLE_STYLE}, T-72B3M Russian tank, olive green, lower profile than Western tanks, Kontakt-5 ERA blocks"),
    ("ru_t72b3m_turret.png", f"{TURRET_STYLE}, T-72B3 turret from above, round compact turret with 125mm gun, olive green"),
    ("ru_bmp3.png", f"{VEHICLE_STYLE}, BMP-3 Russian IFV, tracked amphibious vehicle, olive green, low profile, 100mm gun"),
    ("ru_bmp3_turret.png", f"{TURRET_STYLE}, BMP-3 small turret from above with 100mm and 30mm guns, olive green"),
    ("ru_btr82a.png", f"{VEHICLE_STYLE}, BTR-82A Russian 8x8 APC, wheeled armored vehicle, olive green, 30mm turret"),
    ("ru_btr82a_turret.png", f"{TURRET_STYLE}, BTR-82A small turret from above with 30mm autocannon, olive green"),
    ("ru_2s19.png", f"{VEHICLE_STYLE}, 2S19 Msta-S Russian self-propelled howitzer, tracked, very long 152mm barrel, olive green"),
    ("ru_2s19_turret.png", f"{TURRET_STYLE}, 2S19 Msta large turret from above with long 152mm howitzer barrel, olive green"),
    ("ru_bm21.png", f"{VEHICLE_STYLE}, BM-21 Grad multiple rocket launcher, military truck with 40-tube rocket rack, olive green"),
    ("cn_ztz99a.png", f"{VEHICLE_STYLE}, Chinese Type 99A ZTZ-99A main battle tank, dark green with digital camo, wedge-shaped turret"),
    ("cn_ztz99a_turret.png", f"{TURRET_STYLE}, ZTZ-99A turret from above, angular wedge shape with 125mm barrel, dark green"),
    ("cn_zbd04a.png", f"{VEHICLE_STYLE}, Chinese ZBD-04A tracked IFV, dark green, compact turret with 30mm, low profile"),
    ("cn_zbd04a_turret.png", f"{TURRET_STYLE}, ZBD-04A small turret from above with 30mm cannon, dark green"),
    ("uk_challenger2.png", f"{VEHICLE_STYLE}, British Challenger 2 main battle tank, green-brown camo, very long hull, flat turret"),
    ("uk_challenger2_turret.png", f"{TURRET_STYLE}, Challenger 2 turret from above, flat rectangular with 120mm rifled barrel, green"),
    ("uk_warrior.png", f"{VEHICLE_STYLE}, British Warrior IFV, tracked, green-brown camouflage, 30mm RARDEN turret"),
    ("uk_warrior_turret.png", f"{TURRET_STYLE}, Warrior IFV small turret from above with 30mm cannon, green"),
    ("il_merkava4.png", f"{VEHICLE_STYLE}, Israeli Merkava Mk4 tank, sand-tan color, distinctive wedge turret, Trophy APS boxes"),
    ("il_merkava4_turret.png", f"{TURRET_STYLE}, Merkava 4 turret from above, wedge shape with 120mm barrel, sand tan color"),
    ("il_namer.png", f"{VEHICLE_STYLE}, Israeli Namer heavy APC, based on Merkava hull, sand-tan, very heavy armor, no turret"),
    ("ins_technical.png", f"{VEHICLE_STYLE}, Toyota Hilux technical truck, civilian pickup with DShK heavy machine gun mounted in bed, dusty tan color"),
    ("ins_vbied.png", f"{VEHICLE_STYLE}, car bomb VBIED, old sedan packed with explosives, rusty beat-up civilian vehicle"),
]

TERRAIN_TILES = [
    ("clear.png", f"{TERRAIN_STYLE}, green grass field, European temperate, uniform muted green"),
    ("road.png", f"{TERRAIN_STYLE}, dirt road, brown-grey packed earth road, flat"),
    ("forest.png", f"{TERRAIN_STYLE}, dense forest canopy from above, dark green tree tops"),
    ("urban.png", f"{TERRAIN_STYLE}, urban city block from above, grey concrete buildings, streets"),
    ("water.png", f"{TERRAIN_STYLE}, river or lake water, dark blue-grey water surface"),
    ("mountain.png", f"{TERRAIN_STYLE}, rocky mountain terrain, grey-brown rocky elevated ground"),
]

SYSTEM_SPRITES = [
    ("mpspawn.png", "simple game icon, military spawn point marker, green circle with white star, pixel art, transparent background, 32x32"),
    ("mapeditor.png", "simple game icon, map editor tool icon, pencil on grid, pixel art, transparent background, 32x32"),
]


def main():
    global API_KEY

    if not API_KEY:
        print("ERROR: Set GEMINI_API_KEY environment variable")
        sys.exit(1)

    os.makedirs(SPRITE_DIR, exist_ok=True)
    os.makedirs(TILESET_DIR, exist_ok=True)

    if not probe_endpoints():
        print("FATAL: No working Gemini image generation endpoint found.")
        print("Check your API key and billing status.")
        sys.exit(1)

    total = len(INFANTRY_UNITS) + len(VEHICLE_UNITS) + len(TERRAIN_TILES) + len(SYSTEM_SPRITES)
    success = 0
    failed = []

    print(f"\n=== Generating {total} sprites via Gemini API ===\n")

    print("--- Infantry Units ---")
    for filename, prompt in INFANTRY_UNITS:
        if generate_image(prompt, filename):
            success += 1
        else:
            failed.append(filename)
        time.sleep(2)  # Rate limiting

    print("\n--- Vehicles ---")
    for filename, prompt in VEHICLE_UNITS:
        if generate_image(prompt, filename):
            success += 1
        else:
            failed.append(filename)
        time.sleep(2)

    print("\n--- Terrain Tiles ---")
    # Temporarily point SPRITE_DIR to tileset dir for terrain
    saved_sprite_dir = SPRITE_DIR
    for filename, prompt in TERRAIN_TILES:
        model, method, is_imagen = active_endpoint
        for attempt in range(3):
            if is_imagen:
                img_bytes = try_imagen(prompt, model, retries=1)
            else:
                img_bytes = try_gemini_image(prompt, model, retries=1)
            if img_bytes:
                try:
                    img = Image.open(BytesIO(img_bytes))
                    img = img.resize((32, 32), Image.LANCZOS)
                    img.save(TILESET_DIR / filename, "PNG")
                    print(f"  OK: {filename} (terrain)")
                    success += 1
                    break
                except Exception as e:
                    print(f"  ERR decoding {filename}: {e}")
            if attempt < 2:
                time.sleep(5)
        else:
            print(f"  FAIL: {filename}")
            failed.append(filename)
        time.sleep(2)

    print("\n--- System Sprites ---")
    for filename, prompt in SYSTEM_SPRITES:
        if generate_image(prompt, filename, size=32):
            success += 1
        else:
            failed.append(filename)
        time.sleep(2)

    print(f"\n=== Results: {success}/{total} generated, {len(failed)} failed ===")
    if failed:
        print("Failed sprites:")
        for f in failed:
            print(f"  - {f}")


if __name__ == "__main__":
    main()
