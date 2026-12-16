import os

def solve_one(n, adj):
    if n < 2:
        return n
    order = sorted(range(n), key=lambda v: -adj[v].bit_count())
    pos = [0] * n
    for i, v in enumerate(order):
        pos[v] = i
    a = [0] * n
    for i, v in enumerate(order):
        m = adj[v]
        nm = 0
        while m:
            b = m & -m
            nm |= 1 << pos[b.bit_length() - 1]
            m ^= b
        a[i] = nm
    full = (1 << n) - 1
    na = [full ^ a[v] ^ (1 << v) for v in range(n)]
    best = 1
    for s in range(8 if n > 8 else n):
        cand = a[s]
        size = 1
        while cand:
            bv = -1
            bd = -1
            m = cand
            while m:
                b = m & -m
                v = b.bit_length() - 1
                d = (a[v] & cand).bit_count()
                if d > bd:
                    bd = d
                    bv = v
                m ^= b
            size += 1
            cand &= a[bv]
        if size > best:
            best = size
    alive = full
    changed = True
    while changed:
        changed = False
        m = alive
        while m:
            b = m & -m
            v = b.bit_length() - 1
            if (a[v] & alive).bit_count() < best:
                alive ^= b
                changed = True
            m ^= b
    if alive.bit_count() <= best:
        return best
    bb = [best]
    def expand(depth, cand):
        verts = []
        cols = []
        uncol = cand
        colour = 0
        while uncol:
            colour += 1
            avail = uncol
            while avail:
                b = avail & -avail
                v = b.bit_length() - 1
                verts.append(v)
                cols.append(colour)
                uncol ^= b
                avail &= na[v]
        rest = cand
        cur = bb[0]
        for i in range(len(verts) - 1, -1, -1):
            if depth + cols[i] <= cur:
                return
            v = verts[i]
            rest ^= 1 << v
            new = a[v] & rest
            if new:
                expand(depth + 1, new)
                cur = bb[0]
            elif depth + 1 > cur:
                cur = depth + 1
                bb[0] = cur

    expand(0, alive)
    return bb[0]

def main():
    inp = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = [f for f in os.listdir(inp) if f.endswith(".in")][0]
    nums = list(map(int, open(os.path.join(inp, name), "rb").read().split()))
    idx = 1
    ans = []
    for _ in range(nums[0] if nums else 0):
        n = nums[idx]
        m = nums[idx + 1]
        idx += 2
        if m == 0:
            ans.append("1" if n else "0")
            continue
        if m == n * (n - 1) // 2:
            ans.append(str(n))
            idx += 2 * m
            continue
        adj = [0] * n
        for _ in range(m):
            u = nums[idx]
            v = nums[idx + 1]
            idx += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        ans.append(str(solve_one(n, adj)))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(ans) + ("\n" if ans else ""))

main()
