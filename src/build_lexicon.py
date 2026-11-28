"""Build data/drug_lexicon.txt: every drug name a transcript could land on.

Source: FDA NDC Directory product file (public, no licence needed),
https://www.accessdata.fda.gov/cder/ndctext.zip -> product.txt

    python -m src.build_lexicon /path/to/product.txt

Keeps human prescription + OTC products. Adds brand names, generic names and
active-substance names (with salt words stripped: "cetirizine hydrochloride"
also yields "cetirizine"). One normalised name per line (lowercase, words
separated by single spaces). US-only and currently-listed products only, so
withdrawn brands are missing; pair drugs are covered by data/synonyms.csv.
"""
from __future__ import annotations

import csv
import re
import sys

from .common import DATA

KEEP_TYPES = {"HUMAN PRESCRIPTION DRUG", "HUMAN OTC DRUG"}
SALTS = {
    "hydrochloride", "hcl", "sodium", "potassium", "calcium", "magnesium", "sulfate",
    "maleate", "mesylate", "besylate", "tartrate", "succinate", "citrate", "acetate",
    "phosphate", "fumarate", "bromide", "chloride", "hydrobromide", "monohydrate",
    "dihydrate", "anhydrous", "bitartrate", "disodium", "dipropionate", "propionate",
    "er", "xr", "sr", "cr", "xl", "la", "odt",
}


def normalise(name: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", name.lower()))


def names_from(row: dict) -> tuple[set[str], set[str]]:
    """(brand names, generic/substance names) for one NDC product row."""
    generic = []
    for col, sep in (("NONPROPRIETARYNAME", r",|/| and |;"), ("SUBSTANCENAME", r";")):
        generic += re.split(sep, row[col] or "", flags=re.I)
    return _clean([row["PROPRIETARYNAME"]]), _clean(generic)


def _clean(raw: list[str]) -> set[str]:
    out = set()
    for r in raw:
        n = normalise(r)
        if not n:
            continue
        out.add(n)
        stripped = " ".join(w for w in n.split() if w not in SALTS)
        if stripped:
            out.add(stripped)
    # Short names only: transcripts say "colchicine", not a 6-word product title.
    return {n for n in out if len(n.split()) <= 3 and len(n.replace(" ", "")) >= 4}


def english_words(path: str = "/usr/share/dict/words") -> set[str]:
    try:
        with open(path) as f:
            return {w.strip().lower() for w in f}
    except FileNotFoundError:
        return set()


def main(product_txt: str) -> None:
    brands: set[str] = set()
    generics: set[str] = set()
    with open(product_txt, newline="", encoding="latin-1") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row["PRODUCTTYPENAME"] in KEEP_TYPES:
                b, g = names_from(row)
                brands |= b
                generics |= g
    # Brand names that are ordinary English ("Relief", "Night") would flag
    # harmless mishearings as drugs. Generic names stay even if in the
    # dictionary: colchicine and morphine are real words *and* real drugs.
    eng = english_words()
    dropped = {b for b in brands - generics if all(w in eng for w in b.split())}
    names = generics | (brands - dropped)
    out = DATA / "drug_lexicon.txt"
    out.write_text("\n".join(sorted(names)) + "\n")
    print(f"wrote {len(names)} names to {out} ({len(dropped)} English-word brands dropped)")


if __name__ == "__main__":
    main(sys.argv[1])
