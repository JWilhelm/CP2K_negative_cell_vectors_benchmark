"""Inputs for the other places of CP2K that used the diagonal elements of the cell matrix with their sign:
the same molecule or slab with positive vectors (_pos) and with the named vectors along the negative axes."""
import os, re, sys
tree = sys.argv[1]; Q = tree + "/tests/QS/"; os.makedirs("other_places", exist_ok=True)
MOL = """&GLOBAL
  PROJECT {name}
  RUN_TYPE ENERGY_FORCE
&END GLOBAL
&FORCE_EVAL
  METHOD Quickstep
  &DFT
    BASIS_SET_FILE_NAME BASIS_SET
    POTENTIAL_FILE_NAME POTENTIAL
    {dft}
    &MGRID
      CUTOFF 200
    &END MGRID
    &POISSON
      PERIODIC {per}
      POISSON_SOLVER {solver}
    &END POISSON
    &PRINT
      {pr}
    &END PRINT
    &QS
      EPS_DEFAULT 1.0E-12
    &END QS
    &SCF
      EPS_SCF 1.0E-8
      MAX_SCF 60
      SCF_GUESS ATOMIC
      ADDED_MOS 4
    &END SCF
    &XC
      &XC_FUNCTIONAL PADE
      &END XC_FUNCTIONAL
    &END XC
  &END DFT
  {prop}
  &PRINT
    &FORCES
    &END FORCES
  &END PRINT
  &SUBSYS
    &CELL
      A {a} 0.0 0.0
      B 0.0 {b} 0.0
      C 0.0 0.0 {c}
      PERIODIC {per}
    &END CELL
    &COORD
      O   0.100000    0.000000   -0.065587
      H   0.000000   -0.757136    0.520545
      H   0.000000    0.757136    0.520545
    &END COORD
    &KIND H
      BASIS_SET DZVP-GTH-PADE
      POTENTIAL GTH-PADE-q1
    &END KIND
    &KIND O
      BASIS_SET DZVP-GTH-PADE
      POTENTIAL GTH-PADE-q6
    &END KIND
    &TOPOLOGY
      &CENTER_COORDINATES
      &END CENTER_COORDINATES
    &END TOPOLOGY
  &END SUBSYS
&END FORCE_EVAL
"""
RESP = """&PROPERTIES
    &RESP
      STRIDE 2
      &SPHERE_SAMPLING
        RMAX 2.5
        RMIN 1.5
      &END SPHERE_SAMPLING
    &END RESP
  &END PROPERTIES"""
LDOS = """&DOS
        &R_LDOS
          LIST 1
          XRANGE 1.0 4.0
          YRANGE 1.0 4.0
          ZRANGE 1.0 4.0
        &END R_LDOS
      &END DOS"""
cases = {  # name: periodicity, solver, dft, print, properties
    "analytic0d": ("NONE", "ANALYTIC", "", "", ""), "analytic1d": ("X", "ANALYTIC", "", "", ""), "analytic2d": ("XY", "ANALYTIC", "", "", ""),
    "mt0d": ("NONE", "MT", "", "", RESP), "mt2d": ("XY", "MT", "", "", ""),
    "wavelet0d": ("NONE", "WAVELET", "", "", ""), "ldos": ("NONE", "MT", "", LDOS, ""),
    "decoupling": ("NONE", "MULTIPOLE", "CHARGE 1\n    LSD\n    &DENSITY_FITTING\n    &END DENSITY_FITTING", "", "")}
for n, (per, solver, dft, pr, prop) in cases.items():
    for s, (x, y, z) in {"pos": (1, 1, 1), "neg_ab": (-1, -1, 1), "neg_c": (1, 1, -1)}.items():
        open(f"other_places/{n}_{s}.inp", "w").write(MOL.format(name=f"{n}_{s}", per=per, solver=solver, dft=dft, pr=pr, prop=prop, a=8.0*x, b=8.0*y, c=8.0*z))
def variants(name, text, cell, signs, extra=lambda t: t):
    for s, sg in signs.items():
        c = "&CELL\n" + "".join(f"      {v} " + " ".join(str(e*sg[i]) for e in cell[i]) + "\n" for i, v in enumerate("ABC"))
        t = re.sub(r"&CELL\n(?:\s+(?:A|B|C|ABC) .*\n)+", c, text)
        open(f"other_places/{name}_{s}.inp", "w").write(extra(t))
S = {"pos": (1, 1, 1), "neg_a": (-1, 1, 1), "neg_c": (1, 1, -1)}
d = open(Q + "regtest-slab/hbn3_1h2o_dipcor_ff.inp").read()
os.system(f"cp {Q}regtest-slab/hbn3x_1h2o.xyz other_places/")
variants("dipole", d.replace("@SET PROJECT hbn3_1h2o_dipcor_ff", "@SET PROJECT dipole").replace("@SET XYZ hbn3x", "@SET XYZ ../../other_places/hbn3x").replace("EPSSCF 5.E-4", "EPSSCF 1.E-6").replace("MAX_SCF 4", "MAX_SCF 60"),
         ((7.5, 0, 0), (3.75, 6.49518, 0), (0, 0, 12.0)), S)
