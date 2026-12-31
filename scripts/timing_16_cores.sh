#!/bin/bash
# K2PdF4 2x2 cell on 16 cores, three times before / after with positive and after with negative vectors, one after the other
source /etc/profile >/dev/null 2>&1; module load chem CP2K/2026.2-foss-2025b-cpu >/dev/null 2>&1
D=<run_folder>; mkdir -p $D/timing16; cd $D/timing16
L=<libint>/lib
export OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,sm OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 CP2K_DATA_DIR=$D/source/data; P=$LD_LIBRARY_PATH
for i in 1 2 3; do for v in before_positive after_positive after_negative; do b=${v%_*}; mkdir -p $v.dir; ( cd $v.dir; LD_LIBRARY_PATH=$D/runtime_$b:$L:$P nice -n 10 mpirun --bind-to none -n 16 $D/runtime_$b/cp2k.psmp -i $D/scaling/K2PdF4_2x2_${v#*_}.inp -o ../${v}_$i.out > ../${v}_$i.err 2>&1 ); done; done; echo TIMING_DONE
