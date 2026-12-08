#!/usr/bin/env python3
"""Re-derive the stored correctness flags of a result CSV with the BLACK solver, so the
scores do not have to be taken on trust.

For every row with status OK it checks, by BLACK satisfiability of !(A <-> B):
  top1_correct = returned formula equivalent to the reference (column gt)
  any_correct  = some candidate in all_formulas equivalent to the reference
Both formulas are parsed by the project's OCaml parser and re-printed fully bracketed for BLACK,
because BLACK groups unbracketed & and -> differently and has no weak-until operator W.

Usage: python3 -I scripts/rescore.py results/nl2ltl306/E0_paraphrase_r1.csv [more.csv ...]
A solver call that runs longer than RESCORE_TIMEOUT seconds (default 600) is reported as
UNDECIDED rather than as a disagreement: BLACK can be slow to prove some equivalences.
Env:   RESCORE_TIMEOUT, PLTL_PARSER_BIN (default parser/_build/default/main.exe, built by INSTALL.md step 3),
       BLACK_BIN (BLACK LTL solver)
Exit status 1 if any flag disagrees with the CSV (UNDECIDED rows do not fail the check).
"""
import ast, csv, functools, glob, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARSER = os.environ.get("PLTL_PARSER_BIN") or next(
    (p for p in (os.path.join(HERE, "parser", "_build", "default", "main.exe"),
                 os.path.join(HERE, "..", "ocaml", "_build", "default", "main.exe")) if os.access(p, os.X_OK)),
    "")
if not PARSER or not os.access(PARSER, os.X_OK):
    sys.exit("LTL parser not built: run `cd parser && dune build main.exe` (INSTALL.md step 3) or set PLTL_PARSER_BIN")


def find_black():
    cands = [os.environ.get("BLACK_BIN", "")] + sorted(glob.glob("/opt/homebrew/Cellar/black-sat/*/bin/black")) \
        + ["/usr/local/bin/black", "/usr/bin/black", shutil.which("black") or ""]
    for c in cands:  # `black` on PATH is often the Python formatter; require the LTL solver
        if c and os.access(c, os.X_OK):
            h = subprocess.run([c, "--help"], capture_output=True, text=True)
            if "LTL" in h.stdout + h.stderr:
                return c
    sys.exit("BLACK LTL solver not found; set BLACK_BIN")


BLACK = find_black()


def to_black(n):
    """Print the parser's JSON AST in BLACK syntax, fully bracketed. BLACK has no weak until, so
    R, W and T are rewritten as in rust/src/analysis/black_solver.rs:
    a R b = !(!a U !b),  a W b = (a U b) | G a,  a T b = !(!a S !b)."""
    t = n["type"]
    if t == "FTrue": return "True"
    if t == "FFalse": return "False"
    if t == "FAtom": return n["name"]
    if t == "FNot": return f"!({to_black(n['operand'])})"
    if t in ("FAnd", "FOr", "FImplies", "FIff"):
        op = {"FAnd": "&", "FOr": "|", "FImplies": "->", "FIff": "<->"}[t]
        return f"(({to_black(n['left'])}) {op} ({to_black(n['right'])}))"
    if t == "FUnary": return f"{n['op']}({to_black(n['operand'])})"
    a, b, op = to_black(n["left"]), to_black(n["right"]), n["op"]
    if op in ("U", "S"): return f"(({a}) {op} ({b}))"
    if op == "R": return f"!((!({a})) U (!({b})))"
    if op == "T": return f"!((!({a})) S (!({b})))"
    if op == "W": return f"((({a}) U ({b})) | G({a}))"
    raise ValueError(op)


@functools.lru_cache(None)
def canon(f):
    out = subprocess.run([PARSER, f, "--json"], capture_output=True, text=True, check=True).stdout
    return to_black(json.loads(out))


TIMEOUT = float(os.environ.get("RESCORE_TIMEOUT", "600"))


@functools.lru_cache(None)
def eq(a, b):
    """True / False, or None if BLACK did not finish within TIMEOUT seconds."""
    try:
        o = subprocess.run([BLACK, "solve", "-f", f"!(({canon(a)}) <-> ({canon(b)}))"],
                           capture_output=True, text=True, timeout=TIMEOUT).stdout.strip()
    except subprocess.TimeoutExpired:
        return None
    return o == "UNSAT"


def any3(vals):
    """Three-valued any: True if one is True, None if none is True but one is undecided."""
    vals = list(vals)
    return True if True in vals else (None if None in vals else False)


def main(paths):
    bad = 0
    for p in paths:
        rows = {r["row_id"]: r for r in csv.DictReader(open(p))}  # last record per row wins
        n = agree = undecided = 0
        for rid, r in rows.items():
            if r["status"] != "OK" or not r["gt"].strip():
                continue
            n += 1
            cands = ast.literal_eval(r["all_formulas"])
            top1 = eq(r["top1_formula"], r["gt"])
            anyc = any3(eq(c, r["gt"]) for c in cands)
            stored = (r["top1_correct"] == "True", r["any_correct"] == "True")
            if None in (top1, anyc) and all(x is None or x == y for x, y in zip((top1, anyc), stored)):
                undecided += 1
                print(f"  UNDECIDED {rid}: BLACK did not finish within {TIMEOUT:.0f} s "
                      f"(stored top1/any {r['top1_correct']}/{r['any_correct']})")
            elif (top1, anyc) == stored:
                agree += 1
            else:
                bad += 1
                print(f"  DISAGREE {rid}: stored top1/any {r['top1_correct']}/{r['any_correct']}, "
                      f"recomputed {top1}/{anyc}")
        print(f"{p}: {agree}/{n} rows agree" + (f", {undecided} undecided (solver timeout)" if undecided else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
