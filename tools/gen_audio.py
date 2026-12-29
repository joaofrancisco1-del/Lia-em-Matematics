#!/usr/bin/env python3
"""
Synthesize cozy original CC0-clean 16-bit PCM WAV music & SFX for
  Lia em Matematics — Missão 1: A Espada Unitária
GDD Section 4:
  Music: bosque_bgm (calm), batalha_bgm (upbeat), santuario_sinos (wind + chimes)
  SFX: passo, dash, escudo, dado, acerto, quase, portao, espada
"""

from __future__ import annotations

import math
import random
import struct
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "lia-em-matematics"
SFX_DIR = ROOT / "sounds"
MUS_DIR = ROOT / "music"
SR = 22050


def save_wav(path: Path, samples: list[float]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        raw = bytearray()
        for s in samples:
            v = max(-1.0, min(1.0, s))
            raw.extend(struct.pack("<h", int(v * 30000)))
        wf.writeframes(bytes(raw))


def tri(phase: float) -> float:
    p = phase % 1.0
    return 4.0 * p - 1.0 if p < 0.5 else 3.0 - 4.0 * p


def note_freq(midi: int) -> float:
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def add_tone(buf: list[float], start_s: float, dur_s: float, freq: float, vol: float, wave_type: str = "tri") -> None:
    i0 = int(start_s * SR)
    n = int(dur_s * SR)
    for k in range(n):
        idx = i0 + k
        if idx >= len(buf):
            break
        t = k / SR
        env = min(1.0, k / max(1, int(0.015 * SR))) * math.exp(-3.2 * t / max(0.05, dur_s))
        ph = freq * t
        if wave_type == "sine":
            val = math.sin(2 * math.pi * ph)
        elif wave_type == "chime":
            val = 0.65 * math.sin(2 * math.pi * ph) + 0.35 * math.sin(2 * math.pi * ph * 2.756)
        elif wave_type == "warm":
            val = 0.6 * tri(ph) + 0.4 * math.sin(2 * math.pi * ph)
        else:
            val = tri(ph)
        buf[idx] += val * vol * env


def gen_music() -> None:
    # 1. bosque_bgm.wav — calm pastoral pentatonic lullaby (8.0s seamless loop)
    dur = 8.0
    buf = [0.0] * int(dur * SR)
    melody = [
        (0.0, 64, 0.5), (0.5, 67, 0.5), (1.0, 69, 0.75), (1.75, 67, 0.25),
        (2.0, 64, 0.5), (2.5, 62, 0.5), (3.0, 60, 1.0),
        (4.0, 62, 0.5), (4.5, 64, 0.5), (5.0, 67, 0.75), (5.75, 72, 0.25),
        (6.0, 69, 0.5), (6.5, 67, 0.5), (7.0, 64, 1.0),
    ]
    bass = [(0.0, 48, 2.0), (2.0, 55, 2.0), (4.0, 53, 2.0), (6.0, 55, 2.0)]
    for st, m, d in melody:
        add_tone(buf, st, d * 1.1, note_freq(m), 0.26, "warm")
    for st, m, d in bass:
        add_tone(buf, st, d, note_freq(m), 0.16, "sine")
    save_wav(MUS_DIR / "bosque_bgm.wav", buf)

    # 2. batalha_bgm.wav — playful upbeat rhythmic battle loop (6.4s)
    dur = 6.4
    buf = [0.0] * int(dur * SR)
    step = 0.2
    lead = [64, 67, 71, 69, 67, 64, 62, 67, 69, 71, 74, 72, 71, 69, 67, 64] * 2
    bass_seq = [48, 48, 55, 55, 53, 53, 55, 55] * 4
    for i, m in enumerate(lead):
        add_tone(buf, i * step, step * 0.9, note_freq(m), 0.24, "tri")
        add_tone(buf, i * step, step * 0.85, note_freq(bass_seq[i]), 0.17, "warm")
    save_wav(MUS_DIR / "batalha_bgm.wav", buf)

    # 3. santuario_sinos.wav — serene breeze + shimmering chimes (6.0s)
    dur = 6.0
    buf = [0.0] * int(dur * SR)
    rng = random.Random(42)
    smooth = 0.0
    for i in range(len(buf)):
        smooth = 0.97 * smooth + 0.03 * rng.uniform(-1, 1)
        buf[i] = smooth * 0.12 * (0.6 + 0.4 * math.sin(2 * math.pi * i / (3.0 * SR)))
    for st, m in [(0.4, 79), (1.3, 84), (2.5, 81), (3.6, 88), (4.8, 84)]:
        add_tone(buf, st, 1.4, note_freq(m), 0.22, "chime")
    save_wav(MUS_DIR / "santuario_sinos.wav", buf)


def gen_sfx() -> None:
    rng = random.Random(7)

    # passo.wav — soft grass footstep
    n = int(0.08 * SR)
    s = [rng.uniform(-1, 1) * math.exp(-35 * (i / SR)) * 0.25 for i in range(n)]
    save_wav(SFX_DIR / "passo.wav", s)

    # dash.wav — breezy upward whoosh
    n = int(0.18 * SR)
    s = []
    for i in range(n):
        t = i / SR
        f = 260 + 620 * (t / 0.18)
        env = math.sin(math.pi * t / 0.18)
        s.append((0.45 * tri(f * t) + 0.35 * rng.uniform(-1, 1)) * env * 0.4)
    save_wav(SFX_DIR / "dash.wav", s)

    # escudo.wav — crystalline '=' reflect ping
    buf = [0.0] * int(0.35 * SR)
    add_tone(buf, 0.0, 0.28, note_freq(76), 0.35, "chime")
    add_tone(buf, 0.05, 0.28, note_freq(83), 0.30, "chime")
    save_wav(SFX_DIR / "escudo.wav", buf)

    # dado.wav — wooden dice rattle clicks
    buf = [0.0] * int(0.26 * SR)
    for st, f in [(0.0, 520), (0.06, 680), (0.13, 590), (0.19, 760)]:
        add_tone(buf, st, 0.04, f, 0.35, "tri")
    save_wav(SFX_DIR / "dado.wav", buf)

    # acerto.wav — bright joyful major arpeggio
    buf = [0.0] * int(0.42 * SR)
    for st, m in [(0.0, 67), (0.07, 71), (0.14, 74), (0.21, 79)]:
        add_tone(buf, st, 0.22, note_freq(m), 0.34, "warm")
    save_wav(SFX_DIR / "acerto.wav", buf)

    # quase.wav — gentle encouraging soft two-note nudge
    buf = [0.0] * int(0.32 * SR)
    add_tone(buf, 0.0, 0.14, note_freq(64), 0.28, "sine")
    add_tone(buf, 0.11, 0.18, note_freq(62), 0.26, "sine")
    save_wav(SFX_DIR / "quase.wav", buf)

    # portao.wav — deep stone rumble + chime
    buf = [0.0] * int(0.75 * SR)
    sm = 0.0
    for i in range(len(buf)):
        t = i / SR
        sm = 0.92 * sm + 0.08 * rng.uniform(-1, 1)
        buf[i] = (sm * 0.45 + 0.25 * math.sin(2 * math.pi * 68 * t)) * math.exp(-2.2 * t)
    add_tone(buf, 0.35, 0.35, note_freq(72), 0.25, "chime")
    save_wav(SFX_DIR / "portao.wav", buf)

    # espada.wav — heroic golden fanfare chord
    buf = [0.0] * int(0.95 * SR)
    for st, m in [(0.0, 60), (0.10, 64), (0.20, 67), (0.32, 72), (0.32, 76), (0.32, 79)]:
        add_tone(buf, st, 0.55, note_freq(m), 0.24, "chime")
    save_wav(SFX_DIR / "espada.wav", buf)


def main() -> None:
    gen_music()
    gen_sfx()
    print("AUDIO_GENERATED_OK")


if __name__ == "__main__":
    main()
