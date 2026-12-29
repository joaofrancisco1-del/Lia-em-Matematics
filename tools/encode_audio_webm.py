#!/usr/bin/env python3
"""
Encode verified CC0 Public Domain RPG music tracks + synthesized SFX into
Construct 3's native audio format: WebM Opus (`audio/webm; codecs=opus`).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent.parent / "lia-em-matematics"
MUSIC_DIR = ROOT / "music"
SFX_DIR = ROOT / "sounds"
CC0_DIR = Path(__file__).resolve().parent / "cc0_music"

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def encode_webm(src: Path, dst: Path, bitrate: str = "96k", channels: int = 2, volume_filter: str | None = None) -> None:
    cmd = [FFMPEG, "-y", "-i", str(src), "-vn"]
    if volume_filter:
        cmd.extend(["-af", volume_filter])
    cmd.extend([
        "-c:a", "libopus",
        "-b:a", bitrate,
        "-ac", str(channels),
        "-ar", "48000",
        "-f", "webm",
        str(dst),
    ])
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed for {src.name} -> {dst.name}:\n{proc.stderr}")


def main() -> int:
    MUSIC_DIR.mkdir(parents=True, exist_ok=True)
    SFX_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Encode 4 verified CC0 RPG music tracks -> WebM Opus (normalized loudness so BGM feels warm and clear!)
    music_sources = {
        "menu_bgm.webm": CC0_DIR / "MeadowThoughts.ogg",
        "bosque_bgm.webm": CC0_DIR / "TownTheme.mp3",
        "santuario_sinos.webm": CC0_DIR / "ANewTown.mp3",
        "batalha_bgm.webm": CC0_DIR / "juhani" / "Juhani Junkala [Retro Game Music Pack] Level 2.wav",
    }
    for out_name, src in music_sources.items():
        if not src.is_file():
            print(f"ERROR: missing CC0 music source {src}")
            return 1
        dst = MUSIC_DIR / out_name
        encode_webm(src, dst, bitrate="96k", channels=2, volume_filter="volume=-4dB")
        print(f"  [BGM] {out_name} ({dst.stat().st_size // 1024} KB) <- {src.name}")

    # 2. Encode all 8 synthesized SFX WAVs -> WebM Opus
    for wav in sorted(SFX_DIR.glob("*.wav")):
        dst = SFX_DIR / f"{wav.stem}.webm"
        encode_webm(wav, dst, bitrate="64k", channels=1)
        print(f"  [SFX] {dst.name} ({dst.stat().st_size // 1024} KB)")

    # 3. Remove legacy .wav files from lia-em-matematics/{music,sounds} so C3 project stays 100% pure WebM Opus!
    for old_wav in list(MUSIC_DIR.glob("*.wav")) + list(SFX_DIR.glob("*.wav")):
        old_wav.unlink()

    print("AUDIO_WEBM_OPUS_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
