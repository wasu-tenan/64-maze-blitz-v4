# 64-Maze Blitz v4

[![Competition](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)
[![Rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/wasu-tenan/64-maze-blitz-v4/rank.svg)](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/wasu-tenan/64-maze-blitz-v4/rank.svg)
[![Reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/wasu-tenan/64-maze-blitz-v4/reward.svg)](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/wasu-tenan/64-maze-blitz-v4/reward.svg)

Entry for the [64-Maze Blitz: Fastest Python Solver Wins](https://make.fun) bounty on make.fun.

`main.py` reads a batch of grid mazes from `/input/<id>.in` and writes, for
each maze, the fewest 4-directional steps from `S` to `E` (or `-1` when `E`
is unreachable) to `/output/<id>.out`.

## Approach

Bidirectional bitboard BFS on padded big integers: each maze is packed one
bit per cell into a Python int, with the newline ending each row kept as a
wall bit so shifts never wrap between rows. One BFS layer is four big-int
shifts masked by the cells that side has not visited, and the search runs
from both `S` and `E` until the frontiers meet. Mazes whose frontiers stay
at a cell or two after 128 layers are long one-cell-wide corridors, where
layer-at-a-time shifting loses to a flat queue BFS over the raw bytes, so
those are handed to the flat solver instead.

Python 3.13, standard library only.
