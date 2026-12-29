#!/usr/bin/env python3
"""
Handcrafted pixel-art Menu screen (inspired by classic RPG title screens),
UI buttons (BotaoUI), Pause/Options & Controls Guide (PainelConfig),
floating [F] interaction prompt (PromptInteragir), and living animated
environmental sprites (AmbienteBosque: chimney smoke, wind breeze & leaves,
swaying bushes & trees, butterflies, water sparkles, fireflies, falling petals).
"""

from __future__ import annotations

import math
from pathlib import Path
from PIL import Image

from art_characters import C, PixCanvas
from art_world_and_story import dither_grad_v, blend_p, paint_sparkle, draw_flower

IMG_DIR = Path(__file__).resolve().parent.parent / "lia-em-matematics" / "images"
IMG_DIR.mkdir(parents=True, exist_ok=True)

# Clean crisp 5x7 pixel bitmap font (uppercase + digits + basic symbols) for buttons & controls guide
FONT57: dict[str, list[str]] = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "=": ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "Ã": ["01010", "10100", "01110", "10001", "11111", "10001", "10001"],
    "Á": ["00110", "00100", "01110", "10001", "11111", "10001", "10001"],
    "Â": ["00100", "01010", "01110", "10001", "11111", "10001", "10001"],
    "É": ["00110", "00100", "11111", "10000", "11110", "10000", "11111"],
    "Ê": ["00100", "01010", "11111", "10000", "11110", "10000", "11111"],
    "Í": ["00110", "00100", "01110", "00100", "00100", "00100", "01110"],
    "Ó": ["00110", "00100", "01110", "10001", "10001", "10001", "01110"],
    "Ô": ["00100", "01010", "01110", "10001", "10001", "10001", "01110"],
    "Õ": ["01010", "10100", "01110", "10001", "10001", "10001", "01110"],
    "Ú": ["00110", "00100", "10001", "10001", "10001", "10001", "01110"],
    "Ç": ["01110", "10001", "10000", "10000", "10001", "01110", "00100"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


def draw_pixel_text(
    c: PixCanvas,
    text: str,
    cx: int,
    y: int,
    fg: str | tuple[int, int, int, int],
    sh: str | tuple[int, int, int, int] | None = None,
    scale: int = 1,
    align: str = "center",
    spacing: int = 1,
) -> None:
    clean = text.upper()
    char_w = 5 * scale + spacing * scale
    total_w = len(clean) * char_w - spacing * scale
    x0 = cx - total_w // 2 if align == "center" else cx
    for idx, ch in enumerate(clean):
        rows = FONT57.get(ch, FONT57[" "])
        gx = x0 + idx * char_w
        if sh is not None:
            for ry, row in enumerate(rows):
                for rx, bit in enumerate(row):
                    if bit == "1":
                        c.rect(gx + rx * scale + scale, y + ry * scale + scale, scale, scale, sh)
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    c.rect(gx + rx * scale, y + ry * scale, scale, scale, fg)


# ============================================================================
# 1. MENU INICIAL BACKDROP (480x270 — inspired by menuexemple.jpeg + Lia world!)
# ============================================================================

def draw_menu_backdrop() -> Image.Image:
    """Panoramic pixel-art RPG title screen: sunrise mountains, Portal do Igual, varied pine/oak forest, Espada Unitária & carved logo!"""
    c = PixCanvas(240, 135)
    # 1. Crisp golden-morning sky with ordered Bayer dithering
    dither_grad_v(c, 0, 0, 240, 86, [
        (54, 114, 162),
        (88, 164, 206),
        (156, 212, 224),
        (244, 226, 174),
        (255, 204, 134),
    ])
    # Glowing morning sun top-left & crisp pixel clouds
    c.ellipse(26, 22, 13, 13, "G2"); c.ellipse(26, 22, 9, 9, "G3")
    for cx, cy, rx in [(56, 28, 18), (186, 22, 26), (146, 30, 18), (214, 34, 16)]:
        c.ellipse(cx, cy, rx, 4, (224, 238, 248, 255))
        c.ellipse(cx - 2, cy - 2, rx - 4, 3, "EW")

    # 2. Distant snow-capped purple mountains & shining distant Portal do Igual!
    for x in range(240):
        m1 = 62 - int(abs(math.sin(x * 0.022 + 0.4)) * 22 + math.sin(x * 0.06) * 4)
        m2 = 76 + int(math.sin(x * 0.035) * 9)
        c.rect(x, m1, 1, 135 - m1, (98, 86, 138, 255))
        if m1 < 46:
            c.rect(x, m1, 1, min(6, 46 - m1), "EW")
        c.rect(x, m2, 1, 135 - m2, (74, 128, 92, 255))
    # Distant radiant Portal do Igual ('=') on right peak
    for dy in range(-12, 13):
        for dx in range(-12, 13):
            d = math.hypot(dx, dy)
            if d < 12:
                blend_p(c, 206 + dx, 54 + dy, (111, 231, 221), (1.0 - d / 12.0) * 0.50)
    c.ellipse(206, 54, 6, 6, "Q2"); c.ellipse(206, 54, 3, 3, "Q3")

    # 3. Layered hillside pine & oak silhouettes framing the title (like menuexemple.jpeg!)
    def mini_pine(px: int, py: int, h: int, dark: bool = False) -> None:
        c0 = (28, 62, 42, 255) if dark else (38, 76, 42, 255)
        c1 = (54, 102, 52, 255) if dark else (76, 134, 54, 255)
        c2 = (102, 158, 66, 255) if dark else (142, 194, 78, 255)
        c.rect(px - 2, py, 4, 7, "C0"); c.rect(px - 1, py, 2, 6, "C2")
        for tier in range(3):
            ty = py - tier * (h // 3)
            tw = int(h * (0.48 - tier * 0.09))
            th = h // 2
            for row in range(th):
                hw = max(1, int(tw * (1.0 - row / max(1, th))))
                c.rect(px - hw, ty - row, hw * 2 + 1, 1, c0)
                if hw > 1:
                    c.rect(px - hw + 1, ty - row, hw * 2 - 1, 1, c1)
                    c.rect(px - hw + 1, ty - row, max(1, hw - 1), 1, c2)

    for px, py, ph, dk in [
        (16, 98, 28, True), (36, 94, 34, False), (62, 98, 26, False),
        (178, 96, 30, False), (200, 92, 36, True), (224, 96, 30, False),
    ]:
        mini_pine(px, py, ph, dk)

    # 4. Sunlit meadow ground + ancient cobblestone foreground rim (like menuexemple.jpeg!)
    c.rect(0, 96, 240, 39, "N2")
    c.rect(0, 96, 240, 4, "N3")
    for bx in range(4, 236, 18):
        c.shaded_ellipse(bx, 102, 10, 5, "N0", "N1", "N2")
    # Decorative stone pathway along bottom edge
    c.rect(0, 118, 240, 17, "K0")
    for sx in range(0, 240, 16):
        c.rect(sx + 1, 120, 14, 7, "K2"); c.line(sx + 2, 120, sx + 13, 120, "K3")
        c.rect(sx - 6, 128, 14, 6, "K1"); c.line(sx - 5, 128, sx + 6, 128, "K2")
    for fx, fy in [(18, 112), (46, 108), (192, 110), (222, 114)]:
        draw_flower(c, fx, fy, "G2")

    # 5. Glowing Espada Unitária ('1') planted in a mossy stone pedestal on left foreground!
    px, py = 36, 108
    for dy in range(-18, 16):
        for dx in range(-14, 15):
            d = math.hypot(dx / 14.0, dy / 18.0)
            if d < 1.0:
                blend_p(c, px + dx, py - 10 + dy, (111, 231, 221), (1.0 - d) * 0.42)
    c.rect(px - 10, py, 20, 10, "K0"); c.rect(px - 9, py + 1, 18, 8, "K2"); c.rect(px - 8, py + 1, 16, 3, "K3")
    c.rect(px - 2, py - 24, 5, 22, "V0"); c.rect(px - 1, py - 23, 3, 20, "V2"); c.p(px, py - 22, "EW")
    c.line(px - 2, py - 22, px - 6, py - 18, "V0"); c.line(px - 2, py - 21, px - 5, py - 18, "V2")
    c.rect(px - 7, py - 5, 15, 4, "G0"); c.rect(px - 6, py - 4, 13, 2, "G2"); c.p(px, py - 4, "Q3")
    paint_sparkle(c, px - 9, py - 18, "EW", "Q2", 2)
    paint_sparkle(c, px + 8, py - 12, "G3", "G2", 2)

    # Upscale scenic backdrop 2x to crisp 480x270 BEFORE stamping high-craft pixel title banner!
    im = c.im.resize((480, 270), Image.Resampling.NEAREST)
    hi = PixCanvas(480, 270)
    hi.im = im
    hi.px = hi.im.load()

    # 6. Ornate RPG Title Logo Banner at top center (480x270 crisp pixels!)
    # Wooden/golden ribbon plaque behind subtitle
    hi.rect(108, 60, 264, 20, "C0")
    hi.rect(110, 62, 260, 16, "I0")
    hi.rect(112, 63, 256, 14, "I1")
    hi.box(111, 62, 258, 16, "G1")
    # Big carved golden RPG title "LIA EM MATEMATICS" (3x pixel font with deep outline + top highlight!)
    draw_pixel_text(hi, "LIA EM MATEMATICS", 240, 20, "C0", "C0", scale=3, spacing=1)
    draw_pixel_text(hi, "LIA EM MATEMATICS", 239, 19, "G0", None, scale=3, spacing=1)
    draw_pixel_text(hi, "LIA EM MATEMATICS", 240, 18, "G2", "C0", scale=3, spacing=1)
    # Subtitle inside ribbon (proper PT-BR accents!)
    draw_pixel_text(hi, "MISSÃO 1: A ESPADA UNITÁRIA", 240, 66, "Q3", "I0", scale=1, spacing=1)
    return hi.im


# ============================================================================
# 2. UI BUTTONS (BotaoUI) & PAUSE / CONTROLS OVERLAY (PainelConfig)
# ============================================================================

def draw_stone_menu_button(label: str, base_rgb: tuple[int, int, int], hi_rgb: tuple[int, int, int], dark_rgb: tuple[int, int, int], w: int = 128, h: int = 24) -> Image.Image:
    """Crisp RPG beveled button matching menuexemple.jpeg style with warm wood/gold or emerald/slate finish."""
    c = PixCanvas(w, h)
    b = base_rgb + (255,)
    l = hi_rgb + (255,)
    d = dark_rgb + (255,)
    c.rect(1, 1, w - 2, h - 2, "C0")
    c.rect(2, 2, w - 4, h - 4, d)
    c.rect(2, 2, w - 4, h - 6, b)
    c.rect(3, 3, w - 6, 2, l)
    c.rect(3, 3, 2, h - 7, l)
    # Corner metallic rivets
    for rx, ry in [(4, 4), (w - 6, 4), (4, h - 6), (w - 6, h - 6)]:
        c.rect(rx, ry, 2, 2, "G2")
    for cx, cy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        c.clear(cx, cy)
    draw_pixel_text(c, label, w // 2, (h - 7) // 2, "EW", "C0", scale=1, spacing=1)
    return c.im


def draw_icon_button(kind: str, pressed: bool) -> Image.Image:
    """24x24 pixel-art HUD icon buttons: gear (config) and X (close)."""
    c = PixCanvas(24, 24)
    if kind == "config":
        base, light, dark = (138, 92, 46, 255), (206, 162, 102, 255), (86, 52, 24, 255)
    else:
        base, light, dark = (204, 72, 62, 255), (248, 134, 118, 255), (126, 36, 30, 255)
    c.rect(1, 1, 22, 22, "C0")
    c.rect(2, 2, 20, 20, dark)
    c.rect(2, 2, 20, 18, base if not pressed else dark)
    c.rect(3, 3, 18, 2, light)
    for cx, cy in [(0, 0), (23, 0), (0, 23), (23, 23)]:
        c.clear(cx, cy)
    if kind == "config":
        # Crisp 8-tooth pixel gear!
        cx, cy = 12, 11
        for deg in range(0, 360, 45):
            rad = math.radians(deg)
            tx = int(round(cx + math.cos(rad) * 6.2))
            ty = int(round(cy + math.sin(rad) * 6.2))
            c.rect(tx - 1, ty - 1, 3, 3, "C0")
        c.ellipse(cx, cy, 5.5, 5.5, "C0")
        for deg in range(0, 360, 45):
            rad = math.radians(deg)
            tx = int(round(cx + math.cos(rad) * 6.0))
            ty = int(round(cy + math.sin(rad) * 6.0))
            c.rect(tx - 1, ty - 1, 2, 2, "G2")
        c.ellipse(cx, cy, 4.4, 4.4, "G2")
        c.ellipse(cx, cy, 2.1, 2.1, "C0")
    else:
        # Crisp bold X
        for i in range(-4, 5):
            c.rect(11 + i, 10 + i, 3, 2, "C0")
            c.rect(11 + i, 10 - i, 3, 2, "C0")
        for i in range(-4, 5):
            c.rect(11 + i, 10 + i, 2, 2, "EW")
            c.rect(11 + i, 10 - i, 2, 2, "EW")
    return c.im


def draw_config_panels() -> None:
    """PainelConfig (260x184): Frame 0 = Pause/Options modal, Frame 1 = Illustrated Controls Guide."""
    for f in (0, 1):
        c = PixCanvas(260, 184)
        # Outer dark frame + warm wood bezel + parchment inset
        c.rect(0, 0, 260, 184, "C0")
        c.rect(2, 2, 256, 180, "C2")
        c.rect(4, 4, 252, 176, "C1")
        c.rect(8, 8, 244, 168, "C0")
        c.rect(10, 10, 240, 164, "PF")
        # Header banner
        c.rect(10, 10, 240, 24, "I0")
        c.rect(12, 12, 236, 20, "I1")
        c.line(12, 31, 247, 31, "G1")
        for bx, by in [(3, 3), (253, 3), (3, 177), (253, 177)]:
            c.rect(bx, by, 4, 4, "G2")
        if f == 0:
            draw_pixel_text(c, "OPÇÕES E PAUSA", 122, 18, "G2", "C0", scale=1, spacing=1)
            draw_pixel_text(c, "CLIQUE PARA AJUSTAR OU SALVAR", 130, 160, "C1", None, scale=1, spacing=1)
        else:
            draw_pixel_text(c, "CONTROLES DO JOGO", 122, 18, "Q3", "I0", scale=1, spacing=1)
            rows = [
                ("WASD / SETAS", "ANDAR EM 8 DIREÇÕES"),
                ("SHIFT", "CORRER MAIS RÁPIDO"),
                ("ESPAÇO", "DASH (PULAR O RIO)"),
                ("E OU Z", "ESCUDO DO IGUAL"),
                ("F", "CONVERSAR / INTERAGIR"),
                ("ENTER / CLIQUE", "AVANÇAR FALAS E OK"),
            ]
            y0 = 44
            for key_lbl, desc in rows:
                # Keycap badge
                c.rect(18, y0 - 2, 92, 15, "C0")
                c.rect(19, y0 - 1, 90, 13, "C2")
                c.rect(20, y0, 88, 10, "C3")
                draw_pixel_text(c, key_lbl, 64, y0 + 2, "C0", None, scale=1, spacing=1)
                draw_pixel_text(c, desc, 118, y0 + 2, "C0", None, scale=1, align="left", spacing=1)
                y0 += 20
        c.save(IMG_DIR / f"painelconfig-default-{f:03d}.png")


def draw_interact_prompt() -> None:
    """PromptInteragir (24x22, 2 frames): bobbing golden/cream speech bubble with crisp [F] keycap!"""
    for f in (0, 1):
        c = PixCanvas(24, 22)
        dy = 0 if f == 0 else 2
        # Speech bubble body + pointer tail
        c.rect(3, 2 + dy, 18, 14, "C0")
        c.rect(4, 3 + dy, 16, 12, "G2")
        c.rect(5, 4 + dy, 14, 10, "PF")
        # Tail pointing down to NPC/object
        c.rect(9, 16 + dy, 6, 2, "C0"); c.rect(10, 16 + dy, 4, 1, "G2")
        c.rect(11, 18 + dy, 2, 2, "C0")
        draw_pixel_text(c, "F", 12, 6 + dy, "R0", "G2", scale=1)
        c.save(IMG_DIR / f"promptinteragir-default-{f:03d}.png")


# ============================================================================
# 3. LIVING AMBIENT BOSQUE ANIMATIONS (AmbienteBosque — 0 events needed!)
# ============================================================================

def draw_ambient_sprites() -> None:
    # A. Chimney smoke (24x44, 8 looping frames — gentle translucent puffs rising & dissolving cleanly!)
    for f in range(8):
        c = PixCanvas(24, 44)
        for puff_i in range(4):
            phase = ((f / 8.0) + puff_i / 4.0) % 1.0
            py = int(round(39 - phase * 35))
            px = int(round(10 + math.sin(phase * math.pi * 2.0) * 3.0 + phase * 4.5))
            rad = 2.2 + phase * 3.4 if phase < 0.72 else max(1.2, (1.0 - phase) * 14.0)
            alpha = int(round(185 * (1.0 - phase * 0.78)))
            alpha_hi = int(round(220 * (1.0 - phase * 0.80)))
            c.ellipse(px, py, rad + 0.6, rad * 0.8 + 0.5, (186, 194, 212, max(28, alpha - 35)))
            c.ellipse(px, py, rad, rad * 0.8, (226, 232, 242, max(40, alpha)))
            if phase < 0.68:
                c.ellipse(px - 1, py - 1, max(1.0, rad * 0.52), max(1.0, rad * 0.42), (248, 250, 255, max(48, alpha_hi)))
        c.save(IMG_DIR / f"ambientebosque-fumaca-{f:03d}.png")

    # B. Passing wind gust & drifting leaves (BrisaVento: 64x28, 6 frames — soft translucent ribbon, NOT harsh GIF!)
    for f in range(6):
        c = PixCanvas(64, 28)
        t = f / 6.0
        # 2 delicate translucent wind ribbons curling smoothly with tapered alpha ends
        for ribbon_y, amp, phase_off in [(11, 2.8, 0.0), (19, 2.2, 2.1)]:
            for i in range(42):
                wx = 8 + i
                edge_fade = math.sin((i / 41.0) * math.pi)
                wy = int(round(ribbon_y + math.sin((i * 0.22) - t * math.pi * 2.0 + phase_off) * amp))
                a = int(round(edge_fade * 135))
                if a > 25 and 0 <= wx < 64 and 0 <= wy < 28:
                    c.p(wx, wy, (238, 252, 240, a))
                    if edge_fade > 0.6 and wy + 1 < 28:
                        c.p(wx, wy + 1, (206, 240, 214, int(a * 0.45)))
        # 3 small crisp leaves tumbling softly along the gust
        for l_idx, (ox, oy, col) in enumerate([(14, 7, "N3"), (34, 17, "N2"), (50, 9, "G2")]):
            lx = (ox + f * 5) % 56 + 4
            ly = int(round(oy + math.sin((f + l_idx * 1.8) * 1.05) * 3.2))
            if f % 2 == 0:
                c.rect(lx, ly, 3, 2, "N0")
                c.rect(lx, ly, 2, 1, col)
                c.p(lx + 2, ly + 1, col)
            else:
                c.rect(lx, ly, 2, 3, "N0")
                c.rect(lx, ly + 1, 2, 1, col)
                c.p(lx + 1, ly, col)
        c.save(IMG_DIR / f"brisavento-default-{f:03d}.png")

    # C. Wind-responsive berry bush (FolhaVento: arbusto_vento, 24x18, 4 frames — frame 0 is calm rest!)
    for f in range(4):
        c = PixCanvas(24, 18)
        sway = [0, 1, 2, 1][f]
        c.ellipse(12, 15, 9, 2.5, "N0")
        for dx, dy, rx, ry in [(0, 0, 8, 5.5), (-5, 2, 5, 4), (5, 2, 5, 4), (0, -3, 5.5, 4)]:
            c.ellipse(12 + dx + (sway if dy <= 0 else 0), 11 + dy, rx + 1, ry + 1, "N0")
        for dx, dy, rx, ry in [(0, 0, 7.5, 5), (-5, 2, 4.5, 3.5), (5, 2, 4.5, 3.5), (0, -3, 5, 3.5)]:
            c.ellipse(12 + dx + (sway if dy <= 0 else 0), 11 + dy, rx, ry, "N1")
        c.ellipse(11 + sway, 8, 5.5, 3.5, "N2")
        c.ellipse(9 + sway, 7, 3, 2, "N3")
        for bx, by in [(8, 10), (14, 9), (11, 13), (16, 12)]:
            c.p(bx + sway, by, "R1"); c.p(bx + sway, by - 1, "R2")
        if f == 2:
            # Tiny rustling leaf glint detaching right during peak gust!
            c.rect(20, 6, 2, 1, "N3")
        c.save(IMG_DIR / f"folhavento-arbusto_vento-{f:03d}.png")

    # D. Wind-responsive leafy hero tree canopy (FolhaVento: copa_vento, 48x48, 4 frames — frame 0 is calm rest!)
    for f in range(4):
        c = PixCanvas(48, 48)
        sw = [0, 1, 2, 1][f]
        c.ellipse(24, 43, 14, 3.5, "N0")
        c.rect(20, 32, 8, 12, "C0"); c.rect(21, 32, 6, 11, "C1"); c.rect(21, 32, 3, 10, "C2")
        lobes = [(0, 0, 16, 13), (-10, 4, 10, 9), (10, 4, 10, 9), (-6, -7, 10, 8), (6, -7, 10, 8)]
        for dx, dy, rx, ry in lobes:
            c.ellipse(24 + dx + sw, 21 + dy, rx + 1.5, ry + 1.5, "N0")
        for dx, dy, rx, ry in lobes:
            c.ellipse(24 + dx + sw, 21 + dy, rx, ry, "N1")
        for dx, dy, rx, ry in lobes:
            c.ellipse(23 + dx + sw, 19 + dy, int(rx * 0.78), int(ry * 0.72), "N2")
        c.ellipse(18 + sw, 13, 6, 4.5, "N3"); c.ellipse(28 + sw, 12, 5, 3.5, "N3")
        for lx, ly in [(12 + sw, 18), (30 + sw, 16), (22 + sw, 10), (16 + sw, 25)]:
            c.rect(lx, ly, 2, 1, "N3")
        if f in (1, 2):
            c.rect(41 + f, 16 + f * 3, 2, 1, "N3")
            c.rect(39 + f, 26 + f * 2, 2, 1, "G2")
        c.save(IMG_DIR / f"folhavento-copa_vento-{f:03d}.png")

    # E. Flying monarch-gold butterfly (Borboleta: 16x16, 4 looping frames)
    for f in range(4):
        c = PixCanvas(16, 16)
        by = 7 + [0, -2, -1, 1][f]
        wing_w = [4, 2, 4, 3][f]
        wing_h = [3, 4, 3, 2][f]
        c.ellipse(8 - wing_w, by - 1, wing_w, wing_h, "G0")
        c.ellipse(8 + wing_w, by - 1, wing_w, wing_h, "G0")
        c.ellipse(8 - wing_w, by - 1, max(1, wing_w - 1), max(1, wing_h - 1), "G2")
        c.ellipse(8 + wing_w, by - 1, max(1, wing_w - 1), max(1, wing_h - 1), "G2")
        c.p(8 - wing_w, by - 2, "G3"); c.p(8 + wing_w, by - 2, "G3")
        c.rect(7, by - 1, 2, 4, "C0")
        c.save(IMG_DIR / f"borboleta-default-{f:03d}.png")

    # F. Sparkling river water ripples (36x48, 4 frames)
    for f in range(4):
        c = PixCanvas(36, 48)
        for idx, (rx, ry0, rw) in enumerate([(6, 4, 12), (16, 18, 10), (8, 30, 14), (18, 42, 9)]):
            ry = (ry0 + f * 3) % 46 + 1
            c.rect(rx, ry, rw, 2, (169, 228, 247, 200))
            c.rect(rx + 2, ry, max(2, rw - 4), 1, (255, 255, 255, 220))
        c.save(IMG_DIR / f"ambientebosque-agua_brilho-{f:03d}.png")

    # G. Pulsing fireflies (24x24, 6 frames)
    for f in range(6):
        c = PixCanvas(24, 24)
        for idx, (bx, by) in enumerate([(7, 9), (17, 15), (12, 6)]):
            phase = (f + idx * 2) % 6
            fx = bx + [0, 1, 1, 0, -1, -1][phase]
            fy = by + [0, -1, -2, -1, 0, 1][phase]
            bright = phase in (1, 2, 3)
            if bright:
                c.ellipse(fx, fy, 2.2, 2.2, (255, 224, 138, 150))
                c.p(fx, fy, "G3")
            else:
                c.p(fx, fy, (255, 224, 138, 180))
        c.save(IMG_DIR / f"ambientebosque-vagalume-{f:03d}.png")

    # H. Falling white sanctuary petals (48x48, 6 frames)
    for f in range(6):
        c = PixCanvas(48, 48)
        for idx, (px0, py0) in enumerate([(8, 4), (24, 16), (38, 8), (16, 32), (34, 28)]):
            py = (py0 + f * 8) % 46 + 1
            px = int(round((px0 + math.sin((f + idx) * 1.0) * 4.5))) % 45 + 1
            c.rect(px, py, 2, 2, (255, 255, 255, 215))
            c.p(px + 2, py + 1, (194, 248, 244, 190))
        c.save(IMG_DIR / f"ambientebosque-petalas-{f:03d}.png")


def main() -> None:
    # 1. Menu Backdrop (480x270)
    draw_menu_backdrop().save(IMG_DIR / "fundomenu-default-000.png")

    # 2. BotaoUI animations
    menu_btns = [
        ("jogar", "NOVO JOGO", (68, 158, 92), (126, 214, 134), (36, 94, 54)),
        ("continuar", "CONTINUAR", (58, 136, 186), (126, 198, 236), (32, 78, 118)),
        ("controles", "CONTROLES", (166, 116, 52), (226, 182, 108), (104, 66, 26)),
        ("salvar", "SALVAR JOGO", (196, 146, 44), (248, 212, 118), (126, 86, 20)),
        ("menu", "IR AO MENU", (118, 82, 152), (174, 138, 208), (68, 44, 96)),
    ]
    for anim, label, base, hi, dark in menu_btns:
        draw_stone_menu_button(label, base, hi, dark).save(IMG_DIR / f"botaoui-{anim}-000.png")
        draw_stone_menu_button(label, hi, (255, 249, 212), base).save(IMG_DIR / f"botaoui-{anim}-001.png")

    # Sound button: Frame 0 = SOM: LIGADO (emerald), Frame 1 = SOM: MUDO (muted crimson-slate)
    draw_stone_menu_button("SOM: LIGADO", (62, 152, 134), (118, 218, 202), (32, 92, 82)).save(IMG_DIR / "botaoui-som-000.png")
    draw_stone_menu_button("SOM: MUDO", (134, 74, 78), (186, 122, 124), (78, 38, 44)).save(IMG_DIR / "botaoui-som-001.png")

    # Top-right Gear & Close buttons (24x24)
    for kind in ("config", "fechar"):
        for f in (0, 1):
            draw_icon_button(kind, pressed=bool(f)).save(IMG_DIR / f"botaoui-{kind}-{f:03d}.png")

    # 3. Config & Controls overlay + [F] Interact Prompt + Living Environment Animations
    draw_config_panels()
    draw_interact_prompt()
    draw_ambient_sprites()
    print("ART_MENU_AMBIENT_OK")


if __name__ == "__main__":
    main()
