# Supplementary statistical tables

Source-level analysis. DS \= DeepSeek-OCR 2; MU \= MinerU2.5-Pro; PO \= PaddleOCR-VL-1.6. Real and synthetic subsets contain 50 and 100 independent source documents, respectively. For augmented subsets, scores were averaged across the seven variants of each source document; for combined subsets, scores were averaged across the original image and its seven variants. Category-level tests are exploratory. NED is on a 0–1 scale; EMA is expressed as a percentage. CI denotes the 95% percentile cluster-bootstrap confidence interval for the mean.

## Table S1. Descriptive statistics by field category

### NED

| Subset | Category | Model | Mean | SD | Median | IQR | 95% CI |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| Real original | Text | DS | 0.2533 | 0.3528 | 0.1406 | 0.2625 | 0.1627–0.3535 |
| Real original | Text | MU | 0.0133 | 0.0707 | 0.0000 | 0.0000 | 0.0017–0.0344 |
| Real original | Text | PO | 0.0749 | 0.1723 | 0.0000 | 0.0167 | 0.0325–0.1264 |
| Real original | Dates | DS | 0.1710 | 0.3665 | 0.0000 | 0.0500 | 0.0750–0.2730 |
| Real original | Dates | MU | 0.0190 | 0.0748 | 0.0000 | 0.0000 | 0.0040–0.0430 |
| Real original | Dates | PO | 0.0630 | 0.1699 | 0.0000 | 0.0000 | 0.0210–0.1140 |
| Real original | ID | DS | 0.2000 | 0.3829 | 0.0000 | 0.1429 | 0.1029–0.3086 |
| Real original | ID | MU | 0.0286 | 0.1443 | 0.0000 | 0.0000 | 0.0029–0.0743 |
| Real original | ID | PO | 0.2514 | 0.4267 | 0.0000 | 0.1429 | 0.1400–0.3743 |
| Real augmented | Text | DS | 0.1942 | 0.1832 | 0.1786 | 0.1625 | 0.1480–0.2482 |
| Real augmented | Text | MU | 0.0218 | 0.0538 | 0.0000 | 0.0158 | 0.0089–0.0383 |
| Real augmented | Text | PO | 0.0693 | 0.1116 | 0.0042 | 0.1071 | 0.0410–0.1021 |
| Real augmented | Dates | DS | 0.0923 | 0.1864 | 0.0071 | 0.1076 | 0.0472–0.1480 |
| Real augmented | Dates | MU | 0.0180 | 0.0491 | 0.0000 | 0.0071 | 0.0066–0.0329 |
| Real augmented | Dates | PO | 0.0710 | 0.1235 | 0.0036 | 0.0714 | 0.0400–0.1064 |
| Real augmented | ID | DS | 0.1380 | 0.2397 | 0.0102 | 0.1429 | 0.0771–0.2069 |
| Real augmented | ID | MU | 0.0420 | 0.1470 | 0.0000 | 0.0000 | 0.0122–0.0882 |
| Real augmented | ID | PO | 0.2237 | 0.3067 | 0.1122 | 0.4286 | 0.1433–0.3106 |
| Real combined | Text | DS | 0.2016 | 0.1960 | 0.1718 | 0.1863 | 0.1516–0.2583 |
| Real combined | Text | MU | 0.0208 | 0.0543 | 0.0000 | 0.0144 | 0.0082–0.0377 |
| Real combined | Text | PO | 0.0700 | 0.1137 | 0.0113 | 0.0938 | 0.0416–0.1037 |
| Real combined | Dates | DS | 0.1022 | 0.1998 | 0.0063 | 0.1066 | 0.0533–0.1608 |
| Real combined | Dates | MU | 0.0181 | 0.0511 | 0.0000 | 0.0063 | 0.0065–0.0339 |
| Real combined | Dates | PO | 0.0700 | 0.1241 | 0.0063 | 0.0953 | 0.0390–0.1056 |
| Real combined | ID | DS | 0.1457 | 0.2431 | 0.0089 | 0.2500 | 0.0843–0.2154 |
| Real combined | ID | MU | 0.0404 | 0.1459 | 0.0000 | 0.0000 | 0.0114–0.0861 |
| Real combined | ID | PO | 0.2271 | 0.3145 | 0.0982 | 0.3750 | 0.1450–0.3164 |
| Synthetic original | Text | DS | 0.1701 | 0.1231 | 0.2500 | 0.2500 | 0.1459–0.1939 |
| Synthetic original | Text | MU | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000–0.0000 |
| Synthetic original | Text | PO | 0.0847 | 0.1168 | 0.0000 | 0.2500 | 0.0621–0.1077 |
| Synthetic original | Dates | DS | 0.0200 | 0.0985 | 0.0000 | 0.0000 | 0.0050–0.0400 |
| Synthetic original | Dates | MU | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000–0.0000 |
| Synthetic original | Dates | PO | 0.4200 | 0.1842 | 0.5000 | 0.0000 | 0.3800–0.4550 |
| Synthetic original | ID | DS | 0.2600 | 0.4408 | 0.0000 | 1.0000 | 0.1800–0.3500 |
| Synthetic original | ID | MU | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000–0.0000 |
| Synthetic original | ID | PO | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000–0.0000 |
| Synthetic augmented | Text | DS | 0.1204 | 0.0575 | 0.1173 | 0.1071 | 0.1092–0.1314 |
| Synthetic augmented | Text | MU | 0.0028 | 0.0050 | 0.0000 | 0.0045 | 0.0019–0.0039 |
| Synthetic augmented | Text | PO | 0.0957 | 0.0957 | 0.0518 | 0.2143 | 0.0772–0.1147 |
| Synthetic augmented | Dates | DS | 0.0064 | 0.0270 | 0.0000 | 0.0000 | 0.0021–0.0121 |
| Synthetic augmented | Dates | MU | 0.0001 | 0.0010 | 0.0000 | 0.0000 | 0.0000–0.0004 |
| Synthetic augmented | Dates | PO | 0.3579 | 0.1091 | 0.3571 | 0.1429 | 0.3364–0.3793 |
| Synthetic augmented | ID | DS | 0.2443 | 0.1908 | 0.2857 | 0.2857 | 0.2071–0.2814 |
| Synthetic augmented | ID | MU | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000–0.0000 |
| Synthetic augmented | ID | PO | 0.0614 | 0.1288 | 0.0000 | 0.0357 | 0.0386–0.0886 |
| Synthetic combined | Text | DS | 0.1266 | 0.0564 | 0.1250 | 0.1049 | 0.1157–0.1375 |
| Synthetic combined | Text | MU | 0.0025 | 0.0044 | 0.0000 | 0.0039 | 0.0017–0.0034 |
| Synthetic combined | Text | PO | 0.0943 | 0.0972 | 0.0523 | 0.2188 | 0.0756–0.1135 |
| Synthetic combined | Dates | DS | 0.0081 | 0.0303 | 0.0000 | 0.0000 | 0.0031–0.0144 |
| Synthetic combined | Dates | MU | 0.0001 | 0.0009 | 0.0000 | 0.0000 | 0.0000–0.0003 |
| Synthetic combined | Dates | PO | 0.3656 | 0.1093 | 0.3750 | 0.1250 | 0.3438–0.3862 |
| Synthetic combined | ID | DS | 0.2462 | 0.1772 | 0.2500 | 0.2500 | 0.2125–0.2812 |
| Synthetic combined | ID | MU | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000–0.0000 |
| Synthetic combined | ID | PO | 0.0537 | 0.1127 | 0.0000 | 0.0312 | 0.0338–0.0775 |

