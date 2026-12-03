#!/bin/bash
cd ~/ttt-ai || exit 1
while pgrep -f "bigboard.py data --n 6" > /dev/null; do sleep 20; done
[ -f data_6x6_k4.npz ] || { echo "no 6x6 dataset"; exit 1; }
python3 -u bigboard.py train --n 6 --k 4 --epochs 500
python3 -u bigboard.py eval  --n 6 --k 4 --games 100
echo "ALL DONE $(date)"
