#!/bin/bash
# K2PdF4 2x2 cell on 1 and 4 cores (all variants at the same time), then on 16 cores (one after the other), login node
source /etc/profile >/dev/null 2>&1; module load chem CP2K/2026.2-foss-2025b-cpu >/dev/null 2>&1
D=<run_folder>; mkdir -p $D/scaling_login; cd $D/scaling_login
L=<libint>/lib
export OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,sm OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 CP2K_DATA_DIR=$D/source/data; P=$LD_LIBRARY_PATH
run() { n=2x2_$1cores_$2_$3; mkdir -p $n.dir; ( cd $n.dir; LD_LIBRARY_PATH=$D/runtime_$2:$L:$P nice -n 10 mpirun --bind-to none -n $1 $D/runtime_$2/cp2k.psmp -i $D/scaling/K2PdF4_2x2_$3.inp -o ../$n.out > ../$n.err 2>&1 ); }
for c in 1 4; do run $c before positive & run $c after positive & run $c after negative & done; wait
run 16 before positive; run 16 after positive; run 16 after negative; echo SCALING_DONE
