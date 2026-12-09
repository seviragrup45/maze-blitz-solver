[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/seviragrup45/maze-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/seviragrup45/maze-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

# maze-blitz-solver

Fast exact shortest-path solver for batches of 2D grid mazes in
Python 3.13 (standard library only). Built for the
[make.fun "64-Maze Blitz: Fastest Python Solver Wins" bounty](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
($2 in USDC).

## Protocol

`main.py` is the entrypoint. It reads one batch of mazes from the
single file in `/input` (`<id>.in`) and writes one answer per maze to
`/output/<id>.out` (when no `/input` file exists, it falls back to
reading stdin and writing stdout, as in the listing's free sample
check).

Input format: first line `T` (1..64), then per maze a line `R C`
(2 <= R, C <= 120) followed by `R` lines of exactly `C` characters:
`.` open cell, `#` wall, `S` start, `E` exit. Output: one line per
maze, the fewest 4-directional steps from `S` to `E`, or `-1` when
`E` cannot be reached.

## Algorithm

Per maze, a breadth-first search over a flat grid padded with a ring
of walls, so neighbours never leave the grid and no bounds checks are
needed:

1. **No-wall fast path**: when a maze contains no `#` at all, the
   answer is exactly the Manhattan distance between `S` and `E` —
   no search needed.
2. **Layer-by-layer BFS** otherwise, with the frontier kept as two
   plain lists (current layer / next layer) of flat cell indices,
   a `bytearray` for visited cells, and the exit checked when a
   neighbour is enqueued, so the search stops the moment the
   shortest path is found.

The whole batch is read at once and parsed with C-level byte
operations (`split`, `find`); there is no recursion and no per-cell
coordinate tuples, dictionaries or sets.

## Testing

- All 3 public examples from the kit pass byte-for-byte
  (`ex1-brief`, `ex2-edges`, `p1-practice`).
- 64 random mazes (2x2 up to 120x120, wall densities 0–45%)
  verified against an independent tuple-based BFS from `E` — all
  match.
- Hand cases: `S` adjacent to `E` (1), `S` boxed in by walls (-1),
  diagonal-only reach (-1), open 120x120 (238), serpentine
  120x120 corridor (7140, matches reference).
- Determinism: two runs on the practice test give byte-identical
  output (same sha256).
- Speed (local, CPython 3.12): practice test (~212,000 cells) in
  ~0.09 s including interpreter start; a synthetic 64-maze batch
  of 120x120 mazes (921,600 cells, 3.7x the hidden-test maximum
  of 250,000 cells) in ~0.30 s — well inside the 0.75 s cap.

## License

MIT — see [LICENSE](LICENSE).
