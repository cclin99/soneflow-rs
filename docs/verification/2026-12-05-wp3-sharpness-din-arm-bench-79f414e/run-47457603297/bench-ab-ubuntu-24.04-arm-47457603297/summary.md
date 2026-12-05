# bench-ab summary

Per-round value: Criterion `median.point_estimate`. Paired difference d = new - old. s_d uses n - 1; SE = s_d / sqrt(n); t is the one-sided 95 % quantile for n - 1 degrees of freedom.

## stream_push_10s_480chunk/scalar

| side | n | mean ms | sd ms | median ms | min ms | max ms |
|---|---|---|---|---|---|---|
| old | 30 | 205.711 | 0.111 | 205.679 | 205.569 | 205.994 |
| new | 30 | 205.752 | 0.068 | 205.741 | 205.656 | 206.039 |

- dbar = 0.040 ms (0.020 % of the old mean)
- s_d = 0.116 ms, SE = 0.021 ms, t = 1.699
- dbar + t * SE = 0.076 ms (0.037 % of the old mean)
- dbar by order: old first 0.061 ms, new first 0.020 ms

## zwtv_10s_t1/scalar/480000

| side | n | mean ms | sd ms | median ms | min ms | max ms |
|---|---|---|---|---|---|---|
| old | 30 | 203.621 | 0.318 | 203.706 | 202.993 | 204.026 |
| new | 30 | 203.695 | 0.267 | 203.731 | 203.019 | 204.146 |

- dbar = 0.074 ms (0.036 % of the old mean)
- s_d = 0.236 ms, SE = 0.043 ms, t = 1.699
- dbar + t * SE = 0.147 ms (0.072 % of the old mean)
- dbar by order: old first 0.112 ms, new first 0.036 ms

