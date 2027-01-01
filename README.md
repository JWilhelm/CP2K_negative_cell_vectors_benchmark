# CP2K: wrong energy for rectangular cells with vectors in negative directions

Benchmark for the CP2K pull request https://github.com/cp2k/cp2k/pull/7579. Cells with axes in another order, skew cells and hexagonal cells are in the folder [other_cells](other_cells). The GPU part of the change is now a pull request of its own; its calculations are in the folder [grid_gpu_context](grid_gpu_context). The correction of the loop bounds that replaces both is in the folder [grid_loop_bounds](grid_loop_bounds).

## Issue

A cell such as A = (-a, 0, 0), B = (0, -b, 0), C = (0, 0, c) was treated by `cell2grid` (`src/pw/pw_grids.F`) as `orthorhombic`. The grid routines for such cells (`src/grid/cpu/grid_cpu_collint.h`, `src/grid/ref/grid_ref_collint.h`, `src/grid/common/grid_sphere_cache.c`, `src/grid/gpu/grid_gpu_internal_header.h`) compute the range of grid points around a Gaussian from the inverse grid spacing. For a negative spacing this range is wrong (mostly empty), so that no electrons or a wrong number of electrons are put on the grid. The GPU code decided again from the off-diagonal elements alone whether a cell is orthorhombic. The change (`fix.diff`) treats a cell as orthorhombic only if the three diagonal elements are positive, and the GPU code uses this decision.

## Test set

Seven monolayers of the Materials Cloud two-dimensional crystals database (MC2D): AlHO2, K2PdF4, Fe2SeTe, BaI2O, Au2O8Sr, CuGeO3, AuKS. 21 of the 1104 MC2D monolayers in our list have a rectangular cell with a negative element (`mc2d_negative_cells.csv`). Each monolayer is calculated twice, with identical Cartesian coordinates:

- `*_negative`: cell vectors as in the database,
- `*_positive`: the same lattice with positive vectors.

PBE, GTH pseudopotentials (`POTENTIAL_UZH`), TZVP-MOLOPT-PBE-GTH basis sets (`BASIS_MOLOPT_UZH`), cutoff 600 Ry, periodic in x and y with 15 Å of vacuum, Broyden mixing, Fermi-Dirac smearing at 300 K, EPS_SCF 1.0E-7, 4 MPI ranks. Fe2SeTe is calculated without spin polarisation.

![Total energy and total charge](energy_and_charge.png)

## Other parts of CP2K

`other_places/` (made with `scripts/make_other_places.py`) tests the other parts of CP2K that used the diagonal elements of the cell matrix as lengths. Each case is calculated with positive vectors and with one or two vectors along the negative axes. `outputs/other_before/` is the version in which only the grid routines were corrected, `outputs/other_after/` the whole change.

| part | case | before, negative vectors | after: E(negative) - E(positive) (meV) |
|---|---|---|---|
| size check, analytic, Martyna-Tuckerman and wavelet Poisson solvers | H2O, periodic in no direction, in x, or in x and y | stops: "the system size exceeds the cell size" (non-periodic direction negative) | below 0.00001, forces equal within 1E-9 Ha/bohr |
| size check | AlHO2 and K2PdF4 monolayers, C negative | stops with the same message | below 0.000001 |
| surface dipole correction | BN layer with H2O, A or C negative | energy 23 meV wrong, dipole moment -0.341 instead of -0.221 | -0.001 (A negative), -0.006 (C negative) |
| DDAPC decoupling of periodic images | H2O, charge +1 | stops (size check) | 0.000001 |
| RESP charges, local density of states in a region | H2O | stops (size check) | energies, charges and densities of states equal |
| external potential sin(2 pi x/L) of 1 eV, as a function and from a cube file | H2O, periodic, A negative | energy wrong by 11.3 and -12.0 eV, no warning | below 0.000001, forces equal within 1E-11 Ha/bohr |
| Hartree-Fock stress | H2O, periodic, A, B and C negative | stress up to 0.033 bar different (screening) | up to 0.003 bar, as for C negative |
| implicit Poisson solver with Dirichlet regions | Ar | energy up to 0.19 meV different (regions mirrored), no warning | stops with a clear message |
| implicit Poisson solver with a dielectric constant of 78 (finite-difference gradients) | H2O | energy wrong by 7.7 eV (C negative) and 50 eV (A, B and C negative), no warning | 0.00001 |
| SCCS solvation, gradients CD5 | H2O | energy wrong by 117 eV (A, B and C negative); SCF diverges with C negative (stopped by hand) | 0.0008 |
| implicit Poisson solver, periodic | Ar | 0.00001 meV | 0.00001 |
| active space, PERIODICITY 0 0 0 | H2O | stops: failed assertion | 0.003 (`active0d`: positive vectors take the fast grid routine) |
| QM/MM with a periodic MM cell | three regtest inputs, vectors of the MM cell negative | stops: "QM cell and MM cell differ in size" | below 0.000001 |
| local density of states integrated over z | HI chain | negative values with C negative | positive, same maximum |
| GW for layers (correction at q = 0) | H2 layer, 3x3 unit cells | stops (size check) with C negative | gaps equal within 1 meV |
| NMR with GAUGE ATOM | H2O | stops: failed assertion | stops with a clear message |

