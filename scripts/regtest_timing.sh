#!/bin/bash
# Usage: regtest_timing.sh <runtime folder> <name>: directory regtest-nonortho, 2 ranks x 2 threads, then the new test ten times
D=<run_folder>
R=$D/$1; cd $D/source
source /etc/profile >/dev/null 2>&1; module load chem CP2K/2026.2-foss-2025b-cpu >/dev/null 2>&1
export OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,sm OPENBLAS_NUM_THREADS=1 LD_LIBRARY_PATH=$R:<libint>/lib:$LD_LIBRARY_PATH
W=<build_folder>$2; mkdir -p $W
nice -n 10 python3 tests/do_regtest.py --maxtasks 12 --mpiranks 2 --ompthreads 2 --skip_unittests --cp2kdatadir $D/source/data --workbasedir $W --restrictdir QS/regtest-nonortho $R psmp > $D/nonortho_$2.log 2>&1
mkdir -p $D/ten_$2; cd $D/ten_$2
for i in 1 2 3 4 5 6 7 8 9 10; do s=$(date +%s.%N); OMP_NUM_THREADS=2 CP2K_DATA_DIR=$D/source/data nice -n 10 mpirun --bind-to none -n 2 $R/cp2k.psmp -i $D/source/tests/QS/regtest-nonortho/Si8_cell_vectors_negative_xy.inp -o run$i.out > /dev/null 2>&1; e=$(date +%s.%N); echo "run $i $(echo "$e - $s" | bc) s"; done > $D/ten_$2.log
echo TIMING_DONE >> $D/ten_$2.log
