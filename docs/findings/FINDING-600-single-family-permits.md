# FINDING-600 — Permits predicted single-family starts better than recent starts did

**30 December 2026 · Historical development · [ADR-591](../adr/ADR-591-single-family-permits.md)**

US single-family permit growth gave the closer forecast in **45 of 69**
months. It reduced mean absolute error by **2.347 percentage points**.
Both predeclared conditions passed. This improves the case for forecasting
a construction statistic. It provides no evidence that shares of builders
or suppliers beat a benchmark after costs.

| Forecast of year-over-year growth in starts | Mean absolute error, percentage points | Closer months |
| --- | ---: | ---: |
| Latest permit growth | 6.968 | 45 |
| Latest starts growth | 9.316 | 24 |

An independent calculation from the recorded cells reproduced the dates,
all 345 displayed forecast and error values, and both means. There were
no ties. The rule needed a lower mean error and at least 35 wins. Figures
are rounded separately after comparing exact ratios.

## What could have been known

Each joint Census Bureau and HUD release gave the two forecasts at the
same time. We took the first full month after publication and used that
month's own initial issue to measure starts growth. All 69 targets were
distinct. Every release appeared the following month, making each target
two reference months after its origin.

For example, on 16 February 2006 the January report put one-unit permits
at 1,685 thousand versus 1,635 thousand a year earlier. That gave a 3.058%
growth forecast for March. The corresponding starts figures gave 2.826%.
The March issue published on 18 April gave 2.645%, so persistence won
that pair. We kept every pair, including the housing downturn.

## Interpretation

