#!/usr/bin/env python3
"""Minimum Vertex Cover: Fast Exact Graph Kernel.

Reads the batch from the single .in file in the input directory
($MAKEFUN_INPUT_DIR, default /input) and writes one answer per graph
to the matching .out file in the output directory
($MAKEFUN_OUTPUT_DIR, default /output).

Method (exact): minimum vertex cover = N - maximum independent set.
  1. Kernelize: a vertex of degree <= 1 can always be taken into a
     maximum independent set (removing it and its neighbour), applied
     with a queue as degrees drop.
  2. Split the remaining graph into connected components and solve
     each apart.
  3. Each component is solved as a maximum clique in the complement
     graph by bitmask branch and bound with a greedy-colouring bound
     (Tomita-style MCQ/BBMC), seeded with a greedy independent set.
     Sparse components are first relabelled by increasing degree so
     the colouring meets low-degree vertices first.
Adjacency is kept in Python integer bitmasks (N <= 40).  Standard
library only, deterministic, no network.
"""

import os

BITS = [1 << i for i in range(40)]


def bbmc_mis(adj, mask, full):
    """Size of a maximum independent set inside `mask`.

    Equivalent to a maximum clique of the complement graph restricted
    to `mask`; `full` is the all-vertices mask of the labelling in use.
    """
    # Closed complement adjacency (self bit included): colouring can
    # then drop a whole colour class with one AND-NOT per vertex.
    cadj = [full ^ adj[v] for v in range(len(adj))]
    # Greedy independent set, lowest degree in mask first: lower bound.
    verts = []
    m = mask
    while m:
        b = m & -m
        verts.append(b.bit_length() - 1)
        m ^= b
    # Degrees inside the mask, computed once for the sort key.
    in_deg = {v: (adj[v] & mask).bit_count() for v in verts}
    verts.sort(key=in_deg.__getitem__)
    best = 0
    blocked = 0
    for v in verts:
        if not (blocked >> v) & 1:
            best += 1
            blocked |= BITS[v] | adj[v]

    def expand(depth, P):
        nonlocal best
        # Greedy colouring of P in the complement graph: verts[i] can
        # extend the clique by at most colors[i] more vertices.
        vs = []
        cs = []
        uncolored = P
        color = 0
        while uncolored:
            color += 1
            avail = uncolored
            while avail:
                b = avail & -avail
                v = b.bit_length() - 1
                vs.append(v)
                cs.append(color)
                uncolored ^= b
                avail &= ~cadj[v]
        while vs:
            color = cs.pop()
            v = vs.pop()
            if depth + color <= best:
                return
            new_p = P & cadj[v] & ~BITS[v]
            if new_p:
                expand(depth + 1, new_p)
            elif depth + 1 > best:
                best = depth + 1
            P ^= BITS[v]

    expand(0, mask)
    return best


def solve(adj, n):
    """Size of a minimum vertex cover of the graph given by bitmasks."""
    full = (1 << n) - 1
    deg = [a.bit_count() for a in adj]
    mask = full
    taken = 0
    # Kernelization queue: degree <= 1 vertices join the independent set.
    queue = [v for v in range(n) if deg[v] <= 1]
    in_queue = [d <= 1 for d in deg]
    head = 0
    while head < len(queue):
        v = queue[head]
        head += 1
        in_queue[v] = False
        if not (mask >> v) & 1 or deg[v] > 1:
            continue
        taken += 1
        rem = BITS[v] | (adj[v] & mask)
        mask &= ~rem
        m = rem
        while m:
            b = m & -m
            u = b.bit_length() - 1
            m ^= b
            nb = adj[u] & mask
            while nb:
                b2 = nb & -nb
                w = b2.bit_length() - 1
                nb ^= b2
                deg[w] -= 1
                if deg[w] <= 1 and not in_queue[w]:
                    queue.append(w)
                    in_queue[w] = True
    if not mask:
        return n - taken
    # Connected components of what is left: each is solved apart, so
    # a disjoint union costs the sum of its parts, not their product.
    mis = taken
    rest = mask
    while rest:
        lsb = rest & -rest
        comp = lsb
        frontier = lsb
        while frontier:
            nb = 0
            f = frontier
            while f:
                b = f & -f
                f ^= b
                nb |= adj[b.bit_length() - 1]
            frontier = nb & rest & ~comp
            comp |= frontier
        rest &= ~comp
        k = comp.bit_count()
        if k <= 2:
            mis += 1
            continue
        verts = []
        m = comp
        while m:
            b = m & -m
            verts.append(b.bit_length() - 1)
            m ^= b
        avg_deg = sum(deg[v] for v in verts) / k
        if avg_deg <= 8:
            # Relabel by increasing degree for a better colouring order.
            verts.sort(key=lambda v: deg[v])
            pos = [0] * n
            for i, v in enumerate(verts):
                pos[v] = i
            nadj = [0] * k
            for i, v in enumerate(verts):
                mm = adj[v] & comp
                nm = 0
                while mm:
                    b = mm & -mm
                    mm ^= b
                    nm |= BITS[pos[b.bit_length() - 1]]
                nadj[i] = nm
            mis += bbmc_mis(nadj, (1 << k) - 1, (1 << k) - 1)
        else:
            mis += bbmc_mis(adj, comp, full)
    return n - mis


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    for entry in os.listdir(input_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(input_dir, name), "rb") as handle:
        data = list(map(int, handle.read().split()))
    answers = []
    idx = 1
    for _ in range(data[0]):
        n = data[idx]
        m = data[idx + 1]
        idx += 2
        adj = [0] * n
        for _ in range(m):
            u = data[idx]
            v = data[idx + 1]
            idx += 2
            adj[u] |= BITS[v]
            adj[v] |= BITS[u]
        answers.append(str(solve(adj, n)))
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, name[:-3] + ".out")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(answers) + "\n")
    # The grader reads outputs as another user: keep the file
    # world-readable. Only the file is chmodded, never the directory.
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
