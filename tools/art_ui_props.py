#!/usr/bin/env python3
"""
Handcrafted pixel-art UI, Dice (32x32), Math Buttons (32x32 / 64x32),
Espada Unitária (16x32 & 32x64), Interactive Bosque Props & App Icons.
Warm carved-oak & parchment aesthetic inspired by invetario.jpeg, images.jpeg,
menuexemple.jpeg, and images3.jpeg.
"""

from __future__ import annotations

import math
from pathlib import Path
from PIL import Image

from art_characters import C, PixCanvas

ROOT = Path(__file__).resolve().parent.parent / "lia-em-matematics"
IMG_DIR = ROOT / "images"
ICON_DIR = ROOT / "icons"


def draw_wood_panel(w: int, h: int, parchment: bool = True) -> Image.Image:
    c = PixCanvas(w, h)
    # Outer dark bark border
    c.rect(0, 0, w, h, "C0")
    # Mid oak frame
    c.rect(2, 2, w - 4, h - 4, "C2")
    # Top/left bevel highlight & bottom/right bevel shadow
    c.rect(2, 2, w - 4, 2, "C3")
    c.rect(2, 2, 2, h - 4, "C3")
    c.rect(2, h - 4, w - 4, 2, "C1")
    c.rect(w - 4, 2, 2, h - 4, "C1")
    # Subtle wood grain streaks along frame
    for gx in range(8, w - 8, 18):
        c.line(gx, 3, gx + 7, 3, "C1")
        c.line(gx + 3, h - 4, gx + 10, h - 4, "C0")
    # Inner carved recess
    c.rect(5, 5, w - 10, h - 10, "C0")
    if parchment:
        c.rect(6, 6, w - 12, h - 12, "PF")
        # Inner parchment warm edge bevel
        c.line(6, 6, w - 7, 6, "C3")
        c.line(6, 6, 6, h - 7, "C3")
        c.line(6, h - 7, w - 7, h - 7, (223, 193, 145, 255))
        c.line(w - 7, 6, w - 7, h - 7, (223, 193, 145, 255))
    else:
        c.rect(6, 6, w - 12, h - 12, "C1")
        c.line(6, 6, w - 7, 6, "C2")
    # Brass corner rivets
    for rx, ry in [(3, 3), (w - 5, 3), (3, h - 5), (w - 5, h - 5)]:
        c.rect(rx, ry, 2, 2, "G1")
        c.p(rx, ry, "G3")
    return c.im


def draw_die_face(val: int) -> Image.Image:
    """32x32 cozy carved cream-oak die with rounded bevels & deep pips."""
    c = PixCanvas(32, 32)
    # Soft drop rim
    c.rect(3, 4, 26, 26, "C0")
    c.rect(4, 3, 24, 27, "C0")
    # Wooden shaded side & bottom depth
    c.rect(4, 4, 24, 24, "C3")
    c.rect(4, 24, 24, 4, "C2")
    c.rect(25, 4, 3, 24, "C2")
    # Cream face
    c.rect(5, 5, 20, 19, "PF")
    c.line(5, 5, 24, 5, "EW")
    c.line(5, 5, 5, 23, "EW")
    # Corner pixel rounding clean-up
    for cx, cy in [(3, 3), (28, 3), (3, 29), (28, 29)]:
        c.clear(cx, cy)

    # Crisp pip layout (centered inside 5..24, 5..23 -> center 15, 14)
    pips_map = {
        1: [(15, 14)],
        2: [(10, 9), (20, 19)],
        3: [(10, 9), (15, 14), (20, 19)],
        4: [(10, 9), (20, 9), (10, 19), (20, 19)],
        5: [(10, 9), (20, 9), (15, 14), (10, 19), (20, 19)],
        6: [(10, 9), (20, 9), (10, 14), (20, 14), (10, 19), (20, 19)],
    }
    pip_col = "R0" if val == 1 else "C0"
    pip_hi = "R1" if val == 1 else "C1"
    for px, py in pips_map[val]:
        c.ellipse(px, py, 2.2, 2.2, pip_col)
        c.p(px - 1, py - 1, pip_hi)
    return c.im


