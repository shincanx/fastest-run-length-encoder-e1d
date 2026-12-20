import os


def emit(out, ch, cnt):
    out.append(ch)
    if cnt < 10:
        out.append(48 + cnt)
    else:
        out.extend(str(cnt).encode())


def plain(data, out):
    app = out.append
    ext = out.extend
    prev = 0
    cnt = 0
    for c in data:
        if c == prev:
            cnt += 1
        else:
            if cnt:
                app(prev)
                if cnt < 10:
                    app(48 + cnt)
                else:
                    ext(str(cnt).encode())
            prev = c
            cnt = 1
    if cnt:
        app(prev)
        if cnt < 10:
            app(48 + cnt)
        else:
            ext(str(cnt).encode())
    return out


def no_repeat(block):
    x = int.from_bytes(block, "big")
    y = x ^ (x >> 8)
    return y.to_bytes(len(block), "big").count(0) == 0


def segmented(data, out):
    # Low repeat density: stretches between repeat clusters are all
    # length-1 runs and interleave in C; only clusters need Python work.
    # A zero byte at position i of the shifted XOR means data[i] equals
    # data[i-1], so a zero cluster r..e-1 is one run data[r-1:e].
    n = len(data)
    x = int.from_bytes(data, "big")
    yb = (x ^ (x >> 8)).to_bytes(n, "big")
    ones = b"1" * n
    app = out.append
    ext = out.extend
    find = yb.find
    pos = 0
    r = find(0, 1)
    while r >= 0:
        e = r + 1
        while e < n and yb[e] == 0:
            e += 1
        m = (r - 1) - pos
        if m:
            chunk = bytearray(2 * m)
            chunk[0::2] = data[pos:r - 1]
            chunk[1::2] = ones[:m]
            out += chunk
        cnt = e - r + 1
        app(data[r - 1])
        if cnt < 10:
            app(48 + cnt)
        else:
            ext(str(cnt).encode())
        pos = e
        r = find(0, e + 1) if e + 1 < n else -1
    m = n - pos
    if m:
        chunk = bytearray(2 * m)
        chunk[0::2] = data[pos:]
        chunk[1::2] = ones[:m]
        out += chunk
    return out


def chunked(data, out):
    ones = b"1" * 262144
    pend = -1
    pcnt = 0
    n = len(data)
    pos = 0
    while pos < n:
        block = data[pos:pos + 262144]
        pos += 262144
        if len(block) > 1 and no_repeat(block):
            body = block
            if pend >= 0:
                if body[0] == pend:
                    pcnt += 1
                    body = body[1:]
                emit(out, pend, pcnt)
                pend = -1
                pcnt = 0
            if body:
                m = len(body) - 1
                if m:
                    chunk = bytearray(2 * m)
                    chunk[0::2] = body[:m]
                    chunk[1::2] = ones[:m]
                    out += chunk
                pend = body[-1]
                pcnt = 1
        else:
            for c in block:
                if c == pend:
                    pcnt += 1
                else:
                    if pcnt:
                        emit(out, pend, pcnt)
                    pend = c
                    pcnt = 1
    if pcnt:
        emit(out, pend, pcnt)
    return out


def encode(data):
    n = len(data)
    out = bytearray()
    if n < 8192:
        return plain(data, out)
    # Sample start / middle / end to estimate repeat density.
    repeats = 0
    pairs = 0
    for start in (0, n // 2 - 2048, n - 4096):
        s = data[start:start + 4096]
        x = int.from_bytes(s, "big")
        y = x ^ (x >> 8)
        repeats += y.to_bytes(len(s), "big").count(0)
        pairs += len(s) - 1
    if repeats == 0:
        return chunked(data, out)
    if repeats * 16 < pairs:
        return segmented(data, out)
    if repeats == pairs and data.count(data[:1]) == n:
        out.append(data[0])
        out.extend(str(n).encode())
        return out
    return plain(data, out)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    if data[-1:] == b"\n":
        data = data[:-1]
        if data[-1:] == b"\r":
            data = data[:-1]
    elif data[-1:] == b"\r":
        data = data[:-1]
    out = encode(data)
    out.append(10)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
        f.write(out)


main()
