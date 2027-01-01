# GPU backend of the grid code: choice of the routines for orthorhombic cells

Calculations for the pull request with the GPU part of https://github.com/cp2k/cp2k/pull/7579 (`grid_gpu_context.patch`). Nvidia A40, CUDA 13.0, 4 MPI ranks. Inputs as in the main folder (PBE, seven monolayers of MC2D); `negative` = A and B along -x and -y, `positive` = the same lattice with positive vectors.

- `outputs/only_gpu_pull_request/`: CP2K master (commit fce2e02) with `grid_gpu_context.patch`. Results of the CP2K master without it are in `../outputs/gpu_before/` (commit 078098e758): the same seven calculations stop.
- `outputs/only_pr7579/`: #7579 without its GPU part
- `outputs/both/`: both

| material, negative vectors | only the GPU pull request | only #7579 | both: E (Ha) | both, positive vectors: E (Ha) | difference (meV) |
|---|---|---|---|---|---|
| AlHO2 | stops: cudaErrorIllegalAddress | stops: cudaErrorIllegalAddress | -69.817612863 | -69.817612863 | 0.000000 |
| K2PdF4 | stops: cudaErrorIllegalAddress | stops: cudaErrorIllegalAddress | -280.368094020 | -280.368094020 | 0.000000 |
| Fe2SeTe | stops: cudaErrorIllegalAddress | stops: cudaErrorIllegalAddress | -264.771512678 | -264.771512618 | -0.001628 |
| BaI2O | stops: cudaErrorIllegalAddress | stops: cudaErrorIllegalAddress | -129.042559222 | -129.042559222 | 0.000000 |
| Au2O8Sr | stops: cudaErrorIllegalAddress | stops: cudaErrorIllegalAddress | -224.789014713 | -224.789014622 | -0.002481 |
| CuGeO3 | stops: cudaErrorIllegalAddress | stops: cudaErrorIllegalAddress | -99.823159870 | -99.823159870 | 0.000001 |
| AuKS | stops: NaN or Inf in the electronic entropic energy | stops: NaN or Inf in the electronic entropic energy | -143.355771683 | -143.355771683 | 0.000000 |

With positive vectors, all calculations converge in all three versions. The remaining differences come from the convergence of the SCF.

`outputs/regtests_*.log`: regtests of five directories on the GPU. Only the GPU pull request: 89 of 89 correct. Only #7579: 95 of 100 (`Si8_cell_vectors_negative_xy.inp` stops, four values of `H2O_dipcor_c_negative.inp` are wrong). Both: 100 of 100.

`outputs/grid_unittest_before_after.txt`: grid unit test with the new task `general_negative_xy.task`. On the GPU, it fails with the current CP2K master and passes with the pull request.
