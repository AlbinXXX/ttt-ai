#!/bin/bash
# Week 7 follow-up: does policy-guided search help on 6x6, and does the
# setting matter? Sweeps top-k at depth 2, then one deeper search.
#
# Depth 4 is the expensive opponent here (~0.7 s per move), so it gets
# fewer games than depth 2. Each run writes its own JSON.
cd ~/ttt-ai || exit 1
for spec in "4 2" "6 2" "10 2" "6 4"; do
  set -- $spec
  tk=$1; sd=$2
  echo "=============== top-k ${tk}, search depth ${sd} ==============="
  python3 -u bigboard.py hybrid --n 6 --k 4 \
    --top-k $tk --search-depth $sd \
    --depths 2,4 --games 80 --deep-games 24 --cost-boards 90
done
echo "ALL-DONE-HYB66 $(date)"
