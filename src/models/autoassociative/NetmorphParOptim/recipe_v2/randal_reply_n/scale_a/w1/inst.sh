#!/bin/bash
# scale_a own NES instance (nes-linefix build). make|start|stop|status. Ports API 8800, RPC 8801, NES 8802. taskset to cores in $CORES.
H=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n; d=$H/scale_a/w1/instance; P=8800; CORES=${CORES:-2,3,4,6,8,10,11,12}
B=/home/johnjose/BrainGenix/wt/nes-linefix/Binaries; src=$H/morph_tests2/instances/i0; F=$H/e2e/farm/e2e
case $1 in
make) [ -d $d ] && { echo exists; exit 1; }
  mkdir -p $d/nes $d/api $d/out/Admonishing/Models
  for f in $B/*; do b=$(basename $f); [ "$b" = NES.yaml ] && continue; ln -s $f $d/nes/$b; done
  ln -s /home/johnjose/BrainGenix/wt/linefix-instance/api/BrainGenix-API $d/api/BrainGenix-API
  sed -e "s/^Network_NES_API_Port:.*/Network_NES_API_Port: $((P+2))/" -e "s#^Output_BasePath:.*#Output_BasePath: $d/out#" $src/nes/NES.yaml > $d/nes/NES.yaml
  sed -e "s/^Port=8200/Port=$P/" -e "s/^Port=8201/Port=$((P+1))/" -e "s/^Port=8202/Port=$((P+2))/" -e "s/^Port=8203/Port=$((P+3))/" -e "s/^Port=8204/Port=$((P+4))/" $src/api/API.cfg > $d/api/API.cfg
  for m in $F/i*/out/Admonishing/Models/e2e-*; do ln -s $m $d/out/Admonishing/Models/; done
  cp -a $H/math_tests/instances/j0/Source $d/; echo made $d;;
start) for p in $P $((P+1)) $((P+2)); do ss -ltn | grep -q ":$p " && { echo "port $p busy"; exit 1; }; done
  ( cd $d/nes && source /home/johnjose/BrainGenix/BrainGenix-NES/venv/bin/activate && setsid nohup taskset -c $CORES ./BrainGenix-NES >> $d/nes.log 2>&1 & ); sleep 8
  ( cd $d/api && setsid nohup taskset -c $CORES ./BrainGenix-API >> $d/api.log 2>&1 & ); sleep 5
  ss -ltnp | grep ":$((P+2)) " | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2 > $d/nes.pid; ss -ltnp | grep "127.0.0.1:$P " | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2 > $d/api.pid
  echo "NES $(cat $d/nes.pid) API $(cat $d/api.pid)";;
stop) for f in api nes; do p=$(cat $d/$f.pid 2>/dev/null); [ -n "$p" ] && [ "$(readlink /proc/$p/cwd)" = "$d/$f" ] && kill $p && echo "stopped $f $p"; done;;
status) for f in nes api; do p=$(cat $d/$f.pid 2>/dev/null); echo "$f $p rss_kB $(awk '/VmRSS/{print $2}' /proc/$p/status 2>/dev/null) cwd $(readlink /proc/$p/cwd)"; done;;
esac
