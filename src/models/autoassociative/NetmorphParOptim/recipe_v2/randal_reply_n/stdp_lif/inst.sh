#!/bin/bash
# stdp_lif own NES instance (nes-linefix build). make|start|stop|status|rss. Ports API 8600, RPC 8601, NES 8602 (+8603/8604).
# Models: originals symlinked read-only from linefix-instance; patched copies written only into this instance's out dir.
H=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n; d=$H/stdp_lif/instance; P=8600
B=/home/johnjose/BrainGenix/wt/nes-linefix/Binaries; src=$H/morph_tests2/instances/i0
case $1 in
make) [ -d $d ] && { echo exists; exit 1; }
  mkdir -p $d/nes $d/api $d/out/Admonishing/Models
  for f in $B/*; do b=$(basename $f); [ "$b" = NES.yaml ] && continue; ln -s $f $d/nes/$b; done
  ln -s /home/johnjose/BrainGenix/wt/linefix-instance/api/BrainGenix-API $d/api/BrainGenix-API
  sed -e "s/^Network_NES_API_Port:.*/Network_NES_API_Port: $((P+2))/" -e "s#^Output_BasePath:.*#Output_BasePath: $d/out#" $src/nes/NES.yaml > $d/nes/NES.yaml
  sed -e "s/^Port=8200/Port=$P/" -e "s/^Port=8201/Port=$((P+1))/" -e "s/^Port=8202/Port=$((P+2))/" -e "s/^Port=8203/Port=$((P+3))/" -e "s/^Port=8204/Port=$((P+4))/" $src/api/API.cfg > $d/api/API.cfg
  for m in v2-hdi-V1n20_s66666_p0d0175_i0d030000 v2-hdi-V1n20_s77777_p0d0175_i0d030000; do ln -s /home/johnjose/BrainGenix/wt/linefix-instance/out/Admonishing/Models/$m $d/out/Admonishing/Models/; done
  cp -a $H/math_tests/instances/j0/Source $d/; echo made $d;;
start) for p in $P $((P+1)) $((P+2)); do ss -ltn | grep -q ":$p " && { echo "port $p busy"; exit 1; }; done
  ( cd $d/nes && source /home/johnjose/BrainGenix/BrainGenix-NES/venv/bin/activate && setsid nohup ./BrainGenix-NES >> $d/nes.log 2>&1 & ); sleep 8
  ( cd $d/api && setsid nohup ./BrainGenix-API >> $d/api.log 2>&1 & ); sleep 5
  ss -ltnp | grep ":$((P+2)) " | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2 > $d/nes.pid; ss -ltnp | grep "127.0.0.1:$P " | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2 > $d/api.pid
  echo "NES $(cat $d/nes.pid) API $(cat $d/api.pid)";;
stop) for f in api nes; do p=$(cat $d/$f.pid 2>/dev/null); [ -n "$p" ] && [ "$(readlink /proc/$p/cwd)" = "$d/$f" ] && kill $p && echo "stopped $f $p"; done;;
status) for f in nes api; do p=$(cat $d/$f.pid 2>/dev/null); echo "$f $p rss_kB $(awk '/VmRSS/{print $2}' /proc/$p/status 2>/dev/null) cwd $(readlink /proc/$p/cwd)"; done;;
rss) awk '/VmRSS/{print $2}' /proc/$(cat $d/nes.pid)/status;;
esac
