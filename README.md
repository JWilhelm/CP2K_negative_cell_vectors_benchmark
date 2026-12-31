# CP2K: wrong energy for rectangular cells with vectors in negative directions

Benchmark for the CP2K pull request "Fix wrong energy for orthorhombic cells with vectors along -x, -y or -z".

## Issue

A cell such as A = (-a, 0, 0), B = (0, -b, 0), C = (0, 0, c) was treated by `cell2grid` (`src/pw/pw_grids.F`) as `orthorhombic`. The grid routines for such cells (`src/grid/cpu/grid_cpu_collint.h`, `src/grid/ref/grid_ref_collint.h`, `src/grid/common/grid_sphere_cache.c`, `src/grid/gpu/grid_gpu_internal_header.h`) compute the range of grid points around a Gaussian from the inverse grid spacing. For a negative spacing this range is wrong (mostly empty), so that no electrons or a wrong number of electrons are put on the grid. The GPU code decided again from the off-diagonal elements alone whether a cell is orthorhombic. The change (`fix.diff`) treats a cell as orthorhombic only if the three diagonal elements are positive, and the GPU code uses this decision.

## Test set

Seven monolayers of the Materials Cloud two-dimensional crystals database (MC2D): AlHO2, K2PdF4, Fe2SeTe, BaI2O, Au2O8Sr, CuGeO3, AuKS. 21 of the 1104 MC2D monolayers in our list have a rectangular cell with a negative element (`mc2d_negative_cells.csv`). Each monolayer is calculated twice, with identical Cartesian coordinates:

- `*_negative`: cell vectors as in the database,
- `*_positive`: the same lattice with positive vectors.

PBE, GTH pseudopotentials (`POTENTIAL_UZH`), TZVP-MOLOPT-PBE-GTH basis sets (`BASIS_MOLOPT_UZH`), cutoff 600 Ry, periodic in x and y with 15 Å of vacuum, Broyden mixing, Fermi-Dirac smearing at 300 K, EPS_SCF 1.0E-7, 4 MPI ranks. Fe2SeTe is calculated without spin polarisation.

![Total energy and total charge](energy_and_charge.png)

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
