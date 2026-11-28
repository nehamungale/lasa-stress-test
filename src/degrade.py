"""Step 3: make clean TTS audio sound like a real phone call.

Downsamples to narrowband telephone rate, band-limits to ~300-3400 Hz,
and adds noise at each configured SNR.

    python -m src.degrade   ->  out/audio/degraded/<clip>__<voice>__snr<db>.wav
"""
from __future__ import annotations

from math import gcd

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt

from .common import OUT, load_config


def to_phone(audio: np.ndarray, sr: int, phone_sr: int) -> np.ndarray:
    g = gcd(sr, phone_sr)
    x = resample_poly(audio, phone_sr // g, sr // g)
    sos = butter(4, [300, 3400], btype="band", fs=phone_sr, output="sos")
    return sosfilt(sos, x)


def add_noise(x: np.ndarray, snr_db: float, rng: np.random.Generator) -> np.ndarray:
    # Pink-ish noise: closer to room/line noise than white.
    white = rng.standard_normal(len(x))
    pink = np.cumsum(white)
    pink -= np.convolve(pink, np.ones(64) / 64, mode="same")
    p_sig = np.mean(x**2) + 1e-12
    p_noise = np.mean(pink**2) + 1e-12
    pink *= np.sqrt(p_sig / (p_noise * 10 ** (snr_db / 10)))
    y = x + pink
    return y / max(1.0, np.max(np.abs(y)))


def main() -> None:
    cfg = load_config()["degrade"]
    rng = np.random.default_rng(cfg["seed"])
    src = OUT / "audio" / "clean"
    dst = OUT / "audio" / "degraded"
    dst.mkdir(parents=True, exist_ok=True)
    n = 0
    for path in sorted(src.glob("*.wav")):
        audio, sr = sf.read(path)
        phone = to_phone(audio, sr, cfg["phone_sample_rate"])
        for snr in cfg["snr_db"]:
            out = dst / f"{path.stem}__snr{snr}.wav"
            if not out.exists():
                sf.write(out, add_noise(phone, snr, rng), cfg["phone_sample_rate"])
                n += 1
    print(f"wrote {n} degraded clips")


if __name__ == "__main__":
    main()
