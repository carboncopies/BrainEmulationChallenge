#!/bin/bash
# ND copy (2026-12-30, newdefaults arm): own instance on ports 8770-8774, cores 56-63, dir ND/inst. Never 8730-8744/40-55 (p8) or 8750-8764/32-39 (p4).
# Stack a4 (built 2026-12-29, NOT the default; copy of a3_stack/inst_a3.sh): NES master eef6f1819 (Netmorph 2bba628) and API master
# 7f0133a44, built by w3:p4 in wt/nes-master-a4 and wt/api-master-a4 (a4_stack/build_a4.sh). Ports 8760-8764 (API 8760, RPC callback 8761,
# NES 8762, EVM 8763, NG 8764), cores 32-39 (override with CPUS=). R1R uses 8730-8734/8740-8744 and cores 40-55; a3 uses 8750-8754: never those.
# Storage: NES.yaml is master's default with ONLY the port changed (per-user folders under /var/lib/BrainGenix/NES). make|start|stop|status
d=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/autoassoc_plan/ND/inst; cmd=$1; P=8770; CPUS=56-63
NB=/home/johnjose/BrainGenix/wt/nes-master-a4/Binaries; AB=/home/johnjose/BrainGenix/wt/api-master-a4/Binaries
case $cmd in
make) [ -d $d/nes ] && { echo exists; exit 1; }
  [ -x $NB/BrainGenix-NES ] && [ -x $AB/BrainGenix-API ] || { echo "a4 binaries not built yet (a4_stack/logs/build.log)"; exit 1; }
  mkdir -p $d/nes $d/api
  for f in $NB/*; do b=$(basename $f); [ "$b" = NES.yaml ] && continue; ln -s $f $d/nes/$b; done
  for f in $AB/*; do b=$(basename $f); [ "$b" = API.cfg ] && continue; ln -s $f $d/api/$b; done
  sed -e "s/^Network_NES_API_Port:.*/Network_NES_API_Port: $((P+2))/" $NB/NES.yaml > $d/nes/NES.yaml
  grep -q '^Output_BasePath: /var/lib/BrainGenix/NES$' $d/nes/NES.yaml || { echo "NES.yaml lacks the default Output_BasePath"; exit 1; }
  awk -v P=$P 'BEGIN{map["Network.Service"]=P; map["Network.RPCCallback"]=P+1; map["Network.NES"]=P+2; map["Network.EVM"]=P+3; map["Network.Neuroglancer"]=P+4}
    /^\[/{s=substr($0,2,length($0)-2)} /^Port=/{ if(s in map) $0="Port=" map[s] }
    s=="Network.Service" && /^Host=/{$0="Host=127.0.0.1"} /^Timeout_ms=/{$0="Timeout_ms=600000"} {print}' $AB/API.cfg > $d/api/API.cfg
  grep -n "Port=\|Host=\|Timeout_ms" $d/api/API.cfg; grep -E "Port|Output_BasePath" $d/nes/NES.yaml; echo made $d;;
start) for p in $P $((P+1)) $((P+2)) $((P+3)) $((P+4)); do ss -ltn | grep -q ":$p " && { echo "port $p busy"; exit 1; }; done
  ( cd $d/nes && setsid nohup nice -n 10 taskset -c $CPUS ./BrainGenix-NES >> $d/nes.log 2>&1 & ); sleep 8
  ( cd $d/api && setsid nohup ./BrainGenix-API >> $d/api.log 2>&1 & ); sleep 5
  ss -ltnp | grep ":$((P+2)) " | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2 > $d/nes.pid; ss -ltnp | grep ":$P " | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2 > $d/api.pid
  echo "NES $(cat $d/nes.pid) API $(cat $d/api.pid)";;
stop) for f in api nes; do p=$(cat $d/$f.pid 2>/dev/null); [ -n "$p" ] && [ "$(readlink /proc/$p/cwd)" = "$d/$f" ] && kill $p && echo "stopped $f $p"
    for i in $(seq 1 60); do [ -n "$p" ] && [ -d /proc/$p ] || break; [ $i = 30 ] && [ "$(readlink /proc/$p/cwd)" = "$d/$f" ] && kill -9 $p; sleep 1; done; done;;
status) for f in nes api; do p=$(cat $d/$f.pid 2>/dev/null); echo "$f $p cpu_s $(ps -o times= -p $p 2>/dev/null) rss_kB $(awk '/VmRSS/{print $2}' /proc/$p/status 2>/dev/null)"; done;;
esac