### EMA

| Subset | Category | Model | Mean | SD | Median | IQR | 95% CI |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| Real original | Text | DS | 72.00 | 35.59 | 75.00 | 43.75 | 62.00–81.50 |
| Real original | Text | MU | 95.00 | 11.29 | 100.00 | 0.00 | 91.50–98.00 |
| Real original | Text | PO | 87.00 | 24.35 | 100.00 | 25.00 | 80.00–93.00 |
| Real original | Dates | DS | 76.00 | 38.12 | 100.00 | 50.00 | 65.00–86.00 |
| Real original | Dates | MU | 93.00 | 17.53 | 100.00 | 0.00 | 88.00–97.00 |
| Real original | Dates | PO | 92.00 | 21.09 | 100.00 | 0.00 | 86.00–97.00 |
| Real original | ID | DS | 70.00 | 46.29 | 100.00 | 100.00 | 58.00–82.00 |
| Real original | ID | MU | 92.00 | 27.40 | 100.00 | 0.00 | 84.00–98.00 |
| Real original | ID | PO | 68.00 | 47.12 | 100.00 | 100.00 | 54.00–80.00 |
| Real augmented | Text | DS | 76.00 | 21.07 | 82.14 | 27.68 | 69.93–81.50 |
| Real augmented | Text | MU | 93.29 | 11.63 | 100.00 | 7.14 | 89.93–96.29 |
| Real augmented | Text | PO | 88.07 | 17.54 | 96.43 | 16.96 | 82.93–92.64 |
| Real augmented | Dates | DS | 82.14 | 23.99 | 92.86 | 28.57 | 75.43–88.43 |
| Real augmented | Dates | MU | 92.29 | 15.40 | 100.00 | 7.14 | 87.86–96.14 |
| Real augmented | Dates | PO | 89.57 | 18.32 | 96.43 | 7.14 | 84.29–94.14 |
| Real augmented | ID | DS | 76.00 | 35.05 | 92.86 | 28.57 | 66.29–85.43 |
| Real augmented | ID | MU | 91.14 | 24.47 | 100.00 | 0.00 | 84.00–96.86 |
| Real augmented | ID | PO | 70.29 | 37.39 | 85.71 | 53.57 | 60.00–80.29 |
| Real combined | Text | DS | 75.50 | 22.23 | 81.25 | 28.12 | 69.19–81.31 |
| Real combined | Text | MU | 93.50 | 11.50 | 100.00 | 6.25 | 90.12–96.50 |
| Real combined | Text | PO | 87.94 | 18.01 | 96.88 | 15.62 | 82.69–92.56 |
| Real combined | Dates | DS | 81.38 | 24.98 | 93.75 | 37.50 | 74.38–88.00 |
| Real combined | Dates | MU | 92.38 | 15.43 | 100.00 | 6.25 | 88.00–96.25 |
| Real combined | Dates | PO | 89.88 | 18.07 | 93.75 | 10.94 | 84.75–94.50 |
| Real combined | ID | DS | 75.25 | 35.22 | 93.75 | 34.38 | 65.50–84.50 |
| Real combined | ID | MU | 91.25 | 24.65 | 100.00 | 0.00 | 84.00–97.00 |
| Real combined | ID | PO | 70.00 | 37.88 | 87.50 | 50.00 | 59.50–80.00 |
| Synthetic original | Text | DS | 79.75 | 14.52 | 75.00 | 25.00 | 77.00–82.50 |
| Synthetic original | Text | MU | 100.00 | 0.00 | 100.00 | 0.00 | 100.00–100.00 |
| Synthetic original | Text | PO | 89.25 | 13.88 | 100.00 | 25.00 | 86.50–92.00 |
| Synthetic original | Dates | DS | 98.00 | 9.85 | 100.00 | 0.00 | 96.00–99.50 |
| Synthetic original | Dates | MU | 100.00 | 0.00 | 100.00 | 0.00 | 100.00–100.00 |
| Synthetic original | Dates | PO | 58.00 | 18.42 | 50.00 | 0.00 | 54.50–62.00 |
| Synthetic original | ID | DS | 74.00 | 44.08 | 100.00 | 100.00 | 65.00–82.00 |
| Synthetic original | ID | MU | 100.00 | 0.00 | 100.00 | 0.00 | 100.00–100.00 |
| Synthetic original | ID | PO | 100.00 | 0.00 | 100.00 | 0.00 | 100.00–100.00 |
| Synthetic augmented | Text | DS | 85.11 | 7.73 | 85.71 | 7.14 | 83.57–86.61 |
| Synthetic augmented | Text | MU | 97.82 | 2.78 | 100.00 | 3.57 | 97.25–98.36 |
| Synthetic augmented | Text | PO | 87.57 | 13.04 | 92.86 | 25.00 | 84.96–90.07 |
| Synthetic augmented | Dates | DS | 99.36 | 2.70 | 100.00 | 0.00 | 98.79–99.79 |
| Synthetic augmented | Dates | MU | 99.86 | 1.01 | 100.00 | 0.00 | 99.64–100.00 |
| Synthetic augmented | Dates | PO | 64.21 | 10.91 | 64.29 | 14.29 | 62.07–66.36 |
| Synthetic augmented | ID | DS | 75.57 | 19.08 | 71.43 | 28.57 | 71.86–79.29 |
| Synthetic augmented | ID | MU | 100.00 | 0.00 | 100.00 | 0.00 | 100.00–100.00 |
| Synthetic augmented | ID | PO | 93.86 | 12.88 | 100.00 | 3.57 | 91.14–96.14 |
| Synthetic combined | Text | DS | 84.44 | 7.73 | 84.38 | 9.38 | 82.91–85.91 |
| Synthetic combined | Text | MU | 98.09 | 2.43 | 100.00 | 3.12 | 97.59–98.56 |
| Synthetic combined | Text | PO | 87.78 | 13.02 | 93.75 | 25.00 | 85.16–90.28 |
| Synthetic combined | Dates | DS | 99.19 | 3.03 | 100.00 | 0.00 | 98.56–99.69 |
| Synthetic combined | Dates | MU | 99.88 | 0.88 | 100.00 | 0.00 | 99.69–100.00 |
| Synthetic combined | Dates | PO | 63.44 | 10.93 | 62.50 | 12.50 | 61.38–65.62 |
| Synthetic combined | ID | DS | 75.38 | 17.72 | 75.00 | 25.00 | 71.88–78.75 |
| Synthetic combined | ID | MU | 100.00 | 0.00 | 100.00 | 0.00 | 100.00–100.00 |
| Synthetic combined | ID | PO | 94.62 | 11.27 | 100.00 | 3.12 | 92.25–96.62 |

