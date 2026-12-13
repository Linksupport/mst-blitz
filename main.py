import os

def main():
    inp = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outp = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if os.path.isdir(inp):
        for fn in os.listdir(inp):
            if fn.endswith(".in"):
                fin = os.path.join(inp, fn)
                break
    else:
        fin = inp
    with open(fin, "rb") as f:
        tok = f.read().split()
    n = int(tok[0]); m = int(tok[1])
    fout = os.path.join(outp, os.path.basename(fin)[:-3] + ".out")
    if n == 1:
        with open(fout, "wb") as f:
            f.write(b"0\n")
        return
    # pack (w, u, v) into one int: w<<32 | u<<16 | v (n<=50000 fits 16 bits,
    # w<2^62 fits with room), so we sort plain ints instead of tuples
    codes = [(w << 32) | (a << 16) | b
             for w, a, b in zip(map(int, tok[4::3]), map(int, tok[2::3]), map(int, tok[3::3]))]
    codes.sort()
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for c in codes:
        a = (c >> 16) & 0xffff
        b = c & 0xffff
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
            total += c >> 32
            taken += 1
            if taken == need:
                break
    if taken != need:
        total = -1
    with open(fout, "wb") as f:
        f.write(b"%d\n" % total)

main()
