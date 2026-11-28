# Sound-alike drug stress test for ElevenLabs Scribe

Word error rate treats every mistake the same but a pharmacy doesn't.
*"Refill my prednisolone"* heard as *"prednisone"* is one wrong word in nine
(WER 0.11) and a medication error.

This repo measures how often speech-to-text turns a drug into a different drug
under phone call conditions, using **look-alike/sound-alike (LASA)** pairs from
ISMP's List of Confused Drug Names.

**Write-up: [WRITEUP.md](WRITEUP.md)** · Results: [results/report.md](results/report.md)

## Headline (666 phone-degraded synthetic clips per setup)

| Setup | Wrong drug | Missed | Correct |
|---|---|---|---|
| `scribe_v3` | 7 (1.1%) | 4.7% | 94.3% |
| `scribe_v3` + formulary `keyterms` | **0 (0.0%)** | 0.3% | 99.7% |
| `scribe_v2_medical` | 3 (0.5%) | 5.1% | 94.4% |

Synthetic voices are a stand in for real patients: read the limits in the
write up before quoting these numbers. (`medical_plus_vocab` in the report has
only 6 smoke-test rows and should not be read.)

## Pipeline

| step | command | output |
|---|---|---|
| 1. scripts | `python -m src.make_scripts` | 208 refill requests (30 drug pairs + 7 dose pairs, both directions) |
| 2. speak | `python -m src.generate_audio --template 0 --voices a,b --dry-run` | ElevenLabs TTS, one wav per utterance × voice |
| 3. degrade | `python -m src.degrade` | 8 kHz, 300–3400 Hz band, noise at 30 / 15 / 5 dB SNR |
| 4. transcribe | `python -m src.transcribe --setups scribe_v3 --dry-run` | Batch Scribe setups from `config.yaml` |
| 5. score | `python -m src.score` | `out/scored.csv`, `out/report.md` |
| 6. guardrail | `uvicorn src.guardrail:app` | read-back webhook for an ElevenAgents agent (not yet tested end to end) |

`--dry-run` prints the call count and estimated credits / audio hours without
calling the API. `pytest -q` runs 20 offline tests (no API key needed).

## Scoring

Each transcript is mapped to a drug: RapidFuzz match on the pair, a
brand↔generic table ([data/synonyms.csv](data/synonyms.csv)), and a 23,696 name
lexicon built from the FDA NDC directory ([src/build_lexicon.py](src/build_lexicon.py)).
Outcomes: **correct**, **pair swap** (heard the sound-alike), **off-pair**
(heard another real drug or dose), **missed** (nothing recognisable).
Invented numbers (a dose the caller never said) are flagged separately.
Clips where a human heard the TTS mispronounce the drug are excluded and
listed ([data/tts_faults.csv](data/tts_faults.csv)).

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
echo "ELEVENLABS_API_KEY=..." > .env    # gitignored; load with: set -a; source .env; set +a
```

Model IDs and parameters in `config.yaml` were checked against the ElevenLabs
docs and SDK 2.80.0 on 2026-11-28.

**Cost (measured, Free tier):** TTS `eleven_flash_v2_5` ≈ 0.41 credits/char;
batch Scribe ≈ 2,000 credits per audio hour (+20% with `keyterms`). The run in
`results/` used under 8,500 credits.

## Honest limits

- Three premade synthetic voices (US, British, Australian), `flash` TTS: a
  **lower bound** on difficulty. No real patient audio or data anywhere.
- Small numbers: the 7 `scribe_v3` errors come from 5 spoken clips.
- US-centric names (FDA NDC, US brands). A UK version would use NHS dm+d.

## Next

Medical model + keyterms; Scribe v3 Live (realtime); an ElevenAgents refill
agent with and without the read-back guardrail (Scribe v3 Live Medical is only
available inside ElevenAgents); disfluent callers ("um", self-corrections).