## Table S2. Exploratory Friedman tests

Unadjusted omnibus p-values; significance threshold 0.05.

| Subset | Metric | Category | n | Chi-square | df | p | Kendall W | Status |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| Real original | NED | Text | 50 | 24.729 | 2 | 4.267e-06 | 0.247 | ok |
| Real original | NED | Dates | 50 | 6.033 | 2 | 0.04896 | 0.060 | ok |
| Real original | NED | ID | 50 | 12.000 | 2 | 0.002479 | 0.120 | ok |
| Real original | EMA | Text | 50 | 24.362 | 2 | 5.127e-06 | 0.244 | ok |
| Real original | EMA | Dates | 50 | 11.375 | 2 | 0.003388 | 0.114 | ok |
| Real original | EMA | ID | 50 | 11.565 | 2 | 0.003081 | 0.116 | ok |
| Real augmented | NED | Text | 50 | 52.713 | 2 | 3.576e-12 | 0.527 | ok |
| Real augmented | NED | Dates | 50 | 16.914 | 2 | 0.0002124 | 0.169 | ok |
| Real augmented | NED | ID | 50 | 16.703 | 2 | 0.000236 | 0.167 | ok |
| Real augmented | EMA | Text | 50 | 49.655 | 2 | 1.65e-11 | 0.497 | ok |
| Real augmented | EMA | Dates | 50 | 18.019 | 2 | 0.0001223 | 0.180 | ok |
| Real augmented | EMA | ID | 50 | 18.317 | 2 | 0.0001053 | 0.183 | ok |
| Synthetic original | NED | Text | 100 | 93.529 | 2 | 4.903e-21 | 0.468 | ok |
| Synthetic original | NED | Dates | 100 | 160.381 | 2 | 1.492e-35 | 0.802 | ok |
| Synthetic original | NED | ID | 100 | 52.000 | 2 | 5.109e-12 | 0.260 | ok |
| Synthetic original | EMA | Text | 100 | 96.510 | 2 | 1.104e-21 | 0.483 | ok |
| Synthetic original | EMA | Dates | 100 | 160.381 | 2 | 1.492e-35 | 0.802 | ok |
| Synthetic original | EMA | ID | 100 | 52.000 | 2 | 5.109e-12 | 0.260 | ok |
| Synthetic augmented | NED | Text | 100 | 109.212 | 2 | 1.927e-24 | 0.546 | ok |
| Synthetic augmented | NED | Dates | 100 | 194.337 | 2 | 6.315e-43 | 0.972 | ok |
| Synthetic augmented | NED | ID | 100 | 109.088 | 2 | 2.05e-24 | 0.545 | ok |
| Synthetic augmented | EMA | Text | 100 | 92.906 | 2 | 6.694e-21 | 0.465 | ok |
| Synthetic augmented | EMA | Dates | 100 | 194.337 | 2 | 6.315e-43 | 0.972 | ok |
| Synthetic augmented | EMA | ID | 100 | 109.088 | 2 | 2.05e-24 | 0.545 | ok |
| Real combined | NED | Text | 50 | 53.595 | 2 | 2.301e-12 | 0.536 | ok |
| Real combined | NED | Dates | 50 | 17.294 | 2 | 0.0001756 | 0.173 | ok |
| Real combined | NED | ID | 50 | 17.039 | 2 | 0.0001996 | 0.170 | ok |
| Real combined | EMA | Text | 50 | 48.802 | 2 | 2.528e-11 | 0.488 | ok |
| Real combined | EMA | Dates | 50 | 18.382 | 2 | 0.000102 | 0.184 | ok |
| Real combined | EMA | ID | 50 | 18.496 | 2 | 9.631e-05 | 0.185 | ok |
| Synthetic combined | NED | Text | 100 | 116.080 | 2 | 6.217e-26 | 0.580 | ok |
| Synthetic combined | NED | Dates | 100 | 192.718 | 2 | 1.418e-42 | 0.964 | ok |
| Synthetic combined | NED | ID | 100 | 119.064 | 2 | 1.398e-26 | 0.595 | ok |
| Synthetic combined | EMA | Text | 100 | 101.473 | 2 | 9.237e-23 | 0.507 | ok |
| Synthetic combined | EMA | Dates | 100 | 192.718 | 2 | 1.418e-42 | 0.964 | ok |
| Synthetic combined | EMA | ID | 100 | 119.064 | 2 | 1.398e-26 | 0.595 | ok |

