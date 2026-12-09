#!/usr/bin/env python3
"""Fast exact shortest-path solver for batches of 2D grid mazes.

Entry for the make.fun bounty "64-Maze Blitz: Fastest Python Solver Wins".
Python 3.13, standard library only.

Protocol (per the kit's RULES.txt): the entry reads the batch from the
single file in /input (<id>.in) and writes one answer per maze to
/output/<id>.out. When no /input file exists (e.g. the listing's free
sample check), it falls back to reading stdin and writing stdout.

Input format: line 1 is T (1..64). Each maze has a line "R C"
(2 <= R, C <= 120) followed by R lines of exactly C characters:
'.' open, '#' wall, 'S' start, 'E' exit. Exactly one 'S' and one 'E'
per maze, on different cells. Moves are 4-directional, no wrapping.

Output: T lines, one per maze, the fewest steps from 'S' to 'E',
or -1 when 'E' cannot be reached.
"""

import os
import sys

WALL = 35  # ord('#')


def solve_maze(grid, s, e, w):
    """Breadth-first search over a flat grid padded with walls.

    grid is bytes of length (R + 2) * (W) where W = C + 2; the outer
    ring is all '#', so neighbours never leave the grid and no bounds
    checks are needed. The frontier is kept as two plain lists
    (current layer / next layer) instead of one queue with a head
    index, so each layer is a tight loop over plain ints.
    Returns the fewest steps from s to e, or -1.
    """
    n = len(grid)
    seen = bytearray(n)
    seen[s] = 1
    cur = [s]
    nxt = []
    dist = 0
    up = -w
    down = w
    while cur:
        dist += 1
        for u in cur:
            v = u - 1
            if not seen[v] and grid[v] != WALL:
                if v == e:
                    return dist
                seen[v] = 1
                nxt.append(v)
            v = u + 1
            if not seen[v] and grid[v] != WALL:
                if v == e:
                    return dist
                seen[v] = 1
                nxt.append(v)
            v = u + up
            if not seen[v] and grid[v] != WALL:
                if v == e:
                    return dist
                seen[v] = 1
                nxt.append(v)
            v = u + down
            if not seen[v] and grid[v] != WALL:
                if v == e:
                    return dist
                seen[v] = 1
                nxt.append(v)
        cur, nxt = nxt, cur
        del nxt[:]
    return -1


def solve_all(data):
    """Parse the whole batch and return the answers as bytes."""
    if not data.strip():
        return b""
    lines = data.split(b"\n")
    # Drop a trailing empty piece from the final LF, if present.
    if lines and lines[-1] == b"":
        lines.pop()
    t = int(lines[0])
    idx = 1
    out = []
    append = out.append
    for _ in range(t):
        rc = lines[idx].split()
        idx += 1
        r = int(rc[0])
        c = int(rc[1])
        w = c + 2
        # Flat grid padded with a ring of walls.
        grid = bytearray(b"#" * (w * (r + 2)))
        s = -1
        e = -1
        has_wall = False
        for i in range(r):
            row = lines[idx]
            idx += 1
            base = (i + 1) * w + 1
            grid[base:base + c] = row
            if b"#" in row:
                has_wall = True
            j = row.find(b"S")
            if j >= 0:
                s = base + j
            j = row.find(b"E")
            if j >= 0:
                e = base + j
        if not has_wall:
            # Fast path: with no walls at all the shortest path is
            # exactly the Manhattan distance between S and E.
            sr, sc = divmod(s, w)
            er, ec = divmod(e, w)
            append(str(abs(sr - er) + abs(sc - ec)))
        else:
            append(str(solve_maze(bytes(grid), s, e, w)))
    return ("\n".join(out) + "\n").encode()


def main():
    in_path = None
    out_path = None
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    for name in names:
        if name.endswith(".in"):
            in_path = os.path.join("/input", name)
            stem = name[:-3]
            out_path = os.path.join("/output", stem + ".out")
            break
    if in_path is None:
        # Fallback: the listing's free sample check pipes stdin/stdout.
        data = sys.stdin.buffer.read()
        sys.stdout.buffer.write(solve_all(data))
        return
    with open(in_path, "rb") as f:
        data = f.read()
    result = solve_all(data)
    os.makedirs("/output", exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(result)


if __name__ == "__main__":
    main()
