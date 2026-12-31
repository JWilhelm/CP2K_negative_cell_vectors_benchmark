#!/bin/bash
#SBATCH -J negcell_gpu_time -p gpu_a40 -A <account> --qos=nhr_low_gpu_a40 -N 1 -n 4 -c 1 --gres=gpu:a40:1 -t 00:20:00
cd <run_folder>
export LD_LIBRARY_PATH=/opt/software/pc2/EB-SW/software/CUDA/13.0.0/lib64:$LD_LIBRARY_PATH
for b in before after; do bash scripts/run_all.sh runtime_${b}_cuda gpu_time_$b 1 inputs/*_positive.inp; done
bash scripts/run_all.sh runtime_after_cuda gpu_time_after 1 inputs/*_negative.inp; echo TIME_DONE