Builders often obtain approvals before breaking ground. There is also a
measurement link. The [Survey of Construction](https://www.census.gov/construction/soc/methodology.html)
uses permit counts to weight estimated starts in permit areas. Starts also
cover areas without permits. The result cannot isolate a causal demand
effect. Seasonal revisions, overlapping annual changes and a single housing
cycle limit how far it generalizes.

The next useful experiment would compare the same two fixed forecasts
on a separately approved, untouched span of first issues under a stable
survey design. No later period is reserved or opened here. No securities,
trading costs, strategy trials or paper positions enter the calculation.

## Release checks

Data from the US Census Bureau and US Department of Housing and Urban Development,
[New Residential Construction](https://www.census.gov/construction/nrc/data/releases.html),
January 2006 through November 2011, accessed 30 December 2026. Analysis
and conclusions are ours. The first-issue archive is a reconstruction.

- All releases specify 8:30 a.m. Eastern. The preceding notice confirmed
  the next release date for every issue after the first. All 140 current
  levels used below agree with the release text. The year-over-year changes
  agree with the corresponding tables at their displayed precision.
- The April 2009 archive link had a stray leading letter in its scheme.
  The linked official file path below resolves to the April release.
- The archived February 2011 PDF (CB11-48) was created on 24 March.
  It bears a 16 March release date, also announced in January's issue.
  We found no competing edition or correction notice. Both dates put
  the first full forecast month in April. The hash cannot prove which
  bytes were available on release morning.

## Paired observations

Months are YYYYMM. Growth is in percent and errors are absolute percentage
points. Each growth rate uses the prior-year observation in its own release.

| Origin | Target | Permit growth | Starts growth | Target starts growth | Permit error | Persistence error |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 200601 | 200603 | 3.058 | 2.826 | 2.645 | 0.413 | 0.181 |
| 200602 | 200604 | 0.924 | -0.442 | -8.631 | 9.555 | 8.188 |
| 200603 | 200605 | -0.644 | 2.645 | -7.630 | 6.985 | 10.275 |
| 200604 | 200606 | -9.190 | -8.631 | -13.805 | 4.615 | 5.174 |
| 200605 | 200607 | -12.163 | -7.630 | -16.552 | 4.389 | 8.922 |
| 200606 | 200608 | -17.456 | -13.805 | -20.607 | 3.152 | 6.802 |
| 200607 | 200609 | -23.461 | -16.552 | -20.335 | 3.126 | 3.783 |
| 200608 | 200610 | -25.029 | -20.607 | -31.808 | 6.778 | 11.201 |
| 200609 | 200611 | -32.115 | -20.335 | -28.635 | 3.480 | 8.300 |
| 200610 | 200612 | -31.683 | -31.808 | -24.679 | 7.005 | 7.129 |
| 200611 | 200701 | -33.333 | -28.635 | -38.920 | 5.586 | 10.284 |
| 200612 | 200702 | -29.111 | -24.679 | -32.671 | 3.560 | 7.993 |
| 200701 | 200703 | -32.632 | -38.920 | -24.582 | 8.050 | 14.337 |
| 200702 | 200704 | -32.943 | -32.671 | -18.874 | 14.069 | 13.797 |
| 200703 | 200705 | -28.360 | -24.582 | -26.043 | 2.317 | 1.461 |
| 200704 | 200706 | -28.753 | -18.874 | -21.647 | 7.106 | 2.773 |
| 200705 | 200707 | -27.671 | -26.043 | -25.384 | 2.288 | 0.659 |
| 200706 | 200708 | -27.473 | -21.647 | -27.085 | 0.388 | 5.437 |
| 200707 | 200709 | -23.958 | -25.384 | -30.769 | 6.812 | 5.386 |
| 200708 | 200710 | -27.938 | -27.085 | -25.148 | 2.790 | 1.937 |
| 200709 | 200711 | -28.560 | -30.769 | -34.878 | 6.319 | 4.109 |
| 200710 | 200712 | -31.026 | -25.148 | -36.019 | 4.994 | 10.871 |
| 200711 | 200801 | -33.681 | -34.878 | -33.838 | 0.157 | 1.040 |
| 200712 | 200802 | -41.406 | -36.019 | -40.488 | 0.917 | 4.469 |
| 200801 | 200803 | -40.284 | -33.838 | -43.568 | 3.285 | 9.731 |
| 200802 | 200804 | -41.856 | -40.488 | -42.237 | 0.381 | 1.749 |
| 200803 | 200805 | -46.419 | -43.568 | -41.187 | 5.232 | 2.382 |
| 200804 | 200806 | -40.074 | -42.237 | -43.046 | 2.972 | 0.809 |
| 200805 | 200807 | -41.392 | -41.187 | -39.242 | 2.151 | 1.945 |
| 200806 | 200808 | -39.665 | -43.046 | -34.917 | 4.748 | 8.128 |
| 200807 | 200809 | -41.424 | -39.242 | -41.880 | 0.456 | 2.639 |
| 200808 | 200810 | -40.302 | -34.917 | -39.932 | 0.370 | 5.015 |
| 200809 | 200811 | -38.851 | -41.880 | -45.956 | 7.105 | 4.076 |
| 200810 | 200812 | -43.280 | -39.932 | -48.909 | 5.629 | 8.977 |
| 200811 | 200901 | -46.284 | -45.956 | -53.733 | 7.449 | 7.777 |
| 200812 | 200902 | -49.160 | -48.909 | -50.554 | 1.394 | 1.645 |
| 200901 | 200903 | -50.370 | -53.733 | -49.648 | 0.722 | 4.085 |
| 200902 | 200904 | -42.260 | -50.554 | -45.562 | 3.302 | 4.992 |
| 200903 | 200905 | -41.868 | -49.648 | -40.943 | 0.925 | 8.706 |
| 200904 | 200906 | -42.349 | -45.562 | -28.244 | 14.105 | 17.318 |
| 200905 | 200907 | -35.135 | -40.943 | -22.468 | 12.667 | 18.474 |
| 200906 | 200908 | -28.926 | -28.244 | -21.732 | 7.194 | 6.512 |
| 200907 | 200909 | -20.348 | -22.468 | -8.743 | 11.605 | 13.725 |
| 200908 | 200910 | -15.693 | -21.732 | -10.861 | 4.832 | 10.871 |
| 200909 | 200911 | -14.934 | -8.743 | 5.470 | 20.404 | 14.214 |
| 200910 | 200912 | -4.043 | -10.861 | 16.031 | 20.073 | 26.892 |
| 200911 | 201001 | 12.085 | 5.470 | 35.574 | 23.489 | 30.104 |
| 200912 | 201002 | 37.297 | 16.031 | 39.776 | 2.479 | 23.745 |
| 201001 | 201003 | 48.246 | 35.574 | 47.091 | 1.154 | 11.517 |
| 201002 | 201004 | 32.021 | 39.776 | 53.627 | 21.606 | 13.851 |
| 201003 | 201005 | 50.833 | 47.091 | 15.271 | 35.562 | 31.820 |
| 201004 | 201006 | 22.532 | 53.627 | -4.622 | 27.153 | 58.249 |
| 201005 | 201007 | 3.059 | 15.271 | -13.600 | 16.659 | 28.871 |
| 201006 | 201008 | -6.652 | -4.622 | -9.129 | 2.477 | 4.507 |
| 201007 | 201009 | -13.152 | -13.600 | -10.848 | 2.304 | 2.752 |
| 201008 | 201010 | -16.805 | -9.129 | -8.211 | 8.594 | 0.918 |
| 201009 | 201011 | -14.376 | -10.848 | -7.738 | 6.638 | 3.110 |
| 201010 | 201012 | -13.248 | -8.211 | -14.198 | 0.950 | 5.987 |
| 201011 | 201101 | -14.928 | -7.738 | -19.178 | 4.250 | 11.440 |
| 201012 | 201102 | -14.894 | -14.198 | -28.843 | 13.949 | 14.645 |
| 201101 | 201103 | -17.289 | -19.178 | -21.121 | 3.833 | 1.943 |
| 201102 | 201104 | -26.960 | -28.843 | -30.389 | 3.429 | 1.546 |
| 201103 | 201105 | -25.277 | -21.121 | -8.913 | 16.364 | 12.208 |
| 201104 | 201106 | -18.605 | -30.389 | 0.443 | 19.048 | 30.832 |
| 201105 | 201107 | -6.897 | -8.913 | -0.932 | 5.964 | 7.981 |
| 201106 | 201108 | -3.783 | 0.443 | -2.342 | 1.441 | 2.785 |
| 201107 | 201109 | -1.222 | -0.932 | -4.922 | 3.699 | 3.989 |
| 201108 | 201110 | 1.975 | -2.342 | -0.922 | 2.897 | 1.420 |
| 201109 | 201111 | 3.474 | -4.922 | -1.542 | 5.016 | 3.380 |

## Original issue cells

US one-unit column, seasonally adjusted annual rates in thousands.
Permits come from Table 1, starts from Table 3. Prior means the same
month one year earlier. The last two issues supply targets only.
Each issue links to the PDF whose SHA-256 appears alongside it.

| Issue | Release date | Permits | Prior | Starts | Prior | PDF SHA-256 |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| [200601](https://www.census.gov/construction/nrc/pdf/newresconst_200601.pdf) | 2006-02-16 | 1685 | 1635 | 1819 | 1769 | c4bc501904d0cfe6af59257be294b7e542eca23c8afd6a6edb6f283a6d3515d8 |
| [200602](https://www.census.gov/construction/nrc/pdf/newresconst_200602.pdf) | 2006-03-16 | 1639 | 1624 | 1800 | 1808 | 7cb4efe03041854ffd33ba5f0b281dfbad1f06bcaf8269f1f7e1a4a8336448f0 |
| [200603](https://www.census.gov/construction/nrc/pdf/newresconst_200603.pdf) | 2006-04-18 | 1542 | 1552 | 1591 | 1550 | 58e712c750e7e5e2e607a46050846b2ec39448d94db5e9e84ba184c8f697f187 |
| [200604](https://www.census.gov/construction/nrc/pdf/newresconst_200604.pdf) | 2006-05-16 | 1502 | 1654 | 1535 | 1680 | 980012c031747ee1f928e9a2226230152de1dcfa0b23677cd22e96f385104769 |
| [200605](https://www.census.gov/construction/nrc/pdf/newresconst_200605.pdf) | 2006-06-20 | 1466 | 1669 | 1586 | 1717 | 27b3f0855dc104f05f3672aa43307dffe47ce39bf984936f501aeb1794afc15b |
| [200606](https://www.census.gov/construction/nrc/pdf/newresconst_200606.pdf) | 2006-07-19 | 1395 | 1690 | 1486 | 1724 | d857ecddf43d1e8055f24edbd377011489ae50256fe45bc481932da5b3d46182 |
| [200607](https://www.census.gov/construction/nrc/pdf/newresconst_200607.pdf) | 2006-08-16 | 1318 | 1722 | 1452 | 1740 | e991f317d83ae03439ed33043a6282a9520b4db3c0396495afc0f3b6062135ac |
| [200608](https://www.census.gov/construction/nrc/pdf/newresconst_200608.pdf) | 2006-09-19 | 1279 | 1706 | 1360 | 1713 | 56161eef0c247a98a6bf5ed95eabc9a289782576ce359c32eb3fff65d460b879 |
| [200609](https://www.census.gov/construction/nrc/pdf/newresconst_200609.pdf) | 2006-10-18 | 1207 | 1778 | 1426 | 1790 | a5d09ac766be5ec40a961293f52f7e58e2768e66dccb437584e3b2742e511f89 |
| [200610](https://www.census.gov/construction/nrc/pdf/newresconst_200610.pdf) | 2006-11-17 | 1173 | 1717 | 1177 | 1726 | 74181ec636d90748371c4e1e0d23e0d932bb2c61a6f1e4fdaaf99693c1d7ff2c |
| [200611](https://www.census.gov/construction/nrc/pdf/newresconst_200611.pdf) | 2006-12-19 | 1144 | 1716 | 1281 | 1795 | 75b420e7e273416ea4dd6bbe60d56c76ff21a6d8344cea9e9b33e66632a15d17 |
| [200612](https://www.census.gov/construction/nrc/pdf/newresconst_200612.pdf) | 2007-01-18 | 1164 | 1642 | 1230 | 1633 | 0876eba074522c97db9c3b0baafd2b924ca83da742c3b1b0f6c4b8f2d6c6030f |
| [200701](https://www.census.gov/construction/nrc/pdf/newresconst_200701.pdf) | 2007-02-16 | 1121 | 1664 | 1108 | 1814 | 85be9e6bb0b55123f623694b281be62c26c1e3050055bde3130b26fa91be3515 |
| [200702](https://www.census.gov/construction/nrc/pdf/newresconst_200702.pdf) | 2007-03-20 | 1089 | 1624 | 1220 | 1812 | 6182d1455b9f181d80669da99a864080c8a90b57215a31213ce018f62873a648 |
| [200703](https://www.census.gov/construction/nrc/pdf/newresconst_200703.pdf) | 2007-04-17 | 1114 | 1555 | 1218 | 1615 | c1c3eb36811e2b7c2655d26e399396c4f68fbebdc1157c73a68392307c564d5b |
| [200704](https://www.census.gov/construction/nrc/pdf/newresconst_200704.pdf) | 2007-05-16 | 1063 | 1492 | 1225 | 1510 | c5f5cd081131a9fb27c22191b87781e6d138a6f08fd5881698b41a51c3493acd |
| [200705](https://www.census.gov/construction/nrc/pdf/newresconst_200705.pdf) | 2007-06-19 | 1056 | 1460 | 1170 | 1582 | 54cbfec5d18521206edc9a3f5f6bf21ec439376da1b6c0b63ff56c2953641228 |
| [200706](https://www.census.gov/construction/nrc/pdf/newresconst_200706.pdf) | 2007-07-18 | 1019 | 1405 | 1151 | 1469 | f9155b7382036cd15048b150a8ca372e4502b5eecd9c2098fea7e8a629f39e37 |
| [200707](https://www.census.gov/construction/nrc/pdf/newresconst_200707.pdf) | 2007-08-16 | 1003 | 1319 | 1070 | 1434 | 2baf444141cb56869b82ddf0fe61fbf17de18bf09d9c557b2fc6fe33d763f091 |
| [200708](https://www.census.gov/construction/nrc/pdf/newresconst_200708.pdf) | 2007-09-19 | 926 | 1285 | 988 | 1355 | e264a95d666b828a4af9d426e2754def2583b8c5e9c74bf0584a5074741bd9d9 |
| [200709](https://www.census.gov/construction/nrc/pdf/newresconst_200709.pdf) | 2007-10-17 | 868 | 1215 | 963 | 1391 | 27e9112eccbb5595e0ebe9a5f6dc45f82b86b34f4048121c0f166fc8fd9ae447 |
| [200710](https://www.census.gov/construction/nrc/pdf/newresconst_200710.pdf) | 2007-11-20 | 807 | 1170 | 884 | 1181 | 790c7e247b54ac760fec366d8eefc0333f618e10b8d28fbd0d99d41be4b2c40c |
| [200711](https://www.census.gov/construction/nrc/pdf/newresconst_200711.pdf) | 2007-12-18 | 764 | 1152 | 829 | 1273 | e0d8704e53a5c21da5ac1fa7130de99dc501d4e056ddacbad8ce8c268f7923b7 |
| [200712](https://www.census.gov/construction/nrc/pdf/newresconst_200712.pdf) | 2008-01-17 | 692 | 1181 | 794 | 1241 | 075ed6f59a1655492643f7c3387580e83372cd3fdf26965175797e1b62301d4f |
| [200801](https://www.census.gov/construction/nrc/pdf/newresconst_200801.pdf) | 2008-02-20 | 673 | 1127 | 743 | 1123 | a2ab2193b37d17b1f2843f645eb72b21663354e404147adb329871bac531ae18 |
| [200802](https://www.census.gov/construction/nrc/pdf/newresconst_200802.pdf) | 2008-03-18 | 639 | 1099 | 707 | 1188 | 81df932ab657fb9ee74f59bcebdafc2eba3cea6af975c85d8847733804d21af5 |
| [200803](https://www.census.gov/construction/nrc/pdf/newresconst_200803.pdf) | 2008-04-16 | 606 | 1131 | 680 | 1205 | 332ad7939e2b6104a00101ccbeb7b0abe2f71af03e5a55eadf3e9b48590d4993 |
| [200804](https://www.census.gov/construction/nrc/pdf/newresconst_200804.pdf) | 2008-05-16 | 646 | 1078 | 692 | 1198 | 69d7be1a2e5540ed0ca79f108770040c2459996736fa4ac1f849e07c22326b39 |
| [200805](https://www.census.gov/construction/nrc/pdf/newresconst_200805.pdf) | 2008-06-17 | 623 | 1063 | 674 | 1146 | 2456b77e346fa7c8bf9ab856ee40d838ae2a7850cb393ec75d58d02d2da18249 |
| [200806](https://www.census.gov/construction/nrc/pdf/newresconst_200806.pdf) | 2008-07-17 | 613 | 1016 | 647 | 1136 | 7218265fa2a97edf11717f4306fe605a283711dfbcb1c83ad81e606aeab02f92 |
| [200807](https://www.census.gov/construction/nrc/pdf/newresconst_200807.pdf) | 2008-08-19 | 584 | 997 | 641 | 1055 | 12e9e5faf9d5074e16dc1fd65aa38fb949dcb1c1d4d0febbcb5a6a4337715a71 |
| [200808](https://www.census.gov/construction/nrc/pdf/newresconst_200808.pdf) | 2008-09-17 | 554 | 928 | 630 | 968 | 4518521570c3b2dcabf8898c20b030d11a0761df83b4a262e1192ff2b9c0e48b |
| [200809](https://www.census.gov/construction/nrc/pdf/newresconst_200809.pdf) | 2008-10-17 | 532 | 870 | 544 | 936 | 5ec9ef0ded7c15fa378e39035884c74c59e6a50eea46107f653b50a2bebdc076 |
| [200810](https://www.census.gov/construction/nrc/pdf/newresconst_200810.pdf) | 2008-11-19 | 460 | 811 | 531 | 884 | 4a8a08d4513cbd00f69fa36a553a6967b1333b680464f8d908ce93f9df8346df |
| [200811](https://www.census.gov/construction/nrc/pdf/newresconst_200811.pdf) | 2008-12-16 | 412 | 767 | 441 | 816 | 6fe884036ae9adf28065f7336b09b783463451b3f4449bd4cb65bba2ee826016 |
| [200812](https://www.census.gov/construction/nrc/pdf/newresconst_200812.pdf) | 2009-01-22 | 363 | 714 | 398 | 779 | 1d7f42910dbc1ffec361bb7344feb51e12c9275f7a0035a3ccd889aa498fd5c7 |
| [200901](https://www.census.gov/construction/nrc/pdf/newresconst_200901.pdf) | 2009-02-18 | 335 | 675 | 347 | 750 | b9dacb773e3871de0d993faaaec0c58871d6967bebb1018e38641342f332c924 |
| [200902](https://www.census.gov/construction/nrc/pdf/newresconst_200902.pdf) | 2009-03-17 | 373 | 646 | 357 | 722 | 8602f7180acce17ef407ed0ff1605ec9541effd9184b6c91f5916d0c28a14e8d |
| [200903](https://www.census.gov/construction/nrc/pdf/newresconst_200903.pdf) | 2009-04-16 | 361 | 621 | 358 | 711 | 02357368497c23f55cc2e50b568eec66259352cfcd87a35bf153b8b7ffa42199 |
| [200904](https://www.census.gov/construction/nrc/pdf/newresconst_200904.pdf) | 2009-05-19 | 373 | 647 | 368 | 676 | 46443200534a452615138802a59e87d1472a56b0e2ce37fd0955f5d7f81cc99d |
| [200905](https://www.census.gov/construction/nrc/pdf/newresconst_200905.pdf) | 2009-06-16 | 408 | 629 | 401 | 679 | 0f5a77036c8e21ec4688f3779dcb3470b999d21b09e0c735c689c4a2b845f024 |
| [200906](https://www.census.gov/construction/nrc/pdf/newresconst_200906.pdf) | 2009-07-17 | 430 | 605 | 470 | 655 | 0b84e4ceb25212ec4649c1d3ee423244ac94a9353a6bd81538dbdc55e85d1090 |
| [200907](https://www.census.gov/construction/nrc/pdf/newresconst_200907.pdf) | 2009-08-18 | 458 | 575 | 490 | 632 | bd694c451091b25fcca838f10294402b177c669a5a7ce738dc91fc8e55aa7811 |
| [200908](https://www.census.gov/construction/nrc/pdf/newresconst_200908.pdf) | 2009-09-17 | 462 | 548 | 479 | 612 | 0c773209be87a2608770c7f29683de9f5044380dd84d28662d9decdd92f2eddb |
| [200909](https://www.census.gov/construction/nrc/pdf/newresconst_200909.pdf) | 2009-10-20 | 450 | 529 | 501 | 549 | f0e90bbe84b6cc745158f357bcd22d7633e29eabc39ddafa1b4e99eb0b1810f8 |
| [200910](https://www.census.gov/construction/nrc/pdf/newresconst_200910.pdf) | 2009-11-18 | 451 | 470 | 476 | 534 | 684ac5dbcb6c0a8db031cb8ed64656f4c6dbb0a09fae9e0cd64e5191ebd73421 |
| [200911](https://www.census.gov/construction/nrc/pdf/newresconst_200911.pdf) | 2009-12-16 | 473 | 422 | 482 | 457 | cefca21cb7299d28b23fee05a3e5eb61ffd83a1bc298aca5776674327e321422 |
| [200912](https://www.census.gov/construction/nrc/pdf/newresconst_200912.pdf) | 2010-01-20 | 508 | 370 | 456 | 393 | c9d761e3c69c52e31fbb6fdaef070a9fe60131bede7c991076a577b02febb091 |
| [201001](https://www.census.gov/construction/nrc/pdf/newresconst_201001.pdf) | 2010-02-17 | 507 | 342 | 484 | 357 | e4500d93f4efbcd1db59339d097faddaeaec42967fbe903ca723af81e6fd723b |
| [201002](https://www.census.gov/construction/nrc/pdf/newresconst_201002.pdf) | 2010-03-16 | 503 | 381 | 499 | 357 | 5cf17720c825a7e08e49dabdc58e8a00e8a845177c092357b088df3ad7aa9d47 |
| [201003](https://www.census.gov/construction/nrc/pdf/newresconst_201003.pdf) | 2010-04-16 | 543 | 360 | 531 | 361 | cba7610c798d045b3a99ea50cc0571595aaf9de1e217e3d83506993b2e6a8fd0 |
| [201004](https://www.census.gov/construction/nrc/pdf/newresconst_201004.pdf) | 2010-05-18 | 484 | 395 | 593 | 386 | 7a4b19c3f37fd7b9b62002750e280e8ed03aabc5bf8a27d9b605ff31532a0fca |
| [201005](https://www.census.gov/construction/nrc/pdf/newresconst_201005.pdf) | 2010-06-16 | 438 | 425 | 468 | 406 | b8d28b8f0ec174b88fb8929322ce90fd6e27ce9bbd92fed5b42e60a802cf7ab1 |
| [201006](https://www.census.gov/construction/nrc/pdf/newresconst_201006.pdf) | 2010-07-20 | 421 | 451 | 454 | 476 | ada43419cc96e6860be00583ed9de665b519783fd66740757b5d17acc6f7f02f |
| [201007](https://www.census.gov/construction/nrc/pdf/newresconst_201007.pdf) | 2010-08-17 | 416 | 479 | 432 | 500 | 7dae32c4ec80247adbdf4a235acd0f0cbd3632b96d599ddf1f241f40481fc7ed |
| [201008](https://www.census.gov/construction/nrc/pdf/newresconst_201008.pdf) | 2010-09-21 | 401 | 482 | 438 | 482 | b8d74eb0a66a10773a543c62c27a003f8d60dc7fc3cdf87566a4b88bca4cd990 |
| [201009](https://www.census.gov/construction/nrc/pdf/newresconst_201009.pdf) | 2010-10-19 | 405 | 473 | 452 | 507 | 4970b3e1ad8abb01be3759ec00a4602cc412b0faf66880ae89aee90ef9cef5a5 |
| [201010](https://www.census.gov/construction/nrc/pdf/newresconst_201010.pdf) | 2010-11-17 | 406 | 468 | 436 | 475 | 231390a492eb1d63d8b59010a790b823ef61ebf1504f0ffebe1fc3ed63ec2fca |
| [201011](https://www.census.gov/construction/nrc/pdf/newresconst_201011.pdf) | 2010-12-16 | 416 | 489 | 465 | 504 | 8f9dbd1befdbc4269041714199792a1ed9eb5233dd47800e268abdd27303f98e |
| [201012](https://www.census.gov/construction/nrc/pdf/newresconst_201012.pdf) | 2011-01-19 | 440 | 517 | 417 | 486 | 427947e376c73c1289d612d9a74866dcabf45afa27463f51cae9babe22b4d6bb |
| [201101](https://www.census.gov/construction/nrc/pdf/newresconst_201101.pdf) | 2011-02-16 | 421 | 509 | 413 | 511 | 4a8ed40a36af90af444d9a6a32de0dc7a657a00ffd9807fdc30977173e92f06f |
| [201102](https://www.census.gov/construction/nrc/pdf/newresconst_201102.pdf) | 2011-03-16 | 382 | 523 | 375 | 527 | 8a4c54b6585c066d8f86a19ba8c1ae1a61d69f8c6b26148f5ab83e6be07a6b02 |
| [201103](https://www.census.gov/construction/nrc/pdf/newresconst_201103.pdf) | 2011-04-19 | 405 | 542 | 422 | 535 | 5a24783e8c13de5847ef27e0612caac53346266bfb7e8a77b450f85e6a009918 |
| [201104](https://www.census.gov/construction/nrc/pdf/newresconst_201104.pdf) | 2011-05-17 | 385 | 473 | 394 | 566 | 6f590bdd7ffbb80d95d1ee9c211c240c75d215f412806e866d13be3ffa394552 |
| [201105](https://www.census.gov/construction/nrc/pdf/newresconst_201105.pdf) | 2011-06-16 | 405 | 435 | 419 | 460 | cedcf22737576727831518ddc457053d0813fac653245430fde38ba0591de956 |
| [201106](https://www.census.gov/construction/nrc/pdf/newresconst_201106.pdf) | 2011-07-19 | 407 | 423 | 453 | 451 | da74cce107b56cba233f7faf7771313117b44be761ffc81bd94e5e35dd8e8295 |
| [201107](https://www.census.gov/construction/nrc/pdf/newresconst_201107.pdf) | 2011-08-16 | 404 | 409 | 425 | 429 | 049a3059f9bee75b6f544ef7f651013545772553a2c7a119bc798b1eca90a2c9 |
| [201108](https://www.census.gov/construction/nrc/pdf/newresconst_201108.pdf) | 2011-09-20 | 413 | 405 | 417 | 427 | 54cd9042c67c57e4d426f8218a3524d3d37e93dd552136d807674be1be67bd45 |
| [201109](https://www.census.gov/construction/nrc/pdf/newresconst_201109.pdf) | 2011-10-19 | 417 | 403 | 425 | 447 | acd65ed5ba9ab344a76233211db5cb1bd85fb85000e3de791957901d80222dbb |
| [201110](https://www.census.gov/construction/nrc/pdf/newresconst_201110.pdf) | 2011-11-17 | — | — | 430 | 434 | ea2593a9c3c4e958db84fd6b02cd3e37ac1a612bb54d19088b2e4d9022732ba7 |
| [201111](https://www.census.gov/construction/nrc/pdf/newresconst_201111.pdf) | 2011-12-20 | — | — | 447 | 454 | ad69039f6fe3005ab62b3c1709d87ed7eade441a20fb6a91429274dd0ed07b55 |
