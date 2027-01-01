"""Three water molecules, O atoms on grid planes and on the borders of the parts of the distributed grid."""
import itertools, os
os.makedirs("dist", exist_ok=True)
xyz=[]
for o in ((0,0,0),(6,0,0),(3,4,0)):
    xyz+= [("O",o),("H",(o[0]+0.757,o[1]+0.586,o[2])),("H",(o[0]-0.757,o[1]+0.586,o[2]))]
for m,s,g in itertools.product(("gpw","lri"),("pos","negx","negxyz"),("repl","dist","halo")):
    sg={"pos":(1,1,1),"negx":(-1,1,1),"negxyz":(-1,-1,-1)}[s]; A=(12.0,8.0,8.0)
    rs="" if g=="repl" else "&RS_GRID\n DISTRIBUTION_TYPE DISTRIBUTED\n DISTRIBUTION_LAYOUT 4 1 1\n MAX_DISTRIBUTED_LEVEL 5\n"+(" HALO_REDUCTION_FACTOR 0.4\n" if g=="halo" else "")+"&END RS_GRID\n"
    if g=="repl": rs="&RS_GRID\n DISTRIBUTION_TYPE REPLICATED\n&END RS_GRID\n"
    bas="BASIS_SET ORB SZV-MOLOPT-GTH\nBASIS_SET LRI_AUX LRI_SZV-GTH" if m=="lri" else "BASIS_SET ORB DZVP-MOLOPT-SR-GTH"
    open(f"dist/{m}_{g}_{s}.inp","w").write(f"""&GLOBAL
PRINT_LEVEL MEDIUM
PROJECT {m}_{g}_{s}
RUN_TYPE ENERGY_FORCE
&END GLOBAL
&FORCE_EVAL
METHOD Quickstep
STRESS_TENSOR ANALYTICAL
&PRINT
&FORCES ON
&END FORCES
&STRESS_TENSOR ON
&END STRESS_TENSOR
&END PRINT
&DFT
BASIS_SET_FILE_NAME {"BASIS_LRI" if m=="lri" else "BASIS_MOLOPT"}
POTENTIAL_FILE_NAME POTENTIAL
&MGRID
CUTOFF 300
REL_CUTOFF 40
{rs}&END MGRID
&QS
METHOD {"LRIGPW" if m=="lri" else "GPW"}
EPS_DEFAULT 1.0E-12
&END QS
&SCF
EPS_SCF 1.0E-8
MAX_SCF 60
SCF_GUESS ATOMIC
&DIAGONALIZATION
&END DIAGONALIZATION
&PRINT
&RESTART OFF
&END RESTART
&END PRINT
&END SCF
&XC
&XC_FUNCTIONAL PBE
&END XC_FUNCTIONAL
&END XC
&END DFT
&SUBSYS
&CELL
A {sg[0]*A[0]} 0 0
B 0 {sg[1]*A[1]} 0
C 0 0 {sg[2]*A[2]}
&END CELL
&COORD
"""+"\n".join(f"{e} {p[0]} {p[1]} {p[2]}" for e,p in xyz)+f"""
&END COORD
&KIND H
{bas}
POTENTIAL GTH-PBE-q1
&END KIND
&KIND O
{bas}
POTENTIAL GTH-PBE-q6
&END KIND
&END SUBSYS
&END FORCE_EVAL
""")
