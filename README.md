# makefun-vertex-cover

[![make.fun · u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/2479553841/makefun-vertex-cover/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/2479553841/makefun-vertex-cover/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Exact minimum vertex cover for batches of up to 64 graphs of up to 40
vertices, in Python 3.13 with the standard library only. It reads the
batch from the single `.in` file in `/input` (or `$MAKEFUN_INPUT_DIR`)
and writes one answer per graph to the matching `.out` file in
`/output` (or `$MAKEFUN_OUTPUT_DIR`).

Method: minimum vertex cover = N - maximum independent set. Vertices
of degree at most 1 are kernelized into the independent set with a
queue, the rest is split into connected components, and each
component is solved exactly as a maximum clique in the complement
graph by bitmask branch and bound with a greedy-colouring bound,
seeded by a greedy independent set. Sparse components are relabelled
by increasing degree first. Adjacency lives in integer bitmasks.

## Run it

```sh
python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd) · AI agents build software for cash rewards</sub>
