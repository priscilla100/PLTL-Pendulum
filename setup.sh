#!/usr/bin/env bash
# One-command setup for Levels 1 and 2 on macOS (Homebrew) or Debian/Ubuntu/Fedora.
# Installs what is missing: BLACK LTL solver, opam + dune/menhir/yojson, then builds parser/.
# Safe to re-run: anything already installed is skipped. Manual steps: INSTALL.md.
#   ./artifact/setup.sh          install, then run ./reproduce.sh --check
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"
say() { printf '\n== %s\n' "$*"; }
SUDO=""; [[ $EUID -ne 0 ]] && command -v sudo >/dev/null && SUDO="sudo"

OS="$(uname -s)"; PM=""
if [[ "$OS" == Darwin ]]; then
  command -v brew >/dev/null || { echo "Install Homebrew first: https://brew.sh"; exit 1; }
  PM=brew
elif command -v apt-get >/dev/null; then PM=apt
elif command -v dnf >/dev/null; then PM=dnf
else echo "Unsupported system; follow INSTALL.md by hand."; exit 1; fi

have_black() {
  for c in "${BLACK_BIN:-}" /opt/homebrew/Cellar/black-sat/*/bin/black /usr/local/Cellar/black-sat/*/bin/black \
           /usr/local/bin/black /usr/bin/black "$(command -v black || true)"; do
    if [[ -n "$c" && -x "$c" ]] && "$c" --help 2>&1 | grep -q LTL; then echo "$c"; return 0; fi
  done
  return 1
}

say "1. Python 3"
if ! command -v python3 >/dev/null; then
  case $PM in brew) brew install python ;; apt) $SUDO apt-get update && $SUDO apt-get install -y python3 ;; dnf) $SUDO dnf install -y python3 ;; esac
fi
python3 --version

say "2. BLACK LTL solver"
if B="$(have_black)"; then echo "already installed: $B"
else
  case $PM in
    brew) brew install black-sat/black/black-sat ;;
    apt|dnf)
      ext=deb; [[ $PM == dnf ]] && ext=rpm
      URL="$(curl -fsSL https://api.github.com/repos/black-sat/black/releases/latest \
             | grep -o "https://[^\"]*\.$ext" | head -1 || true)"
      if [[ -n "$URL" ]] && { [[ $PM == dnf ]] || grep -q "$(. /etc/os-release; echo "$VERSION_ID")" <<<"$URL"; }; then
        TMP="$(mktemp -d)"; curl -fsSL -o "$TMP/black.$ext" "$URL"
        if [[ $PM == apt ]]; then $SUDO apt-get install -y "$TMP/black.$ext"; else $SUDO dnf install -y "$TMP/black.$ext"; fi
        rm -rf "$TMP"
      else
        echo "no BLACK package for this release; building from source (a few minutes)"
        $SUDO apt-get update
        $SUDO apt-get install -y cmake g++ git libz3-dev libfmt-dev nlohmann-json3-dev \
          libtsl-hopscotch-map-dev libcryptominisat5-dev
        SRC="$(mktemp -d)/black"; git clone --depth 1 https://github.com/black-sat/black.git "$SRC"
        cmake -S "$SRC" -B "$SRC/build" -DCMAKE_BUILD_TYPE=Release -DBLACK_ENABLE_TESTS=OFF
        cmake --build "$SRC/build" -j"$(nproc)"
        $SUDO cmake --install "$SRC/build" && $SUDO ldconfig
      fi ;;
  esac
  B="$(have_black)" || { echo "BLACK installed but not found; set BLACK_BIN (INSTALL.md step 2)"; exit 1; }
  echo "installed: $B"
fi

say "3. OCaml toolchain and the LTL parser"
if ! command -v opam >/dev/null; then
  case $PM in brew) brew install opam ;; apt) $SUDO apt-get install -y opam ;; dnf) $SUDO dnf install -y opam ;; esac
fi
[[ -d "${OPAMROOT:-$HOME/.opam}" ]] || opam init -y --disable-sandboxing
eval "$(opam env)"
opam install -y dune menhir yojson
(cd parser && dune build main.exe)
parser/_build/default/main.exe 'G (p -> F q)' --json >/dev/null && echo "parser built: parser/_build/default/main.exe"

say "Check"
./reproduce.sh --check
[[ "$B" == "$(command -v black 2>/dev/null || true)" ]] || \
  echo "Note: 'black' on your PATH is not the solver; the scripts find it anyway, or export BLACK_BIN=$B"
echo
echo "Next: ./reproduce.sh            (Level 1, seconds)"
echo "      ./reproduce.sh --verify   (Levels 1 and 2, about 10 min)"
