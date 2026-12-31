#!/usr/bin/env python3
"""CP2K inputs of seven layered materials of MC2D (periodic in x and y), each with the cell vectors
of the data base (negative elements on the diagonal) and with positive vectors of the same lattice."""
import json, pathlib, sys

VALENCE = dict(H=1, O=6, F=7, Al=3, S=6, K=9, Fe=16, Cu=11, Ge=4, Se=6, Sr=10, Pd=18, Te=6, I=7, Ba=10, Au=11)
VACUUM = 15.0  # Angstrom, added to the thickness of the layer
K_MESH_LENGTH = 25.0  # Angstrom, number of k-points times length of the cell vector

TEMPLATE = """&GLOBAL
  PRINT_LEVEL MEDIUM
  PROJECT {project}
  RUN_TYPE ENERGY
&END GLOBAL
&FORCE_EVAL
  METHOD Quickstep
  &DFT
    BASIS_SET_FILE_NAME BASIS_MOLOPT_UZH
    POTENTIAL_FILE_NAME POTENTIAL_UZH
{spin}    &KPOINTS
      SCHEME MONKHORST-PACK {k1} {k2} 1
    &END KPOINTS
    &MGRID
      CUTOFF 600
      REL_CUTOFF 60
    &END MGRID
    &POISSON
      PERIODIC XY
      POISSON_SOLVER ANALYTIC
    &END POISSON
    &QS
      EPS_DEFAULT 1.0E-12
    &END QS
    &SCF
      ADDED_MOS -1
      EPS_SCF 1.0E-7
      MAX_SCF 60
      SCF_GUESS ATOMIC
      &MIXING
        ALPHA 0.2
        BETA 0.5
        METHOD BROYDEN_MIXING
        NBROYDEN 8
      &END MIXING
      &PRINT
        &RESTART OFF
        &END RESTART
      &END PRINT
      &SMEAR ON
        ELECTRONIC_TEMPERATURE [K] 300
        METHOD FERMI_DIRAC
      &END SMEAR
    &END SCF
    &XC
      &XC_FUNCTIONAL PBE
      &END XC_FUNCTIONAL
    &END XC
  &END DFT
  &SUBSYS
    &CELL
      A {a:.8f} 0.0 0.0
      B 0.0 {b:.8f} 0.0
      C 0.0 0.0 {c:.8f}
      PERIODIC XY
    &END CELL
    &COORD
{coord}
    &END COORD
{kinds}  &END SUBSYS
&END FORCE_EVAL
"""

for m in json.load(open(sys.argv[1])):
    a, b = m["vectors"][0][0], m["vectors"][1][1]
    c = m["thickness"] + VACUUM
    elements = sorted({e for e, _ in m["atoms"]})
    electrons = sum(VALENCE[e] for e, _ in m["atoms"])
    spin = "    MULTIPLICITY 2\n    UKS T\n" if electrons % 2 else ""
    coord = "\n".join(f"      {e} {x:.8f} {y:.8f} {z:.8f}" for e, (x, y, z) in m["atoms"])
    kinds = "".join(f"    &KIND {e}\n      BASIS_SET TZVP-MOLOPT-PBE-GTH-q{VALENCE[e]}\n"
                    f"      POTENTIAL GTH-PBE-q{VALENCE[e]}\n    &END KIND\n" for e in elements)
    k1, k2 = (max(1, -int(-K_MESH_LENGTH // abs(v))) for v in (a, b))
    for sign, va, vb in (("negative", a, b), ("positive", abs(a), abs(b))):
        name = f"{m['name']}_{sign}"
        pathlib.Path(sys.argv[2], name + ".inp").write_text(TEMPLATE.format(
            project=name, spin=spin, k1=k1, k2=k2, a=va, b=vb, c=c, coord=coord, kinds=kinds))
    print(m["name"], len(m["atoms"]), "atoms", electrons, "electrons", f"k {k1}x{k2}", f"c {c:.2f}")
