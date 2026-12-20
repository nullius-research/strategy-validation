#!/bin/bash
# Test AB run 01: exactly once, per hypothese-qqq-rsi2-below-200.md v1.0. Null C is not reported (failed noise check).
# Usage: bash run01.sh <dir with QQQ and SPY csv>
set -e
D="$1"; Q="$D/QQQ_yahoo_D1_19990310_20261127.csv"; S="$D/SPY_yahoo_D1_19930129_20261127.csv"
P="python3 -I ../../qqq-rsi2-below-200/qqq_rsi2_below_200.py"
mkdir -p run01
F='^Null C'
$P "$Q" --trades run01/trades_P1.csv --save-nulls run01/nulls_P1.npz | grep -v "$F" > run01/run01_P1.txt
$P "$Q" --start 1999-03-10 --end 2008-12-31 | grep -v "$F" > run01/run01_P2a_1999-2008.txt
$P "$Q" --start 2009-01-01 --end 2019-12-31 | grep -v "$F" > run01/run01_P2b_2009-2019.txt
$P "$Q" --start 2020-01-01 | grep -v "$F" > run01/run01_P2c_2020-2026.txt
$P "$S" --start 1993-01-29 --trades run01/trades_P3_SPY.csv | grep -v "$F" > run01/run01_P3_SPY.txt
for b in 0 6 10; do $P "$Q" --cost-bps $b --no-nulls > run01/sens_cost_${b}bp.txt; done
$P "$Q" --rsi cutler --no-nulls > run01/sens_K1B_cutler.txt
$P "$Q" --ma ema --no-nulls > run01/sens_K2B_ema200.txt
$P "$Q" --first-check 1 --no-nulls > run01/sens_K3B_first_check_1.txt
$P "$Q" --col adjclose --no-nulls > run01/sens_K7B_adjclose.txt
$P "$Q" --regime none --no-nulls > run01/sens_no_ma_filter.txt
$P "$Q" --regime above --no-nulls > run01/sens_mirror_above_ma200.txt
{ for f in run01/run01_P1.txt run01/run01_P2a_1999-2008.txt run01/run01_P2b_2009-2019.txt run01/run01_P2c_2020-2026.txt run01/run01_P3_SPY.txt run01/sens_*.txt; do echo "=== $f"; cat "$f"; echo; done; } > run01.txt
sha256sum run01/* run01.txt
