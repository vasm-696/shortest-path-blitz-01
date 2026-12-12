[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/vasm-696/shortest-path-blitz-01/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/vasm-696/shortest-path-blitz-01/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

# Shortest Path Blitz

Entry for make.fun's "Shortest Path Blitz: Fastest Solver Wins" bounty.
`main.py` (Python 3.13, standard library only) reads the single case in
`$MAKEFUN_INPUT_DIR` (default `/input`) and writes one exact integer answer
per query to the same stem with `.out` in `$MAKEFUN_OUTPUT_DIR`
(default `/output`): the least total weight of a directed path from `s`
to `t`, or `-1` when unreachable.

## Algorithm

Queries are grouped by source with repeated `(s, t)` pairs deduplicated,
so each distinct source costs exactly one Dijkstra run, and each run stops
the moment every target asked from that source is settled (targets are
marked in a reused list for an O(1) check per settled node). Three
engines share that skeleton, chosen per case:

- **Binary heap** (`heapq`) over a fresh distance list — the default for
  few sources and general weights. Exact Python integers throughout, so
  answers past 2^53 stay exact; weights 0, self-loops and parallel edges
  need no special casing.
- **Dial-style buckets** when a strided sample of edge weights is
  uniformly small (≤ 64): buckets keyed by exact distance with a heap over
  the distinct distance levels. When weights are 0/1/2, thousands of nodes
  share few levels and this roughly halves the search time versus a
  binary heap; zero-weight relaxations append to the current bucket
  directly. Correct for any non-negative weights, so a rare large
  shortcut edge cannot break it.
- **Timestamped arrays** when there are many sources relative to `N`
  (`sources × N > 300000`): distances and a generation stamp are reused
  across sources, so a source reaching only a small component costs
  O(reach) instead of allocating a fresh list of `N` entries.

Parsing is one `map(int, data.split())`; adjacency is a list of
`(v, w)` tuple lists built by iterating the flat integer list; answers are
converted to strings once per distinct pair and joined once. `M = 0`
short-circuits to `0`/`-1` answers. Complexity per source is the usual
`O((V_reached + E_reached) log V)` for the heap engines and
`O(V_reached + E_reached + levels log levels)` for buckets, bounded by the
case's reach.

## Local validation

- All 4 public examples byte-identical to the kit references, including
  the practice case (13,003 nodes / 27,207 edges / 10,000 queries):
  111 ms best of 7 subprocess runs including interpreter start
  (first version: 118 ms; the bucket/stamp/list-target iteration above
  is what closed the gap).
- 300 randomized small graphs (zero weights, self-loops, parallel edges,
  weights up to 10^12, unreachable targets, `s = t`, repeated queries)
  checked against an independent Bellman–Ford reference: all match.
- Synthetic hidden-test-shaped cases checked against an independent
  reference Dijkstra, best of 5 subprocess runs including start-up:

  | case | N | M | Q | best |
  | --- | ---: | ---: | ---: | ---: |
  | random sparse, weights ≤ 10^9 | 15,000 | 30,000 | 15,000 | 116 ms |
  | long chain, weights ~10^12 | 20,000 | 29,509 | 10,001 | 113 ms |
  | wide fan-out | 21,003 | 35,000 | 10,001 | 115 ms |
  | repeated pairs (25 distinct) | 7,500 | 17,500 | 50,000 | 114 ms |
  | many ties, weights 0/1/2 grid | 12,320 | 41,617 | 10,000 | 116 ms |
  | road grid, weights 1–1,000 | 12,100 | 43,267 | 10,000 | 120 ms |
  | many sources, small components | 17,533 | 34,976 | 1,050 | 104 ms |
  | no edges | 1,000 | 0 | 603 | 28 ms |

- Engine micro-benchmarks behind the choices: ties grid search
  38.2 ms (heap) → 20.6 ms (buckets); many-source search 56.9 ms
  (fresh list per source) → 39.6 ms (timestamped) vs 47.2 ms (dict
  distances). Encoded-integer adjacency and lazy frontier expansion were
  measured and rejected (slower end-to-end on the practice case).
