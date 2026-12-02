#!/bin/bash
# start|stop|status instance k.  start: NES then API (each setsid, pids in instances/i<k>/*.pid)
H=$(cd $(dirname $0); pwd); cmd=$1; k=$2; d=$H/instances/k$k; case $k in 3) P=9405; CPUS=48-51;; 4) P=9415; CPUS=52-55;; 5) P=9425; CPUS=56-59;; *) P=$((9400+10*k)); CPUS=$((48+4*k))-$((51+4*k));; esac
case $cmd in
start) ( cd $d/nes && source /home/johnjose/BrainGenix/BrainGenix-NES/venv/bin/activate && setsid nohup taskset -c $CPUS ./BrainGenix-NES >> $d/nes.log 2>&1 & echo $! > $d/nes.pid ); sleep 8
       ( cd $d/api && setsid nohup ./BrainGenix-API >> $d/api.log 2>&1 & echo $! > $d/api.pid ); sleep 5
       ss -ltnp | grep ":$((P+2)) " | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2 > $d/nes.pid; ss -ltnp | grep "127.0.0.1:$P " | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2 > $d/api.pid
       echo "k$k NES $(cat $d/nes.pid) API $(cat $d/api.pid) ports $(ss -ltnp | grep -E ":($P|$((P+2))) " | grep -o 'pid=[0-9]*' | tr '\n' ' ')";;
stop) for f in api nes; do p=$(cat $d/$f.pid 2>/dev/null); [ -n "$p" ] && [ "$(readlink /proc/$p/cwd)" = "$d/$f" ] && kill $p && echo "stopped k$k $f $p"; done;;
status) for f in nes api; do p=$(cat $d/$f.pid 2>/dev/null); echo "k$k $f $p rss_kB $(awk '/VmRSS/{print $2}' /proc/$p/status 2>/dev/null)"; done;;
esac
