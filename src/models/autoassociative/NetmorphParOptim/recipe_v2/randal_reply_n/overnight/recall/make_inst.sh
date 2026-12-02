#!/bin/bash
# make_inst.sh K : W2 instance k<K> of the std build (api 9400+10K, nes +2; cores 48+4K..51+4K; models symlinked read-only)
H=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n; k=$1; d=$H/overnight/recall/instances/k$k; case $k in 3) P=9405;; 4) P=9415;; 5) P=9425;; *) P=$((9400+10*k));; esac; src=$H/morph_tests2/instances/i0
B=/home/johnjose/BrainGenix/wt/nes-std-build/Binaries
[ -d $d ] && { echo exists; exit 1; }
mkdir -p $d/nes $d/api $d/out/Admonishing/Models
for f in $B/*; do b=$(basename $f); [ "$b" = NES.yaml ] && continue; ln -s $f $d/nes/$b; done
ln -s /home/johnjose/BrainGenix/wt/linefix-instance/api/BrainGenix-API $d/api/BrainGenix-API
sed -e "s/^Network_NES_API_Port:.*/Network_NES_API_Port: $((P+2))/" -e "s#^Output_BasePath:.*#Output_BasePath: $d/out#" $src/nes/NES.yaml > $d/nes/NES.yaml
sed -e "s/^Port=8200/Port=$P/" -e "s/^Port=8201/Port=$((P+1))/" -e "s/^Port=8202/Port=$((P+2))/" -e "s/^Port=8203/Port=$((P+3))/" -e "s/^Port=8204/Port=$((P+4))/" $src/api/API.cfg > $d/api/API.cfg
for m in $H/scale_a/farm/k40/i1/out/Admonishing/Models/* $H/overnight/grow/farm/ovg1/i0/out/Admonishing/Models/ovg1-G300W_D013-0000 $H/overnight/grow/farm/ovg3/i0/out/Admonishing/Models/ovg3-V2T140-0000; do ln -s $m $d/out/Admonishing/Models/; done
cp -a $H/math_tests/instances/j0/Source $d/
echo made $d ports $P; grep -n Port $d/api/API.cfg | tr '\n' ' '; echo
