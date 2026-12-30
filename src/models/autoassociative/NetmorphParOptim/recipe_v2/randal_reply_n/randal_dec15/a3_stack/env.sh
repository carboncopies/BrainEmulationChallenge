# NOT THE DEFAULT since 2026-12-30 (a4_stack/env.sh is). Source this file to run on a3 on purpose: it sets BGX_STACK=a3, so
# bgx_meta adds no metadata and netmorph_rules leaves recipes as they are (asis), exactly as a3 runs did before.
# Stack a3: the default for every netmorph/NES script from 2026-12-20 (John: "get the latest stack on everything").
# Source it:  . /home/johnjose/cos/netmorph_work/randal_dec15/a3_stack/env.sh
#   NES origin/master 8d24c16a3, API origin/master 8c0cd092c (builds of R1R arm B: wt/nes-master-r1r, wt/api-master-r1r),
#   PythonClient origin/main 55dd018 (installed in a3_stack/venv; source copy in a3_stack/src), realism tester BEC main dd5b9179
#   (tester tree last changed by fc5800cb) in wt/bec-rt-main-a3 (detached, read only).
# Each value can be overridden by setting it before sourcing. Back to a2: BGX_STACK_DIR=.../a2_stack, BGX_PYCLIENT=wt/pyclient-main-a2.
A3_STACK=/home/johnjose/cos/netmorph_work/randal_dec15/a3_stack
export BGX_STACK=${BGX_STACK:-a3}
export BGX_STACK_DIR=${BGX_STACK_DIR:-$A3_STACK}
export BGX_PY=${BGX_PY:-$A3_STACK/venv/bin/python}
export BGX_PYCLIENT=${BGX_PYCLIENT:-$A3_STACK/src/pyclient-55dd018}
export BGX_NES_BIN=${BGX_NES_BIN:-/home/johnjose/BrainGenix/wt/nes-master-r1r/Binaries}
export BGX_API_BIN=${BGX_API_BIN:-/home/johnjose/BrainGenix/wt/api-master-r1r/Binaries}
export BGX_INST=${BGX_INST:-$A3_STACK/inst_a3.sh}
export BGX_API_PORT=${BGX_API_PORT:-8750}
export REALISM_TESTER_DIR=${REALISM_TESTER_DIR:-/home/johnjose/BrainGenix/wt/bec-rt-main-a3/src/components/realism_tester}
unset BRAINGENIX_USER BRAINGENIX_PASSWORD   # login: the saved file of PythonClient/setup-credentials.sh only (johnjose); never printed
