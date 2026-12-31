# Functional score (fscore.py 1bf7afe93f4b)

Window [5, 40] ms after onset; response = >= 1 spike(s) in the readout cells.

| arm | condition | n | rate (95 % CI) | frac correct (95 % CI) | FP | FN | mean spikes | median latency ms |
|---|---|---|---|---|---|---|---|---|
| design | 01 | 30 | 0.0 [-0.0, 0.1135] | 0.0 [-0.0, 0.1135] | 0 | 30 | 0.0 | None |
| design | 00 | 30 | 0.0 [-0.0, 0.1135] | 1.0 [0.8865, 1.0] | 0 | 0 | 0.0 | None |
| design | 10 | 30 | 0.0 [-0.0, 0.1135] | 0.0 [-0.0, 0.1135] | 0 | 30 | 0.0 | None |
| design | 11 | 30 | 0.0 [-0.0, 0.1135] | 1.0 [0.8865, 1.0] | 0 | 0 | 0.0 | None |
| null | 01 | 30 | 0.0 [-0.0, 0.1135] | 0.0 [-0.0, 0.1135] | 0 | 30 | 0.0 | None |
| null | 00 | 30 | 0.0 [-0.0, 0.1135] | 1.0 [0.8865, 1.0] | 0 | 0 | 0.0 | None |
| null | 10 | 30 | 0.0 [-0.0, 0.1135] | 0.0 [-0.0, 0.1135] | 0 | 30 | 0.0 | None |
| null | 11 | 30 | 0.0 [-0.0, 0.1135] | 1.0 [0.8865, 1.0] | 0 | 0 | 0.0 | None |

| criterion | role | stat | value | verdict |
|---|---|---|---|---|
| TT | gate | frac_correct | {"00": 1.0, "01": 0.0, "10": 0.0, "11": 1.0} | **FAIL** |
| NULL | gate | any_condition_below | {"00": 1.0, "01": 0.0, "10": 0.0, "11": 1.0} | **PASS** |
| SEL | report | rate_diff | {"a": 0.0, "b": 0.0} | **FAIL** |
