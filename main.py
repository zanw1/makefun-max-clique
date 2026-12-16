import os

def solve_one(n, a):
    full = (1 << n) - 1
    na = [full ^ a[v] ^ (1 << v) for v in range(n)]
    best = 1
    for s in range(8 if n > 8 else n):
        cand = a[s]
        size = 1
        while cand:
            bv = (cand & -cand).bit_length() - 1
            size += 1
            cand &= a[bv]
        if size > best:
            best = size
    bb = [best]
    def expand(depth, cand):
        classes = []
        uncol = cand
        while uncol:
            avail = uncol
            cls = 0
            while avail:
                b = avail & -avail
                cls |= b
                uncol ^= b
                avail &= na[b.bit_length() - 1]
            classes.append(cls)
        cur = bb[0]
        suf = 0
        for k in range(len(classes) - 1, -1, -1):
            if depth + k + 1 <= cur:
                return
            m = classes[k]
            lower = cand ^ suf ^ m
            suf |= m
            prev = -1
            while m:
                v = m.bit_length() - 1
                m ^= 1 << v
                new = a[v] & lower
                if new == prev:
                    continue
                prev = new
                if new:
                    expand(depth + 1, new)
                    cur = bb[0]
                    if depth + k + 1 <= cur:
                        return
                elif depth + 1 > cur:
                    cur = depth + 1
                    bb[0] = cur
    expand(0, full)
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
        order = sorted(range(n), key=lambda v: -deg[v])
        pos = [0] * n
        for i, v in enumerate(order):
            pos[v] = i
        pb = [1 << pos[v] for v in range(n)]
        ao = [0] * n
        for u, v in zip(flat[0::2], flat[1::2]):
            ao[u] |= pb[v]
            ao[v] |= pb[u]
        a = [ao[order[i]] for i in range(n)]
        ans.append(str(solve_one(n, a)))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(ans) + ("\n" if ans else ""))

main()
