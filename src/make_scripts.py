"""Step 1: turn LASA pairs into short refill-call utterances.

Each pair yields clips where drug A is said and clips where drug B is said,
so every clip has a known target and a known dangerous confusion.

    python -m src.make_scripts  ->  data/scripts.csv
"""
from __future__ import annotations

from .common import DATA, drug_pairs, dose_pairs, load_pairs, write_csv

DRUG_TEMPLATES = [
    "Hi, I'm calling to refill my {drug}, please.",
    "Yeah, it's the {drug} I need, I ran out on Tuesday.",
    "My GP started me on {drug} last month and I need a repeat prescription.",
]

DOSE_TEMPLATES = [
    "I take {n} units of my long-acting insulin at night, can you refill it?",
    "The doctor said {n} milligrams, twice a day.",
]


def build() -> list[dict]:
    pairs = load_pairs()
    rows = []
    for p in drug_pairs(pairs):
        for side, target, other in (("a", p["drug_a"], p["drug_b"]), ("b", p["drug_b"], p["drug_a"])):
            for i, t in enumerate(DRUG_TEMPLATES):
                rows.append({
                    "clip_id": f"{p['pair_id']}_{side}_{i}",
                    "pair_id": p["pair_id"], "kind": "drug",
                    "target": target, "confusable": other,
                    "text": t.format(drug=target),
                })
    for p in dose_pairs(pairs):
        for side, target, other in (("a", p["drug_a"], p["drug_b"]), ("b", p["drug_b"], p["drug_a"])):
            for i, t in enumerate(DOSE_TEMPLATES):
                rows.append({
                    "clip_id": f"{p['pair_id']}_{side}_{i}",
                    "pair_id": p["pair_id"], "kind": "dose",
                    "target": target, "confusable": other,
                    "text": t.format(n=target),
                })
    return rows


if __name__ == "__main__":
    rows = build()
    write_csv(DATA / "scripts.csv", rows)
    print(f"wrote {len(rows)} utterances to data/scripts.csv")
