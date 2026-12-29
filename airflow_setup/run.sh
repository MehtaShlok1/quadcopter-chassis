#!/bin/bash
# run.sh rev U tilt level base iters
cd "$(dirname "$0")"; export MAMBA_ROOT_PREFIX=${MAMBA_ROOT:-$HOME/mm};  N=$(python3 setup.py $1 $2 $3 $4 $5 | tee /dev/stderr | awk 'END{print $1}'); cd $N
sed -i "s/endTime 500/endTime $6/;s/writeInterval 500/writeInterval $6/" system/controlDict
eval "$(micromamba shell hook -s bash)"; micromamba activate of; export LD_LIBRARY_PATH=${MAMBA_ROOT:-$HOME/mm}/envs/of/lib/mpich-3.3:$LD_LIBRARY_PATH
export OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1
blockMesh > l.block 2>&1 && decomposePar -force > l.dec 2>&1 && mpirun -np 2 snappyHexMesh -parallel -overwrite > l.snap 2>&1
for p in processor0 processor1; do cp -r 0.orig $p/0; done
mpirun -np 2 checkMesh -parallel > l.check 2>&1; grep -E "cells:|Failed|Mesh OK|non-ortho|skewness" l.check
rm -rf processor*/0; cp -r 0.orig 0; 
mpirun -np 2 renumberMesh -parallel -overwrite -constant > l.ren 2>&1
for p in 0 1; do cp -r 0.orig processor$p/0; done
mpirun -np 2 potentialFoam -parallel > l.pot 2>&1
mpirun -np 2 simpleFoam -parallel > l.sim 2>&1
grep -A6 FATAL l.pot l.sim | head; grep ExecutionTime l.sim | tail -1
