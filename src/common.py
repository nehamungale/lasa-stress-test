"""Shared helpers: config, pair list, paths."""
from __future__ import annotations

import csv
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "out"


def load_config(path: Path | None = None) -> dict:
    with open(path or ROOT / "config.yaml") as f:
        return yaml.safe_load(f)


def load_pairs(path: Path | None = None) -> list[dict]:
    with open(path or DATA / "lasa_pairs.csv", newline="") as f:
        return list(csv.DictReader(f))


def drug_pairs(pairs: list[dict]) -> list[dict]:
    return [p for p in pairs if p["kind"] != "dose"]


def dose_pairs(pairs: list[dict]) -> list[dict]:
    return [p for p in pairs if p["kind"] == "dose"]


def formulary(pairs: list[dict]) -> list[str]:
    """Every drug name in the test set: the custom-vocabulary list for STT."""
    names = {p[k] for p in drug_pairs(pairs) for k in ("drug_a", "drug_b")}
    return sorted(names, key=str.lower)


def load_synonyms(path: Path | None = None) -> dict[str, list[str]]:
    """Pair drug -> clinically equivalent names (brand <-> generic, UK brands)."""
    out = {}
    for r in read_csv(path or DATA / "synonyms.csv"):
        out[r["name"]] = [s for s in r["same_as"].split("|") if s]
    return out


def load_lexicon() -> set[str]:
    """Every known drug name, normalised: lowercase words joined by one space.
    FDA NDC names (src/build_lexicon.py) plus hand-audited extras."""
    names = set((DATA / "drug_lexicon.txt").read_text().split("\n"))
    for line in (DATA / "lexicon_extra.txt").read_text().splitlines():
        name = line.split("#", 1)[0].strip().lower()
        if name:
            names.add(name)
    names.discard("")
    return names


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("")
        return
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
