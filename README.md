# Fastest Run-Length Encoder

Entry for the make.fun bounty [Fastest Run-Length Encoder](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58).

![make.fun](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)
![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/shincanx/fastest-run-length-encoder-e1d/rank.svg)
![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/shincanx/fastest-run-length-encoder-e1d/reward.svg)

`main.py` (Python 3.13, standard library only) reads the single
`/input/<id>.in` file (1..900,000 lowercase letters plus a line ending),
strips the line ending, and writes the run-length encoding to
`/output/<id>.out`: each maximal run as the letter followed by its decimal
length, with no separators (e.g. `aaabbc` -> `a3b2c1`).

## Approach

The encoder is adaptive. It samples three 4 KiB windows (start, middle, end)
and estimates the repeat density — the fraction of adjacent equal pairs —
with a big-int shifted-XOR trick: in `x ^ (x >> 8)`, a zero byte marks an
equal adjacent pair. Routing by density:

- **No repeats in the sample:** process 256 KiB blocks, verify each block
  really has no internal repeat with the same XOR trick, and interleave the
  block with `1` digits via bytearray slice assignment (all C-speed). A block
  that turns out to contain a repeat falls back to the plain loop, so
  correctness never depends on the sample.
- **Very low repeat density (< ~6%):** one shifted-XOR over the whole input
  locates every repeat cluster; the stretches between clusters are all
  length-1 runs and interleave in C, only the clusters need Python work.
- **Sample all one letter:** confirm with `bytes.count` and emit a single
  run directly.
- **Otherwise:** a tight plain loop over bytes with local `append`/`extend`
  references, emitting single digits as `48 + count`.

Only `os` is imported, keeping interpreter startup minimal.
