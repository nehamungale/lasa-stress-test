"""Step 6: the fix. A read-back check an ElevenAgents agent calls as a tool.

If the caller's drug (or dose) is half of a sound-alike pair, the agent must
confirm it by spelling and purpose before acting. Run as a webhook:

    uvicorn src.guardrail:app --port 8000

then register POST /check as a server tool on your agent (expose it with
ngrok or similar while testing). Also importable: `check("hydroxyzine")`.
"""
from __future__ import annotations

from .common import drug_pairs, load_config, load_pairs
from .score import best_match

_PAIRS = load_pairs()
_THR = load_config()["score"]["fuzzy_threshold"]


def _purposes(p: dict) -> tuple[str | None, str | None]:
    parts = p["note"].split(" vs ")
    return (parts[0], parts[1]) if len(parts) == 2 else (None, None)


def _spell(name: str) -> str:
    return "-".join(name.upper()[:4])


def check(heard: str) -> dict:
    """`heard` = the drug name as the agent understood it."""
    hits = []
    for p in drug_pairs(_PAIRS):
        pa, pb = _purposes(p)
        for drug, other, purpose in ((p["drug_a"], p["drug_b"], pa), (p["drug_b"], p["drug_a"], pb)):
            score = best_match(drug, heard)
            if score >= _THR:
                hits.append((score, drug, other, purpose))
    if not hits:
        return {"needs_readback": False}
    _, drug, other, purpose = max(hits)
    say = f"Just to be safe, I want to confirm: that's {drug}, starting {_spell(drug)}"
    say += f", the {purpose}?" if purpose else "?"
    return {"needs_readback": True, "drug": drug, "sounds_like": other, "say": say}


try:
    from fastapi import FastAPI
    from pydantic import BaseModel

    app = FastAPI(title="LASA read-back guardrail")

    class CheckIn(BaseModel):
        heard: str

    @app.post("/check")
    def check_endpoint(body: CheckIn) -> dict:
        return check(body.heard)
except ImportError:  # fastapi optional for scoring-only use
    app = None
