import os

BITS = [0] + [1 << (i - 1) for i in range(1, 49)]
BITS1 = BITS[1:]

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
    NA = [0] + [full ^ x ^ b for x, b in zip(a, BITS1)]
    def color(cand, NA=NA, BITS=BITS):
        classes = []
        app = classes.append
        uncol = cand
        while uncol:
            avail = uncol
            cls = 0
            while avail:
                bl = avail.bit_length()
                cls |= BITS[bl]
                avail &= NA[bl]
            app(cls)
            uncol ^= cls
        return classes
    classes = color(full)
    ncls = len(classes)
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
    def expand(cand, t, classes=None, off=0, A=A, BITS=BITS, NA=NA):
        if classes is None:
            uncol = cand
            cnt = 0
            while uncol and cnt < t:
                avail = uncol
                while avail:
                    bl = avail.bit_length()
                    uncol ^= BITS[bl]
                    avail &= NA[bl]
                cnt += 1
            if not uncol:
                return t
            classes = []
            app = classes.append
            while uncol:
                avail = uncol
                cls = 0
                while avail:
                    bl = avail.bit_length()
                    cls |= BITS[bl]
                    avail &= NA[bl]
                app(cls)
                cnt += 1
                uncol ^= cls
            if cnt <= t:
                return t
            off = t
        rem = cand
        k = off + len(classes)
        for m in reversed(classes):
            k -= 1
            if k < t:
                break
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
                    r = expand(new, t - 1 if t else 0)
                    if r >= t:
                        t = r + 1
                        if k < t:
                            break
                elif t == 0:
                    t = 1
        return t
    return expand(full, best, classes)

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
        rows = [[] for _ in range(n)]
        it = iter(flat)
        for u, v in zip(it, it):
            rows[u].append(v)
            rows[v].append(u)
        deg = [len(r) for r in rows]
        order = sorted(range(n), key=deg.__getitem__, reverse=True)
        pb = [0] * n
        for i, v in enumerate(order):
            pb[v] = 1 << (n - 1 - i)
        get = pb.__getitem__
        a = [sum(map(get, rows[v])) for v in reversed(order)]
        ans.append(str(solve_one(n, a, deg, order)))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(ans) + ("\n" if ans else ""))

main()
