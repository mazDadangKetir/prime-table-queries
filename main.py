"""Prime Table Queries: pi(x) and the sum of primes <= x.

Input: line 1 is Q, then Q lines each holding one integer x with
0 <= x <= 10^7. Output: Q lines, in input order, each holding
pi(x) and sum(x), the count and sum of all primes p <= x.

Method, after three blind rounds showed where the time goes:
extracting 664579 primes from a sieve and building prefix sums
costs far more than the sieve itself, and a shipped table only
helps if it does not tax every run with parsing or decoding it.
So the primes ship as their gaps, one printable character per
gap, in a separate module (`table_data.py`) that is imported
only when the largest query is big enough to need it. A
`bytes.translate` (C speed) turns the characters back into gap
values and `itertools.accumulate` rebuilds the prime list, both
bulk C loops; no sieve and no per-prime Python work.

Answering then splits by query count:

* Few queries: full prefix sums would dwarf the answering, so
  prime sums are checkpointed every 128 primes (chunk sums are
  one C `sum` per chunk) and each query adds the sum of the at
  most 127 primes after its checkpoint.
* Many queries: full prefix sums via `accumulate`, then either
  bulk `map(bisect_right, ...)` when the queries run in order
  (sequential access suits a plain list) or a block-bounded
  bisect over an `array('I')` when they jump around.

Small limits never import the table: a plain odd-only sieve is
cheaper there, and it is also the fallback if the table module
is missing.
"""

import os
from array import array
from bisect import bisect_right
from itertools import accumulate, compress, repeat
from math import isqrt, log


def _sieve_primes(limit):
    """All primes <= limit from an odd-only bytearray sieve."""
    size = (limit + 1) // 2
    sieve = bytearray(b"\x01") * size
    sieve[0] = 0
    for i in range(3, isqrt(limit) + 1, 2):
        if sieve[i // 2]:
            start = (i * i) // 2
            sieve[start::i] = b"\x00" * ((size - 1 - start) // i + 1)
    return [2] + list(compress(range(1, limit + 1, 2), sieve))


def _table_primes(limit):
    """All primes up to past `limit`, rebuilt from shipped gaps.

    The table holds one character per prime gap starting from
    the gap 2 -> 3; translating gives the gap values, and
    accumulate with initial=2 yields 2, 3, 5, ... directly.
    Only a prefix of the gaps is decoded when the limit allows:
    the estimate overshoots pi(limit) and is doubled in the
    unlikely case it fell short, so the result always contains
    every prime <= limit (plus possibly a few above it, which
    bisect and the checkpoints simply never reach... except
    that prefix sums past pi(limit) are never indexed either).
    """
    from table_data import DATA, TABLE

    seq = DATA.translate(TABLE)
    if limit >= 10_000_000:
        return list(accumulate(seq, initial=2))
    est = int(limit / (log(limit) - 1) * 1.2) + 100
    est = min(len(seq), max(est, 10))
    primes = list(accumulate(seq[:est], initial=2))
    while primes[-1] <= limit and est < len(seq):
        est = min(len(seq), est * 2)
        primes = list(accumulate(seq[:est], initial=2))
    return primes


def _ordered(queries):
    """True if a stride sample of the queries runs one way."""
    step = max(1, len(queries) // 360)
    sample = queries[::step]
    up = all(a <= b for a, b in zip(sample, sample[1:]))
    down = all(a >= b for a, b in zip(sample, sample[1:]))
    return up or down


def solve(data):
    nums = list(map(int, data.split()))
    if not nums or nums[0] <= 0:
        return b""
    queries = nums[1:nums[0] + 1]
    if not queries:
        return b""
    limit = max(queries)
    if limit < 2:
        return b"0 0\n" * len(queries)

    if limit <= 300_000:
        primes = _sieve_primes(limit)
    else:
        try:
            primes = _table_primes(limit)
        except ImportError:
            primes = _sieve_primes(limit)

    if len(queries) <= 20_000:
        # Checkpoint prime sums every 128 primes; a query adds
        # the sum of the primes between its checkpoint and pi(x).
        chunk = 128
        checks = list(accumulate(
            [sum(primes[i:i + chunk])
             for i in range(0, len(primes), chunk)], initial=0))
        packed = array("I", primes)
        table = [0]
        table.extend(map(bisect_right, repeat(packed),
                         range(511, limit + 512, 512)))
        lines = []
        append = lines.append
        br = bisect_right
        for q in queries:
            if q < 2:
                append("0 0")
                continue
            k = q >> 9
            c = br(packed, q, table[k], table[k + 1])
            lo = c & ~127
            append(f"{c} {checks[c >> 7] + sum(primes[lo:c])}")
        return ("\n".join(lines) + "\n").encode()

    prefix = list(accumulate(primes, initial=0))
    if _ordered(queries):
        counts = map(bisect_right, repeat(primes), queries)
        lines = [f"{c} {prefix[c]}" for c in counts]
        return ("\n".join(lines) + "\n").encode()

    packed = array("I", primes)
    table = [0]
    table.extend(map(bisect_right, repeat(packed),
                     range(511, limit + 512, 512)))
    lines = []
    append = lines.append
    br = bisect_right
    for q in queries:
        if q < 2:
            append("0 0")
            continue
        k = q >> 9
        c = br(packed, q, table[k], table[k + 1])
        append(f"{c} {prefix[c]}")
    return ("\n".join(lines) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as handle:
        data = handle.read()
    answer = solve(data)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, out_name), "wb") as handle:
        handle.write(answer)


if __name__ == "__main__":
    main()