def draw_die_rolling(frame: int) -> Image.Image:
    c = PixCanvas(32, 32)
    off = [(-2, -1), (2, -2), (1, 1), (-1, 2)][frame % 4]
    cx, cy = 16 + off[0], 16 + off[1]
    # Tumbling diamond silhouette
    c.ellipse(cx, cy, 11, 10, "C0")
    c.ellipse(cx, cy, 9.5, 8.5, "C3")
    c.ellipse(cx - 1, cy - 1, 7.5, 6.5, "PF")
    for dx, dy in [(-3, -2), (3, 2), (0, 0)]:
        c.rect(cx + dx - 1, cy + dy - 1, 2, 2, "C0")
    # Motion arc lines
    c.line(4, 10 + frame * 2, 7, 10 + frame * 2, "G2")
    c.line(25, 20 - frame * 2, 28, 20 - frame * 2, "G2")
    return c.im


def draw_glyph(c: PixCanvas, sym: str, cx: int, cy: int, fg: str, shadow: str) -> None:
    """Chunky 2px-stroke pixel math symbols inspired by textwxemple.jpeg."""
    def put(dx: int, dy: int) -> None:
        c.rect(cx + dx + 1, cy + dy + 1, 2, 2, shadow)
        c.rect(cx + dx, cy + dy, 2, 2, fg)

    if sym == "+":
        for i in range(-6, 7, 2):
            put(i, -1)
            put(-1, i)
    elif sym == "-":
        for i in range(-6, 7, 2):
            put(i, -1)
    elif sym == "*":
        for i in range(-5, 6, 2):
            put(i, i)
            put(i, -i)
    elif sym == "/":
        for i in range(-6, 7, 2):
            put(i, -1)
        put(-1, -6)
        put(-1, 4)
    elif sym in ("+1", "-1"):
        # Left sign
        for i in range(-9, -2, 2):
            put(i, -1)
        if sym == "+1":
            for i in range(-4, 3, 2):
                put(-6, i)
        # Right numeral '1' (matching Espada Unitária!)
        for y in range(-6, 6, 2):
            put(4, y)
        put(2, -4)
        for x in range(1, 8, 2):
            put(x, 5)
    elif sym == "OK":
        # Crisp bold "OK!" / checkmark + "IR" or "OK"
        # Draw chunky check + "OK" centered in 64x32!
        # Checkmark on left
        pts_chk = [(-22, 0), (-20, 2), (-18, 4), (-16, 2), (-14, 0), (-12, -2), (-10, -4)]
        for dx, dy in pts_chk:
            put(dx, dy)
        # Letters "OK" on right (crisp 6x9 pixel glyphs)
        letters = {
            "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
            "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
        }
        ox = -2
        for ch in "OK":
            rows = letters[ch]
            for ry, row in enumerate(rows):
                for rx, bit in enumerate(row):
                    if bit == "1":
                        put(ox + rx * 2, -7 + ry * 2)
            ox += 14


