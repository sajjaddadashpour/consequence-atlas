# Helicity-feasibility check: Dalton + GIMIC on this box

Date: Tuesday 1 Dec 2026, America/Regina (CST, UTC-6).  
Work directory: `/workspace/physics/forge/helicity-feasibility/`  
Scope: install-and-smoke-test only. No helicity-lock molecules were computed. Nothing was pushed. No outside contact.

## Verdict (short)

| Item | Status |
|---|---|
| **Dalton 2020.1** | **Installed from source.** Serial GNU 14 build succeeded. Driver + `dalton.x` start (usage printed when run with no input). Wall time for the parallel compile: **126 s** (`make -j8`, after a short serial false start). |
| **GIMIC v2.2.1** | **Installed from source.** Official current-density examples completed using precomputed `MOL`/`XDENS`. |
| **conda-forge / pip packages** | **Neither program is packaged.** `micromamba search` on conda-forge: no `dalton`, `gimic`, or `lsdalton`. No PyPI `gimic`. PyPI `dalton` is an unrelated httplib recording library (do not install). |
| **github.com/daltonprogram/dalton** | **404.** Official source is [https://gitlab.com/dalton/dalton](https://gitlab.com/dalton/dalton). GIMIC is [https://github.com/qmcurrents/gimic](https://github.com/qmcurrents/gimic). |
| **Dalton → GIMIC interface** | **Not present in Dalton 2020.1.** GIMIC docs say the working interface is **LSDalton** (plus Turbomole, Gaussian, QChem, CFOUR/ACES2, FERMION++). Quote from GIMIC intro: “Dalton is in the works.” This tree has `tools/lsdalton2gimic/`, not a classic-Dalton converter. LSDalton was **not** installed in this time box. |
| **Aucar et al., arXiv:2603.01885** | Paper + SI-001 retrieved. **4 parent molecules**; points are **heavier-atom substitution variants** (reoptimized), **not** conformer/dihedral scans. Cartesian geometries are **claimed** in the ESI but **not present** in SI-001 or the arXiv source; SI-002 exists but could not be downloaded from this box. |

## Box starting state and toolchain

At start (about 10:22 CST): `gcc` 14.2.0 and Python 3.13.5 were present; **no** `gfortran`, `g++`, `make`, `cmake`, `conda`, or `bzip2`. APT lists were empty until `apt-get update`.

```bash
sudo apt-get update -y
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
  build-essential gfortran cmake python3-dev python3-venv python3-pip \
  libblas-dev liblapack-dev ninja-build bzip2 wget git ca-certificates \
  pkg-config libopenmpi-dev
# only python3 was on PATH; Dalton's setup shebang is `python`
sudo ln -s /usr/bin/python3 /usr/local/bin/python
```

Versions actually used:

- cmake 3.31.6
- GNU Fortran / gcc / g++ 14.2.0 (Debian 14.2.0-19)
- GNU Make 4.4.1
- system BLAS/LAPACK 3.12.1
- OpenMPI 5.0.7 installed but **not** used (serial Dalton and GIMIC builds)

A micromamba 2.10.0 binary was also unpacked under `tools/bin/micromamba` (conda-forge searches and the GIMIC Python env). First unpack failed until `bzip2` was installed.

## GIMIC install (worked)

Tag `v2.2.1` (git `0162c063c9c31340de17d9a47d3e3a5ca7ffcf9d`). The in-tree `version` file still says `2.0`; the wrapper reports **GIMIC 2.2.1**.

Pinned `requirements.txt` wants `cython == 0.29.36`, which does not build against system Python 3.13. `runtest==2.3.4` is **not** on conda-forge.

```bash
BASE=/workspace/physics/forge/helicity-feasibility
cd $BASE/src
git clone --depth 1 --branch v2.2.1 https://github.com/qmcurrents/gimic.git gimic-v2.2.1

# Python 3.10 env for the pinned Cython
$BASE/tools/bin/micromamba create -y -p $BASE/env-gimic -c conda-forge \
  python=3.10 cython=0.29.36 numpy pyparsing=2.4.7 pyyaml
$BASE/env-gimic/bin/pip install runtest==2.3.4

export PATH=$BASE/env-gimic/bin:$PATH
cd $BASE/src/gimic-v2.2.1
./setup --fc=gfortran --cc=gcc --cxx=g++ \
  --prefix=$BASE/install/gimic build-gimic
cd build-gimic
make -j8
cmake --install . --prefix $BASE/install/gimic
```

Env package versions: Python 3.10.22, Cython 0.29.36, NumPy 2.2.6, pyparsing 2.4.7, PyYAML 6.0.3, runtest 2.3.4.

Notes:

- Configure and compile were quick (on the order of 15 s once the env existed).
- `make install` without `--prefix` first dropped files into the **build tree**. A later `cmake --install ... --prefix $BASE/install/gimic` populated `install/gimic/`. The `gimic` wrapper still hard-codes `sys.path` / `LD_LIBRARY_PATH` into `src/gimic-v2.2.1/build-gimic/`. Use either wrapper; keep the Python 3.10 env on `PATH`.
- Working binaries:
  - `$BASE/src/gimic-v2.2.1/build-gimic/bin/gimic` (Python wrapper)
  - `$BASE/src/gimic-v2.2.1/build-gimic/bin/gimic.bin` (ELF)
  - also copied under `$BASE/install/gimic/bin/`

## GIMIC official tests (worked)

All tests used **precomputed** official `MOL`/`XDENS` (benzene or C4H4). No QC calculation was run. No helicity-lock molecule was used.

Command pattern:

```bash
export PATH=$BASE/src/gimic-v2.2.1/build-gimic/bin:$BASE/env-gimic/bin:$PATH
# copy official MOL, XDENS, gimic.inp into a run dir, then:
gimic gimic.inp > gimic.out
```

Times are wall time of the `gimic` process, America/Regina; GIMIC also prints its own internal wall time.

| Run dir under `$BASE/runs/` | Official source | Result | Wall time | Internal time | Output of interest |
|---|---|---|---|---|---|
| `gimic-c4h4-integration` | `test/c4h4/integration` (`calc=integral`) | **OK** | **0.166 s** | 0.10 s | Induced current −19.966416 nA/T; `grid.xyz` |
| `gimic-benzene-int-cdens` | `test/benzene/int-cdens` (`calc=cdens`) | **OK** | **0.275 s** | 0.22 s | `jmod.txt` (current-density modulus) |
| `gimic-benzene-2d` | `test/benzene/2d` (`calc=cdens`) | **OK** | **0.210 s** | 0.16 s | `jvec.vti` |
| `gimic-benzene-integration-lobatto` | `test/benzene/integration-lobatto` | **OK** | **0.361 s** | 0.31 s | Induced current 11.802115 nA/T |
| `gimic-benzene-example-int` | `examples/benzene/int` (documented example, B3LYP/def2-TZVP) | **OK** | **0.572 s** | 0.33 s | Induced current 11.802134 nA/T; ACID 3.348788 nA/T |

One false start: copying `examples/benzene/int/gimic.inp` without the parent `MOL`/`XDENS` fails, because that input uses `basis="../MOL"` and `xdens="../XDENS"`. Error was `read_intgrl(): open failed.` Re-running from a directory layout that matches those relative paths succeeded.

## Dalton install (worked, after a stumble)

```bash
cd $BASE/src
git clone --depth 1 --branch Dalton2020.1 https://gitlab.com/dalton/dalton.git dalton-2020.1
cd dalton-2020.1
git submodule update --init --recursive --depth 1   # gen1int, pelib, qfitlib

./setup --fc=gfortran --cc=gcc --cxx=g++ --type=release \
  --prefix=$BASE/install/dalton \
  --extra-fc-flags="-std=legacy -fallow-argument-mismatch -w" \
  build
cd build
make -j8
make -j8 install
```

GNU 14 Fortran flags were added prophylactically (`-std=legacy -fallow-argument-mismatch`). Configure also injected its own `-std=legacy -fallow-invalid-boz -fallow-argument-mismatch`. MPI was left off (`--mpi` default is false).

Stumble: the first compile used `/usr/bin/time -p make -j8`, but `time` is not installed, so that `make -j8` never started (exit 127 at 10:27:19 CST). CMake had already written an executable driver script `build/dalton`, so a subsequent `make install` started a **serial** compile. That was killed and replaced with `make -j8` at 10:30:02 CST. The parallel make finished at 10:32:11 CST with **`DALTON_MAKE_RC=0 wall_s=126`**.

Binaries:

- Driver script: `$BASE/src/dalton-2020.1/build/dalton` and `$BASE/install/dalton/dalton/dalton`
- Executable: `$BASE/src/dalton-2020.1/build/dalton.x` and `$BASE/install/dalton/dalton/dalton.x` (50,121,920 bytes, ELF 64-bit)
- Version string: **Dalton2020.1 (2022)** (tag `9d7c5e435b75a9695d5ac8714121d12e6486149f`)

`./dalton` with no input prints the usage banner and `Fatal error: Input file[s] not specified` — expected, and confirmation that the driver runs. CMake install layout is `$prefix/dalton/`, not `$prefix/bin/`.

A source search of Dalton 2020.1 found **no GIMIC interface**. Latest stable tag on GitLab is still Dalton2020.1 (Jan 2022). Master is `Dalton2026.0-dev`; it was not built in this time box.

LSDalton (separate repo, [https://gitlab.com/dalton/lsdalton](https://gitlab.com/dalton/lsdalton), latest tag `v2020.0`) is the GIMIC-supported Dalton-family code. **Not installed here.**

## Aucar et al., arXiv:2603.01885

Retrieved and inspected:

- Paper: [https://arxiv.org/abs/2603.01885](https://arxiv.org/abs/2603.01885) (v1, submitted 2 Mar 2026). Local copies: `papers/2603.01885.pdf`, `papers/2603.01885.txt`, source bundle `papers/src-2603.01885/` (from `https://arxiv.org/src/2603.01885`).
- This arXiv record points at the published article **J. Phys. Chem. Lett. 2024, 15, 234–240**, DOI [10.1021/acs.jpclett.3c03038](https://doi.org/10.1021/acs.jpclett.3c03038).
- SI-001 (CC BY-NC 4.0) was downloaded from Figshare file 43853730: `papers/jz3c03038_si_001.pdf` (5 pages). Rendered pages are in `papers/si-pages/`.
- ACS HTML and the first Figshare URL were blocked (Cloudflare / 118-byte stubs). The working URL pattern was `https://ndownloader.figshare.com/files/43853730?private_link=`.
- SI-002 exists (Figshare article 24920073, DOI 10.1021/acs.jpclett.3c03038.s002, 281,909 bytes) but every download from this box returned 403. Europe PMC has the article but no supplement (`hasSuppl: N`). The arXiv source has figures and TeX only, **no coordinate files**.

### Molecule list and parent count

**4 parent molecules**, not a conformer or dihedral scan. After each substitution the geometries were **re-optimized**. Table 1 of the paper (ZA of the substituted atom; original ZA in parentheses):

| Parent | Acronym | Substituted-atom ZA in Table 1 | Substitution described in SI-001 |
|---|---|---|---|
| Alanine | alanine | (8), 16, 34, 52 | **Both** oxygens replaced by S, Se, Te |
| Glyceraldehyde | glyceraldehyde | (8), 16, 34 | **All three** oxygens replaced by S, Se |
| (R)-1-(4-bromophenyl)ethan-1-amine | BPEAR | 9, 17, (35), 53 | Br replaced by F, Cl, I |
| (R)-1-cyclohexylethan-1-amine | CHEAR | (7), 15, 33 | N replaced by P, As; SI caption and main text also name **Sb**; Bi omitted because the geometry “becomes very distorted” |

Point counts from the paper’s correlation figures (4c-B3LYP and DHF are two methods on the **same** structures, not extra molecules):

- BPEAR: **4** points (F, Cl, Br, I) — matches Table 1.
- CHEAR: **3** points on the plot (N, P, As). Sb is named in the SI/main text but is **not** a fourth plotted point and is absent from Table 1.
- Alanine, both oxygens replaced: **4** points (O, S, Se, Te). A “3-points” variant figure is a subset of this series, not new molecules.
- Glyceraldehyde, all three oxygens replaced: **3** points (O, S, Se).
- Additional **1-atom** series (main text: “replace only one atom instead of two or three”): alanine **3** points and glyceraldehyde **3** points, shown as separate figures. These are further substitution patterns of the same two parents, not new parent molecules. Whether the all-O parent is reused from the multi-atom series is not stated in the text.

So: **4 parents**. Table-1 / multi-atom family: **14** distinct substituted molecules if CHEAR is counted as 3 (15 if Sb was actually computed). Plus up to **6** 1-atom structures, some of which may overlap the parents. There is **no** conformer or dihedral scan. The Chemist’s “n of about ten” is in the right ballpark for the multi-atom family; the 1-atom figures add a few more points, and 4c-B3LYP vs DHF must not be double-counted.

The plotted fits are of the form \(f(x)=a\,e^{bx}\) on log-linear axes (R = 0.98–1.00). That is the “logarithmic” reading in the body; the conclusions’ “linear” wording is a different description of the same monotone relationship. Spearman rank is invariant under a monotone transform, as already noted in the lock discussion.

### Are geometries published?

**Not in any file retrieved here.**

- The main text says “whose geometries are given in the ESI file.”
- SI-001’s own intro says “We here give the geometric structures of the molecules analyzed,” but the five pages contain only **ball-and-stick schemes** marking the substituted atoms (Figs. 1–4) plus a pyECM sketch. **No Cartesian coordinates, no XYZ tables, no archives.**
- The arXiv source bundle has no geometry files.
- The authors’ [pyECM](https://github.com/GFAyM/pyECM) repo (`data_external/molecules_coordinates.py`) has demo molecules (water, HF, ibuprofen, etc.), **not** this alanine/glyceraldehyde/BPEAR/CHEAR set.
- SI-002 may hold the coordinates; it could not be fetched from this box (Figshare 403; ACS Cloudflare). A signed-in or browser download of SI-002 would be the next step if the lock needs published geometries.

## What this means for the helicity lock

- GIMIC **can** be run on this box, using official precomputed densities, in well under a second for benzene-sized test jobs.
- Classic **Dalton 2020.1 can be built and started**, and it does have magnetic-response capabilities of its own, but **it cannot currently feed GIMIC**. The documented open-source path is **LSDalton + `lsdalton2gimic.py`**, which was not installed in this time box.
- Calling the helicity current-density test NOT-TESTABLE-YET on *this* Dalton+GIMIC pair is still correct until LSDalton (or another supported QC code) is shown to work here. Do not treat a successful official GIMIC benzene example as evidence that the helicity-lock molecules can be run end-to-end.
- No helicity-lock molecule was computed.

## Paths

```
/workspace/physics/forge/helicity-feasibility/
  NOTES.md
  src/dalton-2020.1/          # official clone, tag Dalton2020.1
  src/gimic-v2.2.1/           # official clone, tag v2.2.1
  src/gimic-v2.2.1/build-gimic/
  src/pyECM/                  # authors' ECM code; no lock geometries
  env-gimic/                  # micromamba Python 3.10 + pinned deps
  tools/bin/micromamba
  install/dalton/dalton/{dalton,dalton.x,VERSION}
  install/gimic/bin/gimic
  runs/                       # official GIMIC smoke tests only
  papers/
    2603.01885.pdf, 2603.01885.txt, 2603.01885.html
    src-2603.01885/           # arXiv source
    jz3c03038_si_001.pdf      # SI schemes, no coordinates
    si-pages/, fig-pages/     # rendered SI and paper figures
```
