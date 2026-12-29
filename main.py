"""Prime Table Queries: pi(x) and the sum of primes <= x.

Input file format:
    line 1: Q, the number of queries
    next Q lines: one integer x each, 0 <= x <= 10^7

Output: Q lines, in input order, each holding pi(x) and sum(x):
the count and the sum of all primes p <= x.

Method: an odd-only sieve of Eratosthenes on a bytearray, marking
multiples with slice assignment so the marking runs in C. The sieve
only goes up to the largest query. How queries are answered then
depends on how many there are, because the expensive stages differ
(measured locally at limit 10^7: sieve ~10 ms, extracting all
664579 primes ~130 ms, prefix sums ~50 ms, one bisect+format per
query ~1.2 us):

* Few queries against a large limit: extracting every prime and
  building prefix sums would dwarf the answering work, so instead
  cumulative count/sum are precomputed per block of 4096 numbers
  (block sums via sum(compress(...)), ~125 ms total) and each query
  adds a correction scan inside its own block only.
* Many queries: primes go into an array('I') via itertools.compress
  (selectors are the sieve itself, no sliced copy; sieve[0] = 0
  already excludes 1) and prefix sums via itertools.accumulate
  (a list while queries are under ~60k, since it builds faster;
  an array('Q') above that, since its lookups are faster). A table
  of pi at every 1024-boundary then
  bounds each bisect_right to the ~64 primes of one block instead
  of all 664579, and lines are formatted in the same single pass.
* In between: the same primes/prefix arrays, answered by one
  comprehension over map(bisect_right, ...) that formats each line
  as its count arrives, so no intermediate counts list is built
  and traversed twice.
"""

import os
from array import array
from bisect import bisect_right
from itertools import accumulate, compress, repeat
from math import isqrt


def _block_answers(queries, sieve, size):
    """Answer few queries from per-block cumulative count/sum.

    Block k covers odd indices [2048k, 2048k+2048), i.e. numbers
    [4096k, 4096k+4096). base_count[k]/base_sum[k] hold pi/sum for
    everything before block k, seeded with the prime 2 (the sieve
    itself only tracks odd numbers, and sieve[0] = 0 excludes 1).
    """
    base_count = [1]
    base_sum = [2]
    count = 1
    total = 2
    for start in range(0, size, 2048):
        end = start + 2048
        count += sieve.count(1, start, end)
        total += sum(compress(range(2 * start + 1, 2 * min(end, size) + 1, 2),
                               sieve[start:end]))
        base_count.append(count)
        base_sum.append(total)

    view = memoryview(sieve)
    lines = []
    append = lines.append
    for q in queries:
        if q < 2:
            append("0 0")
            continue
        k = q >> 12
        start = k << 11
        end = (q + 1) // 2  # sieve indices i with 2*i+1 <= q are i < end
        c = base_count[k] + sieve.count(1, start, end)
        s = base_sum[k] + sum(compress(range(2 * start + 1, q + 1, 2),
                                       view[start:end]))
        append(f"{c} {s}")
    return ("\n".join(lines) + "\n").encode()


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    if nums[0] <= 0:
        return b""
    del nums[nums[0] + 1:]  # ignore anything past the Q queries
    queries = nums[1:]
    if not queries:
        return b""
    limit = max(queries)
    if limit < 2:
        return b"0 0\n" * len(queries)

    # Index i stands for the odd number 2*i+1; i=0 is 1, not prime.
    size = (limit + 1) // 2
    sieve = bytearray(b"\x01") * size
    sieve[0] = 0
    for i in range(3, isqrt(limit) + 1, 2):
        if sieve[i // 2]:
            start = (i * i) // 2
            sieve[start::i] = b"\x00" * ((size - 1 - start) // i + 1)

    # The block path saves the prime extraction + prefix sums
    # (~55 ms at limit 10^7) but pays a within-block scan per query,
    # so it only wins when queries are few relative to the limit.
    if len(queries) <= 800 and limit >= 12000 * len(queries):
        return _block_answers(queries, sieve, size)

    primes = array("I", [2])
    primes.extend(compress(range(1, limit + 1, 2), sieve))
    if len(queries) < 60000:
        prefix = list(accumulate(primes, initial=0))
    else:
        prefix = array("Q", accumulate(primes, initial=0))

    if len(queries) >= 20000:
        # table[k] = pi(1024k - 1), so a query in block k bisects
        # only primes[table[k]:table[k+1]].
        table = [0]
        table.extend(map(bisect_right, repeat(primes),
                         range(1023, limit + 1024, 1024)))
        lines = []
        append = lines.append
        for q in queries:
            if q < 2:
                append("0 0")
                continue
            k = q >> 10
            c = bisect_right(primes, q, table[k], table[k + 1])
            append(f"{c} {prefix[c]}")
        return ("\n".join(lines) + "\n").encode()

    lines = [f"{c} {prefix[c]}"
             for c in map(bisect_right, repeat(primes), queries)]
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
