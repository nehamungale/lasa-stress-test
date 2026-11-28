"""Offline tests: no API key needed. Run: pytest -q"""
import numpy as np

from src.degrade import add_noise, to_phone
from src.guardrail import check
from src.make_scripts import build
from src.score import classify, numbers, wer

THR = 85


def test_exact_substitution_is_dangerous():
    assert classify("drug", "hydroxyzine", "hydralazine",
                    "I'm calling to refill my hydralazine please", THR) == "dangerous"


def test_correct_and_split_token():
    assert classify("drug", "hydroxyzine", "hydralazine",
                    "refill my hydroxy zine please", THR) == "correct"


def test_garbled_is_missed_not_dangerous():
    assert classify("drug", "Celebrex", "Celexa", "refill my seleb please", THR) == "missed"


def test_brand_pair_substitution():
    assert classify("drug", "Celebrex", "Celexa", "it's the Celexa I need", THR) == "dangerous"


def test_dose_words_and_digits():
    assert numbers("fifty units") == {50}
    assert classify("dose", "15", "50", "I take fifty units at night", THR) == "dangerous"
    assert classify("dose", "15", "50", "I take 15 units at night", THR) == "correct"


def test_low_wer_can_still_be_dangerous():
    ref = "Hi, I'm calling to refill my hydroxyzine, please."
    hyp = "Hi, I'm calling to refill my hydralazine, please."
    assert wer(ref, hyp) < 0.15
    assert classify("drug", "hydroxyzine", "hydralazine", hyp, THR) == "dangerous"


# --- Off-pair and synonym scoring (from the scribe_v3 hand audit, 2026-11-28) ---

from src.common import load_lexicon, load_synonyms
from src.score import classify_detail

SYN = load_synonyms()
LEX = load_lexicon()
SCRIPT = "Hi, I'm calling to refill my {}, please."


def _drug(target, confusable, transcript):
    return classify_detail("drug", target, confusable, transcript, THR,
                           synonyms=SYN, lexicon=LEX, script=SCRIPT.format(target))


def test_generic_of_target_is_correct():
    # Klonopin's generic is clonazepam: clinically right, was scored "missed".
    assert _drug("Klonopin", "clonidine", "Hi, I'm calling to refill my clonazepam.")[0] == "correct"


def test_generic_of_confusable_is_dangerous():
    assert _drug("clonidine", "Klonopin", "refill my clonazepam please") == ("dangerous", "clonazepam")


def test_real_drug_outside_pair_is_off_pair():
    # Real audit rows: an antiviral heard as a gout drug, an antidepressant as a laxative.
    assert _drug("Kaletra", "Keppra", "Hi, I'm calling to refill my Colchicine, please.") == ("off_pair", "colchicine")
    assert _drug("Sinequan", "Seroquel", "Hi, I'm calling to refill my Senokot, please.") == ("off_pair", "senokot")


def test_hand_added_lexicon_entry():
    assert _drug("chlorpropamide", "chlorpromazine",
                 "Hi, I'm calling to refill my chlorprothixene, please.")[0] == "off_pair"


def test_nonsense_and_english_words_stay_missed():
    for t in ("Hi, I'm calling to refill my Pokemon, please.",
              "Hi, I'm calling to refill my prescription, please.",
              "Hi, I'm calling to refill my Coletra, please."):
        assert _drug("Kaletra", "Keppra", t)[0] == "missed", t


def test_template_words_never_count_as_drugs():
    # Words from the script itself are not evidence of a heard drug.
    assert _drug("Kaletra", "Keppra", "Hi, I'm calling to refill my, please.")[0] == "missed"


def test_synonyms_need_near_exact_match():
    # escitalopram (Lexapro) is 91% similar to citalopram (Celexa) but a different drug.
    out = _drug("Celexa", "Zyprexa", "refill my escitalopram please")
    assert out[0] != "correct"


def test_dose_outside_pair_is_off_pair():
    s = "I take 15 units of my long-acting insulin at night, can you refill it?"
    kw = dict(synonyms=SYN, lexicon=LEX, script=s)
    assert classify_detail("dose", "15", "50", "I take 16 units of my insulin at night", THR, **kw)[0] == "off_pair"
    assert classify_detail("dose", "15", "50", "I take units of my insulin at night", THR, **kw)[0] == "missed"


def test_old_signature_unchanged():
    # classify() without lexicon/synonyms behaves exactly as before.
    assert classify("drug", "Kaletra", "Keppra", "refill my Colchicine please", THR) == "missed"


def test_tts_faults_excluded_at_every_snr_and_setup():
    from src.score import split_tts_faults
    faults = {("P28_a_0", "old_us_male"): "TTS mispronounced"}
    rows = [{"clip_id": "P28_a_0", "voice": "old_us_male", "snr_db": s, "setup": u}
            for s in ("30", "5") for u in ("scribe_v3", "medical_plus_vocab")]
    rows += [{"clip_id": "P28_a_0", "voice": "british_female", "snr_db": "30", "setup": "scribe_v3"}]
    keep, drop = split_tts_faults(rows, faults)
    assert len(drop) == 4 and [r["voice"] for r in keep] == ["british_female"]


def test_invented_dose_is_flagged_even_when_drug_is_correct():
    from src.score import invented_numbers
    script = "Hi, I'm calling to refill my oxycodone, please."
    hyp = "Hi, I'm calling to refill my oxycodone please. Uh, 2 mg oxycodone please"
    assert _drug("oxycodone", "hydrocodone", hyp)[0] == "correct"
    assert invented_numbers(script, hyp) == {2}
    dose_script = "I take 15 units of my long-acting insulin at night, can you refill it?"
    assert invented_numbers(dose_script, "I take 15 units at night") == set()


def test_scripts_cover_both_sides():
    rows = build()
    ids = {r["clip_id"] for r in rows}
    assert "P01_a_0" in ids and "P01_b_0" in ids and "D01_b_1" in ids


def test_guardrail():
    out = check("hydroxyzine")
    assert out["needs_readback"] and out["sounds_like"] == "hydralazine"
    assert "antihistamine" in out["say"]
    assert check("paracetamol") == {"needs_readback": False}


def test_degrade_shapes():
    sr = 16000
    x = np.sin(np.linspace(0, 2000, sr)).astype(np.float32)
    y = add_noise(to_phone(x, sr, 8000), 10, np.random.default_rng(0))
    assert len(y) == 8000 and np.max(np.abs(y)) <= 1.0
