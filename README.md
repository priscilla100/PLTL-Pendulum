# Artifact: Coverage vs. Selection in NL-to-LTL Translation

This folder holds everything needed to check the paper's numbers: data, frozen candidate pools,
every per-row output, and scripts that recompute the tables. Datasets are described in full in
**[DATASETS.md](DATASETS.md)**.

**New machine?** Run `./artifact/setup.sh` (installs everything for Levels 1 and 2 on macOS or
Linux), or follow **[INSTALL.md](INSTALL.md)** step by step.

## Quick start (2 minutes, Python 3.8+ only)

```bash
./artifact/reproduce.sh            # recompute all GPU-run numbers, diff against expected/  → PASS
./artifact/reproduce.sh --verify   # + re-derive every correctness flag with BLACK (≈10 min)
./artifact/reproduce.sh --check    # which tools are installed
```

## Three levels of reproduction

| Level | What it checks | Needs | Time |
|---|---|---|---|
| 1 Recompute | Every count, interval and test in the paper from stored per-row results | Python 3 (stdlib only) | seconds |
| 2 Re-score | That every stored `top1_correct` / `any_correct` flag is right, by BLACK equivalence against the reference | BLACK 26.05 LTL solver, the bundled OCaml parser (`cd parser && dune build main.exe`); see INSTALL.md | ≈10 min (laptop; one row, n292, takes BLACK about 4 min) |
| 3 Rerun | The model runs themselves (pipeline code not included in this release) | NVIDIA GPU (run on a 16 GB Quadro P5000), Ollama 0.40.19, Gemma-4 31B and 12B, BLACK, Docker/Podman (SALT); Codex CLI for fresh synthesis on the real-world sets | ≈4 days on one Quadro P5000 |

Level 3 needs the pipeline and experiment runner, which are not part of this release; the
settings below record how the stored outputs were produced.
Decoding is seeded (`PENDULUM_OLLAMA_SEED`, default 7; temperature 0) and GGUF weights honor the seed, so repeated passes give
identical outputs (checked: `E0_paraphrase_r1` = `r2`). Other GPUs or Ollama versions may move a few rows.

## Layout

```
README.md  INSTALL.md  DATASETS.md  LICENSE.txt  setup.sh  reproduce.sh
parser/                LTL parser source (OCaml), used by Level 2
data/                  benchmark, audit manifest and tables, real-world sets   (DATASETS.md)
pools/                 frozen Codex and Gemma candidate pools (306 rows each)
results/
  nl2ltl306/           GPU run, one CSV per arm (306 rows; scored on the 248 determinate)
  pure15/ pure30/ fret/  GPU run, real-world sets
  run_metadata/        summary.md, MACHINE_NOTE.txt, WARNINGS.txt, gap_rows.csv from the run
  earlier_run/         proprietary-judge and baseline results, re-scored on the 248 rows
scripts/
  paper_numbers.py     Level 1 (stdlib)
  rescore.py           Level 2 (BLACK)
expected/paper_numbers.txt
```

**Result CSV columns:** `row_id, status` (OK or an error), `top1_correct, any_correct` (BLACK
equivalence of the returned formula / of any candidate with `gt`), `rank` (1-based position of the
first correct candidate), `n_candidates, all_formulas` (the ranked list), `top1_formula, gt, nl`.
If a row appears twice, the last record counts. Coverage = `any_correct`, selection = `top1_correct`,
gap = covered but not selected.

## Where each claim comes from

Section numbers refer to the paper. "GPU" = `results/` + `scripts/paper_numbers.py`, line prefix in
`expected/paper_numbers.txt` in brackets.

| Claim | Value | Source |
|---|---|---|
| Headline coverage / selection / gap (Abstract, §3) | 232 / 219 / 13 of 248 (93.5%, 88.3%) | GPU `E0_paraphrase_r1` [Configurations] |
| Codex pool + 12B judge; 31B vs 12B | 214; p = 0.06 | GPU `E0b_12b_paraphrase` [Configurations] |
| Coverage@k (Fig.) | 88.3 … 93.5 | GPU [Configurations] |
| Repeats identical | 219 = 219 | GPU [Repeats] |
| Robustness, corrected vs unchanged references | 48 / 200 rows | GPU [Robustness] |
| Solver evidence moves selection ≤ 2 rows | 219 → 220 | GPU [Evidence arms] |
| Convention-aware prompt | 4 → 7 on convention rows, 215 → 210/211 elsewhere | GPU [Evidence arms] |
| Five-source pool: judge vs vote; with solver | 211 vs 218 (p = 0.17); 200 (p = 0.02) | GPU [Five-source pool] |
| 13 gap rows, ranks 2/3/4 = 7/5/1; 8 convention + 5 other | — | GPU [Gap rows] |
| Bare “if”: 26 one-time vs 13 standing-rule references | — | GPU [Bare-'if' split] |
| Real-world sets (§3.6, App. real-world) | PURE-15 6/3, PURE-30 18/12, FRET 16/10 | GPU [Real-world sets] |
| Proprietary judges on path-disagreement rows | 24 / 20 / 21 of 36 | `earlier_run/judge_comparison_248.csv` |
| One-shot and ranked-list baselines, Compass | see App. baselines | `earlier_run/other_experiments_248.csv` |
| Gemma pool + 31B / 12B judge | 216/194 and 221/192 of 247 (gap 8.9, 11.7 pts) | GPU `E12_gemma_pool_{31b,12b}` [Configurations] |
| Gap rows shared by all four configurations | 7, all convention/misconception | GPU [Gap rows] |
| Audit: 46 corrections, 56 ambiguous, 2 excluded | — | `data/audit/`, manifest |

The earlier-run results used paid APIs (Codex, Claude) and Gemma on Apple MLX, which ignores the
decoding seed. They are not rerun; their stored outputs are re-scored against the audited references.

## Known limits

- Both Gemma-pool runs (E12) fail on `n080` (`RANK_ERROR`), so their denominators are 247.
- E6 judge arms have 2 rows with `RANK_ERROR` (`run_metadata/WARNINGS.txt`); those comparisons use
  246 rows.
- BLACK is slow to prove a few equivalences. For example, on n292 the Gemma-pool candidate
  `G F (x1 -> (X x2 U !x3))` is equivalent to the reference `G F (x1 -> X (x2 U !x3))` (both mean
  "infinitely often not x1, or infinitely often not x3"), but BLACK needs about 4 minutes to prove it (it does: UNSAT).
  `rescore.py` reports such rows as UNDECIDED after `RESCORE_TIMEOUT` seconds (default 600) instead of
  failing; set a larger value to decide them.
- BLACK has no weak until and groups unbracketed `&`/`->` differently from the benchmark, so
  `rescore.py` re-prints every formula fully bracketed with `W`, `R`, `T` rewritten
  (as the pipeline's own solver interface does). Calling BLACK on raw strings gives wrong verdicts.

## Licenses

Our code (scripts, parser, setup) and our data (audit labels, corrected references, manifest,
candidate pools and per-row results) are released under **Apache-2.0** (`LICENSE.txt`).
Third-party material keeps its own license: BLACK (MIT, installed separately, not included),
NASA FRET case studies (Apache-2.0). **To confirm before release:** the terms of DS_tricky
(Greenman et al., 2022) and PURE (Ferrari et al., 2017), whose sentences are included in `data/`.
