# Independent ARM statistics

All values in milliseconds; n=30; sample SD uses denominator 29.

### batch2-6d80036 — decision batch / 判定批次

| Run / group | old mean | old SD | old median | old min | old max | new mean | new SD | new median | new min | new max |
|---|---|---|---|---|---|---|---|---|---|---|
| bench-ab-macos-15-46989804904 / stream_push_10s_480chunk/scalar | 418.997822 | 49.001917 | 398.039651 | 363.921552 | 548.143198 | 190.741057 | 23.076311 | 181.915072 | 165.808967 | 243.527049 |
| bench-ab-macos-15-46989804904 / zwtv_10s_t1/scalar/480000 | 306.035135 | 35.308026 | 293.570226 | 272.595854 | 397.409875 | 213.180465 | 16.779659 | 209.859059 | 191.822779 | 257.221299 |
| bench-ab-ubuntu-24.04-arm-46989799145 / stream_push_10s_480chunk/scalar | 382.420147 | 1.263720 | 382.337841 | 380.423386 | 384.763587 | 205.449972 | 0.061782 | 205.445706 | 205.332072 | 205.576320 |
| bench-ab-ubuntu-24.04-arm-46989799145 / zwtv_10s_t1/scalar/480000 | 298.286417 | 1.820067 | 298.350352 | 295.121261 | 302.728422 | 203.603167 | 0.293659 | 203.635658 | 202.768310 | 204.062163 |

| Run / group | dbar | s_d | SE | upper | Result |
|---|---|---|---|---|---|
| bench-ab-macos-15-46989804904 / stream_push_10s_480chunk/scalar | -228.256765 | 39.165234 | 7.150561 | -216.107962 | PASS |
| bench-ab-macos-15-46989804904 / zwtv_10s_t1/scalar/480000 | -92.854670 | 28.189222 | 5.146624 | -84.110555 | PASS |
| bench-ab-ubuntu-24.04-arm-46989799145 / stream_push_10s_480chunk/scalar | -176.970175 | 1.288538 | 0.235254 | -176.570479 | PASS |
| bench-ab-ubuntu-24.04-arm-46989799145 / zwtv_10s_t1/scalar/480000 | -94.683250 | 1.895746 | 0.346114 | -94.095202 | PASS |

### batch1-6ad23c9 — excluded from decision / 不進判定

| Run / group | old mean | old SD | old median | old min | old max | new mean | new SD | new median | new min | new max |
|---|---|---|---|---|---|---|---|---|---|---|
| bench-ab-macos-15-46985284715 / stream_push_10s_480chunk/scalar | 394.050899 | 50.596158 | 382.767922 | 344.563094 | 558.298698 | 185.330230 | 21.898332 | 178.167441 | 162.960110 | 235.425308 |
| bench-ab-macos-15-46985284715 / zwtv_10s_t1/scalar/480000 | 294.619874 | 38.874187 | 284.223156 | 259.518757 | 431.170687 | 206.981822 | 16.106946 | 203.673773 | 186.719047 | 242.485201 |
| bench-ab-ubuntu-24.04-arm-46984909557 / stream_push_10s_480chunk/scalar | 383.304703 | 1.740101 | 383.076848 | 380.387173 | 386.765745 | 205.497628 | 0.116739 | 205.472724 | 205.320122 | 205.880552 |
| bench-ab-ubuntu-24.04-arm-46984909557 / zwtv_10s_t1/scalar/480000 | 298.760001 | 1.959118 | 298.541061 | 296.222922 | 304.915237 | 203.907156 | 0.312975 | 203.969412 | 203.077142 | 204.563597 |

| Run / group | dbar | s_d | SE | upper | Result |
|---|---|---|---|---|---|
| bench-ab-macos-15-46985284715 / stream_push_10s_480chunk/scalar | -208.720669 | 40.341183 | 7.365259 | -196.207094 | PASS |
| bench-ab-macos-15-46985284715 / zwtv_10s_t1/scalar/480000 | -87.638052 | 31.543400 | 5.759011 | -77.853493 | PASS |
| bench-ab-ubuntu-24.04-arm-46984909557 / stream_push_10s_480chunk/scalar | -177.807074 | 1.736467 | 0.317034 | -177.268433 | PASS |
| bench-ab-ubuntu-24.04-arm-46984909557 / zwtv_10s_t1/scalar/480000 | -94.852845 | 1.945693 | 0.355233 | -94.249304 | PASS |

