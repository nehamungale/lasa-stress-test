# Does the transcript name the right drug? A sound-alike stress test for ElevenLabs Scribe

Neha Mungale · 28 November 2026 · code and raw outputs in this repo

## Question

A voice agent taking a prescription refill acts on the transcript. Word error
rate counts *hydroxyzine → hydralazine* as one wrong word in nine (WER 0.11). A
pharmacist counts it as an antihistamine swapped for a blood-pressure drug.
**How often does Scribe turn a drug or dose into a different one under
phone-call conditions, and does giving it the formulary help?**

## Method

- **Scripts.** 30 look-alike/sound-alike drug pairs (e.g. Celebrex/Celexa,
  Keppra/Kaletra; 28 are on ISMP's 2024 list) and 7 sound-alike dose pairs (fifteen/fifty …), each side
  spoken separately: 74 short refill requests ("Hi, I'm calling to refill my
  ___, please."), the wording with the least context around the drug name.
- **Audio.** ElevenLabs TTS (`eleven_flash_v2_5`), three premade voices
  (older US male, British female, Australian male), downsampled to 8 kHz
  telephone band (300–3400 Hz) with pink noise at 30, 15 and 5 dB SNR.
  222 spoken clips → 666 test clips.
- **Transcription.** Batch Scribe: `scribe_v3`; `scribe_v3` with the 56 drug
  names passed as `keyterms`; `scribe_v2_medical`.
- **Scoring.** Each transcript is mapped to a drug with RapidFuzz plus a
  brand↔generic table (Klonopin = clonazepam) and a 23,696-name lexicon built
  from the FDA NDC directory. Outcomes: **correct**; **pair swap** (heard the
  sound-alike); **off-pair** (heard some other real drug or dose); **missed**
  (nothing recognisable, so the agent has to ask again: annoying, not harmful).
  Headline metric: **wrong-drug rate** = pair swap + off-pair.
- **Checks.** Every non-correct row read by hand, plus a random 30 "correct"
  rows. I listened to the clean audio behind four suspicious errors; the one
  where the TTS mispronounced the drug is excluded and listed in the report.

## Results (666 clips per setup)

| Setup | Wrong drug | Pair swap | Off-pair | Missed | Correct | Mean WER |
|---|---|---|---|---|---|---|
| `scribe_v3` | **7 (1.1%)** | 4 | 3 | 31 | 94.3% | 0.018 |
| `scribe_v3` + formulary keyterms | **0 (0.0%)** | 0 | 0 | 2 | 99.7% | 0.013 |
| `scribe_v2_medical` | **3 (0.5%)** | 2 | 1 | 34 | 94.4% | 0.022 |

- **The formulary list helped most.** With the 56 drug names as keyterms, wrong
  drugs fell from 7 to 0 and misses from 31 to 2, on identical audio.
- **The medical model alone did not clearly beat the general one.** 3 vs 7
  wrong is too few to separate them, and it had the *highest* WER of the three:
  WER and medication safety ranked the setups differently.
- **Real errors had low WER.** Every wrong-drug transcript had WER 0.11.
  *prednisolone → prednisone* happened on clean 30 dB audio that a human had
  confirmed was pronounced correctly. *chlorpropamide* (a diabetes drug) was
  heard as *chlorpromazine* (an antipsychotic) by both models, in two voices.
- **Doses were never confused** (126/126 correct in every setup). My untested
  guess: synthetic voices stress "fif-TEEN" more clearly than people do.
- **A pair-only scorer undercounts.** My first scorer only knew the two drugs in
  each pair, so *Kaletra → colchicine* and *Sinequan → Senokot* came out as
  harmless "misses". Adding the NDC lexicon moved `scribe_v3` from 4 to 7 wrong.

## The most surprising failure

Caller (TTS) said: *"Hi, I'm calling to refill my oxycodone, please."* The
synthetic voice then added an unscripted second *"…oxycodone, please."*
(the clip is 4.8 s, against that voice's usual 2.6 s; listening confirms an
unclear sound just before the repeat).
`scribe_v2_medical` at 15 dB transcribed the repeat as
**"Uh, 2 mg oxycodone please"**, and at 30 dB as "Uh, two oxycodone please".
The general models wrote the repeat correctly. The drug is right, so a
drug-level scorer calls it correct, but the transcript now holds an opioid dose
the caller never said. It happened on one clip (1 of 666), and it was set off
by a TTS quirk. But real callers mumble and repeat themselves too, so a refill
agent should read back any dose it didn't get from the patient's record, as
well as the drug.

## What this does not show

- **Synthetic speech is a stand-in.** Three premade voices, no Indian, Scottish
  or older-female accent (the Free tier can't use Voice Library voices over the
  API), and the fast `flash` model. Real callers hesitate, mispronounce and
  code-switch, so treat these rates as a **lower bound**. No patient data was
  used anywhere.
- **Small numbers.** The 7 `scribe_v3` errors come from 5 spoken clips; each
  clip appears at three noise levels, so these aren't independent trials. The
  keyterm effect is a strong signal, not a measured effect size.
- **US-centric list.** 28 of the 30 drug pairs are on ISMP's List of Confused
  Drug Names (updated through June 2024). Toradol/tramadol and Flomax/Fosamax
  are not. Neither produced a wrong-drug error, so the headline numbers don't
  depend on them. The lexicon is US NDC plus one hand-added name
  (chlorprothixene, found during the audit). A UK version should use NHS dm+d
  and UK brands.
- **Scorer limits.** 85% fuzzy threshold: the medical model's "Selexa" (83%)
  counts as missed, not correct. The number detector doesn't count one–twelve
  (it missed "two" above).
- **Not yet run:** medical model + keyterms, Scribe v3 Live (realtime), and
  Scribe v3 Live Medical, which is only available inside ElevenAgents.

## Next

Run the missing setups. Test the read-back guardrail (`src/guardrail.py`) in an
ElevenAgents refill agent with simulated callers. Re-run the suite on each new
Scribe release as a regression check. Whole study so far: under 8,500 credits
on the Free tier.
