# Maze Blitz r4 — Min-Limb Rebased Bitboard BFS with Stall-Gated Turn-Portal Dijkstra

[![make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/bayusd/maze-blitz-r4/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/bayusd/maze-blitz-r4/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Exact shortest-path maze solver in pure Python 3.13 (standard library only).

## How it works

- Each maze is parsed straight from the input bytes into one Python big
  integer: one bit per cell, row-major with a zero guard bit after every
  row (the newline itself), so a whole BFS layer is four shifts and three
  ORs on the frontier integer. Parsing is one `bytes.translate` plus one
  base-2 `int()` per maze — no tokenising of maze rows.
- The search starts from whichever endpoint (S or E, forward or
  bit-reversed) gives the frontier the fewest big-int limbs, and the
  frontier window is rebased downward as the search descends, so limb
  work stays proportional to the frontier span instead of the maze
  height. The target is tested only on layers of the right bipartite
  parity, with a shift that costs nothing until the frontier reaches
  the target's row band.
- A short probe from the far endpoint settles pockets first: if that
  frontier dies, the answer is -1 without flooding the open side; if it
  reaches the start, the distance is exact.
- When the frontier stays tiny for many layers (serpentine, spiral and
  perfect corridors), the solver switches to a turn-portal Dijkstra:
  nodes are cells where a path can turn, straight runs between them are
  single weighted edges verified with doubling run masks, and a
  circular Dial bucket queue pops only those nodes.
- Reads `/input/<id>.in`, writes `/output/<id>.out`; falls back to
  stdin/stdout when `/input` is empty (the listing's sample check).

## Verification

- All 3 public dev cases (`ex1-brief`, `ex2-edges`, `p1-practice`)
  match the reference outputs.
- Fuzz against an independent reference BFS (random walls, rooms,
  pockets, caves, serpentine, spiral, perfect/braided, tiny mazes,
  max-size batches): all match.
- Fresh-process bench against the previous rounds on the dev examples
  plus replicas of every hidden-test shape: see the submit packet.
