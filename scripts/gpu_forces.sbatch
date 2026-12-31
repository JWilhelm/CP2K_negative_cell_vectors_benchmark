#!/bin/bash
#SBATCH -J negcell_gpu_force -p gpu_a40 -A <account> --qos=nhr_low_gpu_a40 -N 1 -n 4 -c 1 --gres=gpu:a40:1 -t 00:15:00
cd <run_folder>
export LD_LIBRARY_PATH=/opt/software/pc2/EB-SW/software/CUDA/13.0.0/lib64:$LD_LIBRARY_PATH
bash scripts/run_all.sh runtime_after_cuda gpu_forces 1 more_checks/gapwforce_*.inp; echo FORCE_DONE
