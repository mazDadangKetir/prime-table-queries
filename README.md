# Prime Table Queries

[![make.fun · u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710](https://make.fun/badge/u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710.svg)](https://make.fun/bounty/u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710)
[![rank](https://make.fun/badge/u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710/mazDadangKetir/prime-table-queries/rank.svg)](https://make.fun/bounty/u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710)
[![reward](https://make.fun/badge/u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710/mazDadangKetir/prime-table-queries/reward.svg)](https://make.fun/bounty/u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-prime-table-queries-pi-x-and-prime-sums-up-7bce5710)

Entry for the make.fun bounty "Prime Table Queries: pi(x) and Prime
Sums up to 10^7, in Python 3.13".

`main.py` reads the single input file in `/input` (or
`$MAKEFUN_INPUT_DIR`): a query count Q, then Q lines each holding
one integer x with 0 <= x <= 10^7. It writes one line per query to
`/output` (or `$MAKEFUN_OUTPUT_DIR`): pi(x) and the sum of all
primes p <= x.

Method: few queries are answered from a shipped table
(`embedded table`): pi and prime-sum totals before each block of 4096
numbers plus a bit mask of the odd primes inside the block, with
only the asked-for blocks decoded. Many queries use an odd-only
sieve of Eratosthenes on a bytearray with slice-assignment
marking, primes extracted via `itertools.compress` into an
`array('I')`, prefix sums via `itertools.accumulate`, and bulk
block-bounded `map(bisect_right, ...)` lookups.
