# Datasets: every one, what it is for, which file to use, and when

Paths are relative to `artifact/` unless they start with `../`, which means the repository root.
"Rows" counts data rows. Dates are when each file was frozen (git history or run logs).

## 1. Which file to use: quick answer

| You want to… | Use | Not |
|---|---|---|
| Score anything on the main benchmark | `data/nl2ltl306_corrected.csv` + `data/nl2ltl306_audit_manifest.json` (keep the 248 determinate rows) | `data/original/nl2ltl306_pre_audit.csv` (71 references are wrong or changed) |
| Get only the 248 rows the paper scores | `data/nl2ltl_finalized_determinate_248.csv` | |
| Know why a reference changed | `data/audit/audit_corrections.csv`, `data/audit/audit_all_rows.csv` | |
| Rerun a judge without new synthesis | `pools/pool.jsonl` (Codex pool) or `pools/pool_gemma.jsonl` (Gemma pool) | |
| Run the real-world sets | `data/pure15.csv`, `data/pure-30.csv`, `data/fret/dataset.csv` | `../rebuttal_runs/data/pure_corpus/*` (no references) |

## 2. Datasets the paper's results use

### 2.1 DS_tricky (nl2ltl306): the main benchmark

306 English sentences with LTL references, from the misconception study of Greenman et al. (2022), as
repaired in this project. Atoms are `x1…xn` or single letters, and each row lists its atom mapping.
Nearly all rows are future-only (2 rows use past operators).

| File | Rows | Frozen | Role | When it is used |
|---|---|---|---|---|
| `data/original/nl2ltl306_pre_audit.csv` (= `../priscilla_ds/InputData/input_data/nl2ltl_finalized.csv`) | 306 | 2026-09-15 | Sentences and **pre-audit** references | Input to all synthesis before the audit: the frozen pools (July 2026), the one-shot baselines, Compass and the interventions. Those outputs are **re-scored** against the audited references; never score with this file. |
| `data/nl2ltl306_corrected.csv` | 306 | 2026-11-28 | Same sentences, **audited** references (equal to `revised_gt` in the manifest on all 306 rows) | Input and reference for every GPU-run arm (E0–E12), December 2026. |
| `data/nl2ltl306_audit_manifest.json` | 306 | 2026-11-22 (audit review) | Per-row `status`, `original_gt`, `revised_gt`, `changed`, `reason`, `alternative_formulas` | Defines the evaluation set for every table. Determinate = status not `AMBIGUOUS*`/`EXCLUDED*` → **248 rows** (219 KEEP, 9 CORRECTED, 12 intentional-convention, 6 models-wrong, 2 intentional-challenge). Ambiguous 56, excluded 2. Convention set = 14 rows (convention + challenge). Changed among determinate rows: 48 (the robustness table). |
| `data/nl2ltl_finalized_determinate_248.csv` | 248 | 2026-11-22 | The 248 determinate rows with audited references and an `id` column | Convenience copy of the evaluation set. |
| `data/gt_corrections_post_audit.json` | — | 2026-07-28 → 2026-11-22 | Reference corrections made after the first audit, including n062 (unsatisfiable reference) | Audit provenance (§ audit, App. audit). |
| `data/audit/audit_*.csv` | 306 / 56 / 39 / 14 / 46 / 2 | 2026-11-22 | The paper's supplementary audit tables: all rows, ambiguous, bare-“if”, convention, corrections, excluded | Released with the paper; source of the audit figures. |

Superseded, **do not use**: `../priscilla_ds/nl2ltl306_audit_manifest.pre_review_2026-11-22.json`
(258 determinate rows, the ICLR version), and the **303-row anchor** (306 minus parse-repaired
n014/n017/n234, pre-audit references), which the appendix cites only for continuity with earlier
numbers.

### 2.2 Frozen candidate pools

| File | Rows | Frozen | What | Used by |
|---|---|---|---|---|
| `pools/pool.jsonl` | 306 | 2026-07-25 | Codex (GPT-5.5) synthesis, one JSON line per row: 306 Python-path and 119 SALT-path candidates, each tagged with its `source` | Every Codex-pool arm: E0, E0b, E1, E2, E7, E9 (GPU run) and the earlier proprietary-judge runs |
| `pools/pool_gemma.jsonl` | 306 | 2026-07-26 | The same synthesis with Gemma-4 31B (all-local): 321 Python-path and 150 SALT-path candidates | The Gemma-pool configurations (E12, GPU run) |

