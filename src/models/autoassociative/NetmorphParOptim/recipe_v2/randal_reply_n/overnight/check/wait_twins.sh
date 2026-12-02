#!/bin/bash
cd /home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/overnight/check
for n in V2T090 V2T097; do
  until [ -f ../grow/cards/$n.json ]; do sleep 30; done
  sleep 20
  nice -n 5 python3 bestset.py $n > bs_$n.log 2>&1
done
echo done > twins.done
