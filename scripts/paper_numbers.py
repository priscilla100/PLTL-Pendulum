#!/usr/bin/env python3
"""Recompute every paper number that comes from the GPU run, from the per-row CSVs in results/.
Pure stdlib: no models, no solver. Usage: python3 -I scripts/paper_numbers.py
reproduce.sh compares the output with expected/paper_numbers.txt."""
import csv, json, math, os, re, ast
from collections import Counter
from math import comb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # artifact/
P = lambda *a: os.path.join(ROOT, *a)
VM = P("results")
MAN = json.load(open(P("data/nl2ltl306_audit_manifest.json")))
BY = {m["id"]: m for m in MAN}
DET = [m["id"] for m in MAN if not m["status"].startswith(("AMBIGUOUS", "EXCLUDED"))]
CONV = {i for i in DET if "convention" in BY[i]["status"].lower() or "challenge" in BY[i]["status"].lower()}
T = lambda v: str(v).strip() == "True"


def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def mcnemar(b, c):
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, k) for k in range(min(b, c) + 1)) / 2 ** n)


def load(sub, arm):
    d = {}
    f = os.path.join(VM, sub, arm + ".csv")
    if not os.path.exists(f):
        return None
    for x in csv.DictReader(open(f)):
        d[x["row_id"]] = x
    return d


def ok(d, ids):
    return [i for i in ids if i in d and d[i]["status"] == "OK"]


def cs(d, ids):
    ids = ok(d, ids)
    return len(ids), sum(T(d[i]["any_correct"]) for i in ids), sum(T(d[i]["top1_correct"]) for i in ids)


def paired(a, b, ids=DET):
    com = [i for i in ok(a, ids) if i in ok(b, ids)]
    x = sum(T(a[i]["top1_correct"]) and not T(b[i]["top1_correct"]) for i in com)
    y = sum(T(b[i]["top1_correct"]) and not T(a[i]["top1_correct"]) for i in com)
    return len(com), sum(T(a[i]["top1_correct"]) for i in com), sum(T(b[i]["top1_correct"]) for i in com), x, y, mcnemar(x, y)


def head(t):
    print(f"\n== {t}")