def draw_button(sym: str, w: int, h: int, base: tuple[int, int, int, int], light: tuple[int, int, int, int], dark: tuple[int, int, int, int], selected: bool, disabled: bool = False) -> Image.Image:
    c = PixCanvas(w, h)
    border = "G3" if selected else "C0"
    c.rect(1, 1, w - 2, h - 2, border)
    c.rect(2, 2, w - 4, h - 4, dark)
    c.rect(2, 2, w - 4, h - 7, base)
    c.rect(3, 3, w - 6, 2, light)
    c.rect(3, 3, 2, h - 8, light)
    if selected:
        c.box(0, 0, w, h, "G2")
        c.box(1, 1, w - 2, h - 2, "G3")
    # Rounded corners
    for cx, cy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        if not selected:
            c.clear(cx, cy)
    fg = "V1" if disabled else "EW"
    sh = "K0" if disabled else "C0"
    draw_glyph(c, sym, w // 2, h // 2 - 1, fg, sh)
    return c.im


def draw_espada_unitaria(w: int, h: int, frame: int) -> Image.Image:
    """Silver blade unmistakably shaped as numeral '1' with golden hilt & aura!"""
    c = PixCanvas(w, h)
    s = 2 if w == 32 else 1
    cx = w // 2
    # Subtle golden gleam halo on frame 1
    if frame == 1:
        c.ellipse(cx, h // 2 - 2 * s, 6 * s, 11 * s, "G2")
        c.ellipse(cx, h // 2 - 2 * s, 4 * s, 9 * s, "G3")

    # Numeral '1' angled top serif beak (pointing left-down from sharp apex)
    c.rect(cx - 2 * s, 2 * s, 4 * s, 22 * s, "V0")
    c.rect(cx - 1 * s, 3 * s, 2 * s, 20 * s, "V1")
    c.rect(cx - 1 * s, 3 * s, 1 * s, 19 * s, "V2")
    # Top slanted beak of the '1'
    for i in range(4 * s):
        c.rect(cx - 2 * s - i, 4 * s + i, 2 * s, 2 * s, "V0")
        c.rect(cx - 1 * s - i, 5 * s + i, 1 * s, 1 * s, "V2")
    # Golden core stripe along blade
    c.rect(cx, 6 * s, 1 * s, 14 * s, "G2")
    # Wide horizontal base of numeral '1' = ornate golden crossguard/hilt!
    c.rect(cx - 6 * s, 23 * s, 12 * s, 5 * s, "G0")
    c.rect(cx - 5 * s, 24 * s, 10 * s, 3 * s, "G1")
    c.rect(cx - 4 * s, 24 * s, 8 * s, 1 * s, "G3")
    # Aqua magic gem centered in crossguard
    c.rect(cx - 1 * s, 24 * s, 2 * s, 2 * s, "Q2")
    c.p(cx - 1 * s, 24 * s, "Q3")
    # Pommel grip base
    c.rect(cx - 2 * s, 28 * s, 4 * s, 3 * s, "C0")
    c.rect(cx - 1 * s, 28 * s, 2 * s, 2 * s, "C2")
    # Twinkle stars
    sp_y = 6 * s if frame == 0 else 11 * s
    c.p(cx + 5 * s, sp_y, "G3"); c.p(cx - 5 * s, 15 * s, "Q3")
    return c.im


def draw_props() -> None:
    # Obelisco (32x48) — cracked '=' stone pillar
    for f in range(2):
        c = PixCanvas(32, 48)
        c.ellipse(16, 45, 13, 3, "K0")
        c.rect(6, 40, 20, 6, "K0"); c.rect(7, 41, 18, 4, "K2"); c.rect(7, 41, 18, 1, "K3")
        c.rect(9, 10, 14, 31, "K0"); c.rect(10, 11, 12, 29, "K1"); c.rect(10, 11, 9, 28, "K2"); c.rect(10, 11, 4, 27, "K3")
        # Pyramid cap
        for i in range(7):
            c.rect(9 + i, 10 - i, 14 - 2 * i, 1, "K0" if i in (0, 6) else ("K3" if i > 3 else "K2"))
        # Moss tufts
        c.ellipse(11, 39, 3, 2, "N1"); c.p(10, 38, "N2")
        c.ellipse(22, 16, 2.5, 2, "N1")
        # Glowing cracked '='
        glow = "Q3" if f == 1 else "Q2"
        c.rect(12, 21, 8, 2, glow)
        c.rect(12, 26, 8, 2, glow)
        # Diagonal crack through '='
        c.line(14, 19, 18, 30, "K0")
        c.save(IMG_DIR / f"obelisco-default-{f:03d}.png")

    # AnelPulsar (24x24) — glowing energy ring
    for f in range(2):
        c = PixCanvas(24, 24)
        r = 9 if f == 0 else 10
        for y in range(24):
            for x in range(24):
                d = math.hypot(x - 11.5, y - 11.5)
                if r - 2.6 <= d <= r:
                    c.p(x, y, "Q3" if d > r - 1.2 else ("G2" if f == 1 else "Q2"))
                elif r < d <= r + 1.1:
                    c.p(x, y, "Q0")
        c.save(IMG_DIR / f"anelpulsar-default-{f:03d}.png")

    # CortinaLuz (16x130) — vertical shimmering cyan-gold light curtain
    for f in range(2):
        c = PixCanvas(16, 130)
        for y in range(130):
            wave = int(round(math.sin(y * 0.22 + f * 1.8) * 1.5))
            c.rect(3 + wave, y, 10, 1, "Q1")
            c.rect(5 + wave, y, 6, 1, "Q2")
            c.rect(7 + wave, y, 2, 1, "Q3" if (y + f * 3) % 6 < 4 else "G2")
        c.save(IMG_DIR / f"cortinaluz-default-{f:03d}.png")

    # Portao (32x130) — carved stone gate with ivy & rune recesses
    c = PixCanvas(32, 130)
    c.rect(1, 0, 30, 130, "K0")
    c.rect(3, 2, 26, 126, "K1")
    c.rect(4, 3, 22, 124, "K2")
    for y in range(12, 128, 18):
        c.line(3, y, 28, y, "K0")
        c.line(3, y + 1, 26, y + 1, "K3")
    # Carved rune sockets
    for ry in (23, 49, 75, 101):
        c.rect(8, ry - 9, 16, 18, "K0")
        c.rect(9, ry - 8, 14, 16, "I0")
    # Hanging ivy vines at top
    for ix, iy in [(4, 6), (8, 10), (24, 8), (27, 14), (6, 118), (25, 120)]:
        c.ellipse(ix, iy, 3.2, 2.6, "N1")
        c.p(ix - 1, iy - 1, "N2")
    c.save(IMG_DIR / "portao-default-000.png")

    # RunaPortao (16x16) — frame 0 off, frame 1 lit bright cyan '=' glow
    for f in range(2):
        c = PixCanvas(16, 16)
        c.rect(1, 1, 14, 14, "K0")
        c.rect(2, 2, 12, 12, "Q1" if f == 1 else "I1")
        c.rect(3, 3, 10, 10, "Q2" if f == 1 else "I0")
        col = "Q3" if f == 1 else "K1"
        c.rect(5, 5, 6, 2, col)
        c.rect(5, 9, 6, 2, col)
        c.save(IMG_DIR / f"runaportao-default-{f:03d}.png")

    # AltarDados (32x24) — low carved stone altar with two wooden dice on top!
    c = PixCanvas(32, 24)
    c.rect(2, 6, 28, 17, "K0")
    c.rect(3, 7, 26, 15, "K1")
    c.rect(3, 7, 26, 7, "K2")
    c.rect(4, 8, 24, 4, "K3")
    # Two miniature wooden dice sitting on top
    for dx in (8, 18):
        c.rect(dx, 2, 7, 7, "C0")
        c.rect(dx + 1, 3, 5, 5, "PF")
        c.p(dx + 2, 4, "C0"); c.p(dx + 4, 6, "C0")
    c.save(IMG_DIR / "altardados-default-000.png")

    # EfeitoMagia (32x32) — shield '=' aura & water splash
    for f in range(2):
        c = PixCanvas(32, 32)
        r = 12 + f
        for y in range(32):
            for x in range(32):
                d = math.hypot(x - 15.5, y - 15.5)
                if r - 2.0 <= d <= r:
                    c.p(x, y, "Q3" if (x + y + f) % 2 == 0 else "Q2")
        c.rect(11, 12, 10, 2, "Q3")
        c.rect(11, 17, 10, 2, "Q3")
        c.save(IMG_DIR / f"efeitomagia-escudo-{f:03d}.png")

        sp = PixCanvas(32, 32)
        for ang in range(0, 360, 45):
            rad = math.radians(ang + f * 20)
            dist = 7 + f * 4
            sx = int(16 + math.cos(rad) * dist)
            sy = int(16 + math.sin(rad) * dist)
            sp.ellipse(sx, sy, 2.2, 2.2, (169, 228, 247, 255))
            sp.p(sx, sy, "EW")
        sp.save(IMG_DIR / f"efeitomagia-respingo-{f:03d}.png")

    # Health bars & Target badge
    bg = PixCanvas(116, 18)
    bg.rect(0, 0, 116, 18, "C0")
    bg.rect(2, 2, 112, 14, "C2")
    bg.rect(2, 2, 112, 2, "C3")
    bg.rect(6, 4, 104, 10, (34, 22, 26, 255))
    bg.save(IMG_DIR / "barravidafundo-default-000.png")

    bl = PixCanvas(100, 10)
    bl.rect(0, 0, 100, 10, "N1")
    bl.rect(0, 0, 100, 7, "N2")
    bl.rect(0, 0, 100, 3, "N3")
    for x in range(10, 100, 10):
        bl.line(x, 0, x, 9, "N0")
    bl.save(IMG_DIR / "barravidalia-default-000.png")

    bt = PixCanvas(100, 10)
    bt.rect(0, 0, 100, 10, "I0")
    bt.rect(0, 0, 100, 8, "I1")
    bt.rect(0, 0, 100, 4, "I2")
    for x in range(10, 100, 10):
        bt.line(x, 0, x, 9, "I0")
    bt.save(IMG_DIR / "barravidatobias-default-000.png")

    # Target Rune Emblem (76x34)
    em = PixCanvas(76, 34)
    em.rect(1, 1, 74, 32, "G0")
    em.rect(2, 2, 72, 30, "G2")
    em.rect(4, 4, 68, 26, "I0")
    em.rect(5, 5, 66, 24, "I1")
    em.box(5, 5, 66, 24, "Q2")
    for cx, cy in [(0, 0), (75, 0), (0, 33), (75, 33)]:
        em.clear(cx, cy)
    em.save(IMG_DIR / "emblemaalvo-default-000.png")

    # Transparent invisible sensor/helper sprites so Construct 3 never flashes ugly boxes
    for fname, w, h in [
        ("jogo-default-000.png", 16, 16),
        ("lia-default-000.png", 14, 10),
        ("solidobosque-default-000.png", 16, 16),
        ("bloqueiozona1-default-000.png", 16, 140),
        ("solidovaoponte-default-000.png", 48, 140),
        ("aguariacho-default-000.png", 48, 270),
        ("gatilho-default-000.png", 32, 100),
    ]:
        Image.new("RGBA", (w, h), (0, 0, 0, 0)).save(IMG_DIR / fname)

    # Fade curtain
    Image.new("RGBA", (480, 270), (20, 12, 28, 255)).save(IMG_DIR / "cortinafade-default-000.png")


def main() -> None:
    # 1. Warm wooden/parchment UI panels
    draw_wood_panel(460, 76, parchment=True).save(IMG_DIR / "caixafala-default-000.png")
    draw_wood_panel(480, 80, parchment=False).save(IMG_DIR / "painelfundo-default-000.png")

    # 2. Dice (32x32)
    for v in range(1, 7):
        draw_die_face(v).save(IMG_DIR / f"dado-faces-{v - 1:03d}.png")
    for f in range(4):
        draw_die_rolling(f).save(IMG_DIR / f"dado-rolando-{f:03d}.png")

    # 3. Math & Sword & Confirm Buttons
    btn_palettes = [
        ("mais", "+", 32, 32, (82, 162, 68, 255), (146, 212, 104, 255), (46, 104, 42, 255), False),
        ("menos", "-", 32, 32, (216, 88, 72, 255), (250, 146, 128, 255), (138, 44, 38, 255), False),
        ("vezes", "*", 32, 32, (62, 148, 198, 255), (138, 212, 244, 255), (36, 86, 132, 255), False),
        ("div", "/", 32, 32, (132, 86, 178, 255), (186, 142, 224, 255), (76, 46, 114, 255), False),
        ("div_off", "/", 32, 32, (118, 120, 116, 255), (148, 150, 144, 255), (78, 80, 78, 255), True),
        ("mais1", "+1", 32, 32, (216, 158, 42, 255), (255, 224, 128, 255), (142, 92, 18, 255), False),
        ("menos1", "-1", 32, 32, (216, 158, 42, 255), (255, 224, 128, 255), (142, 92, 18, 255), False),
        ("confirmar", "OK", 64, 32, (68, 166, 122, 255), (124, 228, 186, 255), (34, 102, 76, 255), False),
    ]
    for name, sym, bw, bh, base, light, dark, dis in btn_palettes:
        for sel in (0, 1):
            draw_button(sym, bw, bh, base, light, dark, bool(sel and not dis), dis).save(
                IMG_DIR / f"botaoop-{name}-{sel:03d}.png"
            )

    # 4. Espada Unitária (16x32 & 32x64)
    for f in range(2):
        draw_espada_unitaria(16, 32, f).save(IMG_DIR / f"espadaitem-item-{f:03d}.png")
        draw_espada_unitaria(32, 64, f).save(IMG_DIR / f"espadaitem-cena-{f:03d}.png")

    # 5. Interactive Props & Icons
    draw_props()
    icon_base = draw_espada_unitaria(32, 32, 1)
    for sz, iname in [(16, "icon-16.png"), (32, "icon-32.png"), (128, "icon-128.png"), (256, "icon-256.png"), (128, "loading-logo.png")]:
        bg_ic = Image.new("RGBA", (32, 32), (38, 24, 61, 255))
        bg_ic.paste(icon_base, (0, 0), icon_base)
        bg_ic.resize((sz, sz), Image.Resampling.NEAREST).save(ICON_DIR / iname)

    print("ART_UI_PROPS_OK")


if __name__ == "__main__":
    main()
