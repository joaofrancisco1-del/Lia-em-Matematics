#!/usr/bin/env python3
"""
Staged Construct 3 Free-Edition Folder Project Generator for:
  Lia em Matematics — Missão 1: A Espada Unitária

Supports --stage 1|2|3|4|5 following GDD Section 10:
  Stage 1: Mapa em blocos e movimento (Bosque + 8Direction + Shift run + Scroll To)
  Stage 2: Falas, gatilhos, dash (ponte) e escudo (Pedra-Pulsar)
  Stage 3: Painel compartilhado de dados e Portão das Contas (4 runas)
  Stage 4: Espada Unitária, Batalha com Tobias e layout Historia (prólogo/final)
  Stage 5: Arte pixel-art final + áudio registrado (preserva imagens existentes)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent / "lia-em-matematics"

# Deterministic SID / UID / ImageSpriteId allocators so diffs stay clean
_sid_counter = 500000000000000
_img_id_counter = 1000


def next_sid() -> int:
    global _sid_counter
    _sid_counter += 137
    return _sid_counter


def next_img_id() -> int:
    global _img_id_counter
    _img_id_counter += 1
    return _img_id_counter


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent="\t", ensure_ascii=False) + "\n", encoding="utf-8")


def ensure_placeholder_png(path: Path, w: int, h: int, rgba: tuple[int, int, int, int], label: str, overwrite: bool) -> None:
    if path.exists() and not overwrite:
        with Image.open(path) as im:
            if im.size == (w, h):
                return
    path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGBA", (w, h), rgba)
    dr = ImageDraw.Draw(im)
    if rgba[3] > 0:
        border = (max(0, rgba[0] - 45), max(0, rgba[1] - 45), max(0, rgba[2] - 45), 255)
        dr.rectangle([0, 0, w - 1, h - 1], outline=border)
        if w >= 20 and h >= 16 and label:
            dr.text((2, 2), label[: max(2, (w - 4) // 6)], fill=(255, 255, 255, 255))
    im.save(path, format="PNG")


def make_sprite_ot(
    name: str,
    animations: list[dict[str, Any]],
    *,
    is_global: bool = False,
    inst_vars: list[dict[str, Any]] | None = None,
    behaviors: list[tuple[str, str]] | None = None,
    use_collision_poly: bool = True,
    overwrite_placeholders: bool = False,
) -> dict[str, Any]:
    iv_list = []
    for iv in inst_vars or []:
        iv_list.append(
            {
                "name": iv["name"],
                "type": iv["type"],
                "initialValue": iv["initialValue"],
                "desc": iv.get("desc", ""),
                "show": True,
                "sid": next_sid(),
            }
        )
    bt_list = []
    for bid, bname in behaviors or []:
        bt_list.append({"behaviorId": bid, "name": bname, "sid": next_sid()})

    anim_items = []
    for anim in animations:
        aname = anim["name"]
        w = anim["w"]
        h = anim["h"]
        ox = anim.get("ox", 0.5)
        oy = anim.get("oy", 0.5)
        frames_spec = anim.get("frames", [1])
        color = anim.get("color", (120, 180, 120, 255))
        frames_json = []
        for idx, dur in enumerate(frames_spec):
            fname = f"{name.lower()}-{aname.lower()}-{idx:03d}.png"
            ensure_placeholder_png(ROOT / "images" / fname, w, h, color, f"{name[:4]}{idx}", overwrite_placeholders)
            frames_json.append(
                {
                    "width": w,
                    "height": h,
                    "originX": ox,
                    "originY": oy,
                    "originalSource": "",
                    "exportFormat": "lossless",
                    "exportQuality": 0.8,
                    "fileType": "image/png",
                    "imageSpriteId": next_img_id(),
                    "useCollisionPoly": use_collision_poly,
                    "duration": dur,
                    "tag": "",
                }
            )
        anim_items.append(
            {
                "frames": frames_json,
                "sid": next_sid(),
                "name": aname,
                "isLooping": anim.get("loop", False),
                "isPingPong": False,
                "repeatCount": 1,
                "repeatTo": 0,
                "speed": anim.get("speed", 10),
            }
        )

    return {
        "name": name,
        "plugin-id": "Sprite",
        "sid": next_sid(),
        "isGlobal": is_global,
        "editorNewInstanceIsReplica": True,
        "instanceVariables": iv_list,
        "behaviorTypes": bt_list,
        "effectTypes": [],
        "animations": {"items": anim_items, "subfolders": []},
    }


def make_text_ot(name: str) -> dict[str, Any]:
    return {
        "name": name,
        "plugin-id": "Text",
        "sid": next_sid(),
        "isGlobal": False,
        "editorNewInstanceIsReplica": True,
        "instanceVariables": [],
        "behaviorTypes": [],
        "effectTypes": [],
    }


def make_singleglobal_ot(name: str, plugin_id: str, uid: int, properties: dict[str, Any] | None = None) -> dict[str, Any]:
    return {
        "name": name,
        "plugin-id": plugin_id,
        "sid": next_sid(),
        "singleglobal-inst": {
            "type": name,
            "properties": properties or {},
            "uid": uid,
            "sid": next_sid(),
            "tags": "",
        },
    }


def make_json_ot(name: str) -> dict[str, Any]:
    return {
        "name": name,
        "plugin-id": "Json",
        "sid": next_sid(),
        "isGlobal": True,
        "instanceVariables": [],
    }


def sprite_inst(
    uid: int,
    ot_name: str,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    ox: float = 0.5,
    oy: float = 0.5,
    anim: str = "Default",
    frame: int = 0,
    visible: bool = True,
    opacity: float = 1.0,
    collisions: bool = True,
    inst_vars: dict[str, Any] | None = None,
    behaviors: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "type": ot_name,
        "properties": {
            "initially-visible": visible,
            "initial-animation": anim,
            "initial-frame": frame,
            "enable-collisions": collisions,
            "live-preview": False,
        },
        "uid": uid,
        "sid": next_sid(),
        "tags": "",
        "instanceVariables": inst_vars or {},
        "behaviors": behaviors or {},
        "showing": True,
        "locked": False,
        "world": {
            "x": x,
            "y": y,
            "width": w,
            "height": h,
            "originX": ox,
            "originY": oy,
            "color": [1, 1, 1, opacity],
            "z": 0,
            "angle": 0,
        },
    }


def text_inst(
    uid: int,
    ot_name: str,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    *,
    size: int = 10,
    color: list[float] | None = None,
    halign: str = "left",
    valign: str = "top",
    bold: bool = False,
    visible: bool = True,
) -> dict[str, Any]:
    return {
        "type": ot_name,
        "properties": {
            "text": text,
            "enable-bbcode": False,
            "font": "monospace",
            "size": size,
            "line-height": 1,
            "bold": bold,
            "italic": False,
            "color": color or [0.22, 0.13, 0.07, 1],
            "horizontal-alignment": halign,
            "vertical-alignment": valign,
            "wrapping": "word",
            "initially-visible": visible,
            "origin": "top-left",
        },
        "uid": uid,
        "sid": next_sid(),
        "tags": "",
        "instanceVariables": {},
        "behaviors": {},
        "showing": True,
        "locked": False,
        "world": {
            "x": x,
            "y": y,
            "width": w,
            "height": h,
            "originX": 0,
            "originY": 0,
            "color": [1, 1, 1, 1],
            "z": 0,
            "angle": 0,
        },
    }


def make_layer(name: str, instances: list[dict[str, Any]], parallax: float, transparent: bool, bg: list[float]) -> dict[str, Any]:
    return {
        "name": name,
        "overriden": 0,
        "subLayers": [],
        "instances": instances,
        "sid": next_sid(),
        "effectTypes": [],
        "isInitiallyVisible": True,
        "isInitiallyInteractive": True,
        "isHTMLElementsLayer": False,
        "color": [1, 1, 1, 1],
        "backgroundColor": bg,
        "isTransparent": transparent,
        "sampling": "nearest",
        "parallaxX": parallax,
        "parallaxY": parallax,
        "scaleRate": 1,
        "forceOwnTexture": False,
        "renderingMode": "3d",
        "drawOrder": "z-order",
        "useRenderCells": False,
        "blendMode": "normal",
        "zElevation": 0,
        "global": False,
    }


def cond(obj: str, cid: str, params: dict[str, Any] | None = None, beh: str | None = None, inverted: bool = False) -> dict[str, Any]:
    c: dict[str, Any] = {"id": cid, "objectClass": obj, "sid": next_sid()}
    if beh:
        c["behaviorType"] = beh
    if inverted:
        c["isInverted"] = True
    if params:
        c["parameters"] = params
    return c


def act(obj: str, aid: str, params: dict[str, Any] | None = None, beh: str | None = None) -> dict[str, Any]:
    a: dict[str, Any] = {"id": aid, "objectClass": obj, "sid": next_sid()}
    if beh:
        a["behaviorType"] = beh
    if params:
        a["parameters"] = params
    return a


def call_fn(name: str, params: list[str] | None = None) -> dict[str, Any]:
    c: dict[str, Any] = {"callFunction": name, "sid": next_sid()}
    if params:
        c["parameters"] = params
    return c


def ev_block(
    conditions: list[dict[str, Any]],
    actions: list[dict[str, Any]],
    children: list[dict[str, Any]] | None = None,
    *,
    is_or: bool = False,
) -> dict[str, Any]:
    b: dict[str, Any] = {
        "eventType": "block",
        "conditions": conditions,
        "actions": actions,
        "sid": next_sid(),
    }
    if is_or:
        b["isOrBlock"] = True
    if children:
        b["children"] = children
    return b


def fn_block(
    name: str,
    actions: list[dict[str, Any]],
    params: list[tuple[str, str]] | None = None,
    children: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    fb: dict[str, Any] = {
        "eventType": "function-block",
        "conditions": [],
        "actions": actions,
        "sid": next_sid(),
        "functionName": name,
        "functionDescription": "",
        "functionCategory": "",
        "functionReturnType": "none",
        "functionCopyPicked": False,
        "functionIsAsync": False,
        "functionParameters": [
            {"name": pn, "type": pt, "initialValue": "", "comment": "", "sid": next_sid()}
            for pn, pt in (params or [])
        ],
    }
    if children:
        fb["children"] = children
    return fb


def comment(text: str) -> dict[str, Any]:
    return {"eventType": "comment", "text": text}


def include_sheet(name: str) -> dict[str, Any]:
    return {"eventType": "include", "includeSheet": name}


def build_stage(stage: int) -> None:
    overwrite_placeholders = stage < 5
    for d in ["objectTypes", "layouts", "eventSheets", "images", "files", "sounds", "music", "icons"]:
        (ROOT / d).mkdir(parents=True, exist_ok=True)
    # Clean old jsons so stage transitions don't leave stale files
    for sub in ["objectTypes", "layouts", "eventSheets"]:
        for f in (ROOT / sub).glob("*.json"):
            f.unlink()

    # Create app icons if missing
    for sz, iname in [(16, "icon-16.png"), (32, "icon-32.png"), (128, "icon-128.png"), (256, "icon-256.png"), (128, "loading-logo.png")]:
        ensure_placeholder_png(ROOT / "icons" / iname, sz, sz, (111, 231, 221, 255), "1=", overwrite=False)

    # ---------- 1. OBJECT TYPES ----------
    ots: list[dict[str, Any]] = []
    # Single-global plugins
    ots.append(make_singleglobal_ot("Keyboard", "Keyboard", 9001))
    ots.append(make_singleglobal_ot("Mouse", "Mouse", 9002))
    if stage >= 2:
        ots.append(make_singleglobal_ot("AJAX", "AJAX", 9003))
        ots.append(make_json_ot("JSONFalas"))
    if stage >= 3:
        ots.append(make_json_ot("JSONDesafios"))
    if stage >= 5:
        ots.append(
            make_singleglobal_ot(
                "Audio",
                "Audio",
                9004,
                properties={
                    "timescale-audio": "off",
                    "save-load": "all",
                    "play-in-background": False,
                    "latency-hint": "interactive",
                    "enable-multiple-tags": True,
                    "panning-model": "hrtf",
                    "distance-model": "inverse",
                    "listener-z-height": 600,
                    "reference-distance": 600,
                    "maximum-distance": 10000,
                    "roll-off-factor": 1,
                },
            )
        )

    # Global Jogo state carrier (GDD Section 9 + Menu/Pause/Mute flags)
    ots.append(
        make_sprite_ot(
            "Jogo",
            [{"name": "Default", "w": 16, "h": 16, "color": (255, 224, 138, 0)}],
            is_global=True,
            inst_vars=[
                {"name": "etapa", "type": "number", "initialValue": 0 if stage >= 4 else 1},
                {"name": "vidaLia", "type": "number", "initialValue": 20},
                {"name": "vidaTobias", "type": "number", "initialValue": 20},
                {"name": "turno", "type": "number", "initialValue": 0},
                {"name": "fala", "type": "string", "initialValue": ""},
                {"name": "indiceFala", "type": "number", "initialValue": 0},
                {"name": "emFala", "type": "number", "initialValue": 0},
                {"name": "temEspada", "type": "number", "initialValue": 0},
                {"name": "painelAtivo", "type": "number", "initialValue": 0},
                {"name": "dadoA", "type": "number", "initialValue": 3},
                {"name": "dadoB", "type": "number", "initialValue": 5},
                {"name": "alvo", "type": "number", "initialValue": 8},
                {"name": "op", "type": "string", "initialValue": ""},
                {"name": "ajuste", "type": "number", "initialValue": 0},
                {"name": "resultado", "type": "number", "initialValue": 0},
                {"name": "runaAtual", "type": "number", "initialValue": 0},
                {"name": "dadosProntos", "type": "number", "initialValue": 0},
                {"name": "chaveDesafio", "type": "string", "initialValue": "R1"},
                {"name": "falaFim", "type": "number", "initialValue": 0},
                {"name": "confirmou", "type": "number", "initialValue": 0},
                {"name": "menuAberto", "type": "number", "initialValue": 0},
                {"name": "mudo", "type": "number", "initialValue": 0},
            ],
            overwrite_placeholders=overwrite_placeholders,
        )
    )

    # Bosque map zones (7 frames of 480x270 streamed dynamically across 2 active chunk slots!)
    ots.append(
        make_sprite_ot(
            "ZonaBosque",
            [{"name": "Zonas", "w": 480, "h": 270, "ox": 0.0, "oy": 0.0, "frames": [1, 1, 1, 1, 1, 1, 1], "speed": 0, "color": (124, 179, 66, 255)}],
            inst_vars=[{"name": "slot", "type": "number", "initialValue": 0}],
            overwrite_placeholders=overwrite_placeholders,
        )
    )
    ots.append(
        make_sprite_ot(
            "SolidoBosque",
            [{"name": "Default", "w": 16, "h": 16, "ox": 0.0, "oy": 0.0, "color": (45, 88, 38, 255)}],
            behaviors=[("solid", "Solid")],
            use_collision_poly=False,
            overwrite_placeholders=overwrite_placeholders,
        )
    )

    # Lia physical hitbox (14x10 feet) + LiaMapa 24x32 visual animations
    ots.append(
        make_sprite_ot(
            "Lia",
            [{"name": "Default", "w": 14, "h": 10, "ox": 0.5, "oy": 1.0, "color": (60, 180, 175, 255)}],
            inst_vars=[
                {"name": "dir", "type": "string", "initialValue": "frente"},
                {"name": "correndo", "type": "number", "initialValue": 0},
                {"name": "escudo", "type": "number", "initialValue": 0},
                {"name": "dashTimer", "type": "number", "initialValue": 0},
                {"name": "recargaDash", "type": "number", "initialValue": 0},
                {"name": "dashDX", "type": "number", "initialValue": 1},
                {"name": "dashDY", "type": "number", "initialValue": 0},
            ],
            behaviors=[
                ("EightDir", "8Direction"),
                ("bound", "BoundToLayout"),
                ("scrollto", "ScrollTo"),
                ("Flash", "Flash"),
                ("Timer", "Timer"),
            ],
            use_collision_poly=False,
            overwrite_placeholders=overwrite_placeholders,
        )
    )

    lia_anims: list[dict[str, Any]] = []
    for suffix in ("", "_esp"):
        c_base = (58, 154, 148, 255) if not suffix else (221, 164, 49, 255)
        for d in ("frente", "costas", "lado"):
            lia_anims.append({"name": f"parada_{d}{suffix}", "w": 24, "h": 32, "ox": 0.5, "oy": 1.0, "frames": [1, 1], "speed": 4, "loop": True, "color": c_base})
            lia_anims.append({"name": f"andar_{d}{suffix}", "w": 24, "h": 32, "ox": 0.5, "oy": 1.0, "frames": [1, 1, 1, 1], "speed": 9, "loop": True, "color": c_base})
            lia_anims.append({"name": f"correr_{d}{suffix}", "w": 24, "h": 32, "ox": 0.5, "oy": 1.0, "frames": [1, 1, 1, 1], "speed": 13, "loop": True, "color": (232, 106, 88, 255)})
            lia_anims.append({"name": f"dash_{d}{suffix}", "w": 24, "h": 32, "ox": 0.5, "oy": 1.0, "frames": [1, 1], "speed": 16, "loop": False, "color": (111, 231, 221, 255)})
            lia_anims.append({"name": f"escudo_{d}{suffix}", "w": 24, "h": 32, "ox": 0.5, "oy": 1.0, "frames": [1, 1], "speed": 6, "loop": True, "color": (111, 231, 221, 255)})
    ots.append(make_sprite_ot("LiaMapa", lia_anims, overwrite_placeholders=overwrite_placeholders))

    # Stage 2+ Objects: NPCs, Triggers, Dash River, Pulsar Stone, Dialogue HUD
    if stage >= 2:
        ots.append(
            make_sprite_ot(
                "Arquimedes",
                [{"name": "parado", "w": 24, "h": 32, "ox": 0.5, "oy": 1.0, "frames": [1, 1], "speed": 3, "loop": True, "color": (200, 161, 101, 255)}],
                behaviors=[("solid", "Solid")],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "BloqueioZona1",
                [{"name": "Default", "w": 16, "h": 140, "ox": 0.0, "oy": 0.0, "color": (200, 80, 80, 255)}],
                behaviors=[("solid", "Solid")],
                use_collision_poly=False,
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "SolidoVaoPonte",
                [{"name": "Default", "w": 48, "h": 140, "ox": 0.0, "oy": 0.0, "color": (79, 163, 209, 255)}],
                behaviors=[("solid", "Solid")],
                use_collision_poly=False,
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "AguaRiacho",
                [{"name": "Default", "w": 48, "h": 270, "ox": 0.0, "oy": 0.0, "color": (79, 163, 209, 255)}],
                use_collision_poly=False,
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "Gatilho",
                [{"name": "Default", "w": 32, "h": 100, "ox": 0.5, "oy": 0.5, "color": (255, 224, 138, 255)}],
                inst_vars=[
                    {"name": "id", "type": "string", "initialValue": ""},
                    {"name": "ativo", "type": "number", "initialValue": 1},
                    {"name": "auto", "type": "number", "initialValue": 1},
                ],
                use_collision_poly=False,
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "PromptInteragir",
                [{"name": "Default", "w": 24, "h": 22, "ox": 0.5, "oy": 1.0, "frames": [1, 1], "speed": 4, "loop": True, "color": (255, 224, 138, 255)}],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "AmbienteBosque",
                [
                    {"name": "fumaca", "w": 24, "h": 44, "ox": 0.5, "oy": 1.0, "frames": [1, 1, 1, 1, 1, 1, 1, 1], "speed": 4, "loop": True, "color": (220, 220, 230, 180)},
                    {"name": "agua_brilho", "w": 36, "h": 48, "ox": 0.5, "oy": 0.5, "frames": [1, 1, 1, 1], "speed": 4, "loop": True, "color": (169, 228, 247, 220)},
                    {"name": "vagalume", "w": 24, "h": 24, "ox": 0.5, "oy": 0.5, "frames": [1, 1, 1, 1, 1, 1], "speed": 4, "loop": True, "color": (255, 224, 138, 220)},
                    {"name": "petalas", "w": 48, "h": 48, "ox": 0.5, "oy": 0.5, "frames": [1, 1, 1, 1, 1, 1], "speed": 4, "loop": True, "color": (255, 255, 255, 220)},
                ],
                behaviors=[("Sin", "Sine")],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "FolhaVento",
                [
                    {"name": "arbusto_vento", "w": 24, "h": 18, "ox": 0.5, "oy": 1.0, "frames": [1, 1, 1, 1], "speed": 0, "loop": True, "color": (92, 154, 54, 255)},
                    {"name": "copa_vento", "w": 48, "h": 48, "ox": 0.5, "oy": 1.0, "frames": [1, 1, 1, 1], "speed": 0, "loop": True, "color": (72, 136, 48, 255)},
                ],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "BrisaVento",
                [{"name": "Default", "w": 64, "h": 28, "ox": 0.5, "oy": 0.5, "frames": [1, 1, 1, 1, 1, 1], "speed": 7, "loop": True, "color": (235, 248, 220, 140)}],
                behaviors=[("Bullet", "Bullet"), ("Sin", "Sine"), ("Fade", "Fade")],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "Borboleta",
                [{"name": "Default", "w": 16, "h": 16, "ox": 0.5, "oy": 0.5, "frames": [1, 1, 1, 1], "speed": 8, "loop": True, "color": (245, 199, 88, 255)}],
                behaviors=[("Bullet", "Bullet"), ("Sin", "Sine"), ("Fade", "Fade")],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "Obelisco",
                [{"name": "Default", "w": 32, "h": 48, "ox": 0.5, "oy": 1.0, "frames": [1, 1], "speed": 4, "loop": True, "color": (158, 158, 142, 255)}],
                behaviors=[("solid", "Solid")],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "AnelPulsar",
                [{"name": "Default", "w": 24, "h": 24, "ox": 0.5, "oy": 0.5, "frames": [1, 1], "speed": 8, "loop": True, "color": (111, 231, 221, 255)}],
                inst_vars=[{"name": "refletido", "type": "number", "initialValue": 0}],
                behaviors=[("Bullet", "Bullet")],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "CortinaLuz",
                [{"name": "Default", "w": 16, "h": 130, "ox": 0.5, "oy": 0.5, "frames": [1, 1], "speed": 6, "loop": True, "color": (111, 231, 221, 200)}],
                behaviors=[("solid", "Solid")],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "EfeitoMagia",
                [
                    {"name": "escudo", "w": 32, "h": 32, "ox": 0.5, "oy": 0.5, "frames": [1, 1], "speed": 8, "loop": True, "color": (111, 231, 221, 190)},
                    {"name": "respingo", "w": 32, "h": 32, "ox": 0.5, "oy": 0.5, "frames": [1, 1], "speed": 10, "loop": False, "color": (169, 228, 247, 220)},
                ],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        # Dialogue HUD
        ots.append(
            make_sprite_ot(
                "CaixaFala",
                [{"name": "Default", "w": 460, "h": 76, "ox": 0.0, "oy": 0.0, "color": (141, 90, 43, 255)}],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        portrait_specs = [
            ("lia_neutra", (216, 137, 88, 255)),
            ("lia_surpresa", (232, 145, 95, 255)),
            ("lia_preocupada", (196, 120, 78, 255)),
            ("lia_determinada", (221, 164, 49, 255)),
            ("lia_feliz", (245, 190, 120, 255)),
            ("arq_neutro", (210, 215, 225, 255)),
            ("arq_preocupado", (180, 185, 200, 255)),
            ("arq_feliz", (240, 225, 185, 255)),
            ("tobias_ataque", (126, 87, 181, 255)),
            ("tobias_curado", (111, 231, 221, 255)),
            ("placa", (200, 161, 101, 255)),
        ]
        ots.append(
            make_sprite_ot(
                "Retrato",
                [{"name": pn, "w": 96, "h": 96, "ox": 0.0, "oy": 0.0, "color": pc} for pn, pc in portrait_specs],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(make_text_ot("TextoNome"))
        ots.append(make_text_ot("TextoFala"))

    # Stage 3+ Objects: Portão das Contas + Shared Dice & Math Panel
    if stage >= 3:
        ots.append(
            make_sprite_ot(
                "Portao",
                [{"name": "Default", "w": 32, "h": 130, "ox": 0.5, "oy": 0.5, "color": (110, 112, 104, 255)}],
                behaviors=[("solid", "Solid"), ("Tween", "Tween")],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "RunaPortao",
                [{"name": "Default", "w": 16, "h": 16, "ox": 0.5, "oy": 0.5, "frames": [1, 1], "speed": 0, "color": (59, 42, 90, 255)}],
                inst_vars=[{"name": "idx", "type": "number", "initialValue": 0}],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "AltarDados",
                [{"name": "Default", "w": 32, "h": 24, "ox": 0.5, "oy": 0.5, "color": (200, 161, 101, 255)}],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "PainelFundo",
                [{"name": "Default", "w": 480, "h": 80, "ox": 0.0, "oy": 0.0, "color": (99, 59, 27, 255)}],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "Dado",
                [
                    {"name": "faces", "w": 32, "h": 32, "ox": 0.5, "oy": 0.5, "frames": [1, 1, 1, 1, 1, 1], "speed": 0, "color": (245, 228, 195, 255)},
                    {"name": "rolando", "w": 32, "h": 32, "ox": 0.5, "oy": 0.5, "frames": [1, 1, 1, 1], "speed": 14, "loop": True, "color": (226, 194, 135, 255)},
                ],
                inst_vars=[{"name": "slot", "type": "number", "initialValue": 1}],
                behaviors=[("Tween", "Tween")],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        btn_anims = [
            ("mais", 32, 32, (76, 175, 80, 255)),
            ("menos", 32, 32, (232, 106, 88, 255)),
            ("vezes", 32, 32, (79, 163, 209, 255)),
            ("div", 32, 32, (156, 106, 205, 255)),
            ("div_off", 32, 32, (130, 130, 130, 255)),
            ("mais1", 32, 32, (227, 174, 63, 255)),
            ("menos1", 32, 32, (227, 174, 63, 255)),
            ("confirmar", 64, 32, (85, 160, 65, 255)),
        ]
        ots.append(
            make_sprite_ot(
                "BotaoOp",
                [{"name": bn, "w": bw, "h": bh, "ox": 0.5, "oy": 0.5, "frames": [1, 1], "speed": 0, "color": bc} for bn, bw, bh, bc in btn_anims],
                inst_vars=[
                    {"name": "tipo", "type": "string", "initialValue": "op"},
                    {"name": "valor", "type": "string", "initialValue": "+"},
                    {"name": "habilitado", "type": "number", "initialValue": 1},
                ],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(make_text_ot("TextoAlvo"))
        ots.append(make_text_ot("TextoConta"))

    # Stage 4+ Objects: Espada Unitária, Tobias, Batalha & Historia
    if stage >= 4:
        ots.append(
            make_sprite_ot(
                "EspadaItem",
                [
                    {"name": "item", "w": 16, "h": 32, "ox": 0.5, "oy": 0.5, "frames": [1, 1], "speed": 4, "loop": True, "color": (255, 224, 138, 255)},
                    {"name": "cena", "w": 32, "h": 64, "ox": 0.5, "oy": 0.5, "frames": [1, 1], "speed": 4, "loop": True, "color": (255, 224, 138, 255)},
                ],
                behaviors=[("Tween", "Tween")],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "CenaEspada",
                [{"name": "Default", "w": 480, "h": 270, "ox": 0.0, "oy": 0.0, "color": (255, 224, 138, 255)}],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "TobiasMapa",
                [
                    {"name": "parado", "w": 48, "h": 48, "ox": 0.5, "oy": 1.0, "frames": [1, 1], "speed": 3, "loop": True, "color": (158, 158, 142, 255)},
                    {"name": "ataque", "w": 48, "h": 48, "ox": 0.5, "oy": 1.0, "frames": [1, 1], "speed": 6, "loop": True, "color": (126, 87, 181, 255)},
                ],
                behaviors=[("solid", "Solid")],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "FundoBatalha",
                [{"name": "Default", "w": 480, "h": 270, "ox": 0.0, "oy": 0.0, "color": (217, 101, 72, 255)}],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "LiaBatalha",
                [
                    {"name": "parada", "w": 64, "h": 96, "ox": 0.5, "oy": 1.0, "frames": [1, 1], "speed": 4, "loop": True, "color": (58, 154, 148, 255)},
                    {"name": "ataque", "w": 64, "h": 96, "ox": 0.5, "oy": 1.0, "frames": [1, 1, 1, 1], "speed": 12, "loop": False, "color": (255, 224, 138, 255)},
                    {"name": "defesa", "w": 64, "h": 96, "ox": 0.5, "oy": 1.0, "frames": [1, 1], "speed": 6, "loop": True, "color": (111, 231, 221, 255)},
                    {"name": "dano", "w": 64, "h": 96, "ox": 0.5, "oy": 1.0, "frames": [1, 1], "speed": 8, "loop": False, "color": (232, 106, 88, 255)},
                    {"name": "vitoria", "w": 64, "h": 96, "ox": 0.5, "oy": 1.0, "frames": [1, 1], "speed": 5, "loop": True, "color": (245, 199, 88, 255)},
                ],
                behaviors=[("Flash", "Flash"), ("Tween", "Tween")],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "TobiasBatalha",
                [
                    {"name": "parado", "w": 96, "h": 96, "ox": 0.5, "oy": 0.5, "frames": [1, 1], "speed": 4, "loop": True, "color": (158, 158, 142, 255)},
                    {"name": "ataque", "w": 96, "h": 96, "ox": 0.5, "oy": 0.5, "frames": [1, 1, 1], "speed": 8, "loop": False, "color": (126, 87, 181, 255)},
                    {"name": "dano", "w": 96, "h": 96, "ox": 0.5, "oy": 0.5, "frames": [1, 1], "speed": 8, "loop": False, "color": (199, 201, 188, 255)},
                    {"name": "curado", "w": 96, "h": 96, "ox": 0.5, "oy": 0.5, "frames": [1, 1], "speed": 4, "loop": True, "color": (111, 231, 221, 255)},
                ],
                behaviors=[("Flash", "Flash"), ("Tween", "Tween")],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "BarraVidaFundo",
                [{"name": "Default", "w": 116, "h": 18, "ox": 0.0, "oy": 0.0, "color": (59, 32, 16, 255)}],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "BarraVidaLia",
                [{"name": "Default", "w": 100, "h": 10, "ox": 0.0, "oy": 0.0, "color": (124, 179, 66, 255)}],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "BarraVidaTobias",
                [{"name": "Default", "w": 100, "h": 10, "ox": 0.0, "oy": 0.0, "color": (126, 87, 181, 255)}],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "EmblemaAlvo",
                [{"name": "Default", "w": 76, "h": 34, "ox": 0.5, "oy": 0.5, "color": (59, 42, 90, 255)}],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(make_text_ot("TextoVidaTobias"))
        ots.append(make_text_ot("TextoVidaLia"))
        ots.append(
            make_sprite_ot(
                "QuadroHistoria",
                [
                    {"name": "prologo", "w": 480, "h": 270, "ox": 0.0, "oy": 0.0, "frames": [1, 1, 1], "speed": 0, "color": (38, 30, 62, 255)},
                    {"name": "final", "w": 480, "h": 270, "ox": 0.0, "oy": 0.0, "frames": [1, 1, 1, 1], "speed": 0, "color": (217, 101, 72, 255)},
                ],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "CortinaFade",
                [{"name": "Default", "w": 480, "h": 270, "ox": 0.0, "oy": 0.0, "color": (20, 12, 28, 255)}],
                behaviors=[("Tween", "Tween")],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        # Menu Inicial + Pause / Config / Controls / Save UI
        ots.append(
            make_sprite_ot(
                "FundoMenu",
                [{"name": "Default", "w": 480, "h": 270, "ox": 0.0, "oy": 0.0, "color": (88, 164, 206, 255)}],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ui_btn_specs = [
            ("jogar", 128, 24, (68, 158, 92, 255)),
            ("continuar", 128, 24, (58, 136, 186, 255)),
            ("controles", 128, 24, (166, 116, 52, 255)),
            ("som", 128, 24, (62, 152, 134, 255)),
            ("salvar", 128, 24, (196, 146, 44, 255)),
            ("menu", 128, 24, (118, 82, 152, 255)),
            ("config", 24, 24, (138, 92, 46, 255)),
            ("fechar", 24, 24, (204, 72, 62, 255)),
        ]
        ots.append(
            make_sprite_ot(
                "BotaoUI",
                [{"name": un, "w": uw, "h": uh, "ox": 0.5, "oy": 0.5, "frames": [1, 1], "speed": 0, "color": uc} for un, uw, uh, uc in ui_btn_specs],
                inst_vars=[
                    {"name": "acao", "type": "string", "initialValue": "config"},
                    {"name": "grupo", "type": "string", "initialValue": "topo"},
                ],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(
            make_sprite_ot(
                "PainelConfig",
                [{"name": "Default", "w": 260, "h": 184, "ox": 0.5, "oy": 0.5, "frames": [1, 1], "speed": 0, "color": (141, 90, 43, 255)}],
                overwrite_placeholders=overwrite_placeholders,
            )
        )
        ots.append(make_text_ot("TextoAviso"))

    for ot in ots:
        write_json(ROOT / "objectTypes" / f"{ot['name']}.json", ot)

    # ---------- 2. HELPER FOR SHARED HUD INSTANCES ----------
    def build_dialogue_hud(uid_start: int) -> tuple[list[dict[str, Any]], int]:
        u = uid_start
        insts: list[dict[str, Any]] = []
        if stage >= 2:
            # CaixaFala collisions=True so clicking anywhere on the dialogue box advances text cleanly!
            insts.append(sprite_inst(u, "CaixaFala", 10, 188, 460, 76, ox=0, oy=0, visible=False, collisions=True)); u += 1
            insts.append(sprite_inst(u, "Retrato", 18, 194, 64, 64, ox=0, oy=0, anim="lia_neutra", visible=False, collisions=False)); u += 1
            insts.append(text_inst(u, "TextoNome", 88, 192, 372, 15, "Lia", size=8, bold=True, color=[0.42, 0.22, 0.10, 1], visible=False)); u += 1
            insts.append(text_inst(u, "TextoFala", 88, 207, 372, 52, "", size=7, color=[0.20, 0.12, 0.07, 1], visible=False)); u += 1
        return insts, u

    def build_dice_panel_hud(uid_start: int, show_target_at_top: bool = False) -> tuple[list[dict[str, Any]], int]:
        u = uid_start
        insts: list[dict[str, Any]] = []
        if stage >= 3:
            insts.append(sprite_inst(u, "PainelFundo", 0, 190, 480, 80, ox=0, oy=0, visible=False, collisions=False)); u += 1
            insts.append(sprite_inst(u, "Dado", 34, 232, 32, 32, anim="faces", frame=2, visible=False, collisions=False, inst_vars={"slot": 1})); u += 1
            insts.append(sprite_inst(u, "Dado", 74, 232, 32, 32, anim="faces", frame=4, visible=False, collisions=False, inst_vars={"slot": 2})); u += 1
            insts.append(text_inst(u, "TextoConta", 108, 196, 260, 18, "3 + 5 = 8", size=9, bold=True, color=[0.24, 0.13, 0.06, 1], halign="center", visible=False)); u += 1
            if show_target_at_top:
                insts.append(sprite_inst(u, "EmblemaAlvo", 350, 30, 76, 34, visible=True, collisions=False)); u += 1
                insts.append(text_inst(u, "TextoAlvo", 312, 18, 76, 26, "7", size=14, bold=True, color=[1.0, 0.88, 0.54, 1], halign="center", valign="center", visible=True)); u += 1
            else:
                insts.append(text_inst(u, "TextoAlvo", 14, 196, 86, 18, "Alvo: 8", size=8, bold=True, color=[0.43, 0.90, 0.87, 1], halign="center", visible=False)); u += 1
            # Buttons: + - x / (+1 -1 when temEspada) and Confirmar
            ops = [
                ("mais", "op", "+", 132, 236, 32, 32),
                ("menos", "op", "-", 170, 236, 32, 32),
                ("vezes", "op", "*", 208, 236, 32, 32),
                ("div", "op", "/", 246, 236, 32, 32),
                ("mais1", "espada", "+1", 294, 236, 32, 32),
                ("menos1", "espada", "-1", 332, 236, 32, 32),
                ("confirmar", "confirmar", "ok", 418, 236, 64, 32),
            ]
            for aname, tipo, val, bx, by, bw, bh in ops:
                insts.append(
                    sprite_inst(
                        u, "BotaoOp", bx, by, bw, bh, anim=aname, frame=0, visible=False, collisions=True,
                        inst_vars={"tipo": tipo, "valor": val, "habilitado": 1}
                    )
                ); u += 1
        return insts, u

    def build_config_hud(uid_start: int) -> tuple[list[dict[str, Any]], int]:
        """Gear button top-right + Pause/Options & Illustrated Controls overlay + Save feedback text."""
        u = uid_start
        insts: list[dict[str, Any]] = []
        if stage >= 4:
            # Top-right Gear icon button (always visible at opacity 100)
            insts.append(
                sprite_inst(
                    u, "BotaoUI", 462, 16, 24, 24, anim="config", frame=0, opacity=1.0, collisions=True,
                    inst_vars={"acao": "config", "grupo": "topo"},
                )
            ); u += 1
            # Centered Pause / Controls panel (hidden via opacity=0 until gear clicked)
            insts.append(
                sprite_inst(u, "PainelConfig", 240, 135, 260, 184, anim="Default", frame=0, opacity=0.0, collisions=False)
            ); u += 1
            for anim_name, acao, by in [
                ("som", "som", 88),
                ("controles", "controles", 114),
                ("salvar", "salvar", 140),
                ("menu", "menu", 166),
            ]:
                insts.append(
                    sprite_inst(
                        u, "BotaoUI", 240, by, 128, 24, anim=anim_name, frame=0, opacity=0.0, collisions=True,
                        inst_vars={"acao": acao, "grupo": "pausa"},
                    )
                ); u += 1
            # Close [X] button in top-right corner of PainelConfig
            insts.append(
                sprite_inst(
                    u, "BotaoUI", 354, 59, 24, 24, anim="fechar", frame=0, opacity=0.0, collisions=True,
                    inst_vars={"acao": "fechar", "grupo": "fechar"},
                )
            ); u += 1
            insts.append(
                text_inst(
                    u, "TextoAviso", 130, 183, 220, 16, "", size=9, bold=True,
                    color=[0.16, 0.45, 0.20, 1], halign="center", visible=True,
                )
            ); u += 1
        return insts, u

    # ---------- 3. LAYOUTS (MAX 2 LAYERS EACH: Mundo & HUD) ----------
    layouts_list: list[str] = []

    def nonworld_json_insts(uid_start: int) -> list[dict[str, Any]]:
        nws: list[dict[str, Any]] = []
        u = uid_start
        if stage >= 2:
            nws.append({"type": "JSONFalas", "properties": {}, "uid": u, "sid": next_sid(), "tags": "", "instanceVariables": {}}); u += 1
        if stage >= 3:
            nws.append({"type": "JSONDesafios", "properties": {}, "uid": u, "sid": next_sid(), "tags": "", "instanceVariables": {}}); u += 1
        return nws

    def sine_props(movement: str = "vertical", period: float = 2.0, magnitude: float = 8.0, enabled: bool = True) -> dict[str, Any]:
        return {
            "properties": {
                "movement": movement,
                "wave": "sine",
                "period": period,
                "period-random": round(period * 0.25, 2),
                "period-offset": 0,
                "period-offset-random": period,
                "magnitude": magnitude,
                "magnitude-random": round(magnitude * 0.25, 2),
                "enabled": enabled,
                "live-preview": False,
            }
        }

    def bullet_props(speed: float = 40.0, enabled: bool = True) -> dict[str, Any]:
        return {
            "properties": {
                "speed": speed,
                "acceleration": 0,
                "gravity": 0,
                "bounce-off-solids": False,
                "set-angle": False,
                "step": False,
                "enabled": enabled,
            }
        }

    def fade_props(fade_in: float = 0.4, wait: float = 3.0, fade_out: float = 0.7, destroy: bool = True, enabled: bool = True) -> dict[str, Any]:
        return {
            "properties": {
                "fade-in-time": fade_in,
                "wait-time": wait,
                "fade-out-time": fade_out,
                "destroy": destroy,
                "enabled": enabled,
                "live-preview": False,
            }
        }

    # Layout: Menu Inicial (Stage 4+) — firstLayout = "Menu", uses FolhaComum directly (0 extra sheets!)
    if stage >= 4:
        layouts_list.append("Menu")
        m_uid = 10
        m_mundo: list[dict[str, Any]] = [
            sprite_inst(m_uid, "FundoMenu", 0, 0, 480, 270, ox=0, oy=0, collisions=False),
            sprite_inst(m_uid + 1, "Jogo", -64, -64, 16, 16, visible=False, collisions=False),
            # Smoothly gliding butterflies & gentle drifting petals on Title Screen (no static GIF lines!)
            sprite_inst(
                m_uid + 2, "Borboleta", 118, 194, 16, 16, anim="Default", collisions=False,
                behaviors={
                    "Bullet": bullet_props(0, enabled=False),
                    "Sine": sine_props("horizontal", period=3.6, magnitude=28.0, enabled=True),
                    "Fade": fade_props(0.45, 4.4, 0.85, destroy=True, enabled=False),
                },
            ),
            sprite_inst(
                m_uid + 3, "Borboleta", 374, 202, 16, 16, anim="Default", frame=2, collisions=False,
                behaviors={
                    "Bullet": bullet_props(0, enabled=False),
                    "Sine": sine_props("horizontal", period=4.2, magnitude=24.0, enabled=True),
                    "Fade": fade_props(0.45, 4.4, 0.85, destroy=True, enabled=False),
                },
            ),
            sprite_inst(
                m_uid + 4, "AmbienteBosque", 240, 108, 48, 48, anim="petalas", collisions=False,
                behaviors={"Sine": sine_props("horizontal", period=6.0, magnitude=14.0, enabled=True)},
            ),
        ]
        m_uid += 5
        m_hud: list[dict[str, Any]] = []
        for anim_name, acao, by in [
            ("jogar", "jogar", 110),
            ("continuar", "continuar", 140),
            ("controles", "controles", 170),
            ("som", "som", 200),
        ]:
            m_hud.append(
                sprite_inst(
                    m_uid, "BotaoUI", 240, by, 128, 24, anim=anim_name, frame=0, opacity=1.0, collisions=True,
                    inst_vars={"acao": acao, "grupo": "menu"},
                )
            ); m_uid += 1
        # Controls Guide Modal on Menu (opens when clicking CONTROLES)
        m_hud.append(
            sprite_inst(m_uid, "PainelConfig", 240, 135, 260, 184, anim="Default", frame=1, opacity=0.0, collisions=False)
        ); m_uid += 1
        m_hud.append(
            sprite_inst(
                m_uid, "BotaoUI", 354, 59, 24, 24, anim="fechar", frame=0, opacity=0.0, collisions=True,
                inst_vars={"acao": "fechar", "grupo": "fechar"},
            )
        ); m_uid += 1
        m_hud.append(
            text_inst(m_uid, "TextoAviso", 130, 226, 220, 16, "", size=9, bold=True, color=[1.0, 0.94, 0.72, 1], halign="center")
        ); m_uid += 1
        write_json(
            ROOT / "layouts" / "Menu.json",
            {
                "name": "Menu",
                "layers": [
                    make_layer("Mundo", m_mundo, 1, False, [0.21, 0.45, 0.64, 1]),
                    make_layer("HUD", m_hud, 0, True, [0, 0, 0, 0]),
                ],
                "sid": next_sid(),
                "nonworld-instances": nonworld_json_insts(901),
                "effectTypes": [],
                "width": 480,
                "height": 270,
                "unboundedScrolling": False,
                "vpX": 0.5,
                "vpY": 0.5,
                "projection": "perspective",
                "eventSheet": "FolhaComum",
            },
        )

    # Layout: Bosque (3360 x 270)
    layouts_list.append("Bosque")
    b_mundo: list[dict[str, Any]] = []
    b_hud: list[dict[str, Any]] = []
    uid = 100
    # Dynamic 2-slot chunk streaming: only the current zone & adjacent visible neighbor are active at any time!
    for z in range(2):
        b_mundo.append(sprite_inst(uid, "ZonaBosque", z * 480, 0, 480, 270, ox=0, oy=0, anim="Zonas", frame=z, collisions=False, inst_vars={"slot": z})); uid += 1

    # Solid boundaries + physical prop collisions across ALL 7 Bosque zones (signs, cabin, table, post, planters, fence, logs, boulders, lanterns, altar, pool, sword pedestal, tree trunks!)
    solid_boxes = [
        # Top & bottom forest boundaries
        (0, 0, 3360, 86),
        (0, 214, 3360, 56),
        # Zone 1: Cabin, 5-tally wooden post, outdoor study table
        (288, 40, 108, 66),
        (274, 84, 12, 24),
        (404, 88, 36, 18),
        # Zone 2: Wooden signposts (placa1 & placa2!), 3 oak flower planters, fallen rustic fence
        (512, 114, 16, 19),
        (692, 114, 16, 19),
        (548, 92, 52, 24),
        (632, 182, 70, 24),
        (744, 92, 88, 24),
        (608, 104, 46, 14),
        # Zone 3: Bridge post + riverbank boulders
        (1160, 114, 12, 18),
        (1168, 102, 10, 8),
        (1230, 194, 10, 8),
        (1167, 200, 10, 8),
        (1231, 94, 10, 8),
        # Zone 4: 4 fallen mossy logs framing the Pulsar clearing
        (1630, 96, 86, 14),
        (1640, 198, 92, 14),
        (1795, 96, 60, 14),
        (1795, 196, 60, 14),
        # Zone 5: Glowing stone lanterns + Dice Altar base
        (2277, 92, 10, 16),
        (2277, 190, 10, 16),
        (2226, 140, 28, 20),
        # Zone 6: Sanctuary reflecting pool, sacred white-blossom tree trunk, carved stone sword pedestal
        (2536, 78, 208, 36),
        (2518, 82, 20, 18),
        (2624, 128, 32, 18),
        # Hero tree trunks protruding below y=86
        (58, 82, 16, 16),
        (437, 82, 16, 14),
        (817, 82, 16, 14),
        (1382, 82, 16, 14),
        (1932, 82, 16, 14),
        (2812, 82, 16, 14),
    ]
    for sx, sy, sw, sh in solid_boxes:
        b_mundo.append(sprite_inst(uid, "SolidoBosque", sx, sy, sw, sh, ox=0, oy=0, visible=False)); uid += 1

    if stage >= 2:
        # 1. Continuous gentle ambient sprites (chimney smoke, water shimmer, floating Sine fireflies & sanctuary petals)
        static_ambient = [
            ("fumaca", 372, 31, 24, 44, 0.5, 1.0, 0, sine_props("vertical", 4.0, 0.0, enabled=False)),
            ("agua_brilho", 1204, 48, 36, 48, 0.5, 0.5, 0, sine_props("vertical", 4.0, 0.0, enabled=False)),
            ("agua_brilho", 1204, 118, 36, 48, 0.5, 0.5, 2, sine_props("vertical", 4.0, 0.0, enabled=False)),
            ("agua_brilho", 1204, 214, 36, 48, 0.5, 0.5, 1, sine_props("vertical", 4.0, 0.0, enabled=False)),
            ("agua_brilho", 2640, 62, 36, 48, 0.5, 0.5, 3, sine_props("vertical", 4.0, 0.0, enabled=False)),
            ("vagalume", 1560, 118, 24, 24, 0.5, 0.5, 0, sine_props("horizontal", 5.5, 18.0, enabled=True)),
            ("vagalume", 1680, 184, 24, 24, 0.5, 0.5, 2, sine_props("vertical", 4.8, 14.0, enabled=True)),
            ("vagalume", 1790, 120, 24, 24, 0.5, 0.5, 4, sine_props("horizontal", 6.2, 20.0, enabled=True)),
            ("vagalume", 2130, 174, 24, 24, 0.5, 0.5, 1, sine_props("vertical", 5.0, 12.0, enabled=True)),
            ("petalas", 2528, 96, 48, 48, 0.5, 0.5, 0, sine_props("horizontal", 5.0, 12.0, enabled=True)),
            ("petalas", 2640, 118, 48, 48, 0.5, 0.5, 2, sine_props("horizontal", 6.0, 14.0, enabled=True)),
            ("petalas", 2750, 104, 48, 48, 0.5, 0.5, 4, sine_props("horizontal", 5.5, 12.0, enabled=True)),
        ]
        for anm, ax, ay, aw, ah, aox, aoy, afr, sbeh in static_ambient:
            b_mundo.append(
                sprite_inst(uid, "AmbienteBosque", ax, ay, aw, ah, ox=aox, oy=aoy, anim=anm, frame=afr, collisions=False, behaviors={"Sine": sbeh})
            ); uid += 1

        # 2. Calm trees & bushes (FolhaVento) — stay STILL on frame 0 and rustle ONLY as a passing wind gust sweeps over them!
        foliage_placements = [
            ("copa_vento", 66, 98, 48, 48),
            ("copa_vento", 445, 95, 48, 48),
            ("copa_vento", 825, 94, 48, 48),
            ("copa_vento", 1390, 96, 48, 48),
            ("copa_vento", 1940, 94, 48, 48),
            ("copa_vento", 2820, 96, 48, 48),
            ("arbusto_vento", 190, 96, 24, 18),
            ("arbusto_vento", 418, 224, 24, 18),
            ("arbusto_vento", 590, 94, 24, 18),
            ("arbusto_vento", 775, 226, 24, 18),
            ("arbusto_vento", 1020, 96, 24, 18),
            ("arbusto_vento", 1310, 225, 24, 18),
            ("arbusto_vento", 1505, 95, 24, 18),
            ("arbusto_vento", 1985, 226, 24, 18),
            ("arbusto_vento", 2460, 225, 24, 18),
            ("arbusto_vento", 2940, 222, 24, 18),
        ]
        for fanm, fx, fy, fw, fh in foliage_placements:
            b_mundo.append(
                sprite_inst(uid, "FolhaVento", fx, fy, fw, fh, ox=0.5, oy=1.0, anim=fanm, frame=0, collisions=False)
            ); uid += 1

        # 3. Off-screen Bosque templates for periodic BrisaVento (wind gust) & Borboleta (flying butterfly from trees!)
        b_mundo.append(
            sprite_inst(
                uid, "BrisaVento", -200, -200, 64, 28, anim="Default", collisions=False,
                behaviors={
                    "Bullet": bullet_props(130, enabled=True),
                    "Sine": sine_props("vertical", period=1.6, magnitude=6.0, enabled=True),
                    "Fade": fade_props(0.4, 2.5, 0.7, destroy=True, enabled=True),
                },
            )
        ); uid += 1
        b_mundo.append(
            sprite_inst(
                uid, "Borboleta", -200, -240, 16, 16, anim="Default", collisions=False,
                behaviors={
                    "Bullet": bullet_props(38, enabled=True),
                    "Sine": sine_props("vertical", period=1.3, magnitude=10.0, enabled=True),
                    "Fade": fade_props(0.45, 4.4, 0.85, destroy=True, enabled=True),
                },
            )
        ); uid += 1

        b_mundo.append(sprite_inst(uid, "Arquimedes", 300, 150, 24, 32, ox=0.5, oy=1.0, anim="parado")); uid += 1
        b_mundo.append(sprite_inst(uid, "BloqueioZona1", 456, 84, 16, 134, ox=0, oy=0, visible=False)); uid += 1
        # Zone 3 River: inner water hazard (x = 1188..1220) + exact matching bridge-gap solid (lifted to y=-400 during Dash!)
        b_mundo.append(sprite_inst(uid, "AguaRiacho", 1188, 0, 32, 270, ox=0, oy=0, visible=False)); uid += 1
        b_mundo.append(sprite_inst(uid, "SolidoVaoPonte", 1188, 84, 32, 134, ox=0, oy=0, visible=False)); uid += 1
        # Zone 4 Pulsar Obelisk (1720, 135) & Light Curtain (x = 1856)
        b_mundo.append(sprite_inst(uid, "Obelisco", 1720, 135, 32, 48, ox=0.5, oy=1.0)); uid += 1
        b_mundo.append(sprite_inst(uid, "CortinaLuz", 1856, 150, 16, 130)); uid += 1
        # Single invisible Gatilho object: auto=0 shows bobbing [F] prompt & triggers on [F] (repeatable!); auto=1 triggers once on walk-through
        triggers: list[tuple[str, float, float, float, float, int]] = [
            ("zona1", 300, 142, 76, 80, 0),
            ("placa1", 520, 126, 58, 64, 0),
            ("placa2", 700, 126, 58, 64, 0),
            ("mancha", 900, 130, 64, 64, 0),
            ("ponte_antes", 1080, 150, 36, 110, 1),
            ("ponte_depois", 1265, 150, 36, 110, 1),
            ("pedra_antes", 1540, 150, 36, 110, 1),
        ]
        if stage >= 3:
            triggers.append(("altar", 2240, 150, 68, 72, 0))
        if stage >= 4:
            triggers.append(("santuario", 2640, 146, 72, 84, 1))
            triggers.append(("tobias", 3120, 150, 36, 110, 1))
        for tid, tx, ty, tw, th, tauto in triggers:
            b_mundo.append(
                sprite_inst(uid, "Gatilho", tx, ty, tw, th, visible=False, inst_vars={"id": tid, "ativo": 1, "auto": tauto})
            ); uid += 1

    if stage >= 3:
        b_mundo.append(sprite_inst(uid, "AltarDados", 2240, 150, 32, 24)); uid += 1
        b_mundo.append(sprite_inst(uid, "Portao", 2320, 150, 32, 130)); uid += 1
        for ridx, ry in enumerate([108, 134, 160, 186]):
            b_mundo.append(sprite_inst(uid, "RunaPortao", 2320, ry, 16, 16, inst_vars={"idx": ridx})); uid += 1

    if stage >= 4:
        b_mundo.append(sprite_inst(uid, "EspadaItem", 2640, 135, 16, 32, anim="item")); uid += 1
        b_mundo.append(sprite_inst(uid, "TobiasMapa", 3200, 140, 48, 48, ox=0.5, oy=1.0, anim="parado")); uid += 1

    # Lia hitbox & LiaMapa visual
    b_mundo.append(
        sprite_inst(
            uid, "Lia", 120, 150, 14, 10, ox=0.5, oy=1.0, visible=False,
            behaviors={
                "8Direction": {
                    "properties": {
                        "max-speed": 80,
                        "acceleration": 800,
                        "deceleration": 900,
                        "directions": "dir-8",
                        "set-angle": "no",
                        "default-controls": True,
                        "enabled": True,
                    }
                },
                "BoundToLayout": {"properties": {"bound-by": "edge"}},
                "ScrollTo": {"properties": {"enabled": True}},
            },
        )
    ); uid += 1
    b_mundo.append(sprite_inst(uid, "LiaMapa", 120, 150, 24, 32, ox=0.5, oy=1.0, anim="parada_frente", collisions=False)); uid += 1
    if stage >= 2:
        b_mundo.append(sprite_inst(uid, "EfeitoMagia", 120, 140, 32, 32, anim="escudo", visible=False, collisions=False)); uid += 1
        b_mundo.append(sprite_inst(uid, "PromptInteragir", 300, 104, 24, 22, ox=0.5, oy=1.0, anim="Default", opacity=0.0, collisions=False)); uid += 1

    # Bosque HUD layer (parallax 0x0)
    if stage < 4:
        b_hud.append(sprite_inst(uid, "Jogo", -64, -64, 16, 16, visible=False, collisions=False)); uid += 1
    if stage >= 4:
        b_hud.append(sprite_inst(uid, "CenaEspada", 0, 0, 480, 270, ox=0, oy=0, visible=True, opacity=0.0, collisions=False)); uid += 1
    panel_h, uid = build_dice_panel_hud(uid, show_target_at_top=False)
    b_hud.extend(panel_h)
    dlg_h, uid = build_dialogue_hud(uid)
    b_hud.extend(dlg_h)
    cfg_h, uid = build_config_hud(uid)
    b_hud.extend(cfg_h)

    write_json(
        ROOT / "layouts" / "Bosque.json",
        {
            "name": "Bosque",
            "layers": [
                make_layer("Mundo", b_mundo, 1, False, [0.49, 0.70, 0.26, 1]),
                make_layer("HUD", b_hud, 0, True, [0, 0, 0, 0]),
            ],
            "sid": next_sid(),
            "nonworld-instances": nonworld_json_insts(911) if stage < 4 else [],
            "effectTypes": [],
            "width": 3360,
            "height": 270,
            "unboundedScrolling": False,
            "vpX": 0.5,
            "vpY": 0.5,
            "projection": "perspective",
            "eventSheet": "FolhaBosque",
        },
    )

    # Layout: Historia & Batalha (Stage 4+)
    if stage >= 4:
        layouts_list.insert(1, "Historia")
        h_uid = 500
        h_mundo = [
            sprite_inst(h_uid, "QuadroHistoria", 0, 0, 480, 270, ox=0, oy=0, anim="prologo", frame=0, collisions=False),
        ]
        h_uid += 1
        h_hud: list[dict[str, Any]] = [
            sprite_inst(h_uid, "CortinaFade", 0, 0, 480, 270, ox=0, oy=0, visible=False, collisions=False)
        ]
        h_uid += 1
        hdlg, h_uid = build_dialogue_hud(h_uid)
        h_hud.extend(hdlg)
        hcfg, h_uid = build_config_hud(h_uid)
        h_hud.extend(hcfg)
        write_json(
            ROOT / "layouts" / "Historia.json",
            {
                "name": "Historia",
                "layers": [
                    make_layer("Mundo", h_mundo, 1, False, [0.12, 0.09, 0.20, 1]),
                    make_layer("HUD", h_hud, 0, True, [0, 0, 0, 0]),
                ],
                "sid": next_sid(),
                "nonworld-instances": [],
                "effectTypes": [],
                "width": 480,
                "height": 270,
                "unboundedScrolling": False,
                "vpX": 0.5,
                "vpY": 0.5,
                "projection": "perspective",
                "eventSheet": "FolhaHistoria",
            },
        )

        layouts_list.append("Batalha")
        bt_uid = 700
        bt_mundo = [
            sprite_inst(bt_uid, "FundoBatalha", 0, 0, 480, 270, ox=0, oy=0, collisions=False),
            sprite_inst(bt_uid + 1, "TobiasBatalha", 350, 90, 96, 96, anim="parado", collisions=False),
            sprite_inst(bt_uid + 2, "LiaBatalha", 110, 150, 64, 96, ox=0.5, oy=1.0, anim="parada", collisions=False),
        ]
        bt_uid += 3
        bt_hud: list[dict[str, Any]] = [
            # Tobias HP top-left
            sprite_inst(bt_uid, "BarraVidaFundo", 14, 14, 116, 18, ox=0, oy=0, collisions=False),
            sprite_inst(bt_uid + 1, "BarraVidaTobias", 22, 18, 100, 10, ox=0, oy=0, collisions=False),
            text_inst(bt_uid + 2, "TextoVidaTobias", 14, 34, 130, 14, "Tobias: 20/20", size=9, bold=True, color=[1, 0.95, 0.85, 1]),
            # Lia HP right above panel
            sprite_inst(bt_uid + 3, "BarraVidaFundo", 350, 166, 116, 18, ox=0, oy=0, collisions=False),
            sprite_inst(bt_uid + 4, "BarraVidaLia", 358, 170, 100, 10, ox=0, oy=0, collisions=False),
            text_inst(bt_uid + 5, "TextoVidaLia", 350, 152, 120, 14, "Lia: 20/20", size=9, bold=True, color=[1, 0.95, 0.85, 1], halign="right"),
        ]
        bt_uid += 6
        bpan, bt_uid = build_dice_panel_hud(bt_uid, show_target_at_top=True)
        bt_hud.extend(bpan)
        bdlg, bt_uid = build_dialogue_hud(bt_uid)
        bt_hud.extend(bdlg)
        bcfg, bt_uid = build_config_hud(bt_uid)
        bt_hud.extend(bcfg)
        write_json(
            ROOT / "layouts" / "Batalha.json",
            {
                "name": "Batalha",
                "layers": [
                    make_layer("Mundo", bt_mundo, 1, False, [0.85, 0.40, 0.28, 1]),
                    make_layer("HUD", bt_hud, 0, True, [0, 0, 0, 0]),
                ],
                "sid": next_sid(),
                "nonworld-instances": [],
                "effectTypes": [],
                "width": 480,
                "height": 270,
                "unboundedScrolling": False,
                "vpX": 0.5,
                "vpY": 0.5,
                "projection": "perspective",
                "eventSheet": "FolhaBatalha",
            },
        )

    # ---------- 4. EVENT SHEETS (STRICTLY <= 50 EVENTS TOTAL) ----------
    event_sheets: list[str] = []

    # 4A. FolhaComum (18 events at Stage 5 — shared by Menu, Historia, Bosque, Batalha)
    if stage >= 2:
        event_sheets.append("FolhaComum")
        set_master_vol = [act("Audio", "set-master-volume", {"db": "Jogo.mudo * -100"})] if stage >= 5 else []
        menu_bgm_acts = (
            [
                act("Audio", "stop", {"tag": "\"BGM\""}),
                act("Audio", "play", {"audio-file": "menu_bgm", "loop": "looping", "volume": "-5", "stereo-pan": "0", "tag-optional": "\"BGM\""}),
            ]
            if stage >= 5
            else []
        )
        sfx_save = [act("Audio", "play", {"audio-file": "acerto", "loop": "not-looping", "volume": "-3", "stereo-pan": "0", "tag-optional": "\"SFX\""})] if stage >= 5 else []
        stop_bgm = [act("Audio", "stop", {"tag": "\"BGM\""})] if stage >= 5 else []

        comum_events: list[dict[str, Any]] = [
            comment("Dados JSON, Menu Inicial, Pausa/Som/Controles/Save, Falas e Painel Compartilhado"),
            # E1 + E2: Request falas.json on layout start + auto-create global Jogo if F5 previewed a single layout
            ev_block(
                [cond("System", "on-start-of-layout")],
                [act("AJAX", "request-project-file", {"tag": "\"falas\"", "file": "falas.json"})]
                + ([act("TextoAviso", "set-text", {"text": "\"\""})] if stage >= 4 else []),
                children=[
                    ev_block(
                        [cond("System", "compare-two-values", {"first-value": "Jogo.Count", "comparison": 0, "second-value": "0"})],
                        [
                            act(
                                "System",
                                "create-object",
                                {
                                    "object-to-create": "Jogo",
                                    "layer": "\"HUD\"",
                                    "x": "-64",
                                    "y": "-64",
                                    "create-hierarchy": False,
                                    "template-name": "\"\"",
                                },
                            )
                        ],
                    )
                ],
            ),
            # E3: Parse falas.json, then chain desafios.json
            ev_block(
                [cond("AJAX", "on-completed", {"tag": "\"falas\""})],
                [
                    act("JSONFalas", "parse", {"data": "AJAX.LastData"}),
                    act("Jogo", "set-instvar-value", {"instance-variable": "dadosProntos", "value": "1"}),
                ]
                + (
                    [act("AJAX", "request-project-file", {"tag": "\"desafios\"", "file": "desafios.json"})]
                    if stage >= 3
                    else []
                ),
            ),
        ]
        if stage >= 3:
            # E4 + E5: Parse desafios.json, sync master volume, and start Menu RPG theme when on Menu
            desafios_children = (
                [
                    ev_block(
                        [cond("System", "compare-two-values", {"first-value": "LayoutName", "comparison": 0, "second-value": "\"Menu\""})],
                        menu_bgm_acts,
                    )
                ]
                if stage >= 4 and menu_bgm_acts
                else []
            )
            comum_events.append(
                ev_block(
                    [cond("AJAX", "on-completed", {"tag": "\"desafios\""})],
                    [
                        act("JSONDesafios", "parse", {"data": "AJAX.LastData"}),
                        act("Jogo", "set-instvar-value", {"instance-variable": "menuAberto", "value": "0"}),
                    ]
                    + set_master_vol,
                    children=desafios_children or None,
                )
            )

        # E6 + E7 + E8: Unified Function Fala(chave) — pass chave to start, pass "" to advance!
        comum_events.append(
            fn_block(
                "Fala",
                [
                    act("Jogo", "set-instvar-value", {"instance-variable": "fala", "value": "chave <> \"\" ? chave : Jogo.fala"}),
                    act("Jogo", "set-instvar-value", {"instance-variable": "indiceFala", "value": "chave <> \"\" ? 0 : Jogo.indiceFala + 1"}),
                    act("Jogo", "set-instvar-value", {"instance-variable": "emFala", "value": "1"}),
                ],
                params=[("chave", "string")],
                children=[
                    ev_block(
                        [cond("System", "compare-two-values", {"first-value": "Jogo.indiceFala", "comparison": 2, "second-value": "JSONFalas.ArraySize(Jogo.fala)"})],
                        [
                            act("CaixaFala", "set-visible", {"visibility": "visible"}),
                            act("Retrato", "set-visible", {"visibility": "visible"}),
                            act("TextoNome", "set-visible", {"visibility": "visible"}),
                            act("TextoFala", "set-visible", {"visibility": "visible"}),
                            act("Retrato", "set-animation", {"animation": "JSONFalas.Get(Jogo.fala & \".\" & Jogo.indiceFala & \".retrato\")", "from": "beginning"}),
                            act("TextoNome", "set-text", {"text": "JSONFalas.Get(Jogo.fala & \".\" & Jogo.indiceFala & \".quem\")"}),
                            act("TextoFala", "set-text", {"text": "replace(replace(JSONFalas.Get(Jogo.fala & \".\" & Jogo.indiceFala & \".texto\"), \"[resultado]\", str(Jogo.resultado)), \"[alvo]\", str(Jogo.alvo))"}),
                        ],
                    ),
                    ev_block(
                        [cond("System", "else")],
                        [
                            act("CaixaFala", "set-visible", {"visibility": "invisible"}),
                            act("Retrato", "set-visible", {"visibility": "invisible"}),
                            act("TextoNome", "set-visible", {"visibility": "invisible"}),
                            act("TextoFala", "set-visible", {"visibility": "invisible"}),
                            act("Jogo", "set-instvar-value", {"instance-variable": "emFala", "value": "0"}),
                            act("Jogo", "set-instvar-value", {"instance-variable": "falaFim", "value": "1"}),
                        ],
                    ),
                ],
            )
        )
        # E9 + E10: Advance dialogue on Enter or Click on CaixaFala (only when pause/controls overlay is closed)
        comum_events.append(
            ev_block(
                [
                    cond("Keyboard", "on-key-pressed", {"key": 13}),
                    cond("Mouse", "on-object-clicked", {"mouse-button": "left", "click-type": "clicked", "object-clicked": "CaixaFala"}),
                ],
                [],
                is_or=True,
                children=[
                    ev_block(
                        [
                            cond("Jogo", "compare-instance-variable", {"instance-variable": "emFala", "comparison": 0, "value": "1"}),
                            cond("Jogo", "compare-instance-variable", {"instance-variable": "menuAberto", "comparison": 0, "value": "0"}),
                        ],
                        [call_fn("Fala", ["\"\""])],
                    )
                ],
            )
        )

        # Shared Dice & Math Operations Panel (Stage 3+ — unified into 1 function Painel(chave) -> saves 1 event!)
        if stage >= 3:
            sfx_dado = [act("Audio", "play", {"audio-file": "dado", "loop": "not-looping", "volume": "chave <> \"\" ? -4 : -14", "stereo-pan": "0", "tag-optional": "\"SFX\""})] if stage >= 5 else []
            # E11: Unified Function Painel(chave) — pass chave ("R1"/"A1") to open new challenge, or "" to refresh after click!
            comum_events.append(
                fn_block(
                    "Painel",
                    [
                        act("Jogo", "set-instvar-value", {"instance-variable": "chaveDesafio", "value": "chave <> \"\" ? chave : Jogo.chaveDesafio"}),
                        act("Jogo", "set-instvar-value", {"instance-variable": "dadoA", "value": "chave <> \"\" ? JSONDesafios.Get(chave & \".dadoA\") : Jogo.dadoA"}),
                        act("Jogo", "set-instvar-value", {"instance-variable": "dadoB", "value": "chave <> \"\" ? JSONDesafios.Get(chave & \".dadoB\") : Jogo.dadoB"}),
                        act("Jogo", "set-instvar-value", {"instance-variable": "alvo", "value": "chave <> \"\" ? JSONDesafios.Get(chave & \".alvo\") : Jogo.alvo"}),
                        act("Jogo", "set-instvar-value", {"instance-variable": "op", "value": "chave <> \"\" ? \"\" : Jogo.op"}),
                        act("Jogo", "set-instvar-value", {"instance-variable": "ajuste", "value": "chave <> \"\" ? 0 : Jogo.ajuste"}),
                        act("Jogo", "set-instvar-value", {"instance-variable": "painelAtivo", "value": "1"}),
                        act("PainelFundo", "set-visible", {"visibility": "visible"}),
                        act("Dado", "set-visible", {"visibility": "visible"}),
                        act("BotaoOp", "set-visible", {"visibility": "visible"}),
                        act("TextoConta", "set-visible", {"visibility": "visible"}),
                        act("TextoAlvo", "set-visible", {"visibility": "visible"}),
                        act("TextoAlvo", "set-text", {"text": "LayoutName = \"Batalha\" ? str(Jogo.alvo) : \"Alvo: \" & str(Jogo.alvo)"}),
                        act(
                            "Jogo",
                            "set-instvar-value",
                            {
                                "instance-variable": "resultado",
                                "value": "(Jogo.op = \"+\" ? Jogo.dadoA + Jogo.dadoB : Jogo.op = \"-\" ? max(Jogo.dadoA, Jogo.dadoB) - min(Jogo.dadoA, Jogo.dadoB) : Jogo.op = \"*\" ? Jogo.dadoA * Jogo.dadoB : Jogo.op = \"/\" ? int(max(Jogo.dadoA, Jogo.dadoB) / min(Jogo.dadoA, Jogo.dadoB)) : 0) + Jogo.ajuste",
                            },
                        ),
                        act(
                            "TextoConta",
                            "set-text",
                            {
                                "text": "Jogo.op = \"\" ? str(Jogo.dadoA) & \"  ?  \" & str(Jogo.dadoB) : ((Jogo.op = \"-\") | (Jogo.op = \"/\") ? str(max(Jogo.dadoA, Jogo.dadoB)) & \" \" & (Jogo.op = \"-\" ? \"−\" : \"÷\") & \" \" & str(min(Jogo.dadoA, Jogo.dadoB)) : str(Jogo.dadoA) & \" \" & (Jogo.op = \"*\" ? \"×\" : \"+\") & \" \" & str(Jogo.dadoB)) & (Jogo.ajuste = 1 ? \" + 1\" : Jogo.ajuste = -1 ? \" − 1\" : \"\") & \" = \" & str(Jogo.resultado)",
                            },
                        ),
                        act("Dado", "set-animation", {"animation": "\"faces\"", "from": "beginning"}),
                        act("Dado", "set-animation-frame", {"frame-number": "(Self.slot = 1 ? Jogo.dadoA : Jogo.dadoB) - 1"}),
                        act(
                            "BotaoOp",
                            "set-instvar-value",
                            {
                                "instance-variable": "habilitado",
                                "value": "((Self.valor = \"/\") & (max(Jogo.dadoA, Jogo.dadoB) % min(Jogo.dadoA, Jogo.dadoB) <> 0)) | ((Self.tipo = \"espada\") & (Jogo.temEspada = 0)) ? 0 : 1",
                            },
                        ),
                        act(
                            "BotaoOp",
                            "set-animation",
                            {
                                "animation": "((Self.valor = \"/\") & (Self.habilitado = 0)) ? \"div_off\" : Self.valor = \"+\" ? \"mais\" : Self.valor = \"-\" ? \"menos\" : Self.valor = \"*\" ? \"vezes\" : Self.valor = \"/\" ? \"div\" : Self.valor = \"+1\" ? \"mais1\" : Self.valor = \"-1\" ? \"menos1\" : \"confirmar\"",
                                "from": "beginning",
                            },
                        ),
                        act("BotaoOp", "set-opacity", {"opacity": "(Self.tipo = \"espada\") & (Jogo.temEspada = 0) ? 0 : 100"}),
                        act(
                            "BotaoOp",
                            "set-animation-frame",
                            {"frame-number": "((Self.tipo = \"op\") & (Self.valor = Jogo.op)) | ((Self.tipo = \"espada\") & (Jogo.ajuste <> 0) & (Self.valor = (Jogo.ajuste = 1 ? \"+1\" : \"-1\"))) ? 1 : 0"},
                        ),
                    ]
                    + sfx_dado,
                    params=[("chave", "string")],
                )
            )
            # E12: Click BotaoOp (updates op / +1 -1 inline, refreshes panel via Painel(""), and sets confirmou=1)
            comum_events.append(
                ev_block(
                    [
                        cond("Mouse", "on-object-clicked", {"mouse-button": "left", "click-type": "clicked", "object-clicked": "BotaoOp"}),
                        cond("Jogo", "compare-instance-variable", {"instance-variable": "painelAtivo", "comparison": 0, "value": "1"}),
                        cond("Jogo", "compare-instance-variable", {"instance-variable": "emFala", "comparison": 0, "value": "0"}),
                        cond("Jogo", "compare-instance-variable", {"instance-variable": "menuAberto", "comparison": 0, "value": "0"}),
                        cond("BotaoOp", "compare-instance-variable", {"instance-variable": "habilitado", "comparison": 0, "value": "1"}),
                    ],
                    [
                        act("Jogo", "set-instvar-value", {"instance-variable": "op", "value": "BotaoOp.tipo = \"op\" ? BotaoOp.valor : Jogo.op"}),
                        act(
                            "Jogo",
                            "set-instvar-value",
                            {
                                "instance-variable": "ajuste",
                                "value": "(BotaoOp.tipo = \"espada\") & (Jogo.temEspada = 1) ? (Jogo.ajuste = (BotaoOp.valor = \"+1\" ? 1 : -1) ? 0 : (BotaoOp.valor = \"+1\" ? 1 : -1)) : Jogo.ajuste",
                            },
                        ),
                        act(
                            "Jogo",
                            "set-instvar-value",
                            {
                                "instance-variable": "confirmou",
                                "value": "(BotaoOp.tipo = \"confirmar\") & (Jogo.op <> \"\") ? 1 : 0",
                            },
                        ),
                        call_fn("Painel", ["\"\""]),
                    ],
                )
            )

        # Menu, Pause/Options, Controls Guide, Mute & Native Save/Load (Stage 4+)
        if stage >= 4:
            # E14: Sync ALL UI panels & buttons across Menu / Pause / Controls automatically (handles SOL cleanly!)
            comum_events.append(
                ev_block(
                    [cond("System", "every-tick")],
                    [
                        act("PainelConfig", "set-opacity", {"opacity": "Jogo.menuAberto > 0 ? 100 : 0"}),
                        act("PainelConfig", "set-animation-frame", {"frame-number": "Jogo.menuAberto = 2 ? 1 : 0"}),
                        act(
                            "BotaoUI",
                            "set-opacity",
                            {
                                "opacity": "Self.grupo = \"topo\" ? 100 : Self.grupo = \"menu\" ? (Jogo.menuAberto = 0 ? 100 : 0) : Self.grupo = \"pausa\" ? (Jogo.menuAberto = 1 ? 100 : 0) : (Jogo.menuAberto > 0 ? 100 : 0)"
                            },
                        ),
                        act("BotaoUI", "set-animation-frame", {"frame-number": "Self.acao = \"som\" ? Jogo.mudo : 0"}),
                        act("TextoAviso", "set-opacity", {"opacity": "Jogo.menuAberto = 1 ? 100 : 0"}),
                    ],
                )
            )
            # E15 + E16 + E17 + E18: Click any visible BotaoUI (menu / pause / sound / controls / save / load / return to menu)
            comum_events.append(
                ev_block(
                    [
                        cond("Mouse", "on-object-clicked", {"mouse-button": "left", "click-type": "clicked", "object-clicked": "BotaoUI"}),
                        cond("System", "compare-two-values", {"first-value": "BotaoUI.Opacity", "comparison": 4, "second-value": "50"}),
                    ],
                    [
                        act(
                            "Jogo",
                            "set-instvar-value",
                            {
                                "instance-variable": "menuAberto",
                                "value": "BotaoUI.acao = \"config\" ? (Jogo.menuAberto = 0 ? 1 : 0) : BotaoUI.acao = \"controles\" ? 2 : BotaoUI.acao = \"fechar\" ? 0 : ((BotaoUI.acao = \"jogar\") | (BotaoUI.acao = \"continuar\") | (BotaoUI.acao = \"menu\")) ? 0 : Jogo.menuAberto",
                            },
                        ),
                        act("Jogo", "set-instvar-value", {"instance-variable": "mudo", "value": "BotaoUI.acao = \"som\" ? (1 - Jogo.mudo) : Jogo.mudo"}),
                        act("TextoAviso", "set-text", {"text": "BotaoUI.acao = \"salvar\" ? \"Jogo salvo!\" : \"\""}),
                    ]
                    + set_master_vol,
                    children=[
                        # E16: NOVO JOGO or IR AO MENU
                        ev_block(
                            [
                                cond("BotaoUI", "compare-instance-variable", {"instance-variable": "acao", "comparison": 0, "value": "\"jogar\""}),
                                cond("BotaoUI", "compare-instance-variable", {"instance-variable": "acao", "comparison": 0, "value": "\"menu\""}),
                            ],
                            [
                                act("Jogo", "set-instvar-value", {"instance-variable": "etapa", "value": "0"}),
                                act("Jogo", "set-instvar-value", {"instance-variable": "temEspada", "value": "0"}),
                                act("Jogo", "set-instvar-value", {"instance-variable": "runaAtual", "value": "0"}),
                                act("Jogo", "set-instvar-value", {"instance-variable": "vidaLia", "value": "20"}),
                                act("Jogo", "set-instvar-value", {"instance-variable": "vidaTobias", "value": "20"}),
                                act("Jogo", "set-instvar-value", {"instance-variable": "turno", "value": "0"}),
                                act("Jogo", "set-instvar-value", {"instance-variable": "emFala", "value": "0"}),
                                act("Jogo", "set-instvar-value", {"instance-variable": "painelAtivo", "value": "0"}),
                            ]
                            + stop_bgm
                            + [act("System", "go-to-layout-by-name", {"layout": "BotaoUI.acao = \"jogar\" ? \"Historia\" : \"Menu\""})],
                            is_or=True,
                        ),
                        # E17: CONTINUAR (Load native C3 Save slot)
                        ev_block(
                            [cond("BotaoUI", "compare-instance-variable", {"instance-variable": "acao", "comparison": 0, "value": "\"continuar\""})],
                            [act("System", "load", {"slot": "\"lia_save\""})],
                        ),
                        # E18: SALVAR JOGO (Save native C3 Save slot)
                        ev_block(
                            [cond("BotaoUI", "compare-instance-variable", {"instance-variable": "acao", "comparison": 0, "value": "\"salvar\""})],
                            [act("System", "save", {"slot": "\"lia_save\""})] + sfx_save,
                        ),
                    ],
                )
            )

        write_json(ROOT / "eventSheets" / "FolhaComum.json", {"name": "FolhaComum", "events": comum_events, "sid": next_sid()})

    # 4B. FolhaBosque (22 events at Stage 5)
    event_sheets.append("FolhaBosque")
    bosque_events: list[dict[str, Any]] = [comment("O Bosque — 8 Direções, Shift Correr, Dash 4-eixos, Escudo, Interação [F], Portão e Santuário")]
    if stage >= 2:
        bosque_events.append(include_sheet("FolhaComum"))

    # E1..E6: Native Construct 3 Keyboard conditions (WASD + Shift + Shield E/Z)
    bosque_events.extend([
        ev_block([cond("Keyboard", "key-is-down", {"key": 87})], [act("Lia", "simulate-control", {"control": "up"}, beh="8Direction")]),
        ev_block([cond("Keyboard", "key-is-down", {"key": 83})], [act("Lia", "simulate-control", {"control": "down"}, beh="8Direction")]),
        ev_block([cond("Keyboard", "key-is-down", {"key": 65})], [act("Lia", "simulate-control", {"control": "left"}, beh="8Direction")]),
        ev_block([cond("Keyboard", "key-is-down", {"key": 68})], [act("Lia", "simulate-control", {"control": "right"}, beh="8Direction")]),
        ev_block([cond("Keyboard", "key-is-down", {"key": 16})], [act("Lia", "set-instvar-value", {"instance-variable": "correndo", "value": "1"})]),
        ev_block(
            [
                cond("Keyboard", "key-is-down", {"key": 69}),
                cond("Keyboard", "key-is-down", {"key": 90}),
            ],
            [act("Lia", "set-instvar-value", {"instance-variable": "escudo", "value": "(Jogo.emFala = 0) & (Jogo.painelAtivo = 0) & (Jogo.menuAberto = 0) & (Lia.dashTimer <= 0) ? 1 : 0"})],
            is_or=True,
        ),
    ])

    # Stage 2+: Bosque Init, Dash (with vertical Y-axis unmirror fix!), River Reset, Pedra-Pulsar
    if stage >= 2:
        bosque_bgm_act = (
            [
                act("Audio", "stop", {"tag": "\"BGM\""}),
                act("Audio", "play", {"audio-file": "bosque_bgm", "loop": "looping", "volume": "-6", "stereo-pan": "0", "tag-optional": "\"BGM\""}),
            ]
            if stage >= 5
            else []
        )
        init_tag = "\"desafios\"" if stage >= 3 else "\"falas\""
        # E7: Start Bosque music + opening greeting from Arquimedes
        bosque_events.append(
            ev_block(
                [cond("AJAX", "on-completed", {"tag": init_tag})],
                bosque_bgm_act
                + [
                    act("Jogo", "set-instvar-value", {"instance-variable": "etapa", "value": "max(1, Jogo.etapa)"}),
                    call_fn("Fala", ["\"zona1\""]),
                ],
            )
        )
        # E8: Dash (Space = 32) — cleanly updates Lia.dir & resets LiaMapa.Width to +24 on vertical Y-axis dash!
        sfx_dash = [act("Audio", "play", {"audio-file": "dash", "loop": "not-looping", "volume": "-4", "stereo-pan": "0", "tag-optional": "\"SFX\""})] if stage >= 5 else []
        sfx_splash = [act("Audio", "play", {"audio-file": "quase", "loop": "not-looping", "volume": "-4", "stereo-pan": "0", "tag-optional": "\"SFX\""})] if stage >= 5 else []
        bosque_events.append(
            ev_block(
                [
                    cond("Keyboard", "on-key-pressed", {"key": 32}),
                    cond("Jogo", "compare-instance-variable", {"instance-variable": "emFala", "comparison": 0, "value": "0"}),
                    cond("Jogo", "compare-instance-variable", {"instance-variable": "painelAtivo", "comparison": 0, "value": "0"}),
                    cond("Jogo", "compare-instance-variable", {"instance-variable": "menuAberto", "comparison": 0, "value": "0"}),
                    cond("Lia", "compare-instance-variable", {"instance-variable": "recargaDash", "comparison": 3, "value": "0"}),
                ],
                [
                    act("Lia", "set-instvar-value", {"instance-variable": "dashTimer", "value": "0.17"}),
                    act("Lia", "set-instvar-value", {"instance-variable": "recargaDash", "value": "0.72"}),
                    act("Lia", "set-instvar-value", {"instance-variable": "dashDX", "value": "Lia.8Direction.Speed > 5 ? cos(Lia.8Direction.MovingAngle) : (Lia.dir = \"lado\" ? (LiaMapa.Width < 0 ? -1 : 1) : 0)"}),
                    act("Lia", "set-instvar-value", {"instance-variable": "dashDY", "value": "Lia.8Direction.Speed > 5 ? sin(Lia.8Direction.MovingAngle) : (Lia.dir = \"frente\" ? 1 : Lia.dir = \"costas\" ? -1 : 0)"}),
                    act("Lia", "set-instvar-value", {"instance-variable": "dir", "value": "abs(Lia.dashDX) >= abs(Lia.dashDY) ? \"lado\" : (Lia.dashDY > 0 ? \"frente\" : \"costas\")"}),
                    act("LiaMapa", "set-width", {"width": "Lia.dir <> \"lado\" ? 24 : (Lia.dashDX < -0.1 ? -24 : (Lia.dashDX > 0.1 ? 24 : LiaMapa.Width))"}),
                    act("SolidoVaoPonte", "set-y", {"y": "-400"}),
                ]
                + sfx_dash,
            )
        )
        # E9: River water reset when dash finishes over AguaRiacho
        bosque_events.append(
            ev_block(
                [
                    cond("Lia", "compare-instance-variable", {"instance-variable": "dashTimer", "comparison": 3, "value": "0"}),
                    cond("Lia", "is-overlapping-another-object", {"object": "AguaRiacho"}),
                ],
                [
                    act("Lia", "set-position", {"x": "1150", "y": "150"}),
                    act("Lia", "flash", {"on-time": "0.06", "off-time": "0.06", "duration": "0.25"}, beh="Flash"),
                ]
                + sfx_splash,
            )
        )
        # E10: Pedra-Pulsar every 2 seconds (Zona 4, paused when menuAberto > 0)
        sfx_esc = [act("Audio", "play", {"audio-file": "escudo", "loop": "not-looping", "volume": "-4", "stereo-pan": "0", "tag-optional": "\"SFX\""})] if stage >= 5 else []
        bosque_events.append(
            ev_block(
                [
                    cond("System", "every-x-seconds", {"interval-seconds": "2"}),
                    cond("Jogo", "compare-instance-variable", {"instance-variable": "etapa", "comparison": 2, "value": "5"}),
                    cond("Jogo", "compare-instance-variable", {"instance-variable": "menuAberto", "comparison": 0, "value": "0"}),
                    cond("System", "compare-two-values", {"first-value": "abs(Lia.X - 1720)", "comparison": 2, "second-value": "340"}),
                ],
                [
                    act(
                        "System",
                        "create-object",
                        {
                            "object-to-create": "AnelPulsar",
                            "layer": "\"Mundo\"",
                            "x": "1720",
                            "y": "135",
                            "create-hierarchy": False,
                            "template-name": "\"\"",
                        },
                    ),
                    act("AnelPulsar", "set-angle-of-motion", {"angle": "angle(1720, 135, Lia.X, Lia.Y)"}, beh="Bullet"),
                    act("AnelPulsar", "set-speed", {"speed": "135"}, beh="Bullet"),
                ],
            )
        )
        # E11 + E12: AnelPulsar overlap (flat events — 2 events instead of 3!)
        bosque_events.append(
            ev_block(
                [
                    cond("AnelPulsar", "is-overlapping-another-object", {"object": "Lia"}),
                    cond("AnelPulsar", "compare-instance-variable", {"instance-variable": "refletido", "comparison": 0, "value": "0"}),
                    cond("Lia", "compare-instance-variable", {"instance-variable": "escudo", "comparison": 0, "value": "1"}),
                ],
                [
                    act("AnelPulsar", "set-instvar-value", {"instance-variable": "refletido", "value": "1"}),
                    act("AnelPulsar", "set-angle-of-motion", {"angle": "AnelPulsar.Bullet.AngleOfMotion + 180"}, beh="Bullet"),
                    act("CortinaLuz", "destroy"),
                    act("Jogo", "set-instvar-value", {"instance-variable": "etapa", "value": "max(Jogo.etapa, 5)"}),
                    call_fn("Fala", ["\"pedra_ok\""]),
                ]
                + sfx_esc,
            )
        )
        bosque_events.append(
            ev_block(
                [
                    cond("AnelPulsar", "is-overlapping-another-object", {"object": "Lia"}),
                    cond("AnelPulsar", "compare-instance-variable", {"instance-variable": "refletido", "comparison": 0, "value": "0"}),
                    cond("Lia", "compare-instance-variable", {"instance-variable": "escudo", "comparison": 0, "value": "0"}),
                ],
                [
                    act("AnelPulsar", "destroy"),
                    act("Lia", "set-x", {"x": "max(1456, Lia.X - 32)"}),
                    act("Lia", "flash", {"on-time": "0.05", "off-time": "0.05", "duration": "0.2"}, beh="Flash"),
                ],
            )
        )

    # E13: Unified Every-tick controller (2-chunk map streaming, viewport activity culling, bridge-gap dash clearance, Y-axis mirror fix)
    can_move_expr = "(Jogo.emFala = 0) & (Jogo.painelAtivo = 0) & (Jogo.menuAberto = 0) & (Lia.escudo = 0) & (Lia.dashTimer <= 0)"
    dash_max_x = "Jogo.etapa < 2 ? 446 : Jogo.etapa < 5 ? 1842 : Jogo.runaAtual < 4 ? 2304 : 3174"
    zone_stream_expr = "Self.slot = 0 ? clamp(int(Lia.X / 480), 0, 6) : clamp(int(Lia.X / 480) + (Lia.X % 480 >= 240 ? 1 : -1), 0, 6)"
    tick_actions: list[dict[str, Any]] = [
        # Stream only the 2 active map chunks around Lia.X!
        act("ZonaBosque", "set-x", {"x": f"({zone_stream_expr}) * 480"}),
        act("ZonaBosque", "set-animation-frame", {"frame-number": zone_stream_expr}),
        act("Lia", "set-position", {"x": f"(Jogo.menuAberto = 0) & (Lia.dashTimer > 0) ? clamp(Lia.X + Lia.dashDX * 560 * dt, 12, {dash_max_x}) : Lia.X", "y": "(Jogo.menuAberto = 0) & (Lia.dashTimer > 0) ? clamp(Lia.Y + Lia.dashDY * 560 * dt, 92, 210) : Lia.Y"}),
        act("Lia", "set-max-speed", {"max-speed": f"{can_move_expr} ? (Lia.correndo = 1 ? 130 : 80) : 0"}, beh="8Direction"),
        act("Lia", "set-vector-x", {"vector-x": f"{can_move_expr} ? Lia.8Direction.VectorX : 0"}, beh="8Direction"),
        act("Lia", "set-vector-y", {"vector-y": f"{can_move_expr} ? Lia.8Direction.VectorY : 0"}, beh="8Direction"),
        act("Lia", "set-instvar-value", {"instance-variable": "dir", "value": "(Lia.dashTimer <= 0) & (Lia.8Direction.Speed > 4) ? (abs(Lia.8Direction.VectorX) >= abs(Lia.8Direction.VectorY) ? \"lado\" : (Lia.8Direction.VectorY > 0 ? \"frente\" : \"costas\")) : Lia.dir"}),
        act("LiaMapa", "set-position", {"x": "Lia.X", "y": "Lia.Y"}),
        act("LiaMapa", "set-width", {"width": "Lia.dir <> \"lado\" ? 24 : (Lia.8Direction.VectorX < -1 ? -24 : (Lia.8Direction.VectorX > 1 ? 24 : LiaMapa.Width))"}),
        act("LiaMapa", "set-animation", {"animation": "(Lia.dashTimer > 0 ? \"dash_\" : Lia.escudo = 1 ? \"escudo_\" : Lia.8Direction.Speed > 4 ? (Lia.correndo = 1 ? \"correr_\" : \"andar_\") : \"parada_\") & Lia.dir & (Jogo.temEspada = 1 ? \"_esp\" : \"\")", "from": "current-frame"}),
    ]
    if stage >= 2:
        tick_actions.extend([
            # Lift SolidoVaoPonte out of the way while dashing so 8Direction Solid push-out never blocks the jump across the bridge!
            act("SolidoVaoPonte", "set-y", {"y": "Lia.dashTimer > 0 ? -400 : 84"}),
            act("EfeitoMagia", "set-position", {"x": "Lia.X", "y": "Lia.Y - 14"}),
            act("EfeitoMagia", "set-opacity", {"opacity": "Lia.escudo * 100"}),
            act("EfeitoMagia", "set-visible", {"visibility": "visible"}),
            act("PromptInteragir", "set-opacity", {"opacity": "0"}),
            # Viewport activity culling: off-screen (>320px away) ambient sprites & foliage pause & cull automatically!
            act("AmbienteBosque", "set-opacity", {"opacity": "abs(Self.X - Lia.X) < 320 ? 100 : 0"}),
            act("AmbienteBosque", "set-animation-speed", {"speed": "abs(Self.X - Lia.X) < 320 ? 4 : 0"}),
            act("FolhaVento", "set-opacity", {"opacity": "abs(Self.X - Lia.X) < 320 ? 100 : 0"}),
            act("FolhaVento", "set-animation-speed", {"speed": "(abs(Self.X - Lia.X) < 320) & (BrisaVento.Count > 0) & (abs(Self.X - BrisaVento.X) < 125) ? 7 : (Self.AnimationFrame = 0 ? 0 : 5)"}),
        ])
    tick_actions.extend([
        act("Lia", "set-instvar-value", {"instance-variable": "dashTimer", "value": "Jogo.menuAberto = 0 ? max(0, Lia.dashTimer - dt) : Lia.dashTimer"}),
        act("Lia", "set-instvar-value", {"instance-variable": "recargaDash", "value": "Jogo.menuAberto = 0 ? max(0, Lia.recargaDash - dt) : Lia.recargaDash"}),
        act("Lia", "set-instvar-value", {"instance-variable": "correndo", "value": "0"}),
        act("Lia", "set-instvar-value", {"instance-variable": "escudo", "value": "0"}),
    ])
    bosque_events.append(ev_block([cond("System", "every-tick")], tick_actions))

    # Stage 2+: Interactive [F] Prompt & Auto-Triggers, Portão das Contas & Dialogue Completion
    if stage >= 2:
        # E14 + E15 + E16: Show floating [F] prompt on interactive Gatilho (auto=0); trigger auto=1 once; trigger auto=0 on [F] (repeatable!)
        auto_actions: list[dict[str, Any]] = [
            act("Gatilho", "set-instvar-value", {"instance-variable": "ativo", "value": "0"}),
        ]
        if stage >= 4:
            auto_actions.extend([
                act("Jogo", "set-instvar-value", {"instance-variable": "temEspada", "value": "Gatilho.id = \"santuario\" ? 1 : Jogo.temEspada"}),
                act("Jogo", "set-instvar-value", {"instance-variable": "etapa", "value": "Gatilho.id = \"santuario\" ? 6 : Jogo.etapa"}),
                act("EspadaItem", "set-y", {"y": "Gatilho.id = \"santuario\" ? -400 : EspadaItem.Y"}),
                act("CenaEspada", "set-opacity", {"opacity": "Gatilho.id = \"santuario\" ? 100 : CenaEspada.Opacity"}),
            ])
        auto_actions.append(
            call_fn("Fala", ["Gatilho.id = \"santuario\" ? \"espada\" : Gatilho.id = \"tobias\" ? \"tobias_intro\" : Gatilho.id"])
        )

        bosque_events.append(
            ev_block(
                [
                    cond("Lia", "is-overlapping-another-object", {"object": "Gatilho"}),
                    cond("Jogo", "compare-instance-variable", {"instance-variable": "emFala", "comparison": 0, "value": "0"}),
                    cond("Jogo", "compare-instance-variable", {"instance-variable": "painelAtivo", "comparison": 0, "value": "0"}),
                    cond("Jogo", "compare-instance-variable", {"instance-variable": "menuAberto", "comparison": 0, "value": "0"}),
                ],
                [
                    act("PromptInteragir", "set-position", {"x": "Gatilho.X", "y": "Gatilho.Y - 30"}),
                    act("PromptInteragir", "set-opacity", {"opacity": "Gatilho.auto = 0 ? 100 : 0"}),
                ],
                children=[
                    # E15: Story auto-triggers (ponte_antes, ponte_depois, pedra_antes, santuario, tobias)
                    ev_block(
                        [
                            cond("Gatilho", "compare-instance-variable", {"instance-variable": "auto", "comparison": 0, "value": "1"}),
                            cond("Gatilho", "compare-instance-variable", {"instance-variable": "ativo", "comparison": 0, "value": "1"}),
                        ],
                        auto_actions,
                    ),
                    # E16: Explicit [F] interaction (Arquimedes, Placa 1, Placa 2, Mancha do Borrão, Altar dos Dados)
                    ev_block(
                        [
                            cond("Gatilho", "compare-instance-variable", {"instance-variable": "auto", "comparison": 0, "value": "0"}),
                            cond("Keyboard", "key-is-down", {"key": 70}),
                        ],
                        [
                            call_fn("Fala", ["Gatilho.id = \"altar\" ? \"portao_intro\" : Gatilho.id"]),
                        ],
                    ),
                ],
            )
        )

        # E17 + E18 + E19: Portão das Contas confirmation (3 flat events — saves 2 events vs nested tree!)
        if stage >= 3:
            sfx_ok = [act("Audio", "play", {"audio-file": "acerto", "loop": "not-looping", "volume": "-3", "stereo-pan": "0", "tag-optional": "\"SFX\""})] if stage >= 5 else []
            sfx_portao = [act("Audio", "play", {"audio-file": "portao", "loop": "not-looping", "volume": "-2", "stereo-pan": "0", "tag-optional": "\"SFX\""})] if stage >= 5 else []
            sfx_quase = [act("Audio", "play", {"audio-file": "quase", "loop": "not-looping", "volume": "-3", "stereo-pan": "0", "tag-optional": "\"SFX\""})] if stage >= 5 else []
            # E17: Exact answer on runes 1..3 -> light rune and advance to next rune
            bosque_events.append(
                ev_block(
                    [
                        cond("Jogo", "compare-instance-variable", {"instance-variable": "confirmou", "comparison": 0, "value": "1"}),
                        cond("Jogo", "compare-instance-variable", {"instance-variable": "resultado", "comparison": 0, "value": "Jogo.alvo"}),
                        cond("Jogo", "compare-instance-variable", {"instance-variable": "runaAtual", "comparison": 2, "value": "3"}),
                    ],
                    [
                        act("Jogo", "set-instvar-value", {"instance-variable": "confirmou", "value": "0"}),
                        act("Jogo", "add-to-instvar", {"instance-variable": "runaAtual", "value": "1"}),
                        act("RunaPortao", "set-animation-frame", {"frame-number": "Self.idx < Jogo.runaAtual ? 1 : 0"}),
                        call_fn("Painel", ["\"R\" & str(Jogo.runaAtual + 1)"]),
                    ]
                    + sfx_ok,
                )
            )
            # E18: Exact answer on 4th rune -> light 4th rune, hide panel, sink Portao & speak portao_fim
            bosque_events.append(
                ev_block(
                    [
                        cond("Jogo", "compare-instance-variable", {"instance-variable": "confirmou", "comparison": 0, "value": "1"}),
                        cond("Jogo", "compare-instance-variable", {"instance-variable": "resultado", "comparison": 0, "value": "Jogo.alvo"}),
                        cond("Jogo", "compare-instance-variable", {"instance-variable": "runaAtual", "comparison": 5, "value": "3"}),
                    ],
                    [
                        act("Jogo", "set-instvar-value", {"instance-variable": "confirmou", "value": "0"}),
                        act("Jogo", "add-to-instvar", {"instance-variable": "runaAtual", "value": "1"}),
                        act("RunaPortao", "set-animation-frame", {"frame-number": "Self.idx < Jogo.runaAtual ? 1 : 0"}),
                        act("Jogo", "set-instvar-value", {"instance-variable": "painelAtivo", "value": "0"}),
                        act("PainelFundo", "set-visible", {"visibility": "invisible"}),
                        act("Dado", "set-visible", {"visibility": "invisible"}),
                        act("BotaoOp", "set-visible", {"visibility": "invisible"}),
                        act("TextoConta", "set-visible", {"visibility": "invisible"}),
                        act("TextoAlvo", "set-visible", {"visibility": "invisible"}),
                        act("Portao", "set-collisions-enabled", {"collisions": "disabled"}),
                        act(
                            "Portao",
                            "tween-one-property",
                            {
                                "tags": "\"afundar\"",
                                "property": "y",
                                "end-value": "340",
                                "time": "0.9",
                                "ease": "easeinquad",
                                "destroy-on-complete": "no",
                                "loop": "no",
                                "ping-pong": "no",
                                "repeat-count": "1",
                            },
                            beh="Tween",
                        ),
                        call_fn("Fala", ["\"portao_fim\""]),
                    ]
                    + sfx_portao,
                )
            )
            # E19: Non-exact answer -> keep panel open & give gentle Arquimedes feedback
            bosque_events.append(
                ev_block(
                    [cond("Jogo", "compare-instance-variable", {"instance-variable": "confirmou", "comparison": 0, "value": "1"})],
                    [
                        act("Jogo", "set-instvar-value", {"instance-variable": "confirmou", "value": "0"}),
                        call_fn("Fala", ["\"portao_erro\""]),
                    ]
                    + sfx_quase,
                )
            )

        # E20 + E21 + E22: Dialogue completion on Bosque
        bosque_after_actions: list[dict[str, Any]] = [
            act("Jogo", "set-instvar-value", {"instance-variable": "falaFim", "value": "0"}),
            act("Jogo", "set-instvar-value", {"instance-variable": "etapa", "value": "Jogo.fala = \"zona1\" ? max(Jogo.etapa, 2) : Jogo.etapa"}),
            act("BloqueioZona1", "set-y", {"y": "Jogo.fala = \"zona1\" ? -400 : BloqueioZona1.Y"}),
        ]
        if stage >= 4:
            bosque_after_actions.append(act("CenaEspada", "set-opacity", {"opacity": "0"}))
        bosque_after_dlg: list[dict[str, Any]] = []
        if stage >= 3:
            bosque_after_dlg.append(
                ev_block(
                    [
                        cond("Jogo", "compare-instance-variable", {"instance-variable": "fala", "comparison": 0, "value": "\"portao_intro\""}),
                        cond("Jogo", "compare-instance-variable", {"instance-variable": "runaAtual", "comparison": 2, "value": "4"}),
                    ],
                    [call_fn("Painel", ["\"R\" & str(Jogo.runaAtual + 1)"])],
                )
            )
        if stage >= 4:
            bosque_after_dlg.append(
                ev_block(
                    [cond("Jogo", "compare-instance-variable", {"instance-variable": "fala", "comparison": 0, "value": "\"tobias_intro\""})],
                    ([act("Audio", "stop", {"tag": "\"BGM\""})] if stage >= 5 else [])
                    + [act("System", "go-to-layout", {"layout": "Batalha"})],
                )
            )
        bosque_events.append(
            ev_block(
                [cond("Jogo", "compare-instance-variable", {"instance-variable": "falaFim", "comparison": 0, "value": "1"})],
                bosque_after_actions,
                children=bosque_after_dlg,
            )
        )

        # E23: Natural periodic wind gust (BrisaVento) sweeping left-to-right across the clearing & rustling trees/bushes!
        bosque_events.append(
            ev_block(
                [
                    cond("System", "every-x-seconds", {"interval-seconds": "random(5.5, 9.5)"}),
                    cond("Jogo", "compare-instance-variable", {"instance-variable": "menuAberto", "comparison": 0, "value": "0"}),
                ],
                [
                    act(
                        "System",
                        "create-object",
                        {
                            "object-to-create": "BrisaVento",
                            "layer": "\"Mundo\"",
                            "x": "clamp(Lia.X - 245, 8, 3080)",
                            "y": "random(96, 194)",
                            "create-hierarchy": False,
                            "template-name": "\"\"",
                        },
                    ),
                    act("BrisaVento", "set-speed", {"speed": "random(115, 145)"}, beh="Bullet"),
                    act("BrisaVento", "set-angle-of-motion", {"angle": "random(-6, 6)"}, beh="Bullet"),
                    act("BrisaVento", "start-fade", beh="Fade"),
                ],
            )
        )
        # E24: Natural periodic butterfly (Borboleta) emerging from the upper tree canopy & fluttering diagonally across the map!
        bosque_events.append(
            ev_block(
                [
                    cond("System", "every-x-seconds", {"interval-seconds": "random(4.5, 8.5)"}),
                    cond("Jogo", "compare-instance-variable", {"instance-variable": "menuAberto", "comparison": 0, "value": "0"}),
                ],
                [
                    act(
                        "System",
                        "create-object",
                        {
                            "object-to-create": "Borboleta",
                            "layer": "\"Mundo\"",
                            "x": "clamp(Lia.X + random(-170, 170), 40, 3260)",
                            "y": "62",
                            "create-hierarchy": False,
                            "template-name": "\"\"",
                        },
                    ),
                    act("Borboleta", "set-enabled", {"state": "enabled"}, beh="Bullet"),
                    act("Borboleta", "set-speed", {"speed": "random(30, 48)"}, beh="Bullet"),
                    act("Borboleta", "set-angle-of-motion", {"angle": "random(1) < 0.5 ? random(28, 62) : random(118, 152)"}, beh="Bullet"),
                    act("Borboleta", "start-fade", beh="Fade"),
                ],
            )
        )

    write_json(ROOT / "eventSheets" / "FolhaBosque.json", {"name": "FolhaBosque", "events": bosque_events, "sid": next_sid()})

    # 4C. FolhaHistoria (3 events) & FolhaBatalha (7 events) — Stage 4+
    if stage >= 4:
        event_sheets.insert(0, "FolhaHistoria")
        hist_bgm = (
            [
                act("Audio", "stop", {"tag": "\"BGM\""}),
                act("Audio", "play", {"audio-file": "santuario_sinos", "loop": "looping", "volume": "-5", "stereo-pan": "0", "tag-optional": "\"BGM\""}),
            ]
            if stage >= 5
            else []
        )
        hist_events: list[dict[str, Any]] = [
            comment("Prólogo (etapa 0: quadros 1-3) e Final (etapa 7: quadros 1-4) com música CC0 e retorno ao Menu"),
            include_sheet("FolhaComum"),
            # E1: Init Historia scene & music
            ev_block(
                [cond("AJAX", "on-completed", {"tag": "\"desafios\""})],
                hist_bgm
                + [
                    act("QuadroHistoria", "set-animation", {"animation": "Jogo.etapa = 0 ? \"prologo\" : \"final\"", "from": "beginning"}),
                    act("QuadroHistoria", "set-animation-frame", {"frame-number": "0"}),
                    call_fn("Fala", ["Jogo.etapa = 0 ? \"prologo_1\" : \"final_1\""]),
                ],
            ),
            # E2: Advance to next illustration panel
            ev_block(
                [
                    cond("Jogo", "compare-instance-variable", {"instance-variable": "falaFim", "comparison": 0, "value": "1"}),
                    cond("System", "compare-two-values", {"first-value": "QuadroHistoria.AnimationFrame", "comparison": 2, "second-value": "Jogo.etapa = 0 ? 2 : 3"}),
                ],
                [
                    act("Jogo", "set-instvar-value", {"instance-variable": "falaFim", "value": "0"}),
                    act("QuadroHistoria", "set-animation-frame", {"frame-number": "QuadroHistoria.AnimationFrame + 1"}),
                    call_fn("Fala", ["(Jogo.etapa = 0 ? \"prologo_\" : \"final_\") & str(QuadroHistoria.AnimationFrame + 1)"]),
                ],
            ),
            # E3: End of prologue -> Bosque; end of finale -> Menu
            ev_block(
                [cond("Jogo", "compare-instance-variable", {"instance-variable": "falaFim", "comparison": 0, "value": "1"})],
                [
                    act("Jogo", "set-instvar-value", {"instance-variable": "falaFim", "value": "0"}),
                    act("Jogo", "set-instvar-value", {"instance-variable": "etapa", "value": "Jogo.etapa = 0 ? 1 : 0"}),
                ]
                + ([act("Audio", "stop", {"tag": "\"BGM\""})] if stage >= 5 else [])
                + [act("System", "go-to-layout-by-name", {"layout": "Jogo.etapa = 1 ? \"Bosque\" : \"Menu\""})],
            ),
        ]
        write_json(ROOT / "eventSheets" / "FolhaHistoria.json", {"name": "FolhaHistoria", "events": hist_events, "sid": next_sid()})

        event_sheets.append("FolhaBatalha")
        bat_bgm = (
            [
                act("Audio", "stop", {"tag": "\"BGM\""}),
                act("Audio", "play", {"audio-file": "batalha_bgm", "loop": "looping", "volume": "-5", "stereo-pan": "0", "tag-optional": "\"BGM\""}),
            ]
            if stage >= 5
            else []
        )
        bat_sfx_hit = [act("Audio", "play", {"audio-file": "espada", "loop": "not-looping", "volume": "-2", "stereo-pan": "0", "tag-optional": "\"SFX\""})] if stage >= 5 else []
        bat_sfx_def = [act("Audio", "play", {"audio-file": "escudo", "loop": "not-looping", "volume": "-2", "stereo-pan": "0", "tag-optional": "\"SFX\""})] if stage >= 5 else []
        hide_bat_panel = [
            act("Jogo", "set-instvar-value", {"instance-variable": "confirmou", "value": "0"}),
            act("Jogo", "set-instvar-value", {"instance-variable": "painelAtivo", "value": "0"}),
            act("PainelFundo", "set-visible", {"visibility": "invisible"}),
            act("Dado", "set-visible", {"visibility": "invisible"}),
            act("BotaoOp", "set-visible", {"visibility": "invisible"}),
            act("TextoConta", "set-visible", {"visibility": "invisible"}),
        ]
        start_turn_acts = [
            act("LiaBatalha", "set-animation", {"animation": "\"parada\"", "from": "beginning"}),
            act("TobiasBatalha", "set-animation", {"animation": "\"parado\"", "from": "beginning"}),
            act("BarraVidaTobias", "set-width", {"width": "max(0, Jogo.vidaTobias) * 5"}),
            act("BarraVidaLia", "set-width", {"width": "max(0, Jogo.vidaLia) * 5"}),
            act("TextoVidaTobias", "set-text", {"text": "\"Tobias: \" & str(Jogo.vidaTobias) & \"/20\""}),
            act("TextoVidaLia", "set-text", {"text": "\"Lia: \" & str(Jogo.vidaLia) & \"/20\""}),
            call_fn("Painel", ["(Jogo.turno % 2 = 0 ? \"A\" : \"D\") & str((int(Jogo.turno / 2) % 6) + 1)"]),
        ]
        bat_events: list[dict[str, Any]] = [
            comment("Batalha em Turnos contra Tobias (A1..A6 e D1..D6, sem Game Over)"),
            include_sheet("FolhaComum"),
            # E1: Start battle, RPG battle music & first turn (inlined start_turn_acts -> saves 1 event!)
            ev_block(
                [cond("AJAX", "on-completed", {"tag": "\"desafios\""})],
                bat_bgm
                + [
                    act("Jogo", "set-instvar-value", {"instance-variable": "temEspada", "value": "1"}),
                    act("Jogo", "set-instvar-value", {"instance-variable": "vidaLia", "value": "20"}),
                    act("Jogo", "set-instvar-value", {"instance-variable": "vidaTobias", "value": "20"}),
                    act("Jogo", "set-instvar-value", {"instance-variable": "turno", "value": "0"}),
                ]
                + start_turn_acts,
            ),
            # E2: Attack turn (even turno)
            ev_block(
                [
                    cond("Jogo", "compare-instance-variable", {"instance-variable": "confirmou", "comparison": 0, "value": "1"}),
                    cond("System", "compare-two-values", {"first-value": "Jogo.turno % 2", "comparison": 0, "second-value": "0"}),
                ],
                hide_bat_panel
                + [
                    act("LiaBatalha", "set-animation", {"animation": "\"ataque\"", "from": "beginning"}),
                    act("TobiasBatalha", "set-animation", {"animation": "\"dano\"", "from": "beginning"}),
                    act("TobiasBatalha", "flash", {"on-time": "0.06", "off-time": "0.06", "duration": "0.35"}, beh="Flash"),
                    act("Jogo", "set-instvar-value", {"instance-variable": "vidaTobias", "value": "max(0, Jogo.vidaTobias - (abs(Jogo.resultado - Jogo.alvo) = 0 ? 4 : abs(Jogo.resultado - Jogo.alvo) <= 2 ? 2 : 1))"}),
                    act("BarraVidaTobias", "set-width", {"width": "max(0, Jogo.vidaTobias) * 5"}),
                    act("TextoVidaTobias", "set-text", {"text": "\"Tobias: \" & str(Jogo.vidaTobias) & \"/20\""}),
                    call_fn("Fala", ["abs(Jogo.resultado - Jogo.alvo) = 0 ? \"bat_exato\" : abs(Jogo.resultado - Jogo.alvo) <= 2 ? \"bat_quase\" : \"bat_longe\""]),
                ]
                + bat_sfx_hit,
            ),
            # E4: Defense turn (odd turno)
            ev_block(
                [cond("Jogo", "compare-instance-variable", {"instance-variable": "confirmou", "comparison": 0, "value": "1"})],
                hide_bat_panel
                + [
                    act("TobiasBatalha", "set-animation", {"animation": "\"ataque\"", "from": "beginning"}),
                    act("LiaBatalha", "set-animation", {"animation": "abs(Jogo.resultado - Jogo.alvo) = 0 ? \"defesa\" : \"dano\"", "from": "beginning"}),
                    act("Jogo", "set-instvar-value", {"instance-variable": "vidaTobias", "value": "abs(Jogo.resultado - Jogo.alvo) = 0 ? max(1, Jogo.vidaTobias - 1) : Jogo.vidaTobias"}),
                    act("Jogo", "set-instvar-value", {"instance-variable": "vidaLia", "value": "max(0, Jogo.vidaLia - (abs(Jogo.resultado - Jogo.alvo) = 0 ? 0 : abs(Jogo.resultado - Jogo.alvo) <= 2 ? 3 : 6))"}),
                    act("BarraVidaTobias", "set-width", {"width": "max(0, Jogo.vidaTobias) * 5"}),
                    act("BarraVidaLia", "set-width", {"width": "max(0, Jogo.vidaLia) * 5"}),
                    act("TextoVidaTobias", "set-text", {"text": "\"Tobias: \" & str(Jogo.vidaTobias) & \"/20\""}),
                    act("TextoVidaLia", "set-text", {"text": "\"Lia: \" & str(Jogo.vidaLia) & \"/20\""}),
                    call_fn("Fala", ["abs(Jogo.resultado - Jogo.alvo) = 0 ? \"bat_def_ok\" : abs(Jogo.resultado - Jogo.alvo) <= 2 ? \"bat_quase\" : \"bat_longe\""]),
                ]
                + bat_sfx_def,
            ),
            # E5: Victory -> Historia (final)
            ev_block(
                [
                    cond("Jogo", "compare-instance-variable", {"instance-variable": "falaFim", "comparison": 0, "value": "1"}),
                    cond("Jogo", "compare-instance-variable", {"instance-variable": "vidaTobias", "comparison": 3, "value": "0"}),
                ],
                [
                    act("Jogo", "set-instvar-value", {"instance-variable": "falaFim", "value": "0"}),
                    act("Jogo", "set-instvar-value", {"instance-variable": "etapa", "value": "7"}),
                ]
                + ([act("Audio", "stop", {"tag": "\"BGM\""})] if stage >= 5 else [])
                + [act("System", "go-to-layout", {"layout": "Historia"})],
            ),
            # E6: No Game Over -> Gentle reset if Lia hits 0 HP
            ev_block(
                [
                    cond("Jogo", "compare-instance-variable", {"instance-variable": "falaFim", "comparison": 0, "value": "1"}),
                    cond("Jogo", "compare-instance-variable", {"instance-variable": "vidaLia", "comparison": 3, "value": "0"}),
                    cond("Jogo", "compare-instance-variable", {"instance-variable": "fala", "comparison": 1, "value": "\"bat_zero\""}),
                ],
                [
                    act("Jogo", "set-instvar-value", {"instance-variable": "falaFim", "value": "0"}),
                    act("Jogo", "set-instvar-value", {"instance-variable": "vidaLia", "value": "20"}),
                    act("BarraVidaLia", "set-width", {"width": "100"}),
                    act("TextoVidaLia", "set-text", {"text": "\"Lia: 20/20\""}),
                    call_fn("Fala", ["\"bat_zero\""]),
                ],
            ),
            # E6: Next battle turn
            ev_block(
                [cond("Jogo", "compare-instance-variable", {"instance-variable": "falaFim", "comparison": 0, "value": "1"})],
                [
                    act("Jogo", "set-instvar-value", {"instance-variable": "falaFim", "value": "0"}),
                    act("Jogo", "add-to-instvar", {"instance-variable": "turno", "value": "1"}),
                ]
                + start_turn_acts,
            ),
        ]
        write_json(ROOT / "eventSheets" / "FolhaBatalha.json", {"name": "FolhaBatalha", "events": bat_events, "sid": next_sid()})

    # ---------- 5. PROJECT.C3PROJ ----------
    used_addons = [
        {"type": "plugin", "id": "Sprite", "name": "Sprite", "author": "Scirra", "bundled": False},
        {"type": "plugin", "id": "Text", "name": "Text", "author": "Scirra", "bundled": False},
        {"type": "plugin", "id": "Keyboard", "name": "Keyboard", "author": "Scirra", "bundled": False},
        {"type": "plugin", "id": "Mouse", "name": "Mouse", "author": "Scirra", "bundled": False},
        {"type": "behavior", "id": "EightDir", "name": "8 Direction", "author": "Scirra", "bundled": False},
        {"type": "behavior", "id": "solid", "name": "Solid", "author": "Scirra", "bundled": False},
        {"type": "behavior", "id": "scrollto", "name": "Scroll To", "author": "Scirra", "bundled": False},
        {"type": "behavior", "id": "bound", "name": "Bound to layout", "author": "Scirra", "bundled": False},
        {"type": "behavior", "id": "Flash", "name": "Flash", "author": "Scirra", "bundled": False},
        {"type": "behavior", "id": "Timer", "name": "Timer", "author": "Scirra", "bundled": False},
    ]
    if stage >= 2:
        used_addons.extend([
            {"type": "plugin", "id": "AJAX", "name": "AJAX", "author": "Scirra", "bundled": False},
            {"type": "plugin", "id": "Json", "name": "JSON", "author": "Scirra", "bundled": False},
            {"type": "behavior", "id": "Bullet", "name": "Bullet", "author": "Scirra", "bundled": False},
            {"type": "behavior", "id": "Sin", "name": "Sine", "author": "Scirra", "bundled": False},
            {"type": "behavior", "id": "Fade", "name": "Fade", "author": "Scirra", "bundled": False},
        ])
    if stage >= 3:
        used_addons.append({"type": "behavior", "id": "Tween", "name": "Tween", "author": "Scirra", "bundled": False})
    if stage >= 5:
        used_addons.append({"type": "plugin", "id": "Audio", "name": "Audio", "author": "Scirra", "bundled": False})

    general_files = []
    if stage >= 2:
        general_files.append({"name": "falas.json", "type": "application/json", "sid": next_sid(), "file-info": {"purpose": "none"}})
    if stage >= 3:
        general_files.append({"name": "desafios.json", "type": "application/json", "sid": next_sid(), "file-info": {"purpose": "none"}})

    sound_items = []
    music_items = []
    if stage >= 5:
        for sfx in ["passo", "dash", "escudo", "dado", "acerto", "quase", "portao", "espada"]:
            if (ROOT / "sounds" / f"{sfx}.webm").is_file():
                sound_items.append({"name": f"{sfx}.webm", "type": "audio/webm; codecs=opus", "sid": next_sid(), "file-info": {"purpose": "none"}})
        for bgm in ["menu_bgm", "bosque_bgm", "batalha_bgm", "santuario_sinos"]:
            if (ROOT / "music" / f"{bgm}.webm").is_file():
                music_items.append({"name": f"{bgm}.webm", "type": "audio/webm; codecs=opus", "sid": next_sid(), "file-info": {"purpose": "none"}})

    c3proj = {
        "projectFormatVersion": 1,
        "savedWithRelease": 47604,
        "name": "Lia em Matematics - Missao 1",
        "runtime": "c3",
        "useWorker": "auto",
        "bundleAddons": False,
        "usedAddons": used_addons,
        "uniqueId": "liamatem001",
        "objectTypes": {"items": [ot["name"] for ot in ots], "subfolders": []},
        "functionsName": "Functions",
        "autosaveData": None,
        "containers": [],
        "families": {"items": [], "subfolders": []},
        "layouts": {"items": layouts_list, "subfolders": []},
        "eventSheets": {"items": event_sheets, "subfolders": []},
        "rootFileFolders": {
            "script": {"items": [], "subfolders": []},
            "sound": {"items": sound_items, "subfolders": []},
            "music": {"items": music_items, "subfolders": []},
            "video": {"items": [], "subfolders": []},
            "font": {"items": [], "subfolders": []},
            "icon": [
                {"name": "icon-16.png", "type": "image/png", "sid": next_sid(), "icon-info": {"purpose": "app-icon"}},
                {"name": "icon-32.png", "type": "image/png", "sid": next_sid(), "icon-info": {"purpose": "app-icon"}},
                {"name": "icon-128.png", "type": "image/png", "sid": next_sid(), "icon-info": {"purpose": "app-icon"}},
                {"name": "icon-256.png", "type": "image/png", "sid": next_sid(), "icon-info": {"purpose": "app-icon"}},
                {"name": "loading-logo.png", "type": "image/png", "sid": next_sid(), "icon-info": {"purpose": "loading-logo"}},
            ],
            "general": {"items": general_files, "subfolders": []},
        },
        "timelines": {"items": [], "subfolders": []},
        "flowcharts": {"items": [], "subfolders": []},
        "models3d": {"items": [], "subfolders": []},
        "properties": {
            "description": "Lia em Matematics — Missão 1: A Espada Unitária",
            "version": "1.0.0.0",
            "autoIncrementVersion": False,
            "author": "Lia em Matematics",
            "authorEmail": "",
            "authorWebsite": "",
            "appId": "com.matematics.lia.missao1",
            "pixelRounding": True,
            "zAxisScale": "normalized",
            "fov": 0.7853981633974483,
            "useLoaderLayout": False,
            "fullscreenMode": "letterbox-integer-scale",
            "fullscreenQuality": "low",
            "viewportFit": "auto",
            "backgroundColor": [0.10, 0.08, 0.14, 1],
            "splashColor": [0.10, 0.08, 0.14, 1],
            "useThemeColor": False,
            "themeColor": [0.43, 0.90, 0.87, 1],
            "orientations": "landscape",
            "webgpu": "auto",
            "multitexturing": "auto",
            "gpuPreference": "high-performance",
            "framerateMode": "vsync",
            "fixedFramerate": 60,
            "sampling": "nearest",
            "downscaling": "medium",
            "renderingMode": "auto",
            "anisotropicFiltering": "auto",
            "zNear": 1,
            "zFar": 10000,
            "maxSpriteSheetSize": 2048,
            "loaderStyle": "splash",
            "preloadSounds": True,
            "uidAllocationMode": "increment",
            "cordovaiOSScheme": "app",
            "cordovaAndroidScheme": "https",
            "exportFileStructure": "folders",
            "scriptsType": "module",
        },
        "viewportWidth": 480,
        "viewportHeight": 270,
        "firstLayout": "Menu" if stage >= 4 else "Bosque",
    }
    # Fix icon folder object format to match Scirra's {"items": [...], "subfolders": []}
    c3proj["rootFileFolders"]["icon"] = {
        "items": c3proj["rootFileFolders"]["icon"],
        "subfolders": [],
    }
    write_json(ROOT / "project.c3proj", c3proj)
    print(f"Built Construct 3 project for Stage {stage} at {ROOT}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", type=int, required=True, choices=[1, 2, 3, 4, 5])
    args = ap.parse_args()
    build_stage(args.stage)
    return 0


if __name__ == "__main__":
    sys.exit(main())
