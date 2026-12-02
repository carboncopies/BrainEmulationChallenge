#!/bin/bash
# make_inst.sh K (inhib_c) : instance k<K> of the STD build (ports 8400+10K .. +4; own out dir; models symlinked read-only from the linefix instance)
H=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n; k=$1; d=$H/inhib_c/instances/k$k; P=$((9400+10*k)); src=$H/morph_tests2/instances/i0
B=/home/johnjose/BrainGenix/wt/nes-std-build/Binaries
[ -d $d ] && { echo exists; exit 1; }
mkdir -p $d/nes $d/api $d/out/Admonishing/Models
for f in $B/*; do b=$(basename $f); [ "$b" = NES.yaml ] && continue; ln -s $f $d/nes/$b; done
ln -s /home/johnjose/BrainGenix/wt/linefix-instance/api/BrainGenix-API $d/api/BrainGenix-API
sed -e "s/^Network_NES_API_Port:.*/Network_NES_API_Port: $((P+2))/" -e "s#^Output_BasePath:.*#Output_BasePath: $d/out#" $src/nes/NES.yaml > $d/nes/NES.yaml
sed -e "s/^Port=8200/Port=$P/" -e "s/^Port=8201/Port=$((P+1))/" -e "s/^Port=8202/Port=$((P+2))/" -e "s/^Port=8203/Port=$((P+3))/" -e "s/^Port=8204/Port=$((P+4))/" $src/api/API.cfg > $d/api/API.cfg
for m in v2-hdi-V1n20_s66666_p0d0175_i0d030000 v2-hdi-V1n20_s33333_p0d0175_i0d030000 v2-hdi-V1n20_s77777_p0d0175_i0d030000; do ln -s /home/johnjose/BrainGenix/wt/linefix-instance/out/Admonishing/Models/$m $d/out/Admonishing/Models/; done
cp -a $H/math_tests/instances/j0/Source $d/   # users.json
echo made $d ports $P; grep -n Port $d/api/API.cfg | tr '\n' ' '; echo; cat $d/nes/NES.yaml