`gw_layer_*` (2x2 unit cells of 3 Å) gives another gap with A negative (27.88 instead of 23.61 eV), before and after the change: neighbouring atoms are exactly half a cell vector apart, so that two images are equally near. With 3x3 unit cells (`gw_layer3x3_*`) or a lattice constant of 6 Å (`gw_wide2x2_*`) the gaps agree. A QM cell of a QM/MM calculation with negative vectors is not supported: CP2K stops with a failed assertion, as before.

## Folders

- `inputs/`: the 14 inputs, made with `scripts/make_inputs.py` from `scripts/structures_mc2d.json`
- `outputs/before/`: current CP2K master, commit 078098e758
- `outputs/after/`: the same commit with `fix.diff`
- `regtest/`, `outputs/regtest_before/`, `outputs/regtest_after/`: cubic Si cell with A negative, A and B negative, C negative, all three negative, and with positive vectors (with one or three negative vectors the cell is left-handed). With C negative, the CP2K master stops with "Hartree energy is an abnormal value (NaN/Inf)".
- `more_checks/`, `outputs/ref_before/`, `outputs/ref_after/`, `outputs/more_after/`: the cubic Si cell with the reference version of the grid code, with distributed grids, and with GAPW, forces and stress tensor (on the GPU: `outputs/gpu_forces/`). One or two negative vectors give the same forces within 1E-11 Ha/bohr and the same stress within 1E-4 bar as positive vectors, on CPU and GPU
- `outputs/gpu_before/`, `outputs/gpu_after/`: the same 14 inputs and the Si cell on an Nvidia A40 GPU (CUDA, 4 MPI ranks). Two calculations shared the GPU. In `gpu_before`, AlHO2 with positive vectors stopped in a GPU copy of the Fourier transform while the neighbouring calculation with negative vectors crashed; repeated twice alone (`outputs/gpu_before_alone/`), it gives the correct energy.
- `scaling/`, `outputs/scaling/`: K2PdF4, 2x2 supercell, 20 SCF steps, on 1, 4 and 16 cores

- `outputs/scaling_16_cores_repeated/`, `outputs/gpu_time_before/`, `outputs/gpu_time_after/`: repeated run times

## Run times

- K2PdF4, 2x2 supercell, positive vectors, before / after: 156 / 153 s on 1 core, 68 / 63 s on 4 cores, 19.0 to 19.2 / 18.9 to 19.1 s on 16 cores (repeated runs on a shared node).
- Seven monolayers, positive vectors, GPU, one calculation at a time, sum: 70.3 s before, 69.6 s after.
- Negative against positive vectors, with the change: 1.1 (AuKS) to 1.7 (AlHO2) times for the seven monolayers on the CPU, about 1.3 times in sum on CPU and GPU.

## Results

Energies and charges as printed in the outputs (`scripts/read_results.py`). The remaining differences of up to 0.009 meV (Au2O8Sr, Fe2SeTe) come with a different number of SCF steps.

| material | negative vectors, current CP2K master: E (Ha) / total charge / SCF steps | negative vectors, with the change: E (Ha) / total charge / SCF steps | positive vectors, current CP2K master: E (Ha) / SCF steps | positive vectors, with the change: E (Ha) | E(negative) - E(positive), with the change (meV) |
|---|---|---|---|---|---|
| AlHO2 | 491.240023119 / 32.000000 / 2 | -69.817612863 / 0.000000 / 34 | -69.817612863 / 34 | -69.817612863 | 0.000000 |
| K2PdF4 | 726.837652745 / 64.000000 / 2 | -280.368094020 / 0.000000 / 31 | -280.368094020 / 31 | -280.368094020 | 0.000001 |
| Fe2SeTe | 667.177041133 / 44.000000 / 2 | -264.771512655 / 0.000000 / 39 | -264.771512457 / 40 | -264.771512457 | -0.005380 |
| BaI2O | 339.927147917 / 60.000000 / 2 | -129.042559222 / 0.000000 / 32 | -129.042559222 / 32 | -129.042559222 | 0.000000 |
| Au2O8Sr | 1113.092710162 / 80.000000 / 2 | -224.789014320 / 0.000000 / 33 | -224.789014636 / 32 | -224.789014636 | 0.008591 |
| CuGeO3 | 315.283556009 / 33.000000 / 2 | -99.823159870 / 0.000000 / 45 | -99.823159870 / 45 | -99.823159870 | 0.000001 |
| AuKS | 186.535087160 / 52.000000 / 2 | -143.355771683 / 0.000000 / 29 | -143.355771683 / 29 | -143.355771683 | 0.000000 |

The same calculations on the GPU:

| material | GPU, current CP2K master, negative vectors | GPU, with the change, negative vectors: E (Ha) | GPU, with the change, positive vectors: E (Ha) | difference (meV) |
|---|---|---|---|---|
| AlHO2 | stops: cudaErrorIllegalAddress | -69.817612863 | -69.817612863 | 0.000000 |
| K2PdF4 | stops: cudaErrorIllegalAddress | -280.368094020 | -280.368094020 | 0.000001 |
| Fe2SeTe | stops: cudaErrorIllegalAddress | -264.771512456 | -264.771512528 | 0.001945 |
| BaI2O | stops: cudaErrorIllegalAddress | -129.042559222 | -129.042559222 | 0.000000 |
| Au2O8Sr | stops: cudaErrorIllegalAddress | -224.789014320 | -224.789014668 | 0.009473 |
| CuGeO3 | stops: cudaErrorIllegalAddress | -99.823159870 | -99.823159870 | 0.000001 |
| AuKS | stops: entropic energy is NaN or Inf | -143.355771683 | -143.355771683 | 0.000000 |
