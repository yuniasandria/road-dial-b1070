# Road networks: C-scanner parse, packed adjacency, packed heap / Dial buckets.
import os
from heapq import heappop, heappush
from json import loads
from pathlib import Path

_TAB = bytes.maketrans(b" \n\t\r", b",,,,")

def solve(data):
    if b"  " in data or b"\n\n" in data or b"\t" in data:
        a = list(map(int, data.split()))
    else:
        a = loads(b"[" + data.strip().translate(_TAB) + b"]")
    out = []
    i = 1
    for _ in range(a[0] if a else 0):
        n, m, s = a[i], a[i + 1], a[i + 2]
        i += 3
        hubs = a[i:i + s]
        i += s
        adj = [[] for _ in range(n)]
        end = i + 3 * m
        maxw = max(a[i + 2:end:3]) if m else 0
        for u, v, w in zip(a[i:end:3], a[i + 1:end:3], a[i + 2:end:3]):
            if u != v:
                adj[u].append((v << 20) | w)
        i = end
        inf = 1 << 62
        dist = [inf] * n
        cnt = 0
        tot = 0
        if maxw <= 64 and m:
            # Dial circular buckets, width maxw+1 (edge weights are tiny)
            width = maxw + 1
            buckets = [[] for _ in range(width)]
            remaining = 0
            for hub in hubs:
                if dist[hub]:
                    dist[hub] = 0
                    buckets[0].append(hub)
                    remaining += 1
            settled = bytearray(n)
            d = 0
            while remaining:
                bucket = buckets[d % width]
                while bucket:
                    u = bucket.pop()
                    remaining -= 1
                    if settled[u] or dist[u] != d:
                        continue
                    settled[u] = 1
                    cnt += 1
                    tot += d
                    for e in adj[u]:
                        v = e >> 20
                        nd = d + (e & 1048575)
                        if nd < dist[v]:
                            dist[v] = nd
                            buckets[nd % width].append(v)
                            remaining += 1
                d += 1
        else:
            heap = []
            pop = heappop
            push = heappush
            for hub in hubs:
                if dist[hub]:
                    dist[hub] = 0
                    heap.append(hub)
            while heap:
                x = pop(heap)
                u = x & 8191
                d = x >> 13
                if d != dist[u]:
                    continue
                cnt += 1
                tot += d
                for e in adj[u]:
                    v = e >> 20
                    nd = d + (e & 1048575)
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd << 13) | v)
        out.append(f"{cnt} {tot}")
    return "\n".join(out) + "\n"

def main():
    in_dir = None
    for cand in (os.environ.get("MAKEFUN_INPUT_DIR"), os.environ.get("INPUT_DIR"),
                 "/input", "input"):
        if cand and Path(cand).is_dir():
            in_dir = Path(cand)
            break
    files = sorted(in_dir.glob("*.in")) if in_dir else []
    entry_in = os.environ.get("ENTRY_IN")
    if entry_in and Path(entry_in).is_file():
        files = [Path(entry_in)]
    out_dir = None
    for cand in (os.environ.get("MAKEFUN_OUTPUT_DIR"), os.environ.get("OUTPUT_DIR"),
                 "/output", "output"):
        if cand:
            out_dir = Path(cand)
            break
    if not files:
        import sys
        sys.stdout.write(solve(sys.stdin.buffer.read()))
        return
    for f in files:
        text = solve(f.read_bytes())
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / (f.stem + ".out")).write_text(text)
        entry_out = os.environ.get("ENTRY_OUT")
        if entry_out:
            p = Path(entry_out)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)

if __name__ == "__main__":
    main()
