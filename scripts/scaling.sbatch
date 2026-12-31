#!/bin/bash
# K2PdF4 monolayer: 2x2 cell on 1, 4, 16 cores (node 4) and 5x5 cell on 1 node (nodes 1-3) at the same time, then 5x5 on 4 nodes.
# Variants: positive vectors before and after the change, negative vectors after the change.
#SBATCH -J negcell_scaling -p normal -A <account> --qos=nhr_medium_normal -N 4 --exclusive --ntasks-per-node=24 --cpus-per-task=8 --no-requeue -t 01:00:00
source /etc/profile >/dev/null 2>&1; module load chem CP2K/2026.2-foss-2025b-cpu >/dev/null 2>&1
D=<run_folder>; cd $D; mkdir -p scaling_out; cd scaling_out
L=<libint>/lib
export CP2K_DATA_DIR=$D/source/data OPENBLAS_NUM_THREADS=1; P=$LD_LIBRARY_PATH
N=($(scontrol show hostnames $SLURM_JOB_NODELIST))
run() { # nodes, ranks, threads, node list, build, input, name
  mkdir -p $7.dir; ( cd $7.dir; export OMP_NUM_THREADS=$3 OMP_PLACES=cores OMP_PROC_BIND=close LD_LIBRARY_PATH=$D/runtime_$5:$L:$P
  srun -N $1 -n $2 -c $3 -w $4 --exact --mem-per-cpu=3800M --cpu-bind=cores $D/runtime_$5/cp2k.psmp -i $D/scaling/$6.inp -o ../$7.out > ../$7.err 2>&1 ); }
i=0
for v in "before positive" "after positive" "after negative"; do set -- $v
  run 1 24 8 ${N[$i]} $1 K2PdF4_5x5_$2 5x5_1node_$1_$2 &
  for c in 1 4 16; do run 1 $c 1 ${N[3]} $1 K2PdF4_2x2_$2 2x2_${c}cores_$1_$2 & done
  i=$((i+1))
done; wait
for v in "before positive" "after positive" "after negative"; do set -- $v; run 4 96 8 $(IFS=,; echo "${N[*]}") $1 K2PdF4_5x5_$2 5x5_4nodes_$1_$2; done
echo SCALING_DONE
