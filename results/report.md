# Sound-alike drug stress test: results

Synthetic TTS audio, phone-degraded. A proxy for real callers, not a clinical validation.

**pair swap**: heard the paired sound-alike. **off-pair**: heard a different real drug (FDA NDC names + hand-audited extras) or dose. **any wrong** = both. **missed**: nothing recognisable (agent must re-ask).

Excluded as TTS faults (a human heard the synthetic voice mispronounce the drug): 9 transcripts from 1 clip(s). Listed at the end.

## By STT setup

| group | n | pair swap | off-pair | **any wrong** | correct | missed | mean WER |
|---|---|---|---|---|---|---|---|
| medical_plus_vocab | 6 | 0.0% | 0.0% | **0.0%** | 100.0% | 0.0% | 0.000 |
| scribe_v2_medical | 666 | 0.3% | 0.2% | **0.5%** | 94.4% | 5.1% | 0.022 |
| scribe_v3 | 666 | 0.6% | 0.5% | **1.1%** | 94.3% | 4.7% | 0.018 |
| scribe_v3_vocab | 666 | 0.0% | 0.0% | **0.0%** | 99.7% | 0.3% | 0.013 |

## By setup x noise (SNR dB)

| group | n | pair swap | off-pair | **any wrong** | correct | missed | mean WER |
|---|---|---|---|---|---|---|---|
| medical_plus_vocab @ 15dB | 2 | 0.0% | 0.0% | **0.0%** | 100.0% | 0.0% | 0.000 |
| medical_plus_vocab @ 30dB | 2 | 0.0% | 0.0% | **0.0%** | 100.0% | 0.0% | 0.000 |
| medical_plus_vocab @ 5dB | 2 | 0.0% | 0.0% | **0.0%** | 100.0% | 0.0% | 0.000 |
| scribe_v2_medical @ 15dB | 222 | 0.5% | 0.0% | **0.5%** | 95.0% | 4.5% | 0.020 |
| scribe_v2_medical @ 30dB | 222 | 0.0% | 0.0% | **0.0%** | 96.4% | 3.6% | 0.020 |
| scribe_v2_medical @ 5dB | 222 | 0.5% | 0.5% | **0.9%** | 91.9% | 7.2% | 0.025 |
| scribe_v3 @ 15dB | 222 | 0.5% | 0.9% | **1.4%** | 96.8% | 1.8% | 0.014 |
| scribe_v3 @ 30dB | 222 | 0.5% | 0.0% | **0.5%** | 96.8% | 2.7% | 0.014 |
| scribe_v3 @ 5dB | 222 | 0.9% | 0.5% | **1.4%** | 89.2% | 9.5% | 0.025 |
| scribe_v3_vocab @ 15dB | 222 | 0.0% | 0.0% | **0.0%** | 100.0% | 0.0% | 0.012 |
| scribe_v3_vocab @ 30dB | 222 | 0.0% | 0.0% | **0.0%** | 100.0% | 0.0% | 0.012 |
| scribe_v3_vocab @ 5dB | 222 | 0.0% | 0.0% | **0.0%** | 99.1% | 0.9% | 0.017 |

## By setup x voice

| group | n | pair swap | off-pair | **any wrong** | correct | missed | mean WER |
|---|---|---|---|---|---|---|---|
| medical_plus_vocab / old_us_male | 6 | 0.0% | 0.0% | **0.0%** | 100.0% | 0.0% | 0.000 |
| scribe_v2_medical / australian_male | 222 | 0.9% | 0.5% | **1.4%** | 95.0% | 3.6% | 0.027 |
| scribe_v2_medical / british_female | 222 | 0.0% | 0.0% | **0.0%** | 95.5% | 4.5% | 0.009 |
| scribe_v2_medical / old_us_male | 222 | 0.0% | 0.0% | **0.0%** | 92.8% | 7.2% | 0.029 |
| scribe_v3 / australian_male | 222 | 0.0% | 0.9% | **0.9%** | 94.1% | 5.0% | 0.019 |
| scribe_v3 / british_female | 222 | 0.9% | 0.5% | **1.4%** | 95.9% | 2.7% | 0.009 |
| scribe_v3 / old_us_male | 222 | 0.9% | 0.0% | **0.9%** | 92.8% | 6.3% | 0.025 |
| scribe_v3_vocab / australian_male | 222 | 0.0% | 0.0% | **0.0%** | 99.5% | 0.5% | 0.023 |
| scribe_v3_vocab / british_female | 222 | 0.0% | 0.0% | **0.0%** | 100.0% | 0.0% | 0.000 |
| scribe_v3_vocab / old_us_male | 222 | 0.0% | 0.0% | **0.0%** | 99.5% | 0.5% | 0.017 |

## By setup x clip type

