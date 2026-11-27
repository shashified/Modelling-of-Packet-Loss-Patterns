# Phase 2 results: real packet captures

Loss here is round-trip loss: a probe counts as lost when no reply came back within the timeout.

## Captures

| Label | File | Mode | Target | Packets | Duration | Lost | Loss rate (95% CrI) | RTT median / p95 |
|---|---|---|---|---|---|---|---|---|
| hotspot#1 | hotspot_20261029-142109.csv | icmp | 10.23.154.194 | 6,000 | 120 s | 22 | 0.383% [0.243%, 0.555%] | 6.8 / 15.6 ms |
| hotspot#2 | hotspot_20261030-110608.csv | icmp | 172.20.10.1 | 6,000 | 120 s | 0 | 0.017% [0.000%, 0.061%] | 3.7 / 4.4 ms |
| hotspot#3 | hotspot_20261103-235922.csv | icmp | 10.23.64.23 | 60,000 | 1200 s | 512 | 0.855% [0.783%, 0.930%] | 4.8 / 12.2 ms |
| hotspot_internet#1 | hotspot_internet_20261030-113339.csv | icmp | 1.1.1.1 | 1,500 | 30 s | 1 | 0.133% [0.016%, 0.371%] | 50.1 / 234.2 ms |
| hotspot_internet#2 | hotspot_internet_20261030-115651.csv | icmp | 1.1.1.1 | 1,500 | 30 s | 11 | 0.799% [0.414%, 1.307%] | 131.2 / 912.6 ms |
| wifi | wifi_20261103-232639.csv | icmp | 172.17.104.1 | 60,000 | 1200 s | 257 | 0.430% [0.379%, 0.484%] | 4.8 / 41.6 ms |

Note: hotspot#1, hotspot#2, hotspot_internet#1, hotspot_internet#2 ran for less than 600 s. The Phase 1 power study needs about ten minutes to detect bursts reliably on a low-loss link.

Too few losses for the distribution and independence tests (fewer than 10): hotspot#2, hotspot_internet#1. Only the loss-rate estimate is shown for these.

## Is loss random (independent)?

| Label | Var / mean | Dispersion p | Runs z (p) | P(L given N) | P(L given L) | b/a (95% CrI) | Mean burst | Verdict |
|---|---|---|---|---|---|---|---|---|
| hotspot#1 | 1.28 | 0.0206 | -6.9 (< 1e-10) | 0.33% | 9.1% | 33.0 [7.7, 91.5] | 1.10 | bursty |
| hotspot#3 | 44.06 | < 1e-10 | -236.9 (< 1e-10) | 0.03% | 96.7% | 3248.7 [2107.8, 5392.6] | 30.12 | bursty |
| hotspot_internet#2 | 1.97 | 0.00137 | -10.6 (< 1e-10) | 0.54% | 27.3% | 50.6 [14.8, 138.9] | 1.38 | bursty |
| wifi | 12.54 | < 1e-10 | -179.1 (< 1e-10) | 0.12% | 73.2% | 625.5 [492.9, 805.6] | 3.72 | bursty |

Exact checks for short captures (the runs test above uses a large-sample approximation):

| Label | Back-to-back losses observed | Expected if independent | Fisher exact p | Permutation runs p |
|---|---|---|---|---|
| hotspot#1 | 2 | 0.08 | 0.00284 | 0.0027 |
| hotspot#3 | 495 | 4.36 | < 1e-10 | < 5e-05 |
| hotspot_internet#2 | 3 | 0.07 | 4.71e-05 | 0.0001 |
| wifi | 188 | 1.10 | < 1e-10 | < 5e-05 |

## Distribution fits

| Label | AIC Poisson | AIC Neg. Bin. | Chi-square Poisson p | KS exponential p | AIC exp. | AIC two-phase | Fast share | Fast / slow mean gap |
|---|---|---|---|---|---|---|---|---|
| hotspot#1 | 128 | 126 | n/a | 0.0925 | 112 | 110 | 49% | 1287 ms / 8.6 s |
| hotspot#3 | 4731 | 387 | < 1e-10 | < 0.0005 | 1639 | -2597 | 97% | 20 ms / 66.2 s |
| hotspot_internet#2 | 55 | 48 | n/a | < 0.0005 | 40 | 22 | 49% | 34 ms / 4.8 s |
| wifi | 2166 | 422 | < 1e-10 | < 0.0005 | 1158 | -817 | 89% | 25 ms / 32.8 s |

## Interval estimates

| Label | Naive 95% interval | Design effect | Adjusted 95% interval | Heavy windows: predicted vs observed |
|---|---|---|---|---|
| hotspot#1 | [0.243%, 0.555%] | 2.07 | [0.205%, 0.662%] | 2.21e-06 vs 0.00e+00 |
| hotspot#3 | [0.783%, 0.930%] | 328.29 | [0.239%, 3.497%] | 7.14e-05 vs 1.08e-02 |
| hotspot_internet#2 | [0.414%, 1.307%] | 1.00 | [0.414%, 1.307%] | 9.51e-05 vs 0.00e+00 |
| wifi | [0.379%, 0.484%] | 21.79 | [0.246%, 0.750%] | 2.75e-06 vs 1.75e-02 |

## Comparing captures

Kruskal-Wallis H = 87.9, p = < 1e-10; chi-square homogeneity = 93.8 on 3 df, p = < 1e-10.
- hotspot#1 vs hotspot#3: Bonferroni p = < 1e-10
- hotspot#1 vs hotspot_internet#2: Bonferroni p = 1
- hotspot#1 vs wifi: Bonferroni p = < 1e-10
- hotspot#3 vs hotspot_internet#2: Bonferroni p = 1.7e-07
- hotspot#3 vs wifi: Bonferroni p = 1
- hotspot_internet#2 vs wifi: Bonferroni p = 1.88e-06
