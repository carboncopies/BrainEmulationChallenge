#!/bin/bash
# stdp_enc encode instances (std build). make|start|stop|status E1|E2|E3. E1 API 8200/NES 8202 cores 48-50; E2 8205/8207 cores 51-53; E3 8210/8212 cores 54-55 (total 8 cores)
H=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n; cmd=$1; k=$2; d=$H/stdp_enc/instances/$k
case $k in E1) P=8200; CPUS=48-50;; E2) P=8205; CPUS=51-53;; E3) P=8210; CPUS=54-55;; esac
B=/home/johnjose/BrainGenix/wt/nes-std-build/Binaries; src=$H/morph_tests2/instances/i0
case $cmd in
make) [ -d $d ] && { echo exists; exit 1; }
  mkdir -p $d/nes $d/api $d/out/Admonishing/Models
  for f in $B/*; do b=$(basename $f); [ "$b" = NES.yaml ] && continue; ln -s $f $d/nes/$b; done
  ln -s /home/johnjose/BrainGenix/wt/linefix-instance/api/BrainGenix-API $d/api/BrainGenix-API
  sed -e "s/^Network_NES_API_Port:.*/Network_NES_API_Port: $((P+2))/" -e "s#^Output_BasePath:.*#Output_BasePath: $d/out#" $src/nes/NES.yaml > $d/nes/NES.yaml
  sed -e "s/^Port=8200/Port=$P/" -e "s/^Port=8201/Port=$((P+1))/" -e "s/^Port=8202/Port=$((P+2))/" -e "s/^Port=8203/Port=$((P+3))/" -e "s/^Port=8204/Port=$((P+4))/" $src/api/API.cfg > $d/api/API.cfg
  ln -s $H/overnight/grow/farm/ovg3/i0/out/Admonishing/Models/ovg3-V2T140-0000 $d/out/Admonishing/Models/
  ln -s $H/overnight/grow/farm/ovg1/i0/out/Admonishing/Models/ovg1-G300W_D013-0000 $d/out/Admonishing/Models/
  cp -a $H/math_tests/instances/j0/Source $d/; echo made $d;;
start) for p in $P $((P+1)) $((P+2)) $((P+3)) $((P+4)); do ss -ltn | grep -q ":$p " && { echo "port $p busy"; exit 1; }; done
  ( cd $d/nes && source /home/johnjose/BrainGenix/BrainGenix-NES/venv/bin/activate && setsid nohup taskset -c $CPUS ./BrainGenix-NES >> $d/nes.log 2>&1 & ); sleep 8
  ( cd $d/api && setsid nohup ./BrainGenix-API >> $d/api.log 2>&1 & ); sleep 5
  ss -ltnp | grep ":$((P+2)) " | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2 > $d/nes.pid; ss -ltnp | grep "127.0.0.1:$P " | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2 > $d/api.pid
  echo "$k NES $(cat $d/nes.pid) API $(cat $d/api.pid)";;
stop) for f in api nes; do p=$(cat $d/$f.pid 2>/dev/null); [ -n "$p" ] && [ "$(readlink /proc/$p/cwd)" = "$d/$f" ] && kill $p && echo "stopped $k $f $p"; done;;
status) for f in nes api; do p=$(cat $d/$f.pid 2>/dev/null); echo "$k $f $p rss_kB $(awk '/VmRSS/{print $2}' /proc/$p/status 2>/dev/null)"; done;;
esac