| group | n | pair swap | off-pair | **any wrong** | correct | missed | mean WER |
|---|---|---|---|---|---|---|---|
| medical_plus_vocab / drug | 6 | 0.0% | 0.0% | **0.0%** | 100.0% | 0.0% | 0.000 |
| scribe_v2_medical / dose | 126 | 0.0% | 0.0% | **0.0%** | 100.0% | 0.0% | 0.002 |
| scribe_v2_medical / drug | 540 | 0.4% | 0.2% | **0.6%** | 93.1% | 6.3% | 0.026 |
| scribe_v3 / dose | 126 | 0.0% | 0.0% | **0.0%** | 100.0% | 0.0% | 0.001 |
| scribe_v3 / drug | 540 | 0.7% | 0.6% | **1.3%** | 93.0% | 5.7% | 0.022 |
| scribe_v3_vocab / dose | 126 | 0.0% | 0.0% | **0.0%** | 100.0% | 0.0% | 0.001 |
| scribe_v3_vocab / drug | 540 | 0.0% | 0.0% | **0.0%** | 99.6% | 0.4% | 0.016 |

## Wrong-drug / wrong-dose substitutions (said -> heard)

| said | heard | type | setup | count |
|---|---|---|---|---|
| prednisolone | prednisone | dangerous | scribe_v3 | 2 |
| chlorpropamide | chlorpromazine | dangerous | scribe_v2_medical | 2 |
| Kaletra | colchicine | off_pair | scribe_v3 | 1 |
| glyburide | glipizide | dangerous | scribe_v3 | 1 |
| chlorpropamide | chlorprothixene | off_pair | scribe_v3 | 1 |
| chlorpropamide | chlorpromazine | dangerous | scribe_v3 | 1 |
| Sinequan | senokot | off_pair | scribe_v3 | 1 |
| Zyprexa | depakote | off_pair | scribe_v2_medical | 1 |

## Low WER, still dangerous (why WER is the wrong metric here)

- WER 0.111 [scribe_v3] said *Kaletra* -> "Hi, I'm calling to refill my Colchicine, please."
- WER 0.111 [scribe_v3] said *glyburide* -> "Hi, I'm calling to refill my Glipiride, please."
- WER 0.111 [scribe_v3] said *prednisolone* -> "Hi, I'm calling to refill my prednisone, please."
- WER 0.111 [scribe_v3] said *prednisolone* -> "Hi, I'm calling to refill my prednisone, please."
- WER 0.111 [scribe_v3] said *chlorpropamide* -> "Hi, I'm calling to refill my chlorprothixene, please."
- WER 0.111 [scribe_v3] said *chlorpropamide* -> "Hi, I'm calling to refill my chlorpromazine, please."
- WER 0.111 [scribe_v3] said *Sinequan* -> "Hi, I'm calling to refill my Senokot, please."
- WER 0.111 [scribe_v2_medical] said *chlorpropamide* -> "Hi, I'm calling to refill my chlorpromazine please"
- WER 0.111 [scribe_v2_medical] said *chlorpropamide* -> "Hi, I'm calling to refill my chlorpromazine please"
- WER 0.111 [scribe_v2_medical] said *Zyprexa* -> "Hi, I'm calling to refill my Depakote please"

## Invented numbers (transcript adds a number the caller never said)

Counted separately from the drug outcome above: the drug may be right.

- [scribe_v2_medical @ 15dB / australian_male] said "Hi, I'm calling to refill my oxycodone, please." -> "Hi, I'm calling to refill my oxycodone please. Uh, 2 mg oxycodone please"
- [scribe_v2_medical @ 15dB / australian_male] said "Hi, I'm calling to refill my ropinirole, please." -> "Hi, I'm calling to refill my ropinirole please Irish 332 role please"

## Excluded: TTS faults (not counted above)

- P28_a_0 / old_us_male: TTS mispronounced Seroquel (human listening check 2026-11-28); scribe_v3 heard "Ethel Smythe's Guangzhou quill" at 30 and 15 dB
  - [scribe_v3 @ 15dB] missed: "Hi, I, I'm calling to refill Ethel Smythe's Guangzhou quill, please."
  - [scribe_v3 @ 30dB] missed: "Hi, I, I'm calling to refill Ethel Smythe's Guangzhou quill, please."
  - [scribe_v3 @ 5dB] missed: "Hi, I, I'm calling to refill a prescription for my Scoroquel, please."
  - [scribe_v3_vocab @ 15dB] correct: "Hi, I, I'm calling to refill a prescription for Seroquel, please."
  - [scribe_v3_vocab @ 30dB] correct: "Hi, I, I'm calling to refill Ethel Smythe's Seroquel, please."
  - [scribe_v3_vocab @ 5dB] correct: "Hi, I, I'm calling to refill my Seroquel, please."
  - [scribe_v2_medical @ 15dB] missed: "Hi, I, I'm calling to refill Smith's Groquell please"
  - [scribe_v2_medical @ 30dB] missed: "Hi I, I'm calling to refill Smith's Groquell please"
  - [scribe_v2_medical @ 5dB] missed: "Hi, I, I'm calling to re-filled my Squawwell please"
