#!/usr/bin/env bash
# Artifact check. Run from anywhere.
#   ./artifact/reproduce.sh            Level 1: recompute the paper numbers from the stored per-row
#                                      results and compare with expected/ (seconds, Python 3 only)
#   ./artifact/reproduce.sh --verify   Level 1, then Level 2: re-derive every stored correctness flag
#                                      with the BLACK solver (about 10 min; needs BLACK and the parser)
#   ./artifact/reproduce.sh --check    Only report which tools are installed (see INSTALL.md)
# Level 3 (rerunning the models) is ../rebuttal_runs/run_all.sh; see README.md.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"

check() {
  local ok=0
  if command -v python3 >/dev/null && python3 -c 'import sys; sys.exit(sys.version_info < (3, 8))'; then
    echo "  ok   python3 $(python3 -c 'import platform; print(platform.python_version())')"
  else echo "  MISSING python3 >= 3.8 (INSTALL.md step 1)"; ok=1; fi
  local b=""
  for c in "${BLACK_BIN:-}" /opt/homebrew/Cellar/black-sat/*/bin/black /usr/local/bin/black /usr/bin/black "$(command -v black || true)"; do
    if [[ -n "$c" && -x "$c" ]] && "$c" --help 2>&1 | grep -q LTL; then b="$c"; break; fi
  done
  if [[ -n "$b" ]]; then echo "  ok   BLACK $b"
  else echo "  MISSING BLACK LTL solver, needed for --verify (INSTALL.md step 2; the Python formatter 'black' does not count)"; ok=1; fi
  local p="${PLTL_PARSER_BIN:-parser/_build/default/main.exe}"
  if [[ -x "$p" ]] && "$p" 'G (p -> F q)' --json >/dev/null 2>&1; then echo "  ok   parser $p"
  else echo "  MISSING LTL parser, needed for --verify (INSTALL.md step 3: cd parser && dune build main.exe)"; ok=1; fi
  return $ok
}

if [[ "${1:-}" == "--check" ]]; then
  echo "== Setup check"; check && echo "Everything needed for Levels 1 and 2 is installed." ; exit 0
fi

echo "== Level 1: paper numbers from results/"
if python3 -I scripts/paper_numbers.py | diff - expected/paper_numbers.txt; then
  echo "PASS: output identical to expected/paper_numbers.txt"
else
  echo "FAIL: output differs from expected/paper_numbers.txt (diff above)"; exit 1
fi

if [[ "${1:-}" == "--verify" ]]; then
  echo "== Level 2: re-derive correctness flags with BLACK"
  check >/dev/null || { echo "Setup incomplete:"; check; exit 1; }
  python3 -I scripts/rescore.py results/nl2ltl306/*.csv results/pure15/*.csv results/pure30/*.csv results/fret/*.csv
  echo "PASS: no stored flag disagrees with BLACK (rows listed as UNDECIDED timed out in the solver)"
fi
