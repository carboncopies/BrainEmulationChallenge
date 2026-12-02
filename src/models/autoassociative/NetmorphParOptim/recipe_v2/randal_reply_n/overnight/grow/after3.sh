#!/bin/bash
cd /home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/overnight/grow
until grep -q ALL_READY cards/after2.out; do sleep 30; done
for n in V2T140 V2T150 V2T090 V2T097; do taskset -c 16-31 nice python3 mem_search_p20.py $n > cards/${n}_memp20.log 2>&1; done
echo P20_READY
