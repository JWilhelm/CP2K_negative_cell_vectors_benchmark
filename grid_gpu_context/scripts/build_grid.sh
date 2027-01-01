source /etc/profile; module load toolchain foss/2025b; C=/opt/software/pc2/EB-SW/software/CUDA/13.0.0; export CUDA_PATH=$C PATH=$C/bin:$PATH LIBRARY_PATH=$C/stubs/lib64:$LIBRARY_PATH
t=$1; cd grid_$t/src/grid; cp ../../../src_$t/src/grid/Makefile Makefile
sed -i 's/-arch sm_70/-arch sm_86/; s/-lblas/-lopenblas/; s/grid_gpu_task_list\.o/grid_gpu_context.o/; s/-lcublas -L/-lcublas -lstdc++ -L/' Makefile
nice make -j 2 > ../../make.log 2>&1; echo "make $t exit $?"; ls *.x
