import gc
import os
from operator import itemgetter


def last_link(parent, buckets):
    # Only two components remain. Find the cheapest edge across their cut.
    group = []
    for a in range(len(parent)):
        while parent[a] >= 0:
            a = parent[a]
        group.append(a)
    for edges in buckets:
        w = min((w for a, b, w in edges if group[a] != group[b]), default=None)
        if w is not None:
            return w
    return None


def solve(f):
    n, m = map(int, f.readline().split())
    if n == 1:
        return 0
    if m < n - 1:
        return -1

    fields = f.read().split()
    # Require exactly m triples before sampling weights or consuming the iterator.
    if len(fields) != 3 * m:
        return -1
    # Aim for 11 significant bits. A larger unseen weight goes in the
    # overflow bucket, which is always sorted on the full weight.
    # Sample up to 64 edges across the file so a light prefix cannot
    # by itself force most weights into the overflow bucket.
    stride = 3 * ((m + 63) // 64)
    shift = max(0, max(map(int, fields[2::stride])).bit_length() - 11)
    values = map(int, fields)
    del fields
    buckets = [[] for _ in range(2049)]
    if shift == 51:  # All legal weights fit.
        for edge in zip(values, values, values):
            buckets[edge[2] >> 51].append(edge)
    else:
        for edge in zip(values, values, values):
            i = edge[2] >> shift
            buckets[i if i < 2048 else 2048].append(edge)

    # Roots store negative sizes. All other entries are parent indices.
    parent = [-1] * n
    dense_graph = m > 16 * n
    weight = itemgetter(2)
    total = 0
    for i, edges in enumerate(buckets):
        if not edges:
            continue
        if dense_graph and n == 2:
            w = last_link(parent, buckets[i:])
            return -1 if w is None else total + w
        if shift or i == 2048:
            edges.sort(key=weight)
        for a, b, w in edges:
            while (x := parent[a]) >= 0:
                if (y := parent[x]) < 0:
                    a, x = x, y
                    break
                parent[a] = a = y
            while (y := parent[b]) >= 0:
                if (z := parent[y]) < 0:
                    b, y = y, z
                    break
                parent[b] = b = z
            if a != b:
                if x > y:
                    a, b = b, a
                parent[a] = x + y
                parent[b] = a
                total += w
                n -= 1
                if n == 1:
                    return total
    return -1


def main():
    src = os.getenv('MAKEFUN_INPUT_DIR', '/input')
    dst = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
    if os.path.isdir(src):
        src = os.path.join(src, next(f for f in os.listdir(src) if f.endswith('.in')))
    name = os.path.basename(src)[:-3] + '.out'
    with open(src, 'rb') as f:
        answer = solve(f)
    with open(os.path.join(dst, name), 'wb') as f:
        f.write(b'%d\n' % answer)


# The graph contains no reference cycles. Avoid GC scans of all edge tuples.
gc.disable()
main()
