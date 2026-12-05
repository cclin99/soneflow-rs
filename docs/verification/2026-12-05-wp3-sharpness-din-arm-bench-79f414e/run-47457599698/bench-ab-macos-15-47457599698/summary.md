# bench-ab summary

Per-round value: Criterion `median.point_estimate`. Paired difference d = new - old. s_d uses n - 1; SE = s_d / sqrt(n); t is the one-sided 95 % quantile for n - 1 degrees of freedom.

## stream_push_10s_480chunk/scalar

| side | n | mean ms | sd ms | median ms | min ms | max ms |
|---|---|---|---|---|---|---|
| old | 30 | 171.511 | 14.011 | 167.696 | 159.721 | 231.693 |
| new | 30 | 171.032 | 12.687 | 167.136 | 158.568 | 217.344 |

- dbar = -0.479 ms (-0.279 % of the old mean)
- s_d = 10.883 ms, SE = 1.987 ms, t = 1.699
- dbar + t * SE = 2.897 ms (1.689 % of the old mean)
- dbar by order: old first -2.122 ms, new first 1.163 ms

## zwtv_10s_t1/scalar/480000

| side | n | mean ms | sd ms | median ms | min ms | max ms |
|---|---|---|---|---|---|---|
| old | 30 | 194.568 | 12.594 | 190.141 | 181.145 | 231.751 |
| new | 30 | 195.028 | 12.971 | 190.290 | 181.305 | 240.501 |

- dbar = 0.460 ms (0.237 % of the old mean)
- s_d = 8.051 ms, SE = 1.470 ms, t = 1.699
- dbar + t * SE = 2.958 ms (1.520 % of the old mean)
- dbar by order: old first 0.572 ms, new first 0.349 ms

