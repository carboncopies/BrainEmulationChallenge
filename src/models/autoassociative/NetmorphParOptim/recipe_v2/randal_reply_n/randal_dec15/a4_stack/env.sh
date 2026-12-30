# Stack a4 (NES eef6f1819 / Netmorph 2bba628, API 7f0133a44, PythonClient 1989c65, BEC 0a70345c). NOT the default (a3_stack/env.sh is);
# source this explicitly to run on a4. Every value can be overridden by the caller.
A4=/home/johnjose/cos/netmorph_work/randal_dec15/a4_stack
export BGX_STACK=${BGX_STACK:-a4} BGX_STACK_DIR=${BGX_STACK_DIR:-$A4}
export BGX_PY=${BGX_PY:-$A4/venv/bin/python} BGX_PYCLIENT=${BGX_PYCLIENT:-$A4/src/pyclient-1989c65}
export BGX_NES_BIN=${BGX_NES_BIN:-/home/johnjose/BrainGenix/wt/nes-master-a4/Binaries} BGX_API_BIN=${BGX_API_BIN:-/home/johnjose/BrainGenix/wt/api-master-a4/Binaries}
export BGX_INST=${BGX_INST:-$A4/inst_a4.sh} BGX_API_PORT=${BGX_API_PORT:-8760}
export REALISM_TESTER_DIR=${REALISM_TESTER_DIR:-/home/johnjose/BrainGenix/wt/bec-main-a4/src/components/realism_tester}
unset BRAINGENIX_USER BRAINGENIX_PASSWORD
