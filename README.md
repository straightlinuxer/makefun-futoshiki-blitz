# Futoshiki Blitz solver (make.fun bounty)

Fast Futoshiki solver in Python: each cell keeps its possible values as a bitmask, a work queue propagates the all-different and inequality rules, and the search branches on the most constrained cell.

[![make.fun bounty](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/straightlinuxer/makefun-futoshiki-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/straightlinuxer/makefun-futoshiki-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

## Run

python3 main.py

Reads /input/<id>.in (or $MAKEFUN_INPUT_DIR) and writes /output/<id>.out (or $MAKEFUN_OUTPUT_DIR): one solved grid per puzzle, N lines of N numbers.
