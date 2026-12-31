#!/bin/bash
#SBATCH -J negcell_gpu_cp2k -p gpu_a40 -A <account> --qos=nhr_low_gpu_a40 -N 1 -n 8 -c 1 --gres=gpu:a40:1 -t 00:40:00
# Usage: gpu_cp2k.sbatch <runtime folder> <output folder>
cd <run_folder>
export LD_LIBRARY_PATH=/opt/software/pc2/EB-SW/software/CUDA/13.0.0/lib64:$LD_LIBRARY_PATH
bash scripts/run_all.sh $1 $2 2 regtest/Si8_neg_ab.inp regtest/Si8_pos.inp inputs/*.inp; echo CP2K_DONE
