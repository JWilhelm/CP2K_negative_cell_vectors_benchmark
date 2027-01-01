#!/bin/bash
#SBATCH -J gridctx_cp2k -p gpu_a40 -A project --qos=nhr_low_gpu_a40 -N 1 -c 1 --gres=gpu:a40:1 -n 8 -t 00:40:00
# usage: cp2k.sbatch G|R|RG
cd /scratch/project/112_grid_gpu_cell_vectors; export LD_LIBRARY_PATH=/opt/software/pc2/EB-SW/software/CUDA/13.0.0/lib64:$LD_LIBRARY_PATH
bash run_all.sh runtime_gridctx_$1 out_$1 1 inputs/*.inp; echo DONE
