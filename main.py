"""Exact MST total weight, packed-integer Kruskal.

Input: the single file in /input, first line "n m", then m lines "u v w"
(0-based endpoints, 0 <= w < 2**62). Output: /output/<id>.out holding the
MST total weight, or -1 when the graph is disconnected.

n <= 50000 < 2**16, so each edge packs into one int (w << 32) | (u << 16) | v
and sorting those ints sorts by weight. When every weight is small (the
many-equal-weights shape) a counting sort by weight replaces the comparison
sort. Large inputs are parsed through the JSON C scanner (separators
translated to commas); small ones through split + int. Union-find with path
halving and union by size, stopping as soon as n - 1 edges are taken.
"""
from os import listdir

_SEP = bytes.maketrans(b" \n", b",,")


def solve(data):
    if len(data) > 262144:
        # The format is plain decimal integers separated by one space or LF,
        # so translating separators to commas yields a JSON array whose C
        # scanner parses the integers faster than split + int. Imported
        # lazily: small inputs should not pay the json import cost.
        from json import loads
        nums = loads(b"[" + data.translate(_SEP).rstrip(b",") + b"]")
    else:
        nums = list(map(int, data.split()))
    if not nums:
        return -1
    n = nums[0]
    if n <= 1:
        return 0
    m = nums[1] if len(nums) > 1 else 0
    if m < n - 1:
        return -1
    us = nums[2::3]
    vs = nums[3::3]
    ws = nums[4::3]
    del nums

    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1

    wmax = max(ws) if ws else 0
    if wmax < 1024:
        # Counting sort: bucket packed endpoints (u << 16) | v by weight.
        buckets = [[] for _ in range(wmax + 1)]
        for u, v, w in zip(us, vs, ws):
            if u != v:
                buckets[w].append((u << 16) | v)
        del us, vs, ws
        for w, bucket in enumerate(buckets):
            for e in bucket:
                a = e >> 16
                b = e & 65535
                ra = a
                while parent[ra] != ra:
                    parent[ra] = parent[parent[ra]]
                    ra = parent[ra]
                rb = b
                while parent[rb] != rb:
                    parent[rb] = parent[parent[rb]]
                    rb = parent[rb]
                if ra != rb:
                    if size[ra] < size[rb]:
                        ra, rb = rb, ra
                    parent[rb] = ra
                    size[ra] += size[rb]
                    total += w
                    taken += 1
                    if taken == need:
                        return total
        return -1

    edges = [(w << 32) | (u << 16) | v
             for u, v, w in zip(us, vs, ws) if u != v]
    del us, vs, ws
    edges.sort()
    for e in edges:
        a = (e >> 16) & 65535
        b = e & 65535
        ra = a
        while parent[ra] != ra:
            parent[ra] = parent[parent[ra]]
            ra = parent[ra]
        rb = b
        while parent[rb] != rb:
            parent[rb] = parent[parent[rb]]
            rb = parent[rb]
        if ra != rb:
            if size[ra] < size[rb]:
                ra, rb = rb, ra
            parent[rb] = ra
            size[ra] += size[rb]
            total += e >> 32
            taken += 1
            if taken == need:
                return total
    return -1


def main():
    try:
        names = listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        ans = solve(data)
        out = "/output/" + (name[:-3] if name.endswith(".in") else name) + ".out"
        try:
            with open(out, "w") as f:
                f.write(str(ans) + "\n")
        except OSError:
            from os import makedirs
            makedirs("/output", exist_ok=True)
            with open(out, "w") as f:
                f.write(str(ans) + "\n")
    else:
        # Local fallback only; grading always mounts /input and /output.
        import sys
        sys.stdout.write(str(solve(sys.stdin.buffer.read())) + "\n")


if __name__ == "__main__":
    main()
