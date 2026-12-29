"""Prime Table Queries: pi(x) and the sum of primes <= x.

Input file format:
    line 1: Q, the number of queries
    next Q lines: one integer x each, 0 <= x <= 10^7

Output: Q lines, in input order, each holding pi(x) and sum(x):
the count and the sum of all primes p <= x.

Method: an odd-only sieve of Eratosthenes on a bytearray, marking
multiples with slice assignment so the marking runs in C. The sieve
only goes up to the largest query. Primes are extracted with
itertools.compress into an array('I') (binary search over an array
is markedly faster than over a list here), prefix sums are built
with itertools.accumulate into an array('Q'), and every query is
answered in bulk: map(bisect_right, ...) for the counts, then
map("{} {}".format, ...) for the output lines, so the per-query
work stays in C calls instead of a Python loop.
"""

import os
from array import array
from bisect import bisect_right
from itertools import accumulate, compress, repeat


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    queries = nums[1:1 + nums[0]]
    if not queries:
        return b""
    limit = max(queries)
    if limit < 2:
        return b"0 0\n" * len(queries)

    # Index i stands for the odd number 2*i+1; i=0 is 1, not prime.
    size = (limit + 1) // 2
    sieve = bytearray(b"\x01") * size
    sieve[0] = 0
    for i in range(3, int(limit ** 0.5) + 1, 2):
        if sieve[i // 2]:
            start = (i * i) // 2
            sieve[start::i] = b"\x00" * ((size - 1 - start) // i + 1)

    primes = array("I", [2])
    primes.extend(compress(range(3, limit + 1, 2), sieve[1:]))
    prefix = array("Q", [0])
    prefix.extend(accumulate(primes))

    counts = map(bisect_right, repeat(primes), queries)
    counts = list(counts)
    lines = map("{} {}".format, counts, map(prefix.__getitem__, counts))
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
