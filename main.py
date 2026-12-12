"""Fast exact shortest-path solver for batches of grid mazes.

Reads one batch from /input/<id>.in (the only file in /input) and writes one
answer line per maze to /output/<id>.out. Falls back to stdin/stdout when no
input file is present (the listing's sample check).

Method: bidirectional breadth-first search over a flat grid padded with
walls, expanding the smaller frontier one layer at a time. All distances live
in a single int list: 0 open-unvisited, 1 wall, d+2 from S, -(d+2) from E.
The first meeting between the two searches only bounds the answer; layers
keep expanding until the bound proves the best meeting is optimal.
"""

import os
import sys

_WALL = 35  # ord('#')
_TABLE = bytes(1 if i == _WALL else 0 for i in range(256))
_INF = 1 << 30


def solve_maze(rows, nrows, ncols):
    w = ncols + 2
    flat = b"".join(rows)
    walls = flat.translate(_TABLE)
    body = b"".join(
        [b"\x01" + walls[i * ncols:(i + 1) * ncols] + b"\x01" for i in range(nrows)]
    )
    seen = list(b"\x01" * w + body + b"\x01" * w)
    si = flat.find(b"S")
    ei = flat.find(b"E")
    s = (si // ncols + 1) * w + (si % ncols) + 1
    e = (ei // ncols + 1) * w + (ei % ncols) + 1
    seen[s] = 2
    seen[e] = -2
    qs = [s]
    qe = [e]
    hs = 0
    he = 0
    ns = 1
    ne = 1
    ds = 0
    de = 0
    best = _INF
    while True:
        if ns <= ne:
            nd = ds + 3
            end = hs + ns
            append = qs.append
            while hs < end:
                u = qs[hs]
                hs += 1
                v = u - w
                sv = seen[v]
                if sv <= 0:
                    if sv == 0:
                        seen[v] = nd
                        append(v)
                    else:
                        cc = ds - sv - 1
                        if cc < best:
                            best = cc
                v = u + w
                sv = seen[v]
                if sv <= 0:
                    if sv == 0:
                        seen[v] = nd
                        append(v)
                    else:
                        cc = ds - sv - 1
                        if cc < best:
                            best = cc
                v = u - 1
                sv = seen[v]
                if sv <= 0:
                    if sv == 0:
                        seen[v] = nd
                        append(v)
                    else:
                        cc = ds - sv - 1
                        if cc < best:
                            best = cc
                v = u + 1
                sv = seen[v]
                if sv <= 0:
                    if sv == 0:
                        seen[v] = nd
                        append(v)
                    else:
                        cc = ds - sv - 1
                        if cc < best:
                            best = cc
            ds += 1
            ns = len(qs) - hs
            if ns == 0:
                return best if best < _INF else -1
            if best <= ds + de:
                return best
        else:
            nd = -(de + 3)
            end = he + ne
            append = qe.append
            while he < end:
                u = qe[he]
                he += 1
                v = u - w
                sv = seen[v]
                if sv == 0:
                    seen[v] = nd
                    append(v)
                elif sv >= 2:
                    cc = de + sv - 1
                    if cc < best:
                        best = cc
                v = u + w
                sv = seen[v]
                if sv == 0:
                    seen[v] = nd
                    append(v)
                elif sv >= 2:
                    cc = de + sv - 1
                    if cc < best:
                        best = cc
                v = u - 1
                sv = seen[v]
                if sv == 0:
                    seen[v] = nd
                    append(v)
                elif sv >= 2:
                    cc = de + sv - 1
                    if cc < best:
                        best = cc
                v = u + 1
                sv = seen[v]
                if sv == 0:
                    seen[v] = nd
                    append(v)
                elif sv >= 2:
                    cc = de + sv - 1
                    if cc < best:
                        best = cc
            de += 1
            ne = len(qe) - he
            if ne == 0:
                return best if best < _INF else -1
            if best <= ds + de:
                return best


def solve(data):
    toks = data.split()
    t = int(toks[0])
    i = 1
    out = []
    for _ in range(t):
        r = int(toks[i])
        c = int(toks[i + 1])
        i += 2
        out.append(solve_maze(toks[i:i + r], r, c))
        i += r
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    except OSError:
        names = []
    if names:
        in_path = os.path.join(in_dir, names[0])
        with open(in_path, "rb") as f:
            data = f.read()
        answers = solve(data)
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, names[0][:-3] + ".out")
        with open(out_path, "w") as f:
            f.write("\n".join(map(str, answers)) + "\n")
    else:
        data = sys.stdin.buffer.read()
        answers = solve(data)
        sys.stdout.write("\n".join(map(str, answers)) + "\n")


if __name__ == "__main__":
    main()