## Table S3. Exploratory pairwise Wilcoxon tests

Two-sided tests; p-values Holm-adjusted within each subset, metric and category. r is rank-biserial correlation for A minus B; positive r favors B for NED and A for EMA. Comparisons not performed following a nonsignificant or undefined Friedman test are identified by status. The status `all_zero` indicates that all paired differences were zero; in these cases, p = 1 and r = 0 are reported by convention.

| Subset | Metric | Category | Pair A–B | Statistic | Raw p | Holm p | r | Status |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| Real original | NED | Text | DS–MU | 3.000 | 4.216e-06 | 1.265e-05 | 0.985 | ok |
| Real original | NED | Text | DS–PO | 81.000 | 0.002759 | 0.005518 | 0.628 | ok |
| Real original | NED | Text | MU–PO | 21.000 | 0.008367 | 0.008367 | \-0.725 | ok |
| Real original | NED | Dates | DS–MU | 15.000 | 0.009568 | 0.0287 | 0.750 | ok |
| Real original | NED | Dates | DS–PO | 45.000 | 0.07559 | 0.1512 | 0.474 | ok |
| Real original | NED | Dates | MU–PO | 6.000 | 0.08928 | 0.1512 | \-0.667 | ok |
| Real original | NED | ID | DS–MU | 3.500 | 0.001522 | 0.003045 | 0.933 | ok |
| Real original | NED | ID | DS–PO | 110.000 | 0.5763 | 0.5763 | \-0.130 | ok |
| Real original | NED | ID | MU–PO | 0.000 | 0.0007891 | 0.002367 | \-1.000 | ok |
| Real original | EMA | Text | DS–MU | 17.000 | 2.21e-05 | 6.63e-05 | \-0.910 | ok |
| Real original | EMA | Text | DS–PO | 101.000 | 0.009716 | 0.01891 | \-0.536 | ok |
| Real original | EMA | Text | MU–PO | 21.000 | 0.009455 | 0.01891 | 0.691 | ok |
| Real original | EMA | Dates | DS–MU | 3.000 | 0.003609 | 0.01083 | \-0.923 | ok |
| Real original | EMA | Dates | DS–PO | 13.500 | 0.00655 | 0.0131 | \-0.775 | ok |
| Real original | EMA | Dates | MU–PO | 6.000 | 0.6547 | 0.6547 | 0.200 | ok |
| Real original | EMA | ID | DS–MU | 7.000 | 0.002282 | 0.004564 | \-0.846 | ok |
| Real original | EMA | ID | DS–PO | 110.000 | 0.8273 | 0.8273 | 0.048 | ok |
| Real original | EMA | ID | MU–PO | 0.000 | 0.000532 | 0.001596 | 1.000 | ok |
| Real augmented | NED | Text | DS–MU | 1.000 | 8.044e-09 | 2.413e-08 | 0.998 | ok |
| Real augmented | NED | Text | DS–PO | 121.000 | 4.553e-06 | 9.106e-06 | 0.776 | ok |
| Real augmented | NED | Text | MU–PO | 77.500 | 0.0004857 | 0.0004857 | \-0.706 | ok |
| Real augmented | NED | Dates | DS–MU | 35.000 | 0.001015 | 0.00203 | 0.767 | ok |
| Real augmented | NED | Dates | DS–PO | 222.000 | 0.6096 | 0.6096 | 0.105 | ok |
| Real augmented | NED | Dates | MU–PO | 31.000 | 8.533e-05 | 0.000256 | \-0.847 | ok |
| Real augmented | NED | ID | DS–MU | 54.500 | 0.001121 | 0.002243 | 0.712 | ok |
| Real augmented | NED | ID | DS–PO | 196.000 | 0.1275 | 0.1275 | \-0.301 | ok |
| Real augmented | NED | ID | MU–PO | 41.000 | 7.517e-05 | 0.0002255 | \-0.824 | ok |
| Real augmented | EMA | Text | DS–MU | 22.500 | 3.267e-08 | 9.8e-08 | \-0.955 | ok |
| Real augmented | EMA | Text | DS–PO | 137.500 | 1.728e-05 | 3.456e-05 | \-0.734 | ok |
| Real augmented | EMA | Text | MU–PO | 99.500 | 0.003505 | 0.003505 | 0.599 | ok |
| Real augmented | EMA | Dates | DS–MU | 21.500 | 0.0003767 | 0.00113 | \-0.844 | ok |
| Real augmented | EMA | Dates | DS–PO | 85.500 | 0.006807 | 0.01361 | \-0.579 | ok |
| Real augmented | EMA | Dates | MU–PO | 92.500 | 0.02903 | 0.02903 | 0.473 | ok |
| Real augmented | EMA | ID | DS–MU | 39.500 | 0.0007598 | 0.00152 | \-0.757 | ok |
| Real augmented | EMA | ID | DS–PO | 195.500 | 0.2967 | 0.2967 | 0.212 | ok |
| Real augmented | EMA | ID | MU–PO | 26.000 | 4.657e-05 | 0.0001397 | 0.872 | ok |
| Synthetic original | NED | Text | DS–MU | 0.000 | 4.506e-15 | 1.352e-14 | 1.000 | ok |
| Synthetic original | NED | Text | DS–PO | 405.000 | 3.782e-06 | 3.782e-06 | 0.634 | ok |
| Synthetic original | NED | Text | MU–PO | 0.000 | 6.087e-09 | 1.217e-08 | \-1.000 | ok |
| Synthetic original | NED | Dates | DS–MU | 0.000 | 0.0455 | 0.0455 | 1.000 | ok |
| Synthetic original | NED | Dates | DS–PO | 0.000 | 3.744e-19 | 7.488e-19 | \-1.000 | ok |
| Synthetic original | NED | Dates | MU–PO | 0.000 | 4.948e-20 | 1.484e-19 | \-1.000 | ok |
| Synthetic original | NED | ID | DS–MU | 0.000 | 3.414e-07 | 1.024e-06 | 1.000 | ok |
| Synthetic original | NED | ID | DS–PO | 0.000 | 3.414e-07 | 1.024e-06 | 1.000 | ok |
| Synthetic original | NED | ID | MU–PO | 0.000 | 1 | 1 | 0.000 | all\_zero |
| Synthetic original | EMA | Text | DS–MU | 0.000 | 7.207e-16 | 2.162e-15 | \-1.000 | ok |
| Synthetic original | EMA | Text | DS–PO | 331.500 | 6e-06 | 6e-06 | \-0.613 | ok |
| Synthetic original | EMA | Text | MU–PO | 0.000 | 9.037e-10 | 1.807e-09 | 1.000 | ok |
| Synthetic original | EMA | Dates | DS–MU | 0.000 | 0.0455 | 0.0455 | \-1.000 | ok |
| Synthetic original | EMA | Dates | DS–PO | 0.000 | 3.744e-19 | 7.488e-19 | 1.000 | ok |
| Synthetic original | EMA | Dates | MU–PO | 0.000 | 4.948e-20 | 1.484e-19 | 1.000 | ok |
| Synthetic original | EMA | ID | DS–MU | 0.000 | 3.414e-07 | 1.024e-06 | \-1.000 | ok |
| Synthetic original | EMA | ID | DS–PO | 0.000 | 3.414e-07 | 1.024e-06 | \-1.000 | ok |
| Synthetic original | EMA | ID | MU–PO | 0.000 | 1 | 1 | 0.000 | all\_zero |
| Synthetic augmented | NED | Text | DS–MU | 1.000 | 8.253e-18 | 2.476e-17 | 1.000 | ok |
| Synthetic augmented | NED | Text | DS–PO | 1620.000 | 0.02076 | 0.02076 | 0.274 | ok |
| Synthetic augmented | NED | Text | MU–PO | 68.000 | 4.216e-14 | 8.433e-14 | \-0.960 | ok |
| Synthetic augmented | NED | Dates | DS–MU | 3.000 | 0.017 | 0.017 | 0.867 | ok |
| Synthetic augmented | NED | Dates | DS–PO | 0.000 | 2.532e-18 | 7.443e-18 | \-1.000 | ok |
| Synthetic augmented | NED | Dates | MU–PO | 0.000 | 2.481e-18 | 7.443e-18 | \-1.000 | ok |
| Synthetic augmented | NED | ID | DS–MU | 0.000 | 5.989e-15 | 1.797e-14 | 1.000 | ok |
| Synthetic augmented | NED | ID | DS–PO | 432.000 | 1.649e-09 | 3.299e-09 | 0.752 | ok |
| Synthetic augmented | NED | ID | MU–PO | 0.000 | 7.054e-06 | 7.054e-06 | \-1.000 | ok |
| Synthetic augmented | EMA | Text | DS–MU | 6.500 | 2.498e-17 | 7.494e-17 | \-0.997 | ok |
| Synthetic augmented | EMA | Text | DS–PO | 1622.500 | 0.03023 | 0.03023 | \-0.258 | ok |
| Synthetic augmented | EMA | Text | MU–PO | 182.000 | 4.044e-11 | 8.088e-11 | 0.872 | ok |
| Synthetic augmented | EMA | Dates | DS–MU | 9.000 | 0.08326 | 0.08326 | \-0.600 | ok |
| Synthetic augmented | EMA | Dates | DS–PO | 0.000 | 2.532e-18 | 7.433e-18 | 1.000 | ok |
| Synthetic augmented | EMA | Dates | MU–PO | 0.000 | 2.478e-18 | 7.433e-18 | 1.000 | ok |
| Synthetic augmented | EMA | ID | DS–MU | 0.000 | 5.989e-15 | 1.797e-14 | \-1.000 | ok |
| Synthetic augmented | EMA | ID | DS–PO | 432.000 | 1.649e-09 | 3.299e-09 | \-0.752 | ok |
| Synthetic augmented | EMA | ID | MU–PO | 0.000 | 7.054e-06 | 7.054e-06 | 1.000 | ok |
| Real combined | NED | Text | DS–MU | 1.000 | 5.47e-09 | 1.641e-08 | 0.998 | ok |
| Real combined | NED | Text | DS–PO | 126.000 | 3.55e-06 | 7.1e-06 | 0.777 | ok |
| Real combined | NED | Text | MU–PO | 69.500 | 0.0001625 | 0.0001625 | \-0.752 | ok |
| Real combined | NED | Dates | DS–MU | 37.000 | 0.001241 | 0.002482 | 0.753 | ok |
| Real combined | NED | Dates | DS–PO | 222.500 | 0.4368 | 0.4368 | 0.157 | ok |
| Real combined | NED | Dates | MU–PO | 32.000 | 5.758e-05 | 0.0001727 | \-0.853 | ok |
| Real combined | NED | ID | DS–MU | 49.000 | 0.0004085 | 0.0008171 | 0.759 | ok |
| Real combined | NED | ID | DS–PO | 213.500 | 0.2295 | 0.2295 | \-0.239 | ok |
| Real combined | NED | ID | MU–PO | 38.000 | 6.028e-05 | 0.0001809 | \-0.837 | ok |
| Real combined | EMA | Text | DS–MU | 31.500 | 3.895e-08 | 1.168e-07 | \-0.939 | ok |
| Real combined | EMA | Text | DS–PO | 165.000 | 2.359e-05 | 4.717e-05 | \-0.707 | ok |
| Real combined | EMA | Text | MU–PO | 101.500 | 0.002309 | 0.002309 | 0.616 | ok |
| Real combined | EMA | Dates | DS–MU | 20.000 | 0.0003111 | 0.0009333 | \-0.855 | ok |
| Real combined | EMA | Dates | DS–PO | 83.500 | 0.005975 | 0.01195 | \-0.589 | ok |
| Real combined | EMA | Dates | MU–PO | 95.500 | 0.02031 | 0.02031 | 0.495 | ok |
| Real combined | EMA | ID | DS–MU | 38.000 | 0.0004197 | 0.0008394 | \-0.783 | ok |
| Real combined | EMA | ID | DS–PO | 205.000 | 0.3965 | 0.3965 | 0.173 | ok |
| Real combined | EMA | ID | MU–PO | 24.000 | 3.986e-05 | 0.0001196 | 0.882 | ok |
| Synthetic combined | NED | Text | DS–MU | 0.000 | 5.532e-18 | 1.66e-17 | 1.000 | ok |
| Synthetic combined | NED | Text | DS–PO | 1575.500 | 0.0059 | 0.0059 | 0.323 | ok |
| Synthetic combined | NED | Text | MU–PO | 68.000 | 4.232e-14 | 8.464e-14 | \-0.960 | ok |
| Synthetic combined | NED | Dates | DS–MU | 3.000 | 0.003022 | 0.003022 | 0.923 | ok |
| Synthetic combined | NED | Dates | DS–PO | 0.000 | 2.921e-18 | 8.479e-18 | \-1.000 | ok |
| Synthetic combined | NED | Dates | MU–PO | 0.000 | 2.826e-18 | 8.479e-18 | \-1.000 | ok |
| Synthetic combined | NED | ID | DS–MU | 0.000 | 1.385e-15 | 4.155e-15 | 1.000 | ok |
| Synthetic combined | NED | ID | DS–PO | 307.500 | 2.879e-11 | 5.758e-11 | 0.828 | ok |
| Synthetic combined | NED | ID | MU–PO | 0.000 | 7.054e-06 | 7.054e-06 | \-1.000 | ok |
| Synthetic combined | EMA | Text | DS–MU | 0.000 | 1.015e-17 | 3.044e-17 | \-1.000 | ok |
| Synthetic combined | EMA | Text | DS–PO | 1491.000 | 0.007599 | 0.007599 | \-0.318 | ok |
| Synthetic combined | EMA | Text | MU–PO | 182.000 | 4.118e-11 | 8.236e-11 | 0.872 | ok |
| Synthetic combined | EMA | Dates | DS–MU | 12.000 | 0.02014 | 0.02014 | \-0.692 | ok |
| Synthetic combined | EMA | Dates | DS–PO | 0.000 | 2.921e-18 | 8.477e-18 | 1.000 | ok |
| Synthetic combined | EMA | Dates | MU–PO | 0.000 | 2.826e-18 | 8.477e-18 | 1.000 | ok |
| Synthetic combined | EMA | ID | DS–MU | 0.000 | 1.385e-15 | 4.155e-15 | \-1.000 | ok |
| Synthetic combined | EMA | ID | DS–PO | 307.500 | 2.879e-11 | 5.758e-11 | \-0.828 | ok |
| Synthetic combined | EMA | ID | MU–PO | 0.000 | 7.054e-06 | 7.054e-06 | 1.000 | ok |

