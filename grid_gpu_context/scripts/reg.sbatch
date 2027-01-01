#!/bin/bash
#SBATCH -J gridctx_reg -p gpu_a40 -A project --qos=nhr_low_gpu_a40 -N 1 -c 1 --gres=gpu:a40:1 -n 16 -t 00:40:00
# usage: reg.sbatch G|R|RG
R=/scratch/project/112_grid_gpu_cell_vectors/runtime_gridctx_$1; cd /scratch/project/112_grid_gpu_cell_vectors/src_$1
source /etc/profile >/dev/null 2>&1; module load chem CP2K/2026.2-foss-2025b-cpu >/dev/null 2>&1
export OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,sm OPENBLAS_NUM_THREADS=1 LD_LIBRARY_PATH=$R:/opt/software/pc2/EB-SW/software/CUDA/13.0.0/lib64:/scratch/project/54_Claude/gw_p43_rpa_rirs_small_cell_full_kp/0000_build_otus_forces/libint_install/lib:$LD_LIBRARY_PATH
W=/tmp/reg_$1; mkdir -p $W
python3 tests/do_regtest.py --maxtasks 16 --mpiranks 2 --ompthreads 1 --skip_unittests --cp2kdatadir /scratch/project/112_grid_gpu_cell_vectors/src_G/data --workbasedir $W --restrictdir QS/regtest-nonortho --restrictdir QS/regtest-gpw-4 --restrictdir QS/regtest-slab --restrictdir QS/regtest-corr_dipm --restrictdir QS/regtest-gapw-1 --restrictdir QS/regtest-gpw-1 $R psmp > /scratch/project/112_grid_gpu_cell_vectors/reg_$1.log 2>&1
echo REG_DONE >> /scratch/project/112_grid_gpu_cell_vectors/reg_$1.log
