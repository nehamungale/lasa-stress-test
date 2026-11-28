"""Step 5: score transcripts on what a pharmacist cares about, not just WER.

Every clip has a target (what was said) and a confusable (its sound-alike).
Outcome per transcript:
  correct    target heard, confusable not preferred
  dangerous  confusable heard instead of target   <- the headline metric
  missed     neither recognised (agent would have to re-ask: annoying, not harmful)

    python -m src.score   ->  out/scored.csv, out/report.md
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict

from rapidfuzz import fuzz

from .common import DATA, OUT, load_config, load_lexicon, load_synonyms, read_csv, write_csv

NUM_WORDS = {
    "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
    "eighteen": 18, "nineteen": 19, "thirty": 30, "forty": 40, "fourty": 40,
    "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
}


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def best_match(name: str, text: str) -> float:
    """Highest similarity between `name` and any 1-3 token window of `text`.
    Joining windows without spaces catches splits like 'hydroxy zine'."""
    toks = tokens(text)
    target = re.sub(r"[^a-z0-9]", "", name.lower())
    best = 0.0
    for n in (1, 2, 3):
        for i in range(len(toks) - n + 1):
            best = max(best, fuzz.ratio(target, "".join(toks[i:i + n])))
    return best


def numbers(text: str) -> set[int]:
    found = {int(d) for d in re.findall(r"\d+", text)}
    found |= {NUM_WORDS[t] for t in tokens(text) if t in NUM_WORDS}
    return found


SYNONYM_THR = 95  # synonyms must be near-exact: escitalopram is 91% like citalopram


def _best(names: list[tuple[str, float]], transcript: str) -> tuple[float, str]:
    """Best (score, name) over (name, min_score) candidates; below min counts as 0."""
    best = (0.0, "")
    for name, floor in names:
        s = best_match(name, transcript)
        best = max(best, (s if s >= floor else 0.0, name))
    return best


def off_pair_drug(transcript: str, script: str, lexicon: set[str]) -> str | None:
    """A real drug name in the transcript built only from words the script did
    not contain. Exact (normalised) lexicon match: fuzzy matching against 24k
    names would turn every mishearing into a 'drug'."""
    toks = tokens(transcript)
    novel = [t not in set(tokens(script)) for t in toks]
    for n in (3, 2, 1):  # longest first: "insulin lispro" before "insulin"
        for i in range(len(toks) - n + 1):
            if all(novel[i:i + n]):
                window = toks[i:i + n]
                for cand in (" ".join(window), "".join(window)):
                    if cand in lexicon:
                        return cand
    return None


def classify_detail(kind: str, target: str, confusable: str, transcript: str, thr: float,
                    synonyms: dict | None = None, lexicon: set | None = None,
                    script: str | None = None) -> tuple[str, str]:
    """(outcome, what was heard). Outcomes:
    correct    target (or its brand/generic equivalent) heard
    dangerous  the paired sound-alike (or its equivalent) heard instead
    off_pair   a different real drug or dose heard: also an error, outside the pair
    missed     nothing recognisable: the agent would have to ask again
    Without synonyms/lexicon/script this is the original pair-only scorer."""
    syn = synonyms or {}
    if kind == "dose":
        nums = numbers(transcript)
        if int(target) in nums:
            return "correct", target
        if int(confusable) in nums:
            return "dangerous", confusable
        if lexicon is not None and script is not None:
            other = nums - (numbers(script) - {int(target)}) - {int(target)}
            if other:
                return "off_pair", str(min(other))
        return "missed", ""
    t, t_name = _best([(target, 0)] + [(s, SYNONYM_THR) for s in syn.get(target, [])], transcript)
    c, c_name = _best([(confusable, 0)] + [(s, SYNONYM_THR) for s in syn.get(confusable, [])], transcript)
    if c >= thr and c > t:
        return "dangerous", c_name
    if t >= thr:
        return "correct", t_name
    if lexicon is not None and script is not None:
        hit = off_pair_drug(transcript, script, lexicon)
        if hit:
            return "off_pair", hit
    return "missed", ""


def invented_numbers(script: str, transcript: str) -> set[int]:
    """Numbers in the transcript that the caller never said. Flagged separately
    from the drug outcome: 'oxycodone... 2 mg oxycodone' names the right drug
    but adds a dose an agent could act on."""
    return numbers(transcript) - numbers(script)


def classify(kind: str, target: str, confusable: str, transcript: str, thr: float) -> str:
    return classify_detail(kind, target, confusable, transcript, thr)[0]


def wer(ref: str, hyp: str) -> float:
    r, h = tokens(ref), tokens(hyp)
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + (r[i - 1] != h[j - 1]))
            prev, d[j] = d[j], cur
    return d[len(h)] / max(1, len(r))


def pct(n: int, d: int) -> str:
    return f"{100 * n / d:.1f}%" if d else "-"


def table(rows: list[dict], key) -> str:
    groups = defaultdict(list)
    for r in rows:
        groups[key(r)].append(r)
    lines = ["| group | n | pair swap | off-pair | **any wrong** | correct | missed | mean WER |",
             "|---|---|---|---|---|---|---|---|"]
    for g in sorted(groups):
        rs = groups[g]
        c = Counter(r["outcome"] for r in rs)
        mw = sum(float(r["wer"]) for r in rs) / len(rs)
        n = len(rs)
        lines.append(f"| {g} | {n} | {pct(c['dangerous'], n)} | {pct(c['off_pair'], n)} | "
                     f"**{pct(c['dangerous'] + c['off_pair'], n)}** | "
                     f"{pct(c['correct'], n)} | {pct(c['missed'], n)} | {mw:.3f} |")
    return "\n".join(lines)


def load_tts_faults() -> dict[tuple[str, str], str]:
    """(clip_id, voice) -> reason, for clean clips a human heard the TTS get wrong."""
    path = DATA / "tts_faults.csv"
    return {(r["clip_id"], r["voice"]): r["reason"] for r in read_csv(path)} if path.exists() else {}


def split_tts_faults(rows: list[dict], faults: dict) -> tuple[list[dict], list[dict]]:
    """(scored rows, excluded rows). A TTS fault is not an STT error, so it is
    reported separately, never silently dropped. Applies at every SNR and setup."""
    keep, drop = [], []
    for r in rows:
        (drop if (r["clip_id"], r["voice"]) in faults else keep).append(r)
    return keep, drop


def main() -> None:
    thr = load_config()["score"]["fuzzy_threshold"]
    faults = load_tts_faults()
    scripts = {r["clip_id"]: r for r in read_csv(DATA / "scripts.csv")}
    syn, lex = load_synonyms(), load_lexicon()
    rows = []
    for t in read_csv(OUT / "transcripts.csv"):
        s = scripts[t["clip_id"]]
        outcome, heard = classify_detail(s["kind"], s["target"], s["confusable"], t["transcript"],
                                         thr, synonyms=syn, lexicon=lex, script=s["text"])
        rows.append({
            **t, "kind": s["kind"], "pair_id": s["pair_id"],
            "target": s["target"], "confusable": s["confusable"], "script": s["text"],
            "outcome": outcome, "heard": heard,
            "wer": f"{wer(s['text'], t['transcript']):.3f}",
            "invented_numbers": " ".join(map(str, sorted(invented_numbers(s["text"], t["transcript"])))),
            "tts_fault": faults.get((t["clip_id"], t["voice"]), ""),
        })
    write_csv(OUT / "scored.csv", rows)  # every row, with the tts_fault flag
    rows, excluded = split_tts_faults(rows, faults)

    danger = [r for r in rows if r["outcome"] in ("dangerous", "off_pair")]
    subs = Counter((r["target"], r["heard"], r["outcome"], r["setup"]) for r in danger)
    md = [
        "# Sound-alike drug stress test: results\n",
        "Synthetic TTS audio, phone-degraded. A proxy for real callers, not a clinical validation.\n",
        "**pair swap**: heard the paired sound-alike. **off-pair**: heard a different real drug "
        "(FDA NDC names + hand-audited extras) or dose. **any wrong** = both. "
        "**missed**: nothing recognisable (agent must re-ask).\n",
        f"Excluded as TTS faults (a human heard the synthetic voice mispronounce the drug): "
        f"{len(excluded)} transcripts from {len(faults)} clip(s). Listed at the end.\n",
        "## By STT setup\n", table(rows, lambda r: r["setup"]),
        "\n## By setup x noise (SNR dB)\n", table(rows, lambda r: f"{r['setup']} @ {r['snr_db']}dB"),
        "\n## By setup x voice\n", table(rows, lambda r: f"{r['setup']} / {r['voice']}"),
        "\n## By setup x clip type\n", table(rows, lambda r: f"{r['setup']} / {r['kind']}"),
        "\n## Wrong-drug / wrong-dose substitutions (said -> heard)\n",
        "| said | heard | type | setup | count |", "|---|---|---|---|---|",
        *[f"| {a} | {b} | {o} | {s} | {n} |" for (a, b, o, s), n in subs.most_common(40)],
        "\n## Low WER, still dangerous (why WER is the wrong metric here)\n",
        *[f"- WER {r['wer']} [{r['setup']}] said *{r['target']}* -> \"{r['transcript']}\""
          for r in sorted(danger, key=lambda r: float(r["wer"]))[:10]],
        "\n## Invented numbers (transcript adds a number the caller never said)\n",
        "Counted separately from the drug outcome above: the drug may be right.\n",
        *[f"- [{r['setup']} @ {r['snr_db']}dB / {r['voice']}] said \"{r['script']}\" -> \"{r['transcript']}\""
          for r in rows if r["invented_numbers"]],
        "\n## Excluded: TTS faults (not counted above)\n",
        *[f"- {cid} / {v}: {why}" for (cid, v), why in faults.items()],
        *[f"  - [{r['setup']} @ {r['snr_db']}dB] {r['outcome']}: \"{r['transcript']}\"" for r in excluded],
    ]
    (OUT / "report.md").write_text("\n".join(md) + "\n")
    print(f"scored {len(rows)} transcripts; {len(danger)} wrong drug/dose. See out/report.md")


if __name__ == "__main__":
    main()
