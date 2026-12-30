"""Prime Table Queries: pi(x) and the sum of primes <= x.

Input: line 1 is Q, then Q lines each holding one integer x with
0 <= x <= 10^7. Output: Q lines, in input order, each holding
pi(x) and sum(x), the count and sum of all primes p <= x.

Two paths, chosen by how many queries there are:

* Few queries: a shipped table (table.txt) holds, for each block
  of 4096 numbers, pi and the prime sum before the block (the two
  header lines, base85 of packed arrays) and a 2048-bit mask of
  the odd primes inside the block (one base85 record per block).
  Only the records of blocks that are actually asked for are
  decoded, so a handful of queries against the full 10^7 range
  costs milliseconds instead of a whole sieve plus extraction of
  all 664579 primes.
* Many queries: an odd-only sieve of Eratosthenes on a bytearray
  (slice-assignment marking, so marking runs in C), primes
  extracted with itertools.compress into an array('I'), prefix
  sums with itertools.accumulate, and every query answered in
  bulk: a table of pi at each 1024-boundary bounds each
  bisect_right to about 64 primes, and the bounds for all queries
  are built with map() so the whole lookup runs in C loops
  instead of a Python loop per query.
"""

import os
import operator
from array import array
from base64 import b85decode
from bisect import bisect_right
from itertools import accumulate, compress, repeat
from math import isqrt

_BLOCK = 4096
_RECORD = 321  # 320 base85 chars + newline


def _table_answers(queries):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "table.txt")
    with open(path, "rb") as handle:
        data = handle.read()
    head_pi, head_sum, records = data.split(b"\n", 2)
    pi_before = array("I")
    pi_before.frombytes(b85decode(head_pi))
    sum_before = array("Q")
    sum_before.frombytes(b85decode(head_sum))
    masks = {}
    lines = []
    append = lines.append
    for q in queries:
        if q < 2:
            append("0 0")
            continue
        block = q >> 12
        mask = masks.get(block)
        if mask is None:
            start = block * _RECORD
            mask = int.from_bytes(
                b85decode(records[start:start + 320]), "little")
            masks[block] = mask
        # Odd numbers block*4096+1, +3, ... up to q: that many bits.
        bits = (q - (block << 12) + 1) // 2
        if bits < 2048:
            mask &= (1 << bits) - 1
        count = pi_before[block] + mask.bit_count()
        total = sum_before[block]
        if block == 0:  # totals before block 0 exclude the prime 2
            count += 1
            total += 2
        base = (block << 12) + 1
        while mask:
            low = mask & -mask
            total += base + 2 * (low.bit_length() - 1)
            mask -= low
        append(f"{count} {total}")
    return ("\n".join(lines) + "\n").encode()


def solve(data):
    nums = list(map(int, data.split()))
    if not nums or nums[0] <= 0:
        return b""
    del nums[nums[0] + 1:]  # ignore anything past the Q queries
    queries = nums[1:]
    if not queries:
        return b""
    limit = max(queries)
    if limit < 2:
        return b"0 0\n" * len(queries)

    # Extracting every prime costs ~0.18 s however few queries
    # there are; the shipped table answers few queries directly.
    if len(queries) <= 2000 and limit >= 50000:
        return _table_answers(queries)

    # Index i stands for the odd number 2*i+1; i=0 is 1, not prime.
    size = (limit + 1) // 2
    sieve = bytearray(b"\x01") * size
    sieve[0] = 0
    for i in range(3, isqrt(limit) + 1, 2):
        if sieve[i // 2]:
            start = (i * i) // 2
            sieve[start::i] = b"\x00" * ((size - 1 - start) // i + 1)

    primes = array("I", [2])
    primes.extend(compress(range(1, limit + 1, 2), sieve))
    prefix = list(accumulate(primes, initial=0))
    # Sentinels let every bounded bisect use hi = lo + 200 safely:
    # a 1024-block holds well under 200 primes.
    primes.extend([10 ** 9] * 256)

    if len(queries) >= 20000:
        # table[k] = pi(1024k - 1); a query in block k bisects
        # only the primes of that block. All bounds are built in
        # bulk with map(), so no Python loop runs per query here.
        table = [0]
        table.extend(map(bisect_right, repeat(primes),
                         range(1023, limit + 1024, 1024)))
        blocks = list(map(operator.rshift, queries, repeat(10)))
        lo = list(map(table.__getitem__, blocks))
        hi = list(map(operator.add, lo, repeat(200)))
        counts = list(map(bisect_right, repeat(primes), queries,
                          lo, hi))
    else:
        counts = list(map(bisect_right, repeat(primes), queries))

    lines = [f"{c} {prefix[c]}" for c in counts]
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
