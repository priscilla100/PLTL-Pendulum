# Rebuttal experiments: summary

## agreement (determinate rows)

Reference arm for McNemar: `E6_judge_paraphrase`

| arm | N | coverage | selection | gap | McNemar top-1 vs ref (b, c, p) |
|---|---|---|---|---|---|
| E6_agreement_vote | 248 | 241 (97.2%, [94.3, 98.6]) | 220 (88.7%, [84.2, 92.1]) | 21 | 13, 6, p=0.167 |
| E6_judge_paraphrase | 246 | 237 (96.3%, [93.2, 98.1]) | 211 (85.8%, [80.9, 89.6]) | 26 | — |
| E6_judge_solver | 246 | 237 (96.3%, [93.2, 98.1]) | 200 (81.3%, [76.0, 85.7]) | 37 | 4, 15, p=0.0192 |

| arm | conv+challenge rows: cov / sel | other rows: cov / sel | bare-if, G-ref: sel | bare-if, one-time ref: sel |
|---|---|---|---|---|
| E6_agreement_vote | 13 / 4 of 14 | 228 / 216 of 234 | 9 of 13 | 17 of 26 |
| E6_judge_paraphrase | 14 / 1 of 14 | 223 / 210 of 232 | 10 of 13 | 14 of 26 |
| E6_judge_solver | 14 / 0 of 14 | 223 / 200 of 232 | 11 of 13 | 12 of 26 |

## fret

Reference arm for McNemar: `paraphrase`

| arm | N | coverage | selection | gap | McNemar top-1 vs ref (b, c, p) |
|---|---|---|---|---|---|
| first_candidate | 32 | 10 (31.2%, [18.0, 48.6]) | 9 (28.1%, [15.6, 45.4]) | 1 | 0, 1, p=1 |
| paraphrase | 32 | 16 (50.0%, [33.6, 66.4]) | 10 (31.2%, [18.0, 48.6]) | 6 | — |
| solver | 32 | 16 (50.0%, [33.6, 66.4]) | 10 (31.2%, [18.0, 48.6]) | 6 | 0, 0, p=1 |

## nl2ltl306 (determinate rows)

Reference arm for McNemar: `E0_paraphrase_r1`

| arm | N | coverage | selection | gap | McNemar top-1 vs ref (b, c, p) |
|---|---|---|---|---|---|
| E0_paraphrase_r1 | 248 | 232 (93.5%, [89.8, 96.0]) | 219 (88.3%, [83.7, 91.7]) | 13 | — |
| E0_paraphrase_r2 | 248 | 232 (93.5%, [89.8, 96.0]) | 219 (88.3%, [83.7, 91.7]) | 13 | 0, 0, p=1 |
| E0_solver_r1 | 248 | 232 (93.5%, [89.8, 96.0]) | 220 (88.7%, [84.2, 92.1]) | 12 | 2, 1, p=1 |
| E0_solver_r2 | 248 | 232 (93.5%, [89.8, 96.0]) | 220 (88.7%, [84.2, 92.1]) | 12 | 2, 1, p=1 |
| E0b_12b_paraphrase | 248 | 232 (93.5%, [89.8, 96.0]) | 214 (86.3%, [81.5, 90.0]) | 18 | 0, 5, p=0.0625 |
| E0b_12b_solver | 248 | 232 (93.5%, [89.8, 96.0]) | 218 (87.9%, [83.3, 91.4]) | 14 | 4, 5, p=1 |
| E12_gemma_pool_12b | 247 | 221 (89.5%, [85.0, 92.7]) | 192 (77.7%, [72.1, 82.5]) | 29 | 7, 33, p=4.23e-05 |
| E12_gemma_pool_31b | 247 | 216 (87.4%, [82.7, 91.0]) | 194 (78.5%, [73.0, 83.2]) | 22 | 7, 31, p=0.000116 |
| E1_first_candidate | 248 | 231 (93.1%, [89.3, 95.7]) | 214 (86.3%, [81.5, 90.0]) | 17 | 2, 7, p=0.18 |
| E1_solver_disttrace | 248 | 232 (93.5%, [89.8, 96.0]) | 220 (88.7%, [84.2, 92.1]) | 12 | 2, 1, p=1 |
| E1_solver_tnl | 248 | 232 (93.5%, [89.8, 96.0]) | 220 (88.7%, [84.2, 92.1]) | 12 | 2, 1, p=1 |
| E1_solver_tnlonly | 248 | 232 (93.5%, [89.8, 96.0]) | 220 (88.7%, [84.2, 92.1]) | 12 | 3, 2, p=1 |
| E2_convention_paraphrase | 248 | 232 (93.5%, [89.8, 96.0]) | 217 (87.5%, [82.8, 91.1]) | 15 | 4, 6, p=0.754 |
| E2_convention_solver | 248 | 232 (93.5%, [89.8, 96.0]) | 218 (87.9%, [83.3, 91.4]) | 14 | 5, 6, p=1 |
| E7_dist_explain | 248 | 232 (93.5%, [89.8, 96.0]) | 219 (88.3%, [83.7, 91.7]) | 13 | 2, 2, p=1 |
| E7_explain | 248 | 232 (93.5%, [89.8, 96.0]) | 220 (88.7%, [84.2, 92.1]) | 12 | 2, 1, p=1 |

