"""Exact minimum spanning tree solver (Kruskal, iterative union-find).

Reads the graph from the single .in file in /input (or $MST_INPUT_DIR)
and writes the MST total weight, or -1 when disconnected, to
/output/<id>.out (or $MST_OUTPUT_DIR). Exact Python ints throughout:
weights go up to 2**62 and the answer can exceed 2**63, so no floats
and no 64-bit truncation anywhere.
"""

import os

IN_DIR = os.environ.get("MST_INPUT_DIR", "/input")
OUT_DIR = os.environ.get("MST_OUTPUT_DIR", "/output")


def main():
    in_name = None
    for name in os.listdir(IN_DIR):
        if name.endswith(".in"):
            in_name = name
            break
    if in_name is None:
        raise SystemExit("no .in file in input directory")

    with open(os.path.join(IN_DIR, in_name), "rb") as fh:
        data = fh.read()

    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]

    if n == 1:
        answer = 0
    else:
        # Edges as (weight, u, v) so a plain tuple sort orders by weight.
        # Slicing + zip beats the list comprehension by ~5% on the
        # practice test (measured: ~129 ms vs ~136 ms wall).
        edges = sorted(zip(nums[4::3], nums[2::3], nums[3::3]))

        parent = list(range(n))
        size = [1] * n
        total = 0
        taken = 0
        need = n - 1

        for w, u, v in edges:
            if u == v:
                continue
            # find(u) with path halving, inlined
            while parent[u] != u:
                parent[u] = parent[parent[u]]
                u = parent[u]
            ru = u
            # find(v) with path halving, inlined
            while parent[v] != v:
                parent[v] = parent[parent[v]]
                v = parent[v]
            if ru != v:
                if size[ru] < size[v]:
                    ru, v = v, ru
                parent[v] = ru
                size[ru] += size[v]
                total += w
                taken += 1
                if taken == need:
                    break

        answer = total if taken == need else -1

    os.makedirs(OUT_DIR, exist_ok=True)
    out_name = in_name[:-3] + ".out"
    with open(os.path.join(OUT_DIR, out_name), "w") as fh:
        fh.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
