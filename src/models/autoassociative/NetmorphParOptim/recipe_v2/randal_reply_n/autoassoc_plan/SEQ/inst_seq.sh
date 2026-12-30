#!/bin/bash
# SEQ copy of R1A4/inst_r1a4.sh (only d= changed); R1A4 copy of R2/inst_r2.sh (only d=, P=, CPUS= changed), itself an R1 copy of a2_stack/inst_a2.sh (ports 8730-8734, cores 40-47). A2/A3 new-stack NES+API instance: NES master ba758ff6a (with delay-units fix 73e61cfa8) and API master 8c0cd092c,
# built in wt/nes-master-a2 and wt/api-master-a2. Ports 8720-8724 (API 8720, RPC callback 8721, NES 8722, EVM 8723, NG 8724), cores 32-39 (override with CPUS=).
# Storage: NES.yaml is master's default with ONLY the port changed, so Output_BasePath stays /var/lib/BrainGenix/NES
# (per-user folders). Auth: the API uses the shared /etc/BrainGenix/API users. make|start|stop|status
# Never touches the c08/c12 instances, BrainGenix-NES/, wt/linefix-instance or rkoene's NES/API.
d=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/autoassoc_plan/SEQ/inst; cmd=$1; P=${P:?set P (ports.env)}; CPUS=${CPUS:?set CPUS (ports.env)}  # R1A4 own instance (w3:p8); ports/cores as assigned by p4, from ports.env
NB=${BGX_NES_BIN:-/home/johnjose/BrainGenix/wt/nes-master-a4/Binaries}; AB=${BGX_API_BIN:-/home/johnjose/BrainGenix/wt/api-master-a4/Binaries}  # stack a4 (default from 2026-12-30); a3 was wt/*-master-r1r, a2 wt/*-master-a2
# stack a4 (2026-12-30): binaries above are the a4 builds (BGX_NES_BIN/BGX_API_BIN of a4_stack/env.sh). start refuses an inst/ made
#   for other binaries (all inst/ made before 2026-12-30 link a2): stop it, mv inst inst_a2, make again. P= and CPUS= override the port/cores.
case $cmd in
make) [ -d $d/nes ] && { echo exists; exit 1; }
  mkdir -p $d/nes $d/api
  for f in $NB/*; do b=$(basename $f); [ "$b" = NES.yaml ] && continue; ln -s $f $d/nes/$b; done
  for f in $AB/*; do b=$(basename $f); [ "$b" = API.cfg ] && continue; ln -s $f $d/api/$b; done
  sed -e "s/^Network_NES_API_Port:.*/Network_NES_API_Port: $((P+2))/" $NB/NES.yaml > $d/nes/NES.yaml
  grep -q '^Output_BasePath: /var/lib/BrainGenix/NES$' $d/nes/NES.yaml || { echo "NES.yaml lacks the default Output_BasePath"; exit 1; }
  awk -v P=$P 'BEGIN{map["Network.Service"]=P; map["Network.RPCCallback"]=P+1; map["Network.NES"]=P+2; map["Network.EVM"]=P+3; map["Network.Neuroglancer"]=P+4}
    /^\[/{s=substr($0,2,length($0)-2)} /^Port=/{ if(s in map) $0="Port=" map[s] }
    s=="Network.Service" && /^Host=/{$0="Host=127.0.0.1"} /^Timeout_ms=/{$0="Timeout_ms=600000"} {print}' $AB/API.cfg > $d/api/API.cfg
  grep -n "Port=\|Host=\|Timeout_ms" $d/api/API.cfg; grep -E "Port|Output_BasePath" $d/nes/NES.yaml; echo made $d;;
start) [ "$(readlink $d/nes/BrainGenix-NES)" = "$NB/BrainGenix-NES" ] || { echo "inst/ was made for another stack ($(readlink $d/nes/BrainGenix-NES)); stop it, mv inst inst_<old>, then make"; exit 1; }
  for p in $P $((P+1)) $((P+2)) $((P+3)) $((P+4)); do ss -ltn | grep -q ":$p " && { echo "port $p busy"; exit 1; }; done
  ( cd $d/nes && setsid nohup nice -n 10 taskset -c $CPUS ./BrainGenix-NES >> $d/nes.log 2>&1 & ); sleep 8
  ( cd $d/api && setsid nohup ./BrainGenix-API >> $d/api.log 2>&1 & ); sleep 5
  ss -ltnp | grep ":$((P+2)) " | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2 > $d/nes.pid; ss -ltnp | grep ":$P " | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2 > $d/api.pid
  echo "NES $(cat $d/nes.pid) API $(cat $d/api.pid)";;
stop) for f in api nes; do p=$(cat $d/$f.pid 2>/dev/null); [ -n "$p" ] && [ "$(readlink /proc/$p/cwd)" = "$d/$f" ] && kill $p && echo "stopped $f $p"
    for i in $(seq 1 60); do [ -n "$p" ] && [ -d /proc/$p ] || break; [ $i = 30 ] && [ "$(readlink /proc/$p/cwd)" = "$d/$f" ] && kill -9 $p; sleep 1; done; done;;
status) for f in nes api; do p=$(cat $d/$f.pid 2>/dev/null); echo "$f $p cpu_s $(ps -o times= -p $p 2>/dev/null) rss_kB $(awk '/VmRSS/{print $2}' /proc/$p/status 2>/dev/null)"; done;;
esac
