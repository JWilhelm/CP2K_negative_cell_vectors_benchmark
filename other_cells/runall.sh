#!/bin/bash
# runall.sh <binary dir> <tag> <njobs> <pattern>: every input of geo/ with 2 ranks x 1 thread
D=<path> R=$1
source /etc/profile >/dev/null 2>&1; module load chem CP2K/2026.2-foss-2025b-cpu >/dev/null 2>&1
export OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,sm OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 CP2K_DATA_DIR=$D/source/data LD_LIBRARY_PATH=$R:<path>
export R; mkdir -p $D/out_$2; cd $D/out_$2; export I=$D/geo
ls $I/*.inp | xargs -n1 basename | grep -E "$4" | sed 's/.inp$//' | xargs -P $3 -I{} bash -c 'mkdir -p {}; cd {}; [ -e $I/{}.cube ] && cp $I/{}.cube pot.cube; nice -n 10 timeout 900 mpirun --bind-to none -n $([[ {} == *_1rank ]] && echo 1 || echo 2) $R/cp2k.psmp -i $I/{}.inp -o out > err 2>&1'
echo ALL_DONE
