"""Shortest Path Blitz solver.

Directed graph, non-negative integer weights (0..10^12), many queries.
Queries are grouped by source (repeated pairs deduplicated) and each
distinct source gets one exact-integer Dijkstra run that stops as soon as
every target asked from that source is settled:

- few sources: binary heap over a fresh distance list;
- small sampled edge weights: Dial-style bucket Dijkstra (buckets keyed
  by exact distance, a heap over the distinct distance levels), which
  wins when many nodes share few distance levels (weights 0/1/2 ties);
- many sources relative to N: binary heap over reused timestamped
  distance arrays, so a source reaching only a small component costs
  O(reach), not O(N) fresh-list allocation.

Input is the only file in $MAKEFUN_INPUT_DIR (default /input); answers
go to the same stem with .out in $MAKEFUN_OUTPUT_DIR (default /output).
"""
from heapq import heappop, heappush
from os import environ, listdir

INF = 1 << 62


def main():
    in_dir = environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = listdir(in_dir)[0]
    with open(in_dir + "/" + name, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    n, m, q = nums[0], nums[1], nums[2]
    qbase = 3 + 3 * m
    pop = heappop
    push = heappush

    if m == 0:
        ans = ["0" if s == t else "-1"
               for s, t in zip(nums[qbase::2], nums[qbase + 1::2])]
    else:
        adj = [[] for _ in range(n)]
        it = iter(nums[3:qbase])
        for u in it:
            adj[u].append((next(it), next(it)))

        # Sample edge weights across the whole file: bucket Dijkstra is
        # chosen only when weights look uniformly small.
        step = m // 2048 or 1
        small_weights = max(nums[5:qbase:3 * step]) <= 64

        # groups[s] = {target: [query indices]}; srcs = distinct sources
        groups = [None] * n
        srcs = []
        for idx, (s, t) in enumerate(zip(nums[qbase::2], nums[qbase + 1::2])):
            g = groups[s]
            if g is None:
                groups[s] = {t: [idx]}
                srcs.append(s)
            else:
                lst = g.get(t)
                if lst is None:
                    g[t] = [idx]
                else:
                    lst.append(idx)
        del nums, data

        ans = ["-1"] * q
        is_target = [0] * n
        stamped = len(srcs) * n > 300000
        if stamped:
            dist = [0] * n
            seen = [0] * n
            gen = 0

        for s in srcs:
            targets = groups[s]
            for t in targets:
                is_target[t] = 1
            remaining = len(targets)

            if stamped:
                gen += 1
                dist[s] = 0
                seen[s] = gen
                heap = [(0, s)]
                while heap:
                    d, u = pop(heap)
                    if d != dist[u]:
                        continue
                    if is_target[u]:
                        is_target[u] = 0
                        remaining -= 1
                        if not remaining:
                            break
                    for v, w in adj[u]:
                        nd = d + w
                        if seen[v] != gen or nd < dist[v]:
                            seen[v] = gen
                            dist[v] = nd
                            push(heap, (nd, v))
                for t, idxs in targets.items():
                    is_target[t] = 0
                    if seen[t] == gen:
                        a = str(dist[t])
                        for i in idxs:
                            ans[i] = a
            elif small_weights:
                dist = [INF] * n
                dist[s] = 0
                buckets = {0: [s]}
                levels = [0]
                bget = buckets.get
                while levels and remaining:
                    cur = pop(levels)
                    bucket = buckets.pop(cur, None)
                    if bucket is None:
                        continue
                    while bucket and remaining:
                        u = bucket.pop()
                        if dist[u] != cur:
                            continue
                        if is_target[u]:
                            is_target[u] = 0
                            remaining -= 1
                            if not remaining:
                                break
                        for v, w in adj[u]:
                            nd = cur + w
                            if nd < dist[v]:
                                dist[v] = nd
                                if nd == cur:
                                    bucket.append(v)
                                else:
                                    bb = bget(nd)
                                    if bb is None:
                                        buckets[nd] = [v]
                                        push(levels, nd)
                                    else:
                                        bb.append(v)
                for t, idxs in targets.items():
                    is_target[t] = 0
                    dv = dist[t]
                    if dv != INF:
                        a = str(dv)
                        for i in idxs:
                            ans[i] = a
            else:
                dist = [INF] * n
                dist[s] = 0
                heap = [(0, s)]
                while heap:
                    d, u = pop(heap)
                    if d != dist[u]:
                        continue
                    if is_target[u]:
                        is_target[u] = 0
                        remaining -= 1
                        if not remaining:
                            break
                    for v, w in adj[u]:
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            push(heap, (nd, v))
                for t, idxs in targets.items():
                    is_target[t] = 0
                    dv = dist[t]
                    if dv != INF:
                        a = str(dv)
                        for i in idxs:
                            ans[i] = a

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(out_dir + "/" + out_name, "w") as f:
        f.write("\n".join(ans))
        f.write("\n")


main()
