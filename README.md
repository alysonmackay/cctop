# cctop

`cctop` is a minimal terminal dashboard for computational chemistry output folders.

![cctop TUI showing an SA-CASSCF/NEVPT2 job](assets/cctop.svg)

- ORCA output parsing, including multi-reference and broken-symmetry results.
- Directory scan (recursive; SLURM `slurm-*.out` logs are skipped).
- Single-file inspect.
- CSV/JSON export.
- Interactive Textual TUI when run in a real terminal; colored plain-text report otherwise.

## What gets parsed (ORCA)

Summary fields, shown in the table and exported:

- Status, termination, warnings.
- Job type (SP, OPT, OPTTS, FREQ, CASSCF, MRCI, TDDFT).
- Method and basis. Common DFT functionals are recognized and normalized (e.g. B3LYP, TPSSh, CAM-B3LYP).
- Charge / multiplicity.
- Final single-point energy, Gibbs free energy.
- Imaginary-frequency count and lowest frequency.
- Runtime, nprocs, `%maxcore`.

Detail panels, shown in the TUI and plain-text report (not exported):

- **CASSCF**: final/averaged energy, per-root energies, multiplicities and CI configuration weights.
- **SA-CASSCF transition energies**: read from ORCA's table, or derived from the root energies when the table is absent.
- **NEVPT2**: per-root reference energy, correction and total, plus the NEVPT2 transition-energy table.
- **MRCI / MR-DDCI**: reference and final states, reference weights, leading configurations.
- **Active space**: localized-orbital classification (strongly localized, bond-like, delocalized) and natural occupations.
- **Broken-symmetry coupling**: J(3) Yamaguchi headline with J(1) Noodleman and J(2) Bencini–Gatteschi as alternatives, ⟨S²⟩ for HS and BS, E(HS) − E(BS), and the corresponding-orbital overlaps of the magnetic orbitals.

Energies and weights are printed at ORCA's own precision rather than re-rounded.

![cctop TUI showing a broken-symmetry DFT job](assets/cctop-bs.svg)

## Usage

```bash
cctop .
cctop path/to/orca.out
cctop export .
cctop export . --format json
cctop export . --format csv -o summary.csv
```

When stdout is not attached to a terminal, `cctop` prints a plain-text summary instead of opening the TUI. Set `NO_COLOR` to disable ANSI colors.

Try the demo data (synthetic outputs, including an SA-CASSCF/NEVPT2 job and a BS-DFT job; the screenshots above come from it):

```bash
cctop testing/demo_orca_project
```

### TUI keys

| Key | Action |
| --- | --- |
| `j` / `k` | Move down / up |
| `G` | Jump to bottom |
| `/` | Search; `Esc` clears |
| `s` | Cycle sort (file, status, energy, runtime) |
| `f` | Cycle status filter |
| `r` | Refresh (rescan) |
| `e` | Copy final energy to clipboard |
| `g` | Copy Gibbs energy to clipboard |
| `y` | Copy full details of the selected job as plain text |
| `q` | Quit |

Clipboard copy uses `pbcopy` on macOS and `xclip` on Linux.

## Install

From a local checkout:

```bash
python -m pip install -e .
```

For an isolated command-line install:

```bash
pipx install .
```

The `compchem-cctop` package on PyPI tracks upstream and does not include the multi-reference and broken-symmetry features above.

## Development

```bash
python -m pip install -e ".[dev]"
python -m cctop .
python -m unittest discover -s tests
```
