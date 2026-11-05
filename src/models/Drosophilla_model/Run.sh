#!/bin/bash

# Drosophilla_model - Run Script
# Local front-end to NES API server options.
#
# This model currently implements only the reservoir-generation stage
# (drosophila_resevoir.py). There are no connectome-tuning or
# data-acquisition scripts in this directory yet, so the Neuroglancer,
# segmentation and mesh options used by other models do not apply.

# Local front-end to remote API server options
Rhost="pve.braingenix.org"
Rport="8000"

# Default values
modelfile="nesvbp-mushroombody"
modelname="mushroombody"
growdays=""
NumPN="50"
NumKC="200"
NumMBON="34"
expsdb="./ExpsDB.json"
doobj=""
doblend=""
beveldepth="0.1"
dt="1.0"
stdp=""
pnkc_target=""
kcmbon_target=""
host=""
port=""

# Function to display usage
usage() {
    echo "Usage: $0 [-R] [-H host] [-P port] [-f modelfile] [-m modelname]"
    echo "          [-g growdays] [-N NumPN] [-K NumKC] [-B NumMBON] [-e ExpsDB]"
    echo "          [-o] [-l] [-d beveldepth] [-t Dt] [-T] [-c PNKCtarget]"
    echo "          [-C KCMBONtarget] [-h]"
    echo "  -R  running locally to remote API server at $Rhost:$Rport"
    echo "  -H  Specify alternative API server host address"
    echo "  -P  Specify alternative API server port number"
    echo "  -f  model file name (default nesvbp-mushroombody)"
    echo "  -m  model name (default mushroombody; saved as \$USER-<modelname>)"
    echo "  -g  number of days for Netmorph growth (omit to use the value"
    echo "      already in the model file, currently 21)"
    echo "  -N  number of PN (input) cells (default 50)"
    echo "  -K  number of KC (expansion) cells (default 200)"
    echo "  -B  number of MBON (output) cells (default 34)"
    echo "  -e  path to experiments database JSON file (default ./ExpsDB.json)"
    echo "  -o  Netmorph should produce OBJ output"
    echo "  -l  Netmorph should produce Blender output (implies -o)"
    echo "  -d  Blender neurite bevel depth (default 0.1)"
    echo "  -t  simulation step size in ms (default 1.0)"
    echo "  -T  enable STDP"
    echo "  -c  PN->KC usable-connection g_sum_peak target (optional;"
    echo "      no default on purpose -- see drosophila_resevoir.py)"
    echo "  -C  KC->MBON usable-connection g_sum_peak target (optional)"
    echo "  -h  display this help"
    echo ""
    echo "Note: only reservoir generation is implemented for this model."
    echo ""
    echo "Examples:"
    echo ""
    echo "  ./Run.sh -H localhost -P 8000"
    echo "  Grows the mushroom-body reservoir and saves the model via the API"
    echo "  server at localhost:8000."
    echo ""
    echo "  ./Run.sh -R"
    echo "  As above, but uses the remote API server at $Rhost:$Rport."
    echo ""
    echo "  ./Run.sh -H localhost -P 8000 -K 2000"
    echo "  As above, but grows 2000 Kenyon cells instead of the default 200."
    echo ""
    echo "  ./Run.sh -H localhost -P 8000 -m my-mushroombody"
    echo "  Saves the model as \$USER-my-mushroombody."

    exit 1
}

# Parse command line arguments
while getopts "RH:P:f:m:g:N:K:B:e:old:t:Tc:C:h" opt; do
  case ${opt} in
    R )
      host="-Host $Rhost"
      port="-Port $Rport"
      ;;
    H )
      host="-Host $OPTARG"
      ;;
    P )
      port="-Port $OPTARG"
      ;;
    f )
      modelfile=$OPTARG
      ;;
    m )
      modelname=$OPTARG
      ;;
    g )
      growdays=$OPTARG
      ;;
    N )
      NumPN=$OPTARG
      ;;
    K )
      NumKC=$OPTARG
      ;;
    B )
      NumMBON=$OPTARG
      ;;
    e )
      expsdb=$OPTARG
      ;;
    o )
      doobj="-DoOBJ"
      ;;
    l )
      doobj="-DoOBJ"
      doblend="-DoBlend"
      ;;
    d )
      beveldepth=$OPTARG
      ;;
    t )
      dt=$OPTARG
      ;;
    T )
      stdp="-STDP"
      ;;
    c )
      pnkc_target=$OPTARG
      ;;
    C )
      kcmbon_target=$OPTARG
      ;;
    h )
      usage
      ;;
    \? )
      echo "Invalid option: -$OPTARG" 1>&2
      usage
      ;;
    : )
      echo "Invalid option: -$OPTARG requires an argument" 1>&2
      usage
      ;;
  esac
done
shift $((OPTIND -1))

# Prefix the model name with the user name, as in the other model Run.sh
# scripts, so that models from different users do not collide on a shared
# NES server.
modelname="$USER-$modelname"

if [ "$growdays" != "" ]; then
  growdays_arg="-growdays $growdays"
else
  growdays_arg=""
fi

if [ "$pnkc_target" != "" ]; then
  pnkc_arg="-PNKCGPeakSumTarget $pnkc_target"
else
  pnkc_arg=""
fi

if [ "$kcmbon_target" != "" ]; then
  kcmbon_arg="-KCMBONGPeakSumTarget $kcmbon_target"
else
  kcmbon_arg=""
fi

echo "Using:"
echo "  modelfile   : $modelfile"
echo "  modelname   : $modelname"
echo "  growdays    : ${growdays:-from model file}"
echo "  NumPN       : $NumPN"
echo "  NumKC       : $NumKC"
echo "  NumMBON     : $NumMBON"
echo "  ExpsDB      : $expsdb"
echo "  DoOBJ       : ${doobj:-no}"
echo "  DoBlend     : ${doblend:-no}"
echo "  beveldepth  : $beveldepth"
echo "  Dt          : $dt"
echo "  STDP        : ${stdp:-disabled}"
echo "  PNKCtarget  : ${pnkc_target:-skipped}"
echo "  KCMBONtarget: ${kcmbon_target:-skipped}"
echo "  host        : ${host:-localhost}"
echo "  port        : ${port:-8000}"

# Use Netmorph to build the mushroom-body reservoir
./drosophila_resevoir.py $host $port \
    -modelfile "$modelfile" \
    -modelname "$modelname" \
    -NumPN "$NumPN" \
    -NumKC "$NumKC" \
    -NumMBON "$NumMBON" \
    -ExpsDB "$expsdb" \
    -BevelDepth "$beveldepth" \
    -Dt "$dt" \
    $growdays_arg $doobj $doblend $stdp $pnkc_arg $kcmbon_arg
