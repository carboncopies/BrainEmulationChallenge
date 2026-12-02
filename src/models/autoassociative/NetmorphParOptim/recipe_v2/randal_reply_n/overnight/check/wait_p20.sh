#!/bin/bash
cd /home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/overnight/check
n=$1
until [ -f ../grow/cards/$n.json ]; do sleep 30; done
sleep 20
nice -n 5 python3 bestset_p20.py $n > p20_$n.log 2>&1
echo done > p20_$n.done
