#!/bin/bash
# log growth progress every 30 min until all runners are gone
G=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/overnight/grow
while true; do
  echo "=== $(date '+%F %T')" >> $G/PROGRESS.log
  NESFARM_CONFIG=$G/nesfarm_ovg.json /home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/multi_instance/nesfarm status 2>&1 | grep -E "^tag|i0 " >> $G/PROGRESS.log
  for j in $G/farm/ovg*/jobs/*/job.log; do echo "$(basename $(dirname $j)): $(tr '\r' '\n' < $j | grep -o '[0-9]*%|' | tail -1) $(tr '\r' '\n' < $j | grep -E 'Number of Netmorph|\[.*it/s\]' | tail -1 | cut -c1-90)" >> $G/PROGRESS.log; done
  sleep 1800
done