| arm | conv+challenge rows: cov / sel | other rows: cov / sel | bare-if, G-ref: sel | bare-if, one-time ref: sel |
|---|---|---|---|---|
| E0_paraphrase_r1 | 12 / 4 of 14 | 220 / 215 of 234 | 10 of 13 | 17 of 26 |
| E0_paraphrase_r2 | 12 / 4 of 14 | 220 / 215 of 234 | 10 of 13 | 17 of 26 |
| E0_solver_r1 | 12 / 4 of 14 | 220 / 216 of 234 | 10 of 13 | 17 of 26 |
| E0_solver_r2 | 12 / 4 of 14 | 220 / 216 of 234 | 10 of 13 | 17 of 26 |
| E0b_12b_paraphrase | 12 / 4 of 14 | 220 / 210 of 234 | 10 of 13 | 17 of 26 |
| E0b_12b_solver | 12 / 5 of 14 | 220 / 213 of 234 | 9 of 13 | 19 of 26 |
| E12_gemma_pool_12b | 12 / 3 of 14 | 209 / 189 of 233 | 9 of 13 | 14 of 26 |
| E12_gemma_pool_31b | 12 / 3 of 14 | 204 / 191 of 233 | 10 of 13 | 14 of 26 |
| E1_first_candidate | 11 / 4 of 14 | 220 / 210 of 234 | 10 of 13 | 18 of 26 |
| E1_solver_disttrace | 12 / 4 of 14 | 220 / 216 of 234 | 10 of 13 | 17 of 26 |
| E1_solver_tnl | 12 / 4 of 14 | 220 / 216 of 234 | 10 of 13 | 17 of 26 |
| E1_solver_tnlonly | 12 / 4 of 14 | 220 / 216 of 234 | 10 of 13 | 18 of 26 |
| E2_convention_paraphrase | 12 / 7 of 14 | 220 / 210 of 234 | 8 of 13 | 20 of 26 |
| E2_convention_solver | 12 / 7 of 14 | 220 / 211 of 234 | 8 of 13 | 20 of 26 |
| E7_dist_explain | 12 / 4 of 14 | 220 / 215 of 234 | 10 of 13 | 17 of 26 |
| E7_explain | 12 / 4 of 14 | 220 / 216 of 234 | 10 of 13 | 17 of 26 |

E0_solver repeats, top-1: [220, 220] (range 220–220)

E0_paraphrase repeats, top-1: [219, 219] (range 219–219)

## pure

Reference arm for McNemar: `paraphrase`

| arm | N | coverage | selection | gap | McNemar top-1 vs ref (b, c, p) |
|---|---|---|---|---|---|
| first_candidate | 15 | 4 (26.7%, [10.9, 52.0]) | 3 (20.0%, [7.0, 45.2]) | 1 | 0, 0, p=1 |
| first_candidate_published | 14 | 3 (21.4%, [7.6, 47.6]) | 2 (14.3%, [4.0, 39.9]) | 1 | 0, 1, p=1 |
| paraphrase | 15 | 6 (40.0%, [19.8, 64.3]) | 3 (20.0%, [7.0, 45.2]) | 3 | — |
| paraphrase_published | 14 | 5 (35.7%, [16.3, 61.2]) | 2 (14.3%, [4.0, 39.9]) | 3 | 0, 1, p=1 |
| solver | 15 | 6 (40.0%, [19.8, 64.3]) | 3 (20.0%, [7.0, 45.2]) | 3 | 0, 0, p=1 |
| solver_published | 14 | 5 (35.7%, [16.3, 61.2]) | 2 (14.3%, [4.0, 39.9]) | 3 | 0, 1, p=1 |

## pure30

Reference arm for McNemar: `paraphrase`

| arm | N | coverage | selection | gap | McNemar top-1 vs ref (b, c, p) |
|---|---|---|---|---|---|
| first_candidate | 31 | 12 (38.7%, [23.7, 56.2]) | 12 (38.7%, [23.7, 56.2]) | 0 | 0, 0, p=1 |
| paraphrase | 31 | 18 (58.1%, [40.8, 73.6]) | 12 (38.7%, [23.7, 56.2]) | 6 | — |
| solver | 31 | 18 (58.1%, [40.8, 73.6]) | 12 (38.7%, [23.7, 56.2]) | 6 | 0, 0, p=1 |

