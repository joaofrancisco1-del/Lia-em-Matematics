#!/usr/bin/env python3
"""Verify Construct 3 Free Edition (verified email) constraints + validate.mjs + asset parity."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

import os, shutil
NODE_BIN = shutil.which("node") or "node"
VALIDATE_MJS = os.environ.get("C3_VALIDATE_MJS", "")


def count_events(events: list[dict]) -> tuple[int, int]:
    """Return (actual_event_blocks_and_functions, groups_count)."""
    blocks = 0
    groups = 0
    for ev in events:
        et = ev.get("eventType")
        if et in ("block", "function-block"):
            blocks += 1
        elif et == "group":
            groups += 1
        if "children" in ev and isinstance(ev["children"], list):
            cb, cg = count_events(ev["children"])
            blocks += cb
            groups += cg
    return blocks, groups


def main() -> int:
    proj_dir = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "lia-em-matematics").resolve()
    errors: list[str] = []
    warnings: list[str] = []

    # 1. Run official construct3-typescript validate.mjs (when available)
    if VALIDATE_MJS and Path(VALIDATE_MJS).is_file():
        proc = subprocess.run(
            [NODE_BIN, VALIDATE_MJS, str(proj_dir)],
            capture_output=True,
            text=True,
            check=False,
        )
        print("=== validate.mjs ===")
        print(proc.stdout.strip())
        if proc.stderr.strip():
            print(proc.stderr.strip())
        if proc.returncode != 0:
            errors.append(f"validate.mjs failed with exit code {proc.returncode}")

    c3proj_path = proj_dir / "project.c3proj"
    if not c3proj_path.is_file():
        print("ERROR: missing project.c3proj")
        return 1
    c3 = json.loads(c3proj_path.read_text(encoding="utf-8"))

    # 2. Check Free Edition limits: Families = 0, Effects = 0, Scripts = 0, Viewport = 480x270, nearest, letterbox-integer-scale
    fam_items = c3.get("families", {}).get("items", [])
    if fam_items:
        errors.append(f"Free edition forbids Families, found: {fam_items}")
    script_items = c3.get("rootFileFolders", {}).get("script", {}).get("items", [])
    if script_items:
        errors.append(f"Expected 0 JS/TS scripts for Free edition compatibility, found: {script_items}")
    effect_addons = [a for a in c3.get("usedAddons", []) if a.get("type") == "effect"]
    if effect_addons:
        errors.append(f"Expected 0 effect addons, found: {effect_addons}")

    if c3.get("viewportWidth") != 480 or c3.get("viewportHeight") != 270:
        errors.append(f"Expected viewport 480x270, got {c3.get('viewportWidth')}x{c3.get('viewportHeight')}")
    props = c3.get("properties", {})
    if props.get("sampling") != "nearest":
        errors.append(f"Expected sampling='nearest', got {props.get('sampling')!r}")
    if props.get("fullscreenMode") != "letterbox-integer-scale":
        errors.append(f"Expected fullscreenMode='letterbox-integer-scale', got {props.get('fullscreenMode')!r}")

    # 3. Audit Event Sheets (<= 50 events total + Construct 3 expression/schema lint)
    total_events = 0
    total_groups = 0
    sheet_breakdown: dict[str, dict[str, int]] = {}
    global_functions: dict[str, str] = {}
    COMBO_ONLY_ACTIONS = {
        ("set-enabled", "state"): {"enabled", "disabled"},
        ("set-mirrored", "state"): {"mirrored", "not-mirrored"},
        ("set-visible", "visibility"): {"visible", "invisible"},
        ("set-collisions-enabled", "collisions"): {"enabled", "disabled"},
        ("simulate-control", "control"): {"left", "right", "up", "down", "up-left", "up-right", "down-left", "down-right"},
    }

    def lint_events(sheet_name: str, evs: list[dict]) -> None:
        for ev in evs:
            if ev.get("eventType") == "function-block":
                fname = ev.get("functionName", "")
                if fname in global_functions:
                    errors.append(
                        f"Duplicate global function '{fname}' in {sheet_name} (already defined in {global_functions[fname]})"
                    )
                else:
                    global_functions[fname] = sheet_name
            for kind in ("conditions", "actions"):
                for item in ev.get(kind, []):
                    aid = item.get("id") or item.get("callFunction") or ""
                    params = item.get("parameters", {})
                    pairs = params.items() if isinstance(params, dict) else enumerate(params)
                    for pk, pv in pairs:
                        if isinstance(pv, str):
                            if "/=" in pv or "!=" in pv:
                                errors.append(f"{sheet_name} ({aid}.{pk}): invalid C3 inequality operator (use '<>'): {pv}")
                            if "Keyboard.IsKeyDown" in pv:
                                errors.append(f"{sheet_name} ({aid}.{pk}): Keyboard.IsKeyDown is not a valid C3 expression")
                            if ".IsMirrored" in pv:
                                errors.append(f"{sheet_name} ({aid}.{pk}): .IsMirrored is not a valid C3 expression (use .Width < 0)")
                            if isinstance(pk, str) and (aid, pk) in COMBO_ONLY_ACTIONS and pv not in COMBO_ONLY_ACTIONS[(aid, pk)]:
                                errors.append(f"{sheet_name} ({aid}.{pk}): combo param must be one of {sorted(COMBO_ONLY_ACTIONS[(aid, pk)])}, got {pv!r}")
            if "children" in ev and isinstance(ev["children"], list):
                lint_events(sheet_name, ev["children"])

    es_dir = proj_dir / "eventSheets"
    if es_dir.is_dir():
        for ef in sorted(es_dir.glob("*.json")):
            es = json.loads(ef.read_text(encoding="utf-8"))
            sname = es.get("name", ef.stem)
            b, g = count_events(es.get("events", []))
            total_events += b
            total_groups += g
            sheet_breakdown[sname] = {"events": b, "groups": g}
            lint_events(sname, es.get("events", []))

    if total_events > 50:
        errors.append(f"Event count {total_events} exceeds Construct 3 Free Edition cap of 50!")

    # 4. Audit Layouts (<= 2 layers each, Mundo + HUD parallax 0x0, plus global Json nonworld-instances)
    lay_dir = proj_dir / "layouts"
    layout_summary: dict[str, list[str]] = {}
    nonworld_types: set[str] = set()
    if lay_dir.is_dir():
        for lf in sorted(lay_dir.glob("*.json")):
            lay = json.loads(lf.read_text(encoding="utf-8"))
            for nw in lay.get("nonworld-instances", []):
                if nw.get("type"):
                    nonworld_types.add(nw["type"])
            layers = lay.get("layers", [])
            layer_names = [l.get("name") for l in layers]
            layout_summary[lay.get("name", lf.stem)] = layer_names
            if len(layers) > 2:
                errors.append(f"Layout {lay.get('name')} has {len(layers)} layers (Free Edition max is 2)")
            for l in layers:
                if l.get("effectTypes"):
                    errors.append(f"Layout {lay.get('name')} layer {l.get('name')} has effects")
                if l.get("name") == "HUD":
                    if l.get("parallaxX") != 0 or l.get("parallaxY") != 0:
                        errors.append(f"Layout {lay.get('name')} HUD layer must have parallax 0x0")

    # 5. Audit Object Types & exact image files on disk
    img_dir = proj_dir / "images"
    ot_dir = proj_dir / "objectTypes"
    checked_images = 0
    if ot_dir.is_dir():
        for of in sorted(ot_dir.glob("*.json")):
            ot = json.loads(of.read_text(encoding="utf-8"))
            name = ot.get("name", "")
            pid = ot.get("plugin-id", "")
            if pid == "Json" and name not in nonworld_types:
                errors.append(
                    f"Json ObjectType '{name}' has 0 instances in any layout's nonworld-instances (parse/Get/ArraySize will be silent no-ops!)"
                )
            if ot.get("effectTypes"):
                errors.append(f"ObjectType {name} has effects")
            if pid == "Sprite":
                for anim in ot.get("animations", {}).get("items", []):
                    aname = anim.get("name", "Default")
                    for idx, fr in enumerate(anim.get("frames", [])):
                        fname = f"{name.lower()}-{aname.lower()}-{idx:03d}.png"
                        fpath = img_dir / fname
                        if not fpath.is_file():
                            errors.append(f"Missing sprite image: images/{fname}")
                        else:
                            with Image.open(fpath) as im:
                                if im.size != (fr["width"], fr["height"]):
                                    errors.append(
                                        f"Dimension mismatch on images/{fname}: disk={im.size} vs json=({fr['width']},{fr['height']})"
                                    )
                            checked_images += 1
            elif pid in ("TiledBg", "Tilemap", "NinePatch", "Spritefont2"):
                img_meta = ot.get("image")
                if img_meta:
                    fname = f"{name.lower()}.png"
                    fpath = img_dir / fname
                    if not fpath.is_file():
                        errors.append(f"Missing {pid} image: images/{fname}")
                    else:
                        with Image.open(fpath) as im:
                            if im.size != (img_meta["width"], img_meta["height"]):
                                errors.append(
                                    f"Dimension mismatch on images/{fname}: disk={im.size} vs json=({img_meta['width']},{img_meta['height']})"
                                )
                        checked_images += 1

    # 6. Audit general files, sounds, music, icons registered in project.c3proj
    rff = c3.get("rootFileFolders", {})
    folder_map = [
        ("general", proj_dir / "files"),
        ("sound", proj_dir / "sounds"),
        ("music", proj_dir / "music"),
        ("icon", proj_dir / "icons"),
    ]
    checked_files = 0
    for key, fdir in folder_map:
        for item in rff.get(key, {}).get("items", []):
            iname = item.get("name")
            fpath = fdir / iname
            if not fpath.is_file():
                errors.append(f"Missing registered {key} file: {fdir.name}/{iname}")
            else:
                checked_files += 1

    print("\n=== Free Edition & Asset Audit ===")
    print(f"Total Events: {total_events} / 50 (Groups: {total_groups})")
    for k, v in sheet_breakdown.items():
        print(f"  - {k}: {v['events']} events ({v['groups']} groups)")
    print(f"Layouts ({len(layout_summary)}): {layout_summary}")
    print(f"Verified Images: {checked_images} | Registered Files/Audio/Icons: {checked_files}")

    if warnings:
        print("\nWarnings:")
        for w in warnings:
            print("  ⚠", w)
    if errors:
        print("\nERRORS:")
        for e in errors:
            print("  ✖", e)
        return 1

    print("\n✓ CONSTRUCT 3 FREE EDITION AUDIT PASSED (0 errors)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