## Table S4. Complete primary Friedman test results

Holm adjustment across the 12 primary omnibus comparisons.

| Subset | Metric | n | Chi-square | df | Raw p | Holm p | Kendall W |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| Real original | NED | 50 | 24.057143 | 2 | 5.9711476e-06 | 7.4822512e-06 | 0.240571 |
| Real original | EMA | 50 | 24.992248 | 2 | 3.7411256e-06 | 7.4822512e-06 | 0.249922 |
| Real augmented | NED | 50 | 48.042105 | 2 | 3.6964888e-11 | 1.8482444e-10 | 0.480421 |
| Real augmented | EMA | 50 | 47.737705 | 2 | 4.3041667e-11 | 1.8482444e-10 | 0.477377 |
| Real combined | NED | 50 | 49.769634 | 2 | 1.5583371e-11 | 9.3500224e-11 | 0.497696 |
| Real combined | EMA | 50 | 46.217391 | 2 | 9.2049407e-11 | 2.7614822e-10 | 0.462174 |
| Synthetic original | NED | 100 | 121.103659 | 2 | 5.0428341e-27 | 3.5299839e-26 | 0.605518 |
| Synthetic original | EMA | 100 | 123.034268 | 2 | 1.9206498e-27 | 1.5365198e-26 | 0.615171 |
| Synthetic augmented | NED | 100 | 154.463476 | 2 | 2.8752946e-34 | 2.5877651e-33 | 0.772317 |
| Synthetic augmented | EMA | 100 | 160.391753 | 2 | 1.4837935e-35 | 1.6321728e-34 | 0.801959 |
| Synthetic combined | NED | 100 | 157.889169 | 2 | 5.1856431e-35 | 5.1856431e-34 | 0.789446 |
| Synthetic combined | EMA | 100 | 161.092784 | 2 | 1.0450728e-35 | 1.2540873e-34 | 0.805464 |

