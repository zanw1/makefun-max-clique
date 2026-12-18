import os

BITS = [0] + [1 << (i - 1) for i in range(1, 49)]
BITS1 = BITS[1:]

def solve_one(n, a, deg, order, BITS=BITS, BITS1=BITS1):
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
    NA = [0] + [full - b - x for b, x in zip(BITS1, a)]
    classes = []
    app = classes.append
    uncol = full
    while uncol:
        avail = uncol
        cls = 0
        while avail:
            bl = avail.bit_length()
            cls += BITS[bl]
            avail &= NA[bl]
        app(cls)
        uncol -= cls
    ncls = len(classes)
    if best >= ncls:
        return best
    if ncls - best <= 2:
        cand = full
        size = 0
        for cls in reversed(classes):
            inter = cls & cand
            if inter:
                size += 1
                cand &= A[inter.bit_length()]
                if not cand:
                    break
        if size > best:
            best = size
            if best >= ncls:
                return best
    if ncls - best == 1:
        for s in range(1, 13 if n > 13 else n):
            if deg[order[s]] < best:
                break
            size = greedy(n - s)
            if size > best:
                return size
    else:
        cnt = 0
        for cls in reversed(classes):
            mm = cls
            while mm and cnt < 10:
                bl = mm.bit_length()
                mm -= BITS[bl]
                v = n - bl
                if v:
                    cnt += 1
                    if deg[order[v]] >= best:
                        size = greedy(bl)
                        if size > best:
                            best = size
                            if best >= ncls:
                                return best
            if cnt >= 10:
                break
    def expand(cand, t, classes=None, off=0, A=A, BITS=BITS, NA=NA):
        if classes is None:
            uncol = cand
            cnt = 0
            while uncol and cnt < t:
                avail = uncol
                while avail:
                    bl = avail.bit_length()
                    uncol -= BITS[bl]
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
                    cls += BITS[bl]
                    avail &= NA[bl]
                app(cls)
                uncol -= cls
            off = t
        rem = cand
        k = off + len(classes)
        for m in reversed(classes):
            k -= 1
            if k < t:
                break
            rem -= m
            prev = 0
            while m:
                bl = m.bit_length()
                b = BITS[bl]
                m -= b
                new = A[bl] & rem
                if new:
                    if new | prev == prev:
                        continue
                    prev = new
                    r = expand(new, t - (t > 0))
                    if r >= t:
                        t = r + 1
                        if k < t:
                            break
                elif t == 0:
                    t = 1
        return t
    return expand(full, best, classes)

def main():
    inp = os.getenv("MAKEFUN_INPUT_DIR", "/input")
    out = os.getenv("MAKEFUN_OUTPUT_DIR", "/output")
    for name in os.listdir(inp):
        if name.endswith(".in"):
            break
    data = open(inp + "/" + name, "rb").read()
    ans = []
    app = ans.append
    if data:
        size = len(data)
        x = int.from_bytes(data, "little")
        p01 = int.from_bytes(b"\x01" * size, "little")
        dig = (x >> 4) & p01
        vals = (x & (dig * 15)) * 2561
        dd = dig & (dig >> 8)
        ends = dig ^ dd
        highs = dd & (ends >> 16)
        vals |= highs << 7
        stream = (vals | (((ends | highs) ^ p01) * 255)).to_bytes(
            size, "little").translate(None, delete=b"\xff")
        idx = 1
        total = stream[0]
        if total >= 128:
            total = (total & 127) * 100 + stream[1]
            idx = 2
        for _ in range(total):
            n = stream[idx]
            head = stream[idx + 1]
            idx += 2
            if head >= 128:
                m = (head & 127) * 100 + stream[idx]
                idx += 1
            else:
                m = head
            if m == 0:
                app(1 if n else 0)
                continue
            if m == n * (n - 1) // 2:
                app(n)
                idx += 2 * m
                continue
            flat = stream[idx:idx + 2 * m]
            idx += 2 * m
            rows = [[] for _ in range(n)]
            it = iter(flat)
            for u, w in zip(it, it):
                rows[u].append(w)
                rows[w].append(u)
            deg = list(map(len, rows))
            order = sorted(range(n), key=deg.__getitem__, reverse=True)
            pb = [0] * n
            for v, b in zip(order, BITS[n:0:-1]):
                pb[v] = b
            get = pb.__getitem__
            a = [sum(map(get, rows[v])) for v in reversed(order)]
            app(solve_one(n, a, deg, order))
    txt = "\n".join(map(str, ans)) + ("\n" if ans else "")
    try:
        fd = os.open(out + "/" + name[:-3] + ".out", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o666)
    except FileNotFoundError:
        os.makedirs(out, exist_ok=True)
        fd = os.open(out + "/" + name[:-3] + ".out", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o666)
    os.write(fd, txt.encode())
    os.close(fd)

main()
os._exit(0)
