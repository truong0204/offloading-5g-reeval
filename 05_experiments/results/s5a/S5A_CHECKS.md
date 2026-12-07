# S5a: three checks of the joint twin J (prereg v1.17)

520 (trace, seed, mapping, part) cells. Criteria: multiset identical and |corr_J - corr_T| < 1e-9 in every cell (exact properties of J); 'near zero' for corr_S and acf1_J read as |median| < 0.1 per (mapping, part, environment), with the maxima reported (a single correlation over ~105-519 frames has a sampling SD near 0.05-0.1). Correlations are computed on log h (monotone; under the rate mapping h is exponential in throughput and a few extreme values would dominate a Pearson coefficient).

| mapping | part | env | pairs | multiset_equal | corr_T_med | corr_J_med | corr_S_med | max_abs_JT | max_abs_corr_S | acf1_T_med | acf1_J_med | acf1_S_med | max_abs_acf1_J |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| linear | test | E1_Verizon_walk | 80 | True | 0.0672 | 0.0672 | 0.0094 | 0 | 0.287 | 0.2428 | -0.0017 | -0.0115 | 0.0611 |
| linear | test | E3_TMoNSA_walk | 50 | True | 0.0129 | 0.0129 | -0.0115 | 0 | 0.0798 | 0.2375 | -0.0017 | -0.0079 | 0.0388 |
| linear | train | E1_Verizon_walk | 80 | True | -0.0685 | -0.0685 | -0.0026 | 0 | 0.161 | 0.351 | -0.001 | -0.0068 | 0.0113 |
| linear | train | E3_TMoNSA_walk | 50 | True | -0.0641 | -0.0641 | -0.0123 | 0 | 0.0825 | 0.2889 | -0.0007 | -0.0134 | 0.0096 |
| median | test | E1_Verizon_walk | 80 | True | 0.1209 | 0.1209 | 0.012 | 0 | 0.1414 | 0.336 | -0.0017 | -0.0059 | 0.061 |
| median | test | E3_TMoNSA_walk | 50 | True | 0.082 | 0.082 | -0.007 | 0 | 0.1145 | 0.2911 | -0.0005 | 0.0031 | 0.0446 |
| median | train | E1_Verizon_walk | 80 | True | -0.0753 | -0.0753 | -0.0045 | 0 | 0.1624 | 0.4806 | -0.0009 | -0.0078 | 0.0125 |
| median | train | E3_TMoNSA_walk | 50 | True | -0.047 | -0.047 | -0.0001 | 0 | 0.085 | 0.2061 | -0.0007 | -0.002 | 0.01 |

Training part: all 10 001 rows of the T training matrix (prereg v1.17a).

**ALL CHECKS PASS**