def main():
    H = load("nl2ltl306", "E0_paraphrase_r1")
    head("Configurations (VM)")
    cfg = [("Codex + 31B", "E0_paraphrase_r1"), ("Codex + 12B", "E0b_12b_paraphrase"),
           ("Gemma + 31B", "E12_gemma_pool_31b"), ("Gemma + 12B", "E12_gemma_pool_12b")]
    R = {}
    for name, arm in cfg:
        d = load("nl2ltl306", arm)
        if d is None:
            print(f"{name}: {arm} not available yet"); continue
        R[name] = d
        n, c, s = cs(d, DET); lc, hc = wilson(c, n); ls, hs = wilson(s, n)
        ranks = Counter(int(d[i]["rank"]) for i in ok(d, DET) if T(d[i]["any_correct"]))
        atk = [sum(v for r, v in ranks.items() if 1 <= r <= k) for k in range(1, 6)]
        print(f"{name}: n={n} cov {c} ({100*c/n:.1f}% [{lc:.1f},{hc:.1f}]) sel {s} ({100*s/n:.1f}% [{ls:.1f},{hs:.1f}]) "
              f"gap {c-s} ({100*(c-s)/n:.1f} pts) | coverage@k " + ", ".join(f"{100*v/n:.1f}" for v in atk))
    print("31B vs 12B (Codex pool): n=%d %d vs %d b=%d c=%d p=%.3f" % paired(R["Codex + 31B"], R["Codex + 12B"]))

    head("Repeats")
    for a, b in (("E0_paraphrase_r1", "E0_paraphrase_r2"), ("E0_solver_r1", "E0_solver_r2"), ("E0b_12b_paraphrase", "E0b_12b_solver")):
        print(f"{a} vs {b}: n=%d %d vs %d b=%d c=%d p=%.3f" % paired(load("nl2ltl306", a), load("nl2ltl306", b)))

    head("Robustness: corrected vs unchanged references")
    ch = [i for i in DET if BY[i]["changed"]]; un = [i for i in DET if not BY[i]["changed"]]
    for name, d in R.items():
        out = []
        for S in (ch, un):
            n, c, s = cs(d, S)
            out.append(f"{100*c/n:.1f} / {100*s/n:.1f} gap {100*(c-s)/n:.1f} (n={n})")
        print(f"{name}: changed {out[0]} | unchanged {out[1]}")

    head("Gap rows (headline)")
    gap = [i for i in DET if T(H[i]["any_correct"]) and not T(H[i]["top1_correct"])]
    for i in gap:
        fs = ast.literal_eval(H[i]["all_formulas"]); r = int(H[i]["rank"])
        print(f"{i} {BY[i]['status']:28s} rank {r}  returned {H[i]['top1_formula']!r}  correct {fs[r-1]!r}  gt {H[i]['gt']!r}")
    print("ranks:", Counter(int(H[i]["rank"]) for i in gap))
    for name, S in (("convention/challenge", [i for i in DET if i in CONV]), ("other", [i for i in DET if i not in CONV])):
        n, c, s = cs(H, S)
        print(f"{name}: rows {n} cov {c} sel {s} gap {c-s}")
    if len(R) == 4:
        allg = [i for i in DET if all(i in ok(d, DET) and T(d[i]["any_correct"]) and not T(d[i]["top1_correct"]) for d in R.values())]
        print("gap in all four configs:", allg, [BY[i]["status"] for i in allg])

    head("Bare-'if' split (headline outcomes)")
    bi = {}
    for i in DET:
        nl = BY[i]["natural_language"].strip().lower()
        if re.match(r"^if\b", nl) and not re.search(r"\b(always|whenever|every time|at all times|globally)\b", nl):
            bi[i] = "G" if BY[i]["revised_gt"].replace(" ", "").startswith("G(") else "one-time"
    for kind in ("one-time", "G"):
        S = [i for i in bi if bi[i] == kind]
        sel = sum(T(H[i]["top1_correct"]) for i in S)
        g = [i for i in S if T(H[i]["any_correct"]) and not T(H[i]["top1_correct"])]
        miss = sum(not T(H[i]["any_correct"]) for i in S)
        print(f"{kind}: {len(S)} rows  correct {sel}  gap {len(g)} {g}  not covered {miss}")
    print("gap rows by reference reading:", Counter(("G" if BY[i]["revised_gt"].replace(' ', '').startswith('G(') else "one-time") for i in gap))

    head("Evidence arms (paired vs headline paraphrase judge, and vs solver base)")
    base_s = load("nl2ltl306", "E0_solver_r1")
    for arm in ("E0_solver_r1", "E1_first_candidate", "E1_solver_tnl", "E1_solver_tnlonly", "E1_solver_disttrace",
                "E7_explain", "E7_dist_explain", "E2_convention_paraphrase", "E2_convention_solver"):
        d = load("nl2ltl306", arm)
        n, c, s = cs(d, DET)
        print(f"{arm}: n={n} cov {c} sel {s} | vs E0_paraphrase: n=%d %d vs %d b=%d c=%d p=%.3f" % paired(d, H)
              + " | vs E0_solver: net %+d" % (lambda t: t[3] - t[4])(paired(d, base_s)))
    conv = [i for i in DET if i in CONV]
    for arm in ("E2_convention_paraphrase", "E2_convention_solver"):
        d = load("nl2ltl306", arm)
        print(f"{arm} on convention rows: sel {cs(d, conv)[2]} vs headline {cs(H, conv)[2]}; other rows: {cs(d, [i for i in DET if i not in CONV])[2]} vs {cs(H, [i for i in DET if i not in CONV])[2]}")

    head("Five-source pool (E6)")
    v, jp, js = load("nl2ltl306", "E6_agreement_vote"), load("nl2ltl306", "E6_judge_paraphrase"), load("nl2ltl306", "E6_judge_solver")
    for name, d in (("vote", v), ("judge paraphrase", jp), ("judge solver", js)):
        print(f"{name}: n/cov/sel", cs(d, DET))
    for (an, a), (bn, b) in ((("judge paraphrase", jp), ("vote", v)), (("judge solver", js), ("judge paraphrase", jp)),
                             (("judge paraphrase", jp), ("headline", H)), (("vote", v), ("headline", H))):
        print(f"{an} vs {bn}: n=%d %d vs %d b=%d c=%d p=%.3f" % paired(a, b))

    head("Real-world sets")
    for sub, arms in (("pure15", ("first_candidate", "paraphrase", "solver", "first_candidate_published", "paraphrase_published", "solver_published")),
                      ("pure30", ("first_candidate", "paraphrase", "solver")), ("fret", ("first_candidate", "paraphrase", "solver"))):
        for arm in arms:
            d = load(sub, arm)
            if d is None:
                continue
            ids = list(d)
            n, c, s = cs(d, ids); lc, hc = wilson(c, n); ls, hs = wilson(s, n)
            print(f"{sub}/{arm}: n={n} cov {c} ({100*c/n:.1f}% [{lc:.1f},{hc:.1f}]) sel {s} ({100*s/n:.1f}% [{ls:.1f},{hs:.1f}]) gap {c-s}")
        par, sol = load(sub, "paraphrase"), load(sub, "solver")
        if par and sol:
            print(f"  {sub} paraphrase vs solver: n=%d %d vs %d b=%d c=%d p=%.3f" % paired(par, sol, list(par)))


if __name__ == "__main__":
    main()
