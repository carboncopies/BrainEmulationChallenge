#!/bin/bash
# Atlas c03 Barlow-Levick NES+API instance: stock BrainGenix-NES master build (dee7ee406), API 8660 / NES 8662, cores 52-55. make|start|stop|status
# Pattern copied from c01_xor/inst_x.sh and calib_g/plateau/inst_p.sh. Never touches rkoene's NES/API (8000/8001).
H=/home/johnjose/cos/netmorph_work/atlas_circuits/c03_barlow_levick; cmd=$1; d=$H/inst; P=8660; CPUS=52-55
B=/home/johnjose/BrainGenix/BrainGenix-NES/Binaries; src=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/morph_tests2/instances/i0
case $cmd in
make) [ -d $d/nes ] && { echo exists; exit 1; }
  mkdir -p $d/nes $d/api $d/out/Admonishing/Models
  for f in $B/*; do b=$(basename $f); [ "$b" = NES.yaml ] && continue; ln -s $f $d/nes/$b; done
  ln -s /home/johnjose/BrainGenix/wt/linefix-instance/api/BrainGenix-API $d/api/BrainGenix-API
  sed -e "s/^Network_NES_API_Port:.*/Network_NES_API_Port: $((P+2))/" -e "s#^Output_BasePath:.*#Output_BasePath: $d/out#" $src/nes/NES.yaml > $d/nes/NES.yaml
  sed -e "s/^Port=8200/Port=$P/" -e "s/^Port=8201/Port=$((P+1))/" -e "s/^Port=8202/Port=$((P+2))/" -e "s/^Port=8203/Port=$((P+3))/" -e "s/^Port=8204/Port=$((P+4))/" -e "s/^Timeout_ms=.*/Timeout_ms=600000/" $src/api/API.cfg > $d/api/API.cfg
  cp -a /home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/math_tests/instances/j0/Source $d/; grep -n "Port=\|Timeout_ms" $d/api/API.cfg; grep Port $d/nes/NES.yaml; echo made $d;;
start) for p in $P $((P+1)) $((P+2)) $((P+3)) $((P+4)); do ss -ltn | grep -q ":$p " && { echo "port $p busy"; exit 1; }; done
  ( cd $d/nes && source /home/johnjose/BrainGenix/BrainGenix-NES/venv/bin/activate && setsid nohup nice -n 10 taskset -c $CPUS ./BrainGenix-NES >> $d/nes.log 2>&1 & ); sleep 8
  ( cd $d/api && setsid nohup ./BrainGenix-API >> $d/api.log 2>&1 & ); sleep 5
  ss -ltnp | grep ":$((P+2)) " | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2 > $d/nes.pid; ss -ltnp | grep "127.0.0.1:$P " | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2 > $d/api.pid
  echo "NES $(cat $d/nes.pid) API $(cat $d/api.pid)";;
stop) for f in api nes; do p=$(cat $d/$f.pid 2>/dev/null); [ -n "$p" ] && [ "$(readlink /proc/$p/cwd)" = "$d/$f" ] && kill $p && echo "stopped $f $p"; done;;
status) for f in nes api; do p=$(cat $d/$f.pid 2>/dev/null); echo "$f $p cpu_s $(ps -o times= -p $p 2>/dev/null) rss_kB $(awk '/VmRSS/{print $2}' /proc/$p/status 2>/dev/null)"; done;;
esac
