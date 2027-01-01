# Correct loop bounds for cell vectors along -x, -y or -z

Calculations for the CP2K pull request that corrects the loop bounds of the fast grid routines (`change.diff`) and replaces https://github.com/cp2k/cp2k/pull/7610.

"before" is CP2K at commit a7b81014c (with pull request 7579), "fix" and "this pull request" is the same commit with the change. The timed runs were done with a version that differs from `change.diff` only in comments, in the names of two variables and in the place where one multiplication is written.

- `gpu_before`, `gpu_this_pull_request`: seven monolayers, each with A and B along -x and -y (`*_negative`) and along +x and +y (`*_positive`), 4 MPI ranks and one Nvidia A40, two runs each. Inputs: `../inputs`.
- `cpu_one_core`, `cpu_4_and_16_cores`: K2PdF4, 2x2 supercell, AMD EPYC. Inputs: `../scaling`.
- `distributed_grids`: three H2O with atoms on grid points, real-space grid replicated, distributed over 4 MPI ranks, and distributed with a small halo (GPW); one H2O with LRI (3 SCF steps).
- `grid_unit_test`: output of `grid_unittest` for the CPU, reference and GPU backends.

![Run time](run_time.png)

Time of the grid routines (`grid_collocate_task_list` + `grid_integrate_task_list`) for K2PdF4 in seconds:

| CPU cores | -x, -y: before | -x, -y: this pull request | +x, +y: before | +x, +y: this pull request |
|---|---|---|---|---|
| 1 | 86.2 | 38.6 | 39.4 | 39.6 |
| 4 | 21.6 | 9.8 | 10.0 | 9.8 |
| 16 | 5.8 | 2.8 | 2.9 | 2.8 |
