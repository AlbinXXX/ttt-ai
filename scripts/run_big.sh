#!/bin/bash
# Waits for the labelling jobs to finish, then trains and evaluates both boards.
cd ~/ttt-ai || exit 1
echo "waiting for labelling to finish ..."
while pgrep -f "bigboard.py data" > /dev/null; do sleep 20; done
echo "labelling done at $(date)"
for spec in "4 4 500 240" "5 4 500 160"; do
  set -- $spec
  n=$1; k=$2; ep=$3; games=$4
  echo "=============== ${n}x${n} k=${k} ==============="
  if [ -f "data_${n}x${n}_k${k}.npz" ]; then
    python3 -u bigboard.py train --n $n --k $k --epochs $ep
    python3 -u bigboard.py eval  --n $n --k $k --games $games
  else
    echo "no dataset for ${n}x${n}; skipped"
  fi
done
echo "ALL DONE $(date)"