## Table S5. Complete primary Wilcoxon test results

Holm adjustment across all 36 primary pairwise comparisons. Positive r favors B for NED and A for EMA. Nonzero denotes the number of nonzero paired differences, and W denotes the Wilcoxon signed-rank statistic. Statistical significance was determined using Holm-adjusted p-values at α = 0.05.

| Subset | Metric | Pair A–B | n | Nonzero | W | Raw p | Holm p | r | Significant |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| Real original | NED | DS–MU | 50 | 35 | 28.500 | 2.6061678e-06 | 3.9092517e-05 | 0.909524 | Yes |
| Real original | NED | DS–PO | 50 | 37 | 203.000 | 0.024680903 | 0.074042709 | 0.422475 | No |
| Real original | NED | MU–PO | 50 | 27 | 29.500 | 0.00011552884 | 0.0011552884 | \-0.843915 | Yes |
| Real original | EMA | DS–MU | 50 | 30 | 24.000 | 1.2852149e-05 | 0.00016707794 | \-0.896774 | Yes |
| Real original | EMA | DS–PO | 50 | 34 | 161.000 | 0.017084066 | 0.068336265 | \-0.458824 | No |
| Real original | EMA | MU–PO | 50 | 26 | 55.500 | 0.0011261557 | 0.0078830897 | 0.683761 | Yes |
| Real augmented | NED | DS–MU | 50 | 49 | 18.000 | 3.3375799e-09 | 7.6764337e-08 | 0.970612 | Yes |
| Real augmented | NED | DS–PO | 50 | 48 | 283.000 | 0.0017577894 | 0.010546737 | 0.518707 | Yes |
| Real augmented | NED | MU–PO | 50 | 43 | 88.500 | 3.4186059e-06 | 4.7860482e-05 | \-0.812896 | Yes |
| Real augmented | EMA | DS–MU | 50 | 46 | 9.000 | 6.1204822e-09 | 1.2853013e-07 | \-0.983349 | Yes |
| Real augmented | EMA | DS–PO | 50 | 46 | 223.500 | 0.00052697702 | 0.0047427932 | \-0.586494 | Yes |
| Real augmented | EMA | MU–PO | 50 | 42 | 138.500 | 8.7016338e-05 | 0.00095717972 | 0.693245 | Yes |
| Real combined | NED | DS–MU | 50 | 49 | 20.000 | 3.7672868e-09 | 8.288031e-08 | 0.967347 | Yes |
| Real combined | NED | DS–PO | 50 | 48 | 289.000 | 0.0021631414 | 0.010815707 | 0.508503 | Yes |
| Real combined | NED | MU–PO | 50 | 44 | 86.000 | 1.8041752e-06 | 2.8866804e-05 | \-0.826263 | Yes |
| Real combined | EMA | DS–MU | 50 | 45 | 18.000 | 1.6738724e-08 | 3.0129704e-07 | \-0.965217 | Yes |
| Real combined | EMA | DS–PO | 50 | 47 | 244.000 | 0.00070064021 | 0.0056051216 | \-0.567376 | Yes |
| Real combined | EMA | MU–PO | 50 | 43 | 141.500 | 5.9535512e-05 | 0.00071442614 | 0.700846 | Yes |
| Synthetic original | NED | DS–MU | 100 | 72 | 0.000 | 6.9069747e-14 | 1.7267437e-12 | 1.000000 | Yes |
| Synthetic original | NED | DS–PO | 100 | 72 | 970.500 | 0.048485148 | 0.096970297 | \-0.261416 | No |
| Synthetic original | NED | MU–PO | 100 | 89 | 0.000 | 2.8674535e-17 | 7.7421245e-16 | \-1.000000 | Yes |
| Synthetic original | EMA | DS–MU | 100 | 72 | 0.000 | 3.5532458e-14 | 9.2384391e-13 | \-1.000000 | Yes |
| Synthetic original | EMA | DS–PO | 100 | 65 | 856.000 | 0.13152253 | 0.13152253 | 0.201865 | No |
| Synthetic original | EMA | MU–PO | 100 | 89 | 0.000 | 2.2747834e-17 | 6.3693935e-16 | 1.000000 | Yes |
| Synthetic augmented | NED | DS–MU | 100 | 98 | 1.000 | 8.4652293e-18 | 2.5395688e-16 | 0.999588 | Yes |
| Synthetic augmented | NED | DS–PO | 100 | 91 | 567.000 | 1.5150663e-09 | 3.6361592e-08 | \-0.729097 | Yes |
| Synthetic augmented | NED | MU–PO | 100 | 100 | 0.000 | 3.824442e-18 | 1.3003103e-16 | \-1.000000 | Yes |
| Synthetic augmented | EMA | DS–MU | 100 | 98 | 4.500 | 8.5299773e-18 | 2.5395688e-16 | \-0.998145 | Yes |
| Synthetic augmented | EMA | DS–PO | 100 | 88 | 591.000 | 1.2039391e-08 | 2.2874842e-07 | 0.698161 | Yes |
| Synthetic augmented | EMA | MU–PO | 100 | 100 | 0.000 | 3.5758841e-18 | 1.2873183e-16 | 1.000000 | Yes |
| Synthetic combined | NED | DS–MU | 100 | 99 | 0.000 | 5.6141787e-18 | 1.7965372e-16 | 1.000000 | Yes |
| Synthetic combined | NED | DS–PO | 100 | 92 | 649.500 | 6.5284327e-09 | 1.3056865e-07 | \-0.696353 | Yes |
| Synthetic combined | NED | MU–PO | 100 | 100 | 0.000 | 3.8413217e-18 | 1.3003103e-16 | \-1.000000 | Yes |
| Synthetic combined | EMA | DS–MU | 100 | 98 | 0.000 | 7.5402718e-18 | 2.3374843e-16 | \-1.000000 | Yes |
| Synthetic combined | EMA | DS–PO | 100 | 88 | 673.000 | 8.5601549e-08 | 1.4552263e-06 | 0.656282 | Yes |
| Synthetic combined | EMA | MU–PO | 100 | 100 | 0.000 | 3.6578113e-18 | 1.2873183e-16 | 1.000000 | Yes |

