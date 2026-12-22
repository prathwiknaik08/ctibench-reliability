# How failed responses affect CTIBench rankings

Re-analysis of 22,500 archived predictions from [CTIBench](https://github.com/maveryn/cti-bench) across five models and three splits. No new model calls were made.

| Root-cause mapping policy | Gemini-1.5 | Llama-3-70B |
| --- | ---: | ---: |
| Each model's valid responses | 66.63% | 65.90% |
| All 1,000 cases | 61.50% | 65.90% |

The 77 Gemini errors have no recorded cause. On the 923 shared valid rows, Gemini led by 0.98 percentage points (p = 0.515). Including every row reversed the ranking (p = 0.00252). These exploratory two-sided McNemar tests use paired correctness, without adjustment for multiple comparisons.

Three- and four-vote consensus did not show a significant advantage over GPT-4 on matched rows. At five votes the two answers coincide by definition.

## Reproduce

Download the CTIBench source archive linked above. Use Python 3.9+ with the standard library.

```sh
python3 audit.py /path/to/cti-bench-main.zip
python3 paired.py /path/to/cti-bench-main.zip
```

## Methods and limitations

Source: Alam, Bhusal, Nguyen & Rastogi, CTIBench (NeurIPS 2024),
https://github.com/maveryn/cti-bench. Input is the supplied cti-bench-main.zip.
Original benchmark and model predictions belong to their authors. This package
contains an independent reanalysis only. Python 3.9+, standard library.
Run: python3 audit.py /path/to/cti-bench-main.zip > rerun.txt
Compare rerun.txt to analysis.txt. The three hashes are SHA256 of input TSVs.
The assertion on 108 is a regression check for this particular snapshot.

scores.csv mirrors the notebook's uppercase exact match and validity checks.
MCQ X counts as incorrect. RCM accepts predictions beginning with CWE-.
The 2021 split has one blank; it is treated as invalid in this reanalysis.
The all_rows column counts all failures against the model. Wilson 95%
intervals are descriptive, assuming independent items. No new inference.
The supplied notebook's MCQ scoring on the supplied rows may differ slightly
from the published summary. The 2021 comparison split is separate from the
main benchmark. Row counts across splits do not imply unique cases.

agreement.csv accepts an item if at least k models emit the same valid
non-X answer. Coverage is accepted/total; accuracy is correct/accepted.
GPT-4 is evaluated on the identical selected subset, which includes its own
vote. This is a retrospective selection analysis, not an independent test.
The RCM errors omitted by the valid-only policy are 77/1000 for Gemini.
The 5.13 percentage point change is 615/923 minus 615/1000, times 100.

MCQ label shuffle: keep each model's predictions stratified by reference
letter and independently permute their row assignments (first column fixed
by symmetry). Expected unanimous mistakes = sum over gold g and wrong w
of n_g times the product of model-specific P(answer=w | gold=g).
This null breaks shared question difficulty, content and distractor effects.
Large excess agreement does not imply model collusion, leakage or a causal
explanation. 1,000 draws, seed 42. No raw prompts or predictions included.

## Provenance

Experiment run on 22 December 2026. The experimental code, analysis and documentation were produced with AI assistance. Upstream authors retain credit for the original work.