diag = lambda *l: tuple(tuple(l[i] if i == j else 0.0 for j in range(3)) for i in range(3))
variants("active", open(Q + "regtest-as/h2o.inp").read(), diag(6., 6., 6.), S)
variants("active0d", open(Q + "regtest-as/h2o.inp").read().replace("OPERATOR COULOMB", "OPERATOR COULOMB\n        PERIODICITY 0 0 0"), diag(6., 6., 6.), S)
variants("gauge_atom", open(Q + "regtest-nmr-5/h2o-gapw-4.inp").read(), diag(4., 4., 4.), S)
g = open(Q + "regtest-scalable-gw/02_G0W0_IH_SOC_LDOS.inp").read().replace("ABC [angstrom]", "ABC").replace("./REGTEST_BASIS", "../../other_places/REGTEST_BASIS")
os.system(f"cp {Q}regtest-scalable-gw/REGTEST_BASIS other_places/")
variants("gw_ldos", g, diag(3., 10., 3.), S)
# QM/MM with periodic images: only the vectors of the MM cell are turned around (the QM cell must have positive vectors)
M = tree + "/tests/QMMM/QS/regtest-4/"
for n in ("crys_per_qmmm", "crys_per_qmmm_anal", "acn-qmmm-re"):
    t = open(M + n + ".inp").read(); i = t.rindex("&CELL"); l = re.search(r"ABC (\S+) (\S+) (\S+)", t[i:]); v = [float(x) for x in l.groups()]
    t = re.sub(r"(BASIS_SET_FILE_NAME|POTENTIAL_FILE_NAME|PARM_FILE_NAME|MM_POTENTIAL_FILE_NAME|COORD_FILE_NAME|CONN_FILE_NAME) +\.\./", r"\1 " + os.path.abspath(tree) + "/tests/QMMM/QS/", t); i = t.rindex("&CELL")
    for s, sg in S.items():
        c = "\n".join(f"      {k} " + " ".join(str(v[a]*sg[a]) if a == b else "0.0" for b in range(3)) for a, k in enumerate("ABC")).strip()
        open(f"other_places/qmmm_{n.replace('-', '_')}_{s}.inp", "w").write(t[:i] + t[i:].replace(l.group(0), c, 1))
os.system(f"cp {Q}regtest-gw-realspace/REGTEST_BASIS other_places/REGTEST_BASIS_RI_RS")
g = open(Q + "regtest-gw-realspace/10_RIRS_G0W0_PBE_2D_Gamma_H2_GPW.inp").read().replace(" REGTEST_BASIS", " ../../other_places/REGTEST_BASIS_RI_RS")
i = g.rindex("&CELL"); l = re.search(r"ABC +(?:\[angstrom\] +)?(\S+) +(\S+) +(\S+)", g[i:], re.I); v = [float(x) for x in l.groups()]
for s, sg in S.items():
    c = "\n".join(f"      {k} " + " ".join(str(v[a]*sg[a]) if a == b else "0.0" for b in range(3)) for a, k in enumerate("ABC")).strip()
    x = re.sub(r"\n +ALPHA_BETA_GAMMA.*", "", g[:i] + g[i:].replace(l.group(0), c, 1))
    open(f"other_places/gw_layer_{s}.inp", "w").write(x)
    # 3x3 unit cells: no two atoms are exactly half a cell vector apart
    open(f"other_places/gw_layer3x3_{s}.inp", "w").write(x.replace("MULTIPLE_UNIT_CELL 2 2 1", "MULTIPLE_UNIT_CELL 3 3 1"))
# external potential sin(2 pi x/L) as a function and from a cube file, Hartree-Fock stress, implicit Poisson solver
x = open("other_places/analytic0d_pos.inp").read().replace("PERIODIC NONE", "PERIODIC XYZ").replace("POISSON_SOLVER ANALYTIC", "POISSON_SOLVER PERIODIC")
x = re.sub(r"&TOPOLOGY.*?&END TOPOLOGY", "", x, flags=re.S).replace("O   0.100000 ", "O   1.100000 ").replace("H   0.000000 ", "H   1.000000 ")
fun = "&EXTERNAL_POTENTIAL\n      FUNCTION A*SIN(2*3.14159265358979*X/B)\n      PARAMETERS A B\n      VALUES [eV] 1.0 [angstrom] 8.0\n    &END EXTERNAL_POTENTIAL\n    &MGRID"
cub = "&EXTERNAL_POTENTIAL\n      READ_FROM_CUBE\n    &END EXTERNAL_POTENTIAL\n    &MGRID"
for s, a in {"pos": "8.0", "neg_a": "-8.0"}.items():
    y = x.replace("A 8.0 0.0", f"A {a} 0.0")
    open(f"other_places/extpot_{s}.inp", "w").write(y.replace("&MGRID", fun, 1))
    open(f"other_places/extcube_{s}.inp", "w").write(y.replace("&MGRID", cub, 1))
h = open(Q + "regtest-hfx-stress/h2o.inp").read()
i = open(Q + "regtest-ps-implicit-1-1/Ar_periodic.inp").read(); j = open(Q + "regtest-ps-implicit-1-3/Ar_mixed_planar.inp").read()
for n, t in (("hfxstress", h), ("implicit", i), ("implicit_regions", j)):
    v = [float(k) for k in re.search(r"&CELL\s+ABC (\S+) (\S+) (\S+)", t).groups()]
    variants(n, t, diag(*v), {"pos": (1, 1, 1), "neg_abc": (-1, -1, -1), "neg_c": (1, 1, -1)})
# finite-difference gradients: implicit Poisson solver with a density-dependent dielectric constant, and SCCS solvation
for n, p in (("implicit_dielectric", "regtest-ps-implicit-2-1/H2O_periodic.inp"), ("sccs_cd5", "regtest-sccs-1/H2O_sccs_td_cd5_fg.inp")):
    t = open(Q + p).read(); v = [float(k) for k in re.search(r"&CELL\s+ABC (?:\[angstrom\] )?(\S+) +(\S+) +(\S+)", t).groups()]
    variants(n, t, diag(*v), {"pos": (1, 1, 1), "neg_abc": (-1, -1, -1), "neg_c": (1, 1, -1)})