## Table S6. Complete source-level descriptive statistics for the primary overall metrics

SD: sample standard deviation; Q1 and Q3: first and third quartiles; IQR: interquartile range; Min/Max: observed extremes of source-level scores; CI: 95% percentile cluster-bootstrap confidence interval for the mean. These summaries are also the source of Figures 3 and 4\.

### NED

| Subset | Model | n | Mean | SD | Median | Q1 | Q3 | IQR | Min | Max | 95% CI |
| :---- | :---- | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | :---- |
| Real original | DS | 50 | 0.222146 | 0.351472 | 0.094643 | 0.000000 | 0.163265 | 0.163265 | 0.000000 | 1.000000 | 0.132276–0.322131 |
| Real original | MU | 50 | 0.017111 | 0.049705 | 0.000000 | 0.000000 | 0.013095 | 0.013095 | 0.000000 | 0.285714 | 0.005634–0.032344 |
| Real original | PO | 50 | 0.096738 | 0.165230 | 0.009226 | 0.000000 | 0.142857 | 0.142857 | 0.000000 | 0.768067 | 0.056157–0.145578 |
| Real augmented | DS | 50 | 0.157043 | 0.177297 | 0.112615 | 0.059038 | 0.169679 | 0.110641 | 0.000000 | 1.000000 | 0.113231–0.210400 |
| Real augmented | MU | 50 | 0.023629 | 0.046520 | 0.002733 | 0.000000 | 0.019770 | 0.019770 | 0.000000 | 0.183673 | 0.011899–0.037363 |
| Real augmented | PO | 50 | 0.091847 | 0.121037 | 0.049707 | 0.020408 | 0.126449 | 0.106041 | 0.000000 | 0.563100 | 0.061507–0.127165 |
| Real combined | DS | 50 | 0.165181 | 0.190164 | 0.116905 | 0.053571 | 0.162500 | 0.108929 | 0.000000 | 1.000000 | 0.117431–0.221275 |
| Real combined | MU | 50 | 0.022814 | 0.045934 | 0.002392 | 0.000000 | 0.018359 | 0.018359 | 0.000000 | 0.187872 | 0.011296–0.036538 |
| Real combined | PO | 50 | 0.092459 | 0.122860 | 0.056548 | 0.017857 | 0.125000 | 0.107143 | 0.000000 | 0.588721 | 0.061802–0.128387 |
| Synthetic original | DS | 100 | 0.140080 | 0.115905 | 0.142857 | 0.000000 | 0.285714 | 0.285714 | 0.000000 | 0.306122 | 0.117980–0.162282 |
| Synthetic original | MU | 100 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000–0.000000 |
| Synthetic original | PO | 100 | 0.168377 | 0.086005 | 0.142857 | 0.142857 | 0.285714 | 0.142857 | 0.000000 | 0.321429 | 0.151117–0.185221 |
| Synthetic augmented | DS | 100 | 0.105554 | 0.053292 | 0.102041 | 0.067055 | 0.143586 | 0.076531 | 0.000000 | 0.224490 | 0.095198–0.115690 |
| Synthetic augmented | MU | 100 | 0.001642 | 0.002892 | 0.000000 | 0.000000 | 0.002551 | 0.002551 | 0.000000 | 0.020408 | 0.001134–0.002257 |
| Synthetic augmented | PO | 100 | 0.165718 | 0.057895 | 0.163265 | 0.122449 | 0.209515 | 0.087066 | 0.061224 | 0.293732 | 0.154375–0.177110 |
| Synthetic combined | DS | 100 | 0.109870 | 0.051742 | 0.107143 | 0.071429 | 0.154974 | 0.083546 | 0.000000 | 0.232143 | 0.099899–0.119734 |
| Synthetic combined | MU | 100 | 0.001436 | 0.002530 | 0.000000 | 0.000000 | 0.002232 | 0.002232 | 0.000000 | 0.017857 | 0.000993–0.001975 |
| Synthetic combined | PO | 100 | 0.166050 | 0.059505 | 0.160714 | 0.125000 | 0.214286 | 0.089286 | 0.053571 | 0.292730 | 0.154391–0.177700 |