Freezing the pools is what lets judge experiments be compared row for row: synthesis is never redone
for the 248-row arms.

### 2.3 Real-world requirement sets (main text, §“The Gap Holds on Real Requirements”)

Fresh Codex synthesis happens in the GPU run for each set, followed by the same judge.

| Set | File | Rows | Frozen | Source and references | Arm |
|---|---|---|---|---|---|
| PURE-15 | `data/pure15.csv` | 15 | 2026-11-10, wording fixed 2026-11-28 | 15 requirements from PURE (Ferrari et al., 2017) as formalized in arXiv 2608.06287. Two references: `Ground Truth` = **published**, unedited (14 parse; one has an unbalanced bracket), and `corrected_formula` = **corrected** by the authors (6 differ in meaning; every row has a `correction_reason`). Ranked once, scored against both. | E4 |
| PURE-30 | `data/pure-30.csv` | 31 | 2026-11-26 | PURE requirements pr001–pr036 from the 315-row sample (`../rebuttal_runs/data/pure_corpus/sample_320.csv`), formalized by one author **before any system ran on them** | E10 |
| NASA FRET | `data/fret/dataset.csv` | 32 | 2026-11-28 | Requirements with the expert past-time formalizations of the FRET tool (Lockheed Martin and liquid-mixer case studies, Apache-2.0). Built by `../rebuttal_runs/datasets/build_fret.py`: arithmetic tests renamed to atoms, outer `H`→`G`, `Z !p`→`!Y p`. 13 formula shapes; uses `Y`, `S`, `H`. | E11 |
| FRET exclusions | `data/fret/fret_excluded.csv` | 16 | 2026-11-28 | Rows dropped from FRET, each with its reason | — |

Raw sources stay in the repository: `../rebuttal_runs/data/fret_casestudies/` (FRET JSON) and
`../rebuttal_runs/data/pure_corpus/raw/requirements-xml.zip` (PURE XML).

## 3. Built or considered, but no result in the paper

| Data | File | Rows | Status |
|---|---|---|---|
| PURE annotation pool | `../rebuttal_runs/data/pure_corpus/{pool,sample_320,annotation_template}.csv` | 788 / 315 / 315 | Sampling frame for PURE-30. No references beyond PURE-30. |
| Textbook corpus | `../priscilla_ds/InputData/input_data/textbook_data.csv` (99 temporal rows → E3b) | 140 | Ran only in the 4-row smoke test of the GPU run, not in the full run; no results in the paper. |
| VLTL-Bench | fetched at commit `383baea` by `../rebuttal_runs/datasets/build_vltl.py` (E3) | — | Opt-in only, not run: templated, AI-generated. Cited in related work only. |

## 4. In the repository but unrelated to this paper

`../test_inputs_ground_truth.txt` (internal agent development set, 994 lines),
`../priscilla_ds/InputData/input_data/{past_ltl,past_ast,nl2pl*,wff*,trace_ast*,ast_test,textbook_test}.csv`:
earlier projects and parser tests. None feeds a number in the paper.

## 5. Timeline

| Date (2026) | Event | Data produced or used |
|---|---|---|
| Jul 23 | DS_tricky (306 rows) enters the repository | `nl2ltl_finalized.csv` |
| Jul 25–26 | Codex and Gemma pools synthesized and frozen | `pools/*.jsonl` |
| Jul–Sep | Earlier runs: MLX Gemma judges, proprietary judges, one-shot baselines, Compass, interventions (pre-audit references) | `results/earlier_run/` (re-scored) |
| Jul 28 | n062 reference corrected | `gt_corrections_post_audit.json` |
| Nov 10 | PURE-15 added | `pure15.csv` |
| Nov 22 | Audit review: 258 → **248** determinate rows | manifest, `audit_*.csv`, 248-row CSV |
| Nov 26–28 | PURE-30 annotated; FRET built; runner frozen | `pure-30.csv`, `fret/` |
| Dec 2–6 | GPU run (Quadro P5000, Ollama 0.40.19, GGUF), all other arms | `results/{nl2ltl306,pure15,pure30,fret}/` |
| Dec 6–7 | E12 (Gemma pool, 31B and 12B judges), finished 13:30 UTC Dec 7 | `results/nl2ltl306/E12_gemma_pool_{31b,12b}.csv` |
