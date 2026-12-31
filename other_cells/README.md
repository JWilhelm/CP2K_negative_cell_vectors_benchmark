# Cells with axes in another order, skew cells and hexagonal cells

Second part of the pull request: the same lattice is described by different cell vectors, so that the energy has to be the same.

![MoS2 monolayer in an external potential](mos2_external_potential.png)

Total energy of a MoS₂ monolayer (PBE, 8x8 k-points in the hexagonal cell) in the external potential 1 eV · sin(2πy/L), where L is the lattice period along y. Inputs: `m_hex.inp`, `m_rect.inp` (2 MoS₂); without potential: `m_hexnone.inp`, `m_rectnone.inp`.

## Folders

- `inputs/`: all inputs. `cp2k_master/`: outputs of the CP2K master, commit 078098e758 (examples only). `first_version/`: outputs with the first commit of the pull request. `this_pull_request/`: outputs with both commits (`second_commit.diff`). After the pull request was put on the CP2K master of 31 December 2026 (d5b82c1518), 59 of these inputs were repeated: the energies agree within 0.0003 meV.
- `neumann/`: H₂O, implicit Poisson solver with dielectric and Neumann boundary conditions along z, before (`*_before.out`) and with (`*_after.out`) this pull request. `ref`: cubic cell, `neg`: A and B along −x and −y, `negc`: C along −z, `skew`: other vectors of the same lattice, `cellref`: with a 10 % larger `CELL_REF`.
- `regtests/`: output of the regtests of the affected directories.
- `scaling/`: H₂O, 9 Å, 600 Ry, SCCS with `CD5`, on 1, 4 and 16 cores: 59.1 / 28.9 / 11.9 s before, 57.8 / 27.3 / 12.3 s after.

2 MPI ranks, `*_1rank`: 1 MPI rank. A cube file `pot.cube` for `extcube_*` is written by `gencube.py`.

## Names

- `_ref`, `_xyz`: A, B, C along x, y, z. `_perm`, `_yzx`: axes in another order. `_skew`, `_tilt`: other cell vectors of the same lattice. `_neg`, `_negc`, `_m`: vectors along negative axes. `_p`: C along +z.
- `extpot_*`, `extcube_*`: external potential as a function and from a cube file. `m_*`: MoS₂.
- `sccs_*`, `implicit_dielectric_*`: finite-difference gradients in SCCS and in the implicit Poisson solver. `x_plain_*`, `x_vactol_*`: the implicit solver with a tight tolerance against the plain periodic solver.
- `w_h2o_*`, `s_skew*`, `s_yzx400`: H₂O with external potential and SCCS (the regtests in `regtest-nonortho`; `400`: larger cutoff).
- `efg_*`, `w_efg_yzx`, `s_efg_*`: electric field gradient of NO₂ with `INTERPOLATION`.
- `dip_*`: surface dipole correction, H₂O input of the review; `auto`: automatic plane, `fix`: `SURF_DIP_POS 1.5`. `y_hbn_*`: BN layer with H₂O, the number is `SURF_DIP_POS` (6.0 stops, as this plane is not in the vacuum). `s_dip_*`: plane next to the cell boundary.
- `h3o_*`: H₃O⁺ with the surface dipole correction; `_u`, `_d`: O displaced along +z and −z for the finite difference of the energy.
- `active0d_*`: active space with `PERIODICITY 0 0 0`. `gapwcube_*`: GAPW with a cube file of the total density.

## Results

| case | before | with the pull request |
|---|---|---|
| MoS₂, hexagonal against rectangular cell | −2.529 eV per MoS₂ | 0.001 eV |
| H₂O, external potential from a cube file, 1 MPI rank against 2, cubic cell | 5.7 eV | equal |
| NO₂, electric field gradient, axes in another order | 0.03 instead of 10.28 | equal |
| H₃O⁺, energy with C along −z against +z | 0.53 eV (first commit) | equal |
| H₃O⁺, force on O along z against the finite difference (Ha/bohr) | −0.0025, −0.0053 | −0.0092, −0.0092 |
| H₂O, implicit Poisson solver with Neumann boundary conditions, skew against cubic cell | −1.97 Ha | stops with a message |
| Same, with against without `CELL_REF` | 10.4 Ha | 0.002 meV |
