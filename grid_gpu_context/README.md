# GPU backend of the grid code: choice of the routines for orthorhombic cells

Calculations for the pull request with the GPU part of https://github.com/cp2k/cp2k/pull/7579 (`grid_gpu_context.patch`). Nvidia A40, CUDA 13.0, 4 MPI ranks. Inputs as in the main folder (PBE, seven monolayers of MC2D); `negative` = A and B along -x and -y, `positive` = the same lattice with positive vectors.

**#7579 alone is enough**: in GPU builds, it uses the CPU grid backend for cell vectors along -x, -y or -z (`cpu_backend_in_pr7579.patch`). Outputs: `outputs/only_pr7579_with_cpu_backend/` (all seven monolayers converge to the energies of the cells with positive vectors within 0.003 meV; 111.5 s against 76.3 s in total) and `outputs/regtests_only_pr7579_with_cpu_backend.log` (100 of 100 correct). The calculations below are for the later change of the GPU code; `only_pr7579` there is #7579 without the CPU backend for these cells.

- `outputs/current_cp2k_master/`: CP2K master, commit fce2e02. The seven calculations with negative vectors stop, as with only the GPU pull request.
- `outputs/only_gpu_pull_request/`: the same commit with `grid_gpu_context.patch`
- `outputs/only_pr7579/`: #7579 without its GPU part
- `outputs/both/`: both

| material, negative vectors | current CP2K master, and only the GPU pull request | only #7579 | both: E (Ha) | both, positive vectors: E (Ha) | difference (meV) |
|---|---|---|---|---|---|
| AlHO2 | stops: cudaErrorIllegalAddress | stops: cudaErrorIllegalAddress | -69.817612863 | -69.817612863 | 0.000000 |
| K2PdF4 | stops: cudaErrorIllegalAddress | stops: cudaErrorIllegalAddress | -280.368094020 | -280.368094020 | 0.000000 |
| Fe2SeTe | stops: cudaErrorIllegalAddress | stops: cudaErrorIllegalAddress | -264.771512678 | -264.771512618 | -0.001628 |
| BaI2O | stops: cudaErrorIllegalAddress | stops: cudaErrorIllegalAddress | -129.042559222 | -129.042559222 | 0.000000 |
| Au2O8Sr | stops: cudaErrorIllegalAddress | stops: cudaErrorIllegalAddress | -224.789014713 | -224.789014622 | -0.002481 |
| CuGeO3 | stops: cudaErrorIllegalAddress | stops: cudaErrorIllegalAddress | -99.823159870 | -99.823159870 | 0.000001 |
| AuKS | stops: NaN or Inf in the electronic entropic energy | stops: NaN or Inf in the electronic entropic energy | -143.355771683 | -143.355771683 | 0.000000 |

With positive vectors, all calculations converge in all four versions. The remaining differences come from the convergence of the SCF.

`outputs/regtests_*.log`: regtests of five directories on the GPU. Only the GPU pull request: 89 of 89 correct. Only #7579: 95 of 100 (`Si8_cell_vectors_negative_xy.inp` stops, four values of `H2O_dipcor_c_negative.inp` are wrong). Both: 100 of 100.

`outputs/grid_unittest_before_after.txt`: grid unit test with the new task `general_negative_xy.task`. On the GPU, it fails with the current CP2K master and passes with the pull request.

Run time of the two changed GPU routines with positive vectors, current CP2K master / GPU pull request, mean of four alternating runs: AlHO2: collocate 1.46 / 1.47 s, integrate 1.02 / 1.02 s; K2PdF4: collocate 1.60 / 1.61 s, integrate 1.53 / 1.53 s; CuGeO3: collocate 3.19 / 3.20 s, integrate 2.81 / 2.80 s (`outputs/repeated_timings.txt`). The total times scatter more, because other users share the node. Sum of the CP2K times of the seven monolayers, one run each on a shared node (s): positive vectors: current_cp2k_master 78.1, only_pr7579 84.3, only_gpu_pull_request 85.1, both 81.8; negative vectors: both 96.8.

Sum over the seven monolayers in `outputs/both`, negative against positive vectors (s): `grid_collocate_task_list` 20.1 against 12.4, `grid_integrate_task_list` 22.5 against 11.0, total 96.8 against 81.8. Negative vectors need the general routines.
