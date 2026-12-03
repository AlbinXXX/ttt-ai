#!/bin/bash
cd ~/ttt-ai || exit 1
python3 -u bigboard.py eval  --n 4 --k 4 --games 240
echo "=============== 5x5 ==============="
python3 -u bigboard.py train --n 5 --k 4 --epochs 500
python3 -u bigboard.py eval  --n 5 --k 4 --games 120
echo "ALL DONE $(date)"