### EMA

| Subset | Model | n | Mean | SD | Median | Q1 | Q3 | IQR | Min | Max | 95% CI |
| :---- | :---- | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | ----: | :---- |
| Real original | DS | 50 | 72.8571 | 33.8123 | 85.7143 | 71.4286 | 100.0000 | 28.5714 | 0.0000 | 100.0000 | 63.1429–81.4286 |
| Real original | MU | 50 | 94.0000 | 9.6114 | 100.0000 | 85.7143 | 100.0000 | 14.2857 | 71.4286 | 100.0000 | 91.1429–96.5714 |
| Real original | PO | 50 | 85.7143 | 21.4043 | 85.7143 | 85.7143 | 100.0000 | 14.2857 | 0.0000 | 100.0000 | 79.4286–91.1429 |
| Real augmented | DS | 50 | 77.7551 | 18.2501 | 81.6327 | 71.4286 | 89.7959 | 18.3673 | 0.0000 | 100.0000 | 72.4480–82.4082 |
| Real augmented | MU | 50 | 92.6939 | 9.4569 | 97.9592 | 85.7143 | 100.0000 | 14.2857 | 67.3469 | 100.0000 | 90.0000–95.1837 |
| Real augmented | PO | 50 | 85.9592 | 16.0728 | 89.7959 | 81.6327 | 97.9592 | 16.3265 | 26.5306 | 100.0000 | 81.3061–90.1224 |
| Real combined | DS | 50 | 77.1429 | 19.4548 | 83.0357 | 71.4286 | 88.8393 | 17.4107 | 0.0000 | 100.0000 | 71.5000–82.1429 |
| Real combined | MU | 50 | 92.8571 | 9.3869 | 98.2143 | 86.1607 | 100.0000 | 13.8393 | 67.8571 | 100.0000 | 90.1786–95.3214 |
| Real combined | PO | 50 | 85.9286 | 16.4640 | 89.2857 | 82.1429 | 98.2143 | 16.0714 | 23.2143 | 100.0000 | 81.1429–90.1786 |
| Synthetic original | DS | 100 | 84.1429 | 12.3334 | 85.7143 | 71.4286 | 100.0000 | 28.5714 | 57.1429 | 100.0000 | 81.8571–86.5714 |
| Synthetic original | MU | 100 | 100.0000 | 0.0000 | 100.0000 | 100.0000 | 100.0000 | 0.0000 | 100.0000 | 100.0000 | 100.0000–100.0000 |
| Synthetic original | PO | 100 | 81.8571 | 9.9172 | 85.7143 | 71.4286 | 85.7143 | 14.2857 | 57.1429 | 100.0000 | 79.8571–83.8571 |
| Synthetic augmented | DS | 100 | 87.8163 | 5.9408 | 87.7551 | 83.6735 | 91.8367 | 8.1633 | 67.3469 | 100.0000 | 86.6735–88.9796 |
| Synthetic augmented | MU | 100 | 98.7143 | 1.6060 | 100.0000 | 97.9592 | 100.0000 | 2.0408 | 93.8776 | 100.0000 | 98.3878–99.0204 |
| Synthetic augmented | PO | 100 | 81.7959 | 7.4896 | 83.6735 | 77.5510 | 87.7551 | 10.2041 | 61.2245 | 93.8776 | 80.3469–83.2653 |
| Synthetic combined | DS | 100 | 87.3571 | 5.8634 | 87.5000 | 83.9286 | 91.0714 | 7.1429 | 66.0714 | 100.0000 | 86.2321–88.4821 |
| Synthetic combined | MU | 100 | 98.8750 | 1.4053 | 100.0000 | 98.2143 | 100.0000 | 1.7857 | 94.6429 | 100.0000 | 98.5893–99.1429 |
| Synthetic combined | PO | 100 | 81.8036 | 7.6130 | 83.9286 | 76.7857 | 87.5000 | 10.7143 | 62.5000 | 94.6429 | 80.3393–83.2857 |

&nbsp;

## Figure S1. Recognition performance by field category

![Figure S1](figure_s01_category_recognition_corrected.png)

Bars represent mean source-level NED and EMA for the Text, Dates, and ID categories in the combined datasets. Category-level comparisons are exploratory.

