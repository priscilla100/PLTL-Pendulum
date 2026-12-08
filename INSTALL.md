# Installation (new machine)

What you need depends on the level you want (README, "Three levels of reproduction").

| Level | Needs | Install time |
|---|---|---|
| 1 Recompute the paper numbers | Python 3.8+ only | none |
| 2 Re-score every flag with the solver | + BLACK, + the bundled LTL parser (OCaml) | about 15 min |
| 3 Rerun the models | + NVIDIA GPU, Ollama, Gemma weights, Docker/Podman | about 1 h + ~4 days of runs |

**Two ways to install:**
- **Automatic:** `./setup.sh` installs whatever is missing for Levels 1 and 2 (Python, BLACK,
  opam + the parser) on macOS (Homebrew) or Debian/Ubuntu/Fedora, then runs the check. Safe to re-run.
- **By hand:** steps 1–3 below, one tool at a time.

Either way, `./reproduce.sh --check` shows what is installed and what is missing.

## 1. Python (Level 1)

macOS ships `python3` with the Xcode command-line tools (`xcode-select --install`); on
Debian/Ubuntu: `sudo apt install python3`. No packages are needed (standard library only).

```bash
./reproduce.sh          # → PASS: output identical to expected/paper_numbers.txt
```

## 2. BLACK LTL solver (Level 2)

We used BLACK 26.05 (https://www.black-sat.org).

**macOS (Homebrew):**
```bash
brew install black-sat/black/black-sat
```

**Ubuntu / Debian:** download the `.deb` for your release from
https://github.com/black-sat/black/releases and install it:
```bash
sudo apt install ./black-sat-26.05.0.ubuntu26.04.x86_64.deb
```
**Fedora:** the `.rpm` from the same page (`sudo dnf install ./black-sat-*.rpm`).

**Other Linux, or no matching package:** build from source.
```bash
sudo apt install cmake g++ git libz3-dev libfmt-dev nlohmann-json3-dev \
                 libtsl-hopscotch-map-dev libcryptominisat5-dev
git clone --depth 1 https://github.com/black-sat/black.git && cd black
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBLACK_ENABLE_TESTS=OFF
cmake --build build -j && sudo cmake --install build && sudo ldconfig
```

**Check:** `black --help` must mention LTL. Watch out: `black` is also the name of a Python
code formatter. If that one is first on your `PATH`, point the scripts at the solver:
```bash
export BLACK_BIN=/path/to/the/solver/black     # e.g. $(brew --prefix black-sat)/bin/black
```
If a later Homebrew upgrade of `z3` breaks BLACK (library not loaded), run
`brew reinstall --build-from-source black-sat`.

## 3. LTL parser (Level 2)

The scripts parse every formula with our parser (source in `parser/`, about 20 KB of OCaml)
before handing it to BLACK, because BLACK reads unbracketed formulas differently and has no
weak until. Install OCaml through opam, then build:

```bash
# macOS
brew install opam
# Ubuntu / Debian
sudo apt install opam

opam init -y && eval "$(opam env)"
opam install -y dune menhir yojson
cd parser && dune build main.exe && cd ..
parser/_build/default/main.exe 'G (p -> F q)' --json     # prints the formula as JSON
```
We used OCaml 4.14, dune 3.20, menhir 20250912 and yojson 2.2; newer versions should work.
To use a parser built elsewhere: `export PLTL_PARSER_BIN=/path/to/main.exe`.

Then:
```bash
./reproduce.sh --check     # all three lines "ok"
./reproduce.sh --verify    # Level 1, then every stored flag re-derived by BLACK (≈10 min)
```

## 4. Rerunning the models (Level 3)

Level 3 needs the full code repository, not just this folder. On Linux with an NVIDIA GPU,
`rebuttal_runs/setup_linux_gpu.sh` installs everything above plus Ollama, the Gemma-4 31B and
12B weights, Docker or Podman (for the SALT compiler) and the Rust tool server, then
`rebuttal_runs/run_all.sh --check` and `rebuttal_runs/run_all.sh` run all experiments
(resumable). See `rebuttal_runs/README.md`. We used Ubuntu, one 16 GB Quadro P5000 and
Ollama 0.40.19; the full run took about 115 hours. Codex CLI (paid) is only needed to
regenerate the real-world candidate pools; the stored pools in `pools/` and `data/` make
this unnecessary.
