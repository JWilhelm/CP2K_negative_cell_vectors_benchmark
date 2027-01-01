#!/bin/bash
#SBATCH -J gridctx_unit -p gpu_a40 -A project --qos=nhr_low_gpu_a40 -N 1 -n 4 -c 1 --gres=gpu:a40:1 -t 00:10:00
source /etc/profile >/dev/null 2>&1; module load toolchain foss/2025b >/dev/null 2>&1
export LD_LIBRARY_PATH=/opt/software/pc2/EB-SW/software/CUDA/13.0.0/lib64:$LD_LIBRARY_PATH OMP_NUM_THREADS=2
cd /scratch/project/112_grid_gpu_cell_vectors
for b in M G; do echo "=== $b"; grid_$b/src/grid/grid_unittest.x grid_$b 2>&1 | grep -vE "^ *-|^ *$" ; echo "exit ${PIPESTATUS[0]}"; done; echo DONE
