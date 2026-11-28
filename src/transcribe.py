"""Step 4: transcribe every degraded clip with every STT setup.

    python -m src.transcribe [--limit 50]   ->  out/transcripts.csv

Batch models only. Scribe v3 Live / Live Medical run over a WebSocket; to add
them, write a `transcribe_live(path, model_id)` that streams the wav in
chunks per the realtime docs, and register it in SETUPS by label. Keep the
same output columns so score.py needs no change.

Resumable: rows already in out/transcripts.csv are skipped.
"""
from __future__ import annotations

import argparse
import os

from .common import OUT, formulary, load_config, load_pairs, read_csv, write_csv


def parse_name(stem: str) -> dict:
    clip_id, voice, snr = stem.split("__")
    return {"clip_id": clip_id, "voice": voice, "snr_db": snr.removeprefix("snr")}


def main(limit: int | None, setup_labels: list[str] | None = None, dry_run: bool = False) -> None:
    import soundfile as sf

    cfg = load_config()["stt"]
    setups = [s for s in cfg["setups"] if not setup_labels or s["label"] in setup_labels]
    if not setups:
        raise SystemExit("No matching setups in config.yaml.")
    vocab = formulary(load_pairs())

    out_path = OUT / "transcripts.csv"
    rows = read_csv(out_path) if out_path.exists() else []
    done = {(r["clip_id"], r["voice"], r["snr_db"], r["setup"]) for r in rows}

    clips = sorted((OUT / "audio" / "degraded").glob("*.wav"))[:limit]
    todo = [(s, p) for s in setups for p in clips
            if (*parse_name(p.stem).values(), s["label"]) not in done]
    secs = sum(sf.info(p).duration for _, p in todo)
    print(f"{len(todo)} transcriptions to run, {secs / 3600:.2f} h of audio "
          f"({', '.join(s['label'] for s in setups)})")
    if dry_run:
        return

    from elevenlabs.client import ElevenLabs
    client = ElevenLabs(api_key=os.environ["ELEVENLABS_API_KEY"])
    try:
        for setup in setups:
            extra = {k: (vocab if v == "FORMULARY" else v) for k, v in setup["extra"].items()}
            for path in clips:
                meta = parse_name(path.stem)
                key = (meta["clip_id"], meta["voice"], meta["snr_db"], setup["label"])
                if key in done:
                    continue
                with open(path, "rb") as f:
                    res = client.speech_to_text.convert(
                        file=f, model_id=setup["model_id"],
                        language_code=cfg["language_code"], **extra,
                    )
                rows.append({**meta, "setup": setup["label"], "transcript": res.text})
                done.add(key)
                print(setup["label"], path.stem, "->", res.text)
                if len(rows) % 25 == 0:
                    write_csv(out_path, rows)  # checkpoint
    finally:
        # Every call is billed: save what we have even on quota errors or Ctrl-C.
        write_csv(out_path, rows)
        print(f"{len(rows)} transcripts in {out_path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--setups", default=None, help="comma-separated setup labels from config.yaml")
    ap.add_argument("--dry-run", action="store_true", help="print the count and audio hours, call nothing")
    a = ap.parse_args()
    main(a.limit, a.setups.split(",") if a.setups else None, a.dry_run)
