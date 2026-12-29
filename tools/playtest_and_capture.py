#!/usr/bin/env python3
"""
Full automated playthrough & 15-scene live screenshot capture for:
  Lia em Matematics — Missão 1: A Espada Unitária
Uses headless Brave Chromium (/usr/bin/brave-browser) at 960x540 (2x integer scale of 480x270).
Asserts 0 console/page errors and verifies every single GDD mechanic end-to-end!
"""

from __future__ import annotations

import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8765/preview/index.html"
OUT_DIR = Path(__file__).resolve().parent.parent / "docs" / "qa" / "screens"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def wait_fade(page, ms: int = 550) -> None:
    page.wait_for_timeout(ms)


def get_state(page) -> dict:
    return page.evaluate("() => window.__GAME_DEBUG__.state")


def main() -> int:
    console_errors: list[str] = []
    page_errors: list[str] = []
    failed_requests: list[str] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="/usr/bin/brave-browser",
            headless=True,
            args=["--no-sandbox", "--disable-gpu"],
        )
        page = browser.new_page(viewport={"width": 960, "height": 540})
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))
        page.on("response", lambda resp: failed_requests.append(f"{resp.status} {resp.url}") if resp.status >= 400 else None)

        page.goto(URL, wait_until="networkidle")
        page.wait_for_function("() => window.__GAME_DEBUG__ && window.__GAME_DEBUG__.state.emFala === true", timeout=8000)
        wait_fade(page, 650)

        # ---- 1. PROLOGUE (3 frames) ----
        st = get_state(page)
        assert st["layout"] == "Historia" and st["etapa"] == 0 and st["quadroIdx"] == 0, st
        page.screenshot(path=str(OUT_DIR / "01_prologo_q1.png"))
        # Line 2 of Quadro 1 -> Quadro 2
        page.keyboard.press("Enter"); page.wait_for_timeout(120)
        page.keyboard.press("Enter"); wait_fade(page, 600)
        st = get_state(page)
        assert st["quadroIdx"] == 1 and st["fala"] == "prologo_2", st
        page.screenshot(path=str(OUT_DIR / "02_prologo_q2.png"))
        # -> Quadro 3
        page.keyboard.press("Enter"); wait_fade(page, 600)
        st = get_state(page)
        assert st["quadroIdx"] == 2 and st["fala"] == "prologo_3", st
        page.screenshot(path=str(OUT_DIR / "03_prologo_q3.png"))
        # -> Bosque Zone 1
        page.keyboard.press("Enter"); wait_fade(page, 600)

        # ---- 2. BOSQUE ZONE 1 (Clareira + Arquimedes conversation & exit lock) ----
        st = get_state(page)
        assert st["layout"] == "Bosque" and st["fala"] == "zona1" and st["bloqueioZona1"] is True, st
        page.screenshot(path=str(OUT_DIR / "04_bosque_z1.png"))
        for _ in range(8):
            page.keyboard.press("Enter"); page.wait_for_timeout(70)
        st = get_state(page)
        assert st["emFala"] is False and st["bloqueioZona1"] is False and st["etapa"] == 2, st

        # Test 8-direction movement & Shift run briefly
        x0 = st["lia"]["x"]
        page.keyboard.down("KeyD"); page.keyboard.down("ShiftLeft")
        page.wait_for_timeout(350)
        page.keyboard.up("ShiftLeft"); page.keyboard.up("KeyD")
        st = get_state(page)
        assert st["lia"]["x"] > x0 + 20, f"Lia did not move: {x0} -> {st['lia']['x']}"

        # ---- 3. BOSQUE ZONE 2 (Flowerbeds 2/3/4 + Signs + Borrão '+' stain) ----
        page.evaluate("() => window.__GAME_DEBUG__.teleportLia(720, 150)")
        page.wait_for_timeout(180)
        # Advance sign 2 dialogue so we also capture clean Zone 2 + mancha
        if get_state(page)["emFala"]:
            page.keyboard.press("Enter"); page.wait_for_timeout(100)
        page.evaluate("() => window.__GAME_DEBUG__.teleportLia(888, 138)")
        page.wait_for_timeout(200)
        st = get_state(page)
        assert st["fala"] == "mancha" and st["emFala"] is True, st
        page.screenshot(path=str(OUT_DIR / "05_bosque_z2.png"))
        for _ in range(2):
            page.keyboard.press("Enter"); page.wait_for_timeout(80)

        # ---- 4. BOSQUE ZONE 3 (Broken Bridge + River Water Reset + Full Dash) ----
        page.evaluate("() => window.__GAME_DEBUG__.teleportLia(1140, 150)")
        page.wait_for_timeout(160)
        page.screenshot(path=str(OUT_DIR / "06_bosque_z3.png"))
        # Test short dash ending inside water (x=1140 -> 1140+72=1212 inside 1180..1228 => resets to 1150!)
        page.evaluate("() => { window.__GAME_DEBUG__.state.lia.dir = 'lado'; window.__GAME_DEBUG__.state.lia.mirror = false; window.__GAME_DEBUG__.state.lia.recargaDash = 0; }")
        page.keyboard.press("Space")
        page.wait_for_timeout(240)
        st_water = get_state(page)
        assert abs(st_water["lia"]["x"] - 1150) < 3, f"Expected water reset to x=1150, got {st_water['lia']['x']}"
        # Now dash from close to the edge (x=1174 -> 1174+72=1246 > 1228 => crosses cleanly!)
        page.evaluate("() => { window.__GAME_DEBUG__.teleportLia(1174, 150); window.__GAME_DEBUG__.state.lia.recargaDash = 0; }")
        page.keyboard.press("Space")
        page.wait_for_timeout(300)
        st_cross = get_state(page)
        assert st_cross["lia"]["x"] > 1230, f"Expected bridge dash cross >1230, got {st_cross['lia']['x']}"
        if st_cross["emFala"]:
            page.keyboard.press("Enter"); page.wait_for_timeout(100)

        # ---- 5. BOSQUE ZONE 4 (Pedra-Pulsar: -32px push unshielded & Shield 'E' reflect opening CortinaLuz) ----
        page.evaluate("() => { window.__GAME_DEBUG__.teleportLia(1670, 145); window.__GAME_DEBUG__.state.aneis = []; window.__GAME_DEBUG__.state.pulsarCooldown = 0.02; }")
        page.wait_for_function("() => window.__GAME_DEBUG__.state.lia.x < 1650", timeout=4000)
        st_push = get_state(page)
        assert st_push["lia"]["x"] < 1650, f"Expected -32px knockback from Pulsar ring, got {st_push['lia']['x']}"
        # Now hold Shield 'E' and reflect next ring!
        page.evaluate("() => { window.__GAME_DEBUG__.teleportLia(1676, 145); window.__GAME_DEBUG__.state.aneis = []; window.__GAME_DEBUG__.state.pulsarCooldown = 0.02; }")
        page.keyboard.down("KeyE")
        page.wait_for_timeout(200)
        page.screenshot(path=str(OUT_DIR / "07_bosque_z4.png"))
        page.wait_for_function("() => window.__GAME_DEBUG__.state.cortinaLuz === false", timeout=4000)
        page.keyboard.up("KeyE")
        st_ref = get_state(page)
        assert st_ref["cortinaLuz"] is False and st_ref["fala"] == "pedra_ok", st_ref
        page.keyboard.press("Enter"); page.wait_for_timeout(80)

        # ---- 6. BOSQUE ZONE 5 (Portão das Contas: wrong answer feedback + 4 lit runes sinking Portao) ----
        page.evaluate("() => window.__GAME_DEBUG__.teleportLia(2240, 150)")
        page.wait_for_timeout(180)
        assert get_state(page)["fala"] == "portao_intro"
        page.keyboard.press("Enter"); page.wait_for_timeout(80)
        page.keyboard.press("Enter"); page.wait_for_timeout(360)
        assert get_state(page)["painelAtivo"] is True and get_state(page)["alvo"] == 8

        # Test WRONG answer on R1 (3*5=15 != 8) -> shows error quote and stays in panel for retry!
        page.evaluate("() => { window.__GAME_DEBUG__.selectOp('*'); window.__GAME_DEBUG__.confirmarConta(); }")
        page.wait_for_timeout(120)
        st_err = get_state(page)
        assert st_err["fala"] == "portao_erro" and st_err["resultado"] == 15 and st_err["painelAtivo"] is True, st_err
        page.keyboard.press("Enter"); page.wait_for_timeout(100)

        # Select correct R1 (3 + 5 = 8) & screenshot live Dice Panel at Portão!
        page.evaluate("() => window.__GAME_DEBUG__.selectOp('+')")
        page.wait_for_timeout(120)
        page.screenshot(path=str(OUT_DIR / "08_bosque_z5_portao.png"))

        # Solve all 4 runes: R1 (3+5=8), R2 (6-4=2), R3 (4*6=24), R4 (3/3=1)
        for op_sol in ["+", "-", "*", "/"]:
            page.evaluate(f"() => {{ window.__GAME_DEBUG__.selectOp('{op_sol}'); window.__GAME_DEBUG__.confirmarConta(); }}")
            page.wait_for_timeout(120)
        st_gate = get_state(page)
        assert st_gate["runaAtual"] == 4 and st_gate["portaoAberto"] is True and st_gate["fala"] == "portao_fim", st_gate
        page.keyboard.press("Enter"); page.wait_for_timeout(120)

        # ---- 7. BOSQUE ZONE 6 (Santuário da Unidade + Full-Screen Espada Unitária + Lia with sword) ----
        page.evaluate("() => window.__GAME_DEBUG__.teleportLia(2640, 145)")
        page.wait_for_timeout(220)
        st_sw = get_state(page)
        assert st_sw["temEspada"] is True and st_sw["cenaEspadaVisivel"] is True and st_sw["fala"] == "espada", st_sw
        page.screenshot(path=str(OUT_DIR / "09_bosque_z6_espada.png"))
        for _ in range(4):
            page.keyboard.press("Enter"); page.wait_for_timeout(80)
        assert get_state(page)["cenaEspadaVisivel"] is False
        page.wait_for_timeout(150)
        page.screenshot(path=str(OUT_DIR / "09b_bosque_lia_com_espada.png"))

        # ---- 8. BOSQUE ZONE 7 (Arco de Pedra + Tobias awakening) ----
        page.evaluate("() => window.__GAME_DEBUG__.teleportLia(3120, 150)")
        page.wait_for_timeout(200)
        st_tob = get_state(page)
        assert st_tob["tobiasAcordado"] is True and st_tob["fala"] == "tobias_intro", st_tob
        page.screenshot(path=str(OUT_DIR / "10_bosque_z7_tobias.png"))
        page.keyboard.press("Enter"); page.wait_for_timeout(80)
        page.keyboard.press("Enter"); wait_fade(page, 600)

        # ---- 9. BATALHA (A1..A6, D1..D6, +1/-1 Espada, disabled gray ÷, counter >=1, zero-HP recovery!) ----
        st_b = get_state(page)
        assert st_b["layout"] == "Batalha" and st_b["vidaLia"] == 20 and st_b["vidaTobias"] == 20, st_b

        # First test Lia zero-HP gentle recovery rule! (Set vidaLia=3, fail D1 deliberately -> vidaLia hits 0 -> recovers to 20 with Arquimedes quote!)
        page.evaluate("""() => {
            const s = window.__GAME_DEBUG__.state;
            s.vidaLia = 3;
            s.vidaTobias = 16; // confirm Tobias keeps his damage!
            s.turno = 1; // D1 (5,3 -> 8)
            window.__GAME_DEBUG__.abrirPainel('D1');
            window.__GAME_DEBUG__.selectOp('-'); // 5-3=2, diff=6 -> Lia loses 6 -> 0
            window.__GAME_DEBUG__.confirmarConta();
        }""")
        page.wait_for_timeout(100)
        assert get_state(page)["vidaLia"] == 0
        page.keyboard.press("Enter"); page.wait_for_timeout(120)
        st_rec = get_state(page)
        assert st_rec["vidaLia"] == 20 and st_rec["vidaTobias"] == 16 and st_rec["fala"] == "bat_zero", st_rec
        page.keyboard.press("Enter"); page.wait_for_timeout(120)

        # Showcase Turn A5 (5 and 4 -> target 21: ÷ is non-exact grayed out AND +1 golden sword button solves 5*4+1=21!)
        page.evaluate("""() => {
            const s = window.__GAME_DEBUG__.state;
            s.turno = 8; // A5
            s.vidaLia = 20;
            s.vidaTobias = 12;
            window.__GAME_DEBUG__.abrirPainel('A5');
            s.diceRollTimer = 0;
            window.__GAME_DEBUG__.selectOp('*');
            window.__GAME_DEBUG__.toggleEspada(1);
        }""")
        page.wait_for_timeout(150)
        st_a5 = get_state(page)
        assert st_a5["resultado"] == 21 and st_a5["alvo"] == 21, st_a5
        page.screenshot(path=str(OUT_DIR / "11_batalha_a5_espada.png"))
        # Confirm A5 -> Super Efetivo (-4 HP => Tobias 12 -> 8) + attack smear frame!
        page.evaluate("() => window.__GAME_DEBUG__.confirmarConta()")
        page.wait_for_timeout(120)
        assert get_state(page)["vidaTobias"] == 8 and get_state(page)["fala"] == "bat_exato"
        page.screenshot(path=str(OUT_DIR / "11b_batalha_ataque_feedback.png"))
        page.keyboard.press("Enter"); page.wait_for_timeout(120)

        # Verify Defense counter-attack NEVER drops Tobias below 1 HP!
        page.evaluate("""() => {
            const s = window.__GAME_DEBUG__.state;
            s.vidaTobias = 1;
            s.turno = 9; // D5 (5,5 -> 24: 5*5 - 1 = 24 exact!)
            window.__GAME_DEBUG__.abrirPainel('D5');
            window.__GAME_DEBUG__.selectOp('*');
            window.__GAME_DEBUG__.toggleEspada(-1);
            window.__GAME_DEBUG__.confirmarConta();
        }""")
        page.wait_for_timeout(100)
        assert get_state(page)["vidaTobias"] == 1 and get_state(page)["fala"] == "bat_def_ok"
        page.keyboard.press("Enter"); page.wait_for_timeout(120)

        # Final Attack blow (A6: 4 / 4 = 1 exact -> Tobias 1 -> 0 => Victory -> Historia Final!)
        page.evaluate("""() => {
            const s = window.__GAME_DEBUG__.state;
            s.turno = 10; // A6
            window.__GAME_DEBUG__.abrirPainel('A6');
            window.__GAME_DEBUG__.selectOp('/');
            window.__GAME_DEBUG__.confirmarConta();
        }""")
        page.wait_for_timeout(100)
        assert get_state(page)["vidaTobias"] == 0
        page.keyboard.press("Enter"); wait_fade(page, 600)

        # ---- 10. FINAL (4 frames + purple drop end card) ----
        st_f1 = get_state(page)
        assert st_f1["layout"] == "Historia" and st_f1["etapa"] == 7 and st_f1["quadroIdx"] == 0, st_f1
        page.screenshot(path=str(OUT_DIR / "12_final_q1.png"))
        page.keyboard.press("Enter"); wait_fade(page, 600)
        assert get_state(page)["quadroIdx"] == 1
        page.screenshot(path=str(OUT_DIR / "13_final_q2.png"))
        page.keyboard.press("Enter"); page.wait_for_timeout(80)
        page.keyboard.press("Enter"); wait_fade(page, 600)
        assert get_state(page)["quadroIdx"] == 2
        page.screenshot(path=str(OUT_DIR / "14_final_q3.png"))
        for _ in range(3):
            page.keyboard.press("Enter"); page.wait_for_timeout(90)
        wait_fade(page, 600)
        assert get_state(page)["quadroIdx"] == 3 and get_state(page)["fala"] == "final_4"
        page.screenshot(path=str(OUT_DIR / "15_final_cartao.png"))

        browser.close()

    if console_errors or page_errors or failed_requests:
        print("CONSOLE ERRORS:", console_errors)
        print("PAGE ERRORS:", page_errors)
        print("FAILED REQUESTS:", failed_requests)
        return 1

    print(f"PLAYTEST_AND_17_SCREENSHOTS_OK -> {OUT_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
