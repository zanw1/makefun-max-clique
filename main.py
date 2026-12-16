import os

BITS = [0] + [1 << (i - 1) for i in range(1, 49)]

def solve_one(n, a, deg, order):
    full = (1 << n) - 1
    A = [0] + a
    NA = [0] + [full ^ x ^ (1 << i) for i, x in enumerate(a)]
    def greedy(s):
        cand = a[s]
        size = 1
        while cand:
            bv = (cand & -cand).bit_length() - 1
            size += 1
            cand &= a[bv]
        return size
    best = greedy(0)
    classes = []
    app = classes.append
    uncol = full
    while uncol:
        avail = uncol
        cls = 0
        while avail:
            b = avail & -avail
            cls |= b
            avail &= NA[b.bit_length()]
        app(cls)
        uncol ^= cls
    if best >= len(classes):
        return best
    if len(classes) - best == 1:
        for s in range(1, 8 if n > 8 else n):
            if deg[order[s]] < best:
                break
            size = greedy(s)
            if size > best:
                return size
    else:
        starts = []
        for cls in reversed(classes):
            mm = cls
            while mm and len(starts) < 7:
                b = mm & -mm
                mm ^= b
                v = b.bit_length() - 1
                if v:
                    starts.append(v)
            if len(starts) >= 7:
                break
        for s in starts:
            if deg[order[s]] >= best:
                size = greedy(s)
                if size > best:
                    best = size
                    if best >= len(classes):
                        return best
    bb = [best]
    def expand(depth, cand, classes=None):
        if classes is None:
            classes = []
            uncol = cand
            app = classes.append
            while uncol:
                avail = uncol
                cls = 0
                while avail:
                    b = avail & -avail
                    cls |= b
                    avail &= NA[b.bit_length()]
                app(cls)
                uncol ^= cls
        cur = bb[0]
        rem = cand
        for k in range(len(classes) - 1, -1, -1):
            if depth + k + 1 <= cur:
                return
            m = classes[k]
            rem ^= m
            prev = 0
            while m:
                bl = m.bit_length()
                m ^= BITS[bl]
                new = A[bl] & rem
                if new:
                    if new | prev == prev:
                        continue
                    prev = new
                    expand(depth + 1, new)
                    cur = bb[0]
                    if depth + k + 1 <= cur:
                        return
                elif depth + 1 > cur:
                    cur = depth + 1
                    bb[0] = cur
    expand(0, full, classes)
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
        flat = nums[idx:idx + 2 * m]
        idx += 2 * m
        deg = [0] * n
        for x in flat:
            deg[x] += 1
        order = sorted(range(n), key=deg.__getitem__, reverse=True)
        pb = [0] * n
        for i, v in enumerate(order):
            pb[v] = 1 << i
        ao = [0] * n
        it = iter(flat)
        for u, v in zip(it, it):
            ao[u] |= pb[v]
            ao[v] |= pb[u]
        a = [ao[i] for i in order]
        ans.append(str(solve_one(n, a, deg, order)))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(ans) + ("\n" if ans else ""))

main()
