#!/bin/bash
# Usage: run_all.sh <runtime folder> <output folder> <runs at the same time> <input files...>; 4 MPI ranks x 1 thread per run
R=$(realpath $1); O=$2; N=$3; shift 3
source /etc/profile >/dev/null 2>&1; module load chem CP2K/2026.2-foss-2025b-cpu >/dev/null 2>&1
LIBINT=/scratch/project/54_Claude/gw_p43_rpa_rirs_small_cell_full_kp/0000_build_otus_forces/libint_install/lib
export OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,sm OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 LD_LIBRARY_PATH=$R:$LIBINT:$LD_LIBRARY_PATH
export CP2K_DATA_DIR=/scratch/project/112_grid_gpu_cell_vectors/src_G/data R O
mkdir -p $O; O=$(realpath $O)
printf '%s\n' "$@" | xargs -P $N -I{} bash -c 'f=$(realpath {}); n=$(basename $f .inp); mkdir -p $O/$n && cd $O/$n && nice -n 10 mpirun --bind-to none -n 4 $R/cp2k.psmp -i $f -o ../$n.out > ../$n.err 2>&1; echo $n $?'
echo ALL_DONE
