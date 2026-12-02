#!/bin/bash
G=/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/overnight/grow; cd $G
until grep -q TWINS_READY cards/twins_after.out; do sleep 30; done
for n in V2T090 V2T097; do taskset -c 16-31 nice python3 mem_search_dmin.py $n > cards/${n}_memdmin.log 2>&1; done
until [ $(grep -l '"rc"' farm/ovg3/jobs/V2T1*/status.json 2>/dev/null | wc -l) -ge 2 ]; do sleep 60; done
for n in V2T140 V2T150; do taskset -c 16-31 nice python3 card.py $n > cards/${n}_card.log 2>&1; done
for n in V2T140 V2T150; do taskset -c 16-31 nice python3 mem_search.py $n > cards/${n}_mem.log 2>&1; taskset -c 16-31 nice python3 mem_search_dmin.py $n > cards/${n}_memdmin.log 2>&1; done
echo ALL_READY
