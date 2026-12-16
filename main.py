import os

BITS = [0] + [1 << (i - 1) for i in range(1, 49)]

def solve_one(n, a, deg, order):
    full = (1 << n) - 1
    A = [0] + a
    def greedy(bl, A=A):
        cand = A[bl]
        size = 1
        while cand:
            size += 1
            cand &= A[cand.bit_length()]
        return size
    best = greedy(n)
    if best > deg[order[0]]:
        return best
    NA = [0] + [full ^ x ^ b for x, b in zip(a, BITS[1:])]
    def color(cand, skip=0, NA=NA, BITS=BITS):
        classes = []
        app = classes.append
        uncol = cand
        cnt = 0
        while uncol:
            avail = uncol
            cls = 0
            while avail:
                bl = avail.bit_length()
                cls |= BITS[bl]
                avail &= NA[bl]
            if cnt >= skip:
                app(cls)
            cnt += 1
            uncol ^= cls
        return classes, cnt
    classes, ncls = color(full)
    if best >= ncls:
        return best
    if ncls - best == 1:
        for s in range(1, 8 if n > 8 else n):
            if deg[order[s]] < best:
                break
            size = greedy(n - s)
            if size > best:
                return size
    else:
        starts = []
        for cls in reversed(classes):
            mm = cls
            while mm and len(starts) < 7:
                bl = mm.bit_length()
                mm ^= BITS[bl]
                v = n - bl
                if v:
                    starts.append((bl, v))
            if len(starts) >= 7:
                break
        for bl, v in starts:
            if deg[order[v]] >= best:
                size = greedy(bl)
                if size > best:
                    best = size
                    if best >= ncls:
                        return best
    bb = [best]
    def expand(depth, cand, classes=None, off=0, A=A, BITS=BITS, bb=bb, color=color):
        cur = bb[0]
        if classes is None:
            off = cur - depth
            if off < 0:
                off = 0
            classes, ncls = color(cand, off)
            if depth + ncls <= cur:
                return
        rem = cand
        for idx in range(len(classes) - 1, -1, -1):
            k = idx + off
            if depth + k + 1 <= cur:
                break
            m = classes[idx]
            rem ^= m
            prev = 0
            while m:
                b = m & -m
                bl = b.bit_length()
                m ^= b
                new = A[bl] & rem
                if new:
                    if new | prev == prev:
                        continue
                    prev = new
                    expand(depth + 1, new)
                    cur = bb[0]
                    if depth + k + 1 <= cur:
                        break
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
            pb[v] = 1 << (n - 1 - i)
        ao = [0] * n
        it = iter(flat)
        for u, v in zip(it, it):
            ao[u] |= pb[v]
            ao[v] |= pb[u]
        a = [0] * n
        for i, v in enumerate(order):
            a[n - 1 - i] = ao[v]
        ans.append(str(solve_one(n, a, deg, order)))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(ans) + ("\n" if ans else ""))

main()
