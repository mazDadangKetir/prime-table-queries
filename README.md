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

Method: the primes ship as their gaps, one printable character
per gap in `table_data.py`, imported only for large limits;
`bytes.translate` plus `itertools.accumulate` rebuild the prime
list in bulk C loops, with no sieve and no per-prime Python
work. Few queries use prime-sum checkpoints every 128 primes;
many queries use full prefix sums with bulk or block-bounded
`bisect_right` lookups. Small limits use a plain odd-only sieve
and never import the table.
