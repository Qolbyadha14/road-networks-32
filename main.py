"""32 Road Networks: fastest Python shortest paths.

Reads T weighted directed maps from /input/<id>.in and writes, per map,
"<reachable count> <sum of shortest distances from the nearest hub>"
to /output/<id>.out.  Least CPU time wins, so the solver picks one of
three exact multi-source Dijkstra variants per map, by shape:

- dense maps (more roads than n*n, so at most ~158 nodes): a min-edge
  matrix plus the O(n*n) array Dijkstra -- parallel roads collapse to
  their minimum while parsing and no heap is touched;
- small integer weights (max road length <= 64): Dial's circular
  bucket queue, bucket count the next power of two above the max
  weight, with a Python-int bitmask of non-empty buckets so the next
  distance is found with C-level bit operations instead of a scan;
- everything else: binary-heap Dijkstra over packed integer entries
  (distance << 13 | node; n <= 5000 < 8192), stale entries skipped.

Parsing is streaming (a lazy map(int, ...) consumed through islice),
so no list of every integer in the file is materialised.  heapq is
imported lazily, only when a map actually needs the heap path, since
compiling it costs measurable CPU on every run.  Exact Python ints
throughout: distances pass 2**32 and sums pass 10**13.
"""

import os
from itertools import islice

INF = 10 ** 18


def main():
    name = os.listdir("/input")[0]
    fd = os.open("/input/" + name, os.O_RDONLY)
    chunks = []
    while True:
        block = os.read(fd, 1 << 20)
        if not block:
            break
        chunks.append(block)
    os.close(fd)
    it = map(int, b"".join(chunks).split())
    out = []
    push = pop = None
    for _ in range(next(it)):
        n = next(it)
        m = next(it)
        hubs = [next(it) for _ in range(next(it))]
        seg = islice(it, 3 * m)
        dist = [INF] * n
        for hub in hubs:
            dist[hub] = 0
        cnt = 0
        tot = 0
        if m > n * n:
            # Dense: min-edge matrix + O(n*n) Dijkstra.
            rows = [[INF] * n for _ in range(n)]
            for u, v, w in zip(seg, seg, seg):
                row = rows[u]
                if w < row[v]:
                    row[v] = w
            done = bytearray(n)
            for _ in range(n):
                d = min(dist)
                if d == INF:
                    break
                u = dist.index(d)
                done[u] = 1
                dist[u] = INF
                cnt += 1
                tot += d
                if cnt == n:
                    break
                for v, w in enumerate(rows[u]):
                    if not done[v]:
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
        else:
            adj = [[] for _ in range(n)]
            # Bound appends cached once: no per-road attribute lookup.
            adj_append = [row.append for row in adj]
            maxw = 0
            for u, v, w in zip(seg, seg, seg):
                adj_append[u]((v, w))
                if w > maxw:
                    maxw = w
            if maxw <= 64:
                # Dial's algorithm: frontier distances always lie in
                # [d, d + maxw], so circular buckets never collide.
                size = 1
                while size <= maxw:
                    size <<= 1
                buckets = [[] for _ in range(size)]
                maskbits = size - 1
                buckets[0] = list(hubs)
                mask = 1
                d = 0
                while mask:
                    idx = d & maskbits
                    bucket = buckets[idx]
                    if not bucket:
                        rot = (mask >> idx) | (mask << (size - idx)) if idx else mask
                        d += (rot & -rot).bit_length() - 1
                        idx = d & maskbits
                        bucket = buckets[idx]
                    buckets[idx] = []
                    mask &= ~(1 << idx)
                    for u in bucket:
                        if d != dist[u]:
                            continue
                        cnt += 1
                        tot += d
                        for v, w in adj[u]:
                            nd = d + w
                            if nd < dist[v]:
                                dist[v] = nd
                                bi = nd & maskbits
                                bucket = buckets[bi]
                                if not bucket:
                                    # Non-empty bucket: bit already set.
                                    mask |= 1 << bi
                                bucket.append(v)
                    if cnt == n:
                        break
            else:
                if push is None:
                    from heapq import heappush as push, heappop as pop
                heap = sorted(hubs)
                while heap:
                    x = pop(heap)
                    d = x >> 13
                    u = x & 8191
                    if d != dist[u]:
                        continue
                    cnt += 1
                    tot += d
                    if cnt == n:
                        break
                    for v, w in adj[u]:
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            push(heap, (nd << 13) | v)
        out.append(f"{cnt} {tot}")
    outname = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        pass
    fd = os.open("/output/" + outname, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    os.write(fd, ("\n".join(out) + "\n").encode())
    os.close(fd)
    os._exit(0)


main()
