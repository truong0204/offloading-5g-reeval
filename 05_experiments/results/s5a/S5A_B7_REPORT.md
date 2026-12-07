# S5a B7: joint twin J (prereg v1.17)

Delta = (LyDROO frozen - H2)/H2 (%) per arm; d_order = Delta_T - Delta_J, d_dep = Delta_J - Delta_S, d = d_order + d_dep (pp). Bootstrap env -> trace -> seed, 10 000 resamples, seeds from 1000. T and S from the stored runs; J new. Holm over {d_order, d_dep} of the original condition, p95 (family v1.17).

Identity check max |d - d_order - d_dep| per (trace, seed): 5.551115123125783e-17

| cond | metric | quantity | est | lo | hi | p_boot | p_holm |
|---|---|---|---|---|---|---|---|
| orig | p95 | T | 32.88 | 24.44 | 40.11 | 0 | nan |
| orig | p95 | J | 22.57 | 15.81 | 33.11 | 0 | nan |
| orig | p95 | S | 21.78 | 16.44 | 29.58 | 0 | nan |
| orig | p95 | d_order | 10.32 | 3.568 | 16.22 | 0.0036 | 0.0072 |
| orig | p95 | d_dep | 0.7892 | -1.763 | 4.711 | 0.5872 | 0.5872 |
| orig | p95 | d | 11.1 | 5.709 | 16.93 | 0 | nan |
| orig | backlog | T | 39.33 | 30.19 | 48.66 | 0 | nan |
| orig | backlog | J | 30.28 | 23.35 | 39.09 | 0 | nan |
| orig | backlog | S | 31.29 | 24.5 | 40.71 | 0 | nan |
| orig | backlog | d_order | 9.055 | 4.285 | 13.85 | 0.0002 | nan |
| orig | backlog | d_dep | -1.008 | -3.636 | 1.087 | 0.3568 | nan |
| orig | backlog | d | 8.046 | 3.363 | 13.21 | 0.0004 | nan |
| gain | p95 | T | 23.18 | 17.27 | 28.94 | 0 | nan |
| gain | p95 | J | 24.67 | 18.1 | 31.8 | 0 | nan |
| gain | p95 | S | 24.68 | 19.1 | 30.2 | 0 | nan |
| gain | p95 | d_order | -1.493 | -4.326 | 0.66 | 0.1812 | nan |
| gain | p95 | d_dep | -0.0097 | -2.257 | 2.853 | 0.9528 | nan |
| gain | p95 | d | -1.502 | -3.404 | 0.5577 | 0.1514 | nan |
| gain | backlog | T | 36.94 | 29.79 | 44.59 | 0 | nan |
| gain | backlog | J | 37.72 | 30.62 | 45.46 | 0 | nan |
| gain | backlog | S | 37.59 | 31.44 | 43.62 | 0 | nan |
| gain | backlog | d_order | -0.7863 | -2.688 | 1.215 | 0.431 | nan |
| gain | backlog | d_dep | 0.13 | -1.941 | 2.613 | 0.8606 | nan |
| gain | backlog | d | -0.6563 | -2.989 | 1.952 | 0.7074 | nan |
| load | p95 | T | 34.04 | 28.45 | 39.06 | 0 | nan |
| load | p95 | J | 37.46 | 25.42 | 52.53 | 0 | nan |
| load | p95 | S | 35.49 | 24.25 | 46.21 | 0 | nan |
| load | p95 | d_order | -3.417 | -17.41 | 7.742 | 0.7908 | nan |
| load | p95 | d_dep | 1.968 | -3.65 | 9.055 | 0.599 | nan |
| load | p95 | d | -1.449 | -11.47 | 7.967 | 0.933 | nan |
| load | backlog | T | 29.86 | 21.36 | 36.51 | 0 | nan |
| load | backlog | J | 33.35 | 19.6 | 48.78 | 0 | nan |
| load | backlog | S | 31.12 | 19.76 | 43.38 | 0 | nan |
| load | backlog | d_order | -3.489 | -12.69 | 3.188 | 0.6258 | nan |
| load | backlog | d_dep | 2.228 | -0.7285 | 6.327 | 0.3778 | nan |
| load | backlog | d | -1.261 | -6.873 | 3.117 | 0.8312 | nan |

**Rules:** R1 (orig, p95): CI of d_dep contains 0 -> 'contributed nothing measurable'; R1 (orig, backlog): CI of d_dep contains 0 -> 'contributed nothing measurable'; R1 (gain, p95): CI of d_dep contains 0 -> 'contributed nothing measurable'; R1 (gain, backlog): CI of d_dep contains 0 -> 'contributed nothing measurable'; R1 (load, p95): CI of d_dep contains 0 -> 'contributed nothing measurable'; R1 (load, backlog): CI of d_dep contains 0 -> 'contributed nothing measurable'

## Per trace (mean over seeds, %)

| env | test | T | J | S | d_order | d_dep | cond | metric |
|---|---|---|---|---|---|---|---|---|
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15656 | 26.94 | 19.16 | 17.46 | 7.79 | 1.7 | orig | p95 |
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15657 | 53.23 | 23.87 | 23.97 | 29.37 | -0.1 | orig | p95 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r331 | 19.99 | 17.07 | 15.32 | 2.92 | 1.75 | orig | p95 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r69 | 45.03 | 23.16 | 20.55 | 21.87 | 2.61 | orig | p95 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s0 | 19.87 | 9.48 | 11.81 | 10.39 | -2.33 | orig | p95 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s1 | 12.93 | 14.4 | 17.32 | -1.47 | -2.92 | orig | p95 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s2 | 10.9 | 10.22 | 13.37 | 0.68 | -3.15 | orig | p95 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r77 | 48.04 | 25.28 | 23.16 | 22.76 | 2.12 | orig | p95 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20075 | 43.93 | 24.46 | 27.18 | 19.47 | -2.73 | orig | p95 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20076 | 38.83 | 26.44 | 24.31 | 12.4 | 2.12 | orig | p95 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20077 | 36.2 | 22.52 | 27.31 | 13.68 | -4.79 | orig | p95 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20085 | 34.3 | 36.05 | 27.43 | -1.76 | 8.62 | orig | p95 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20086 | 37.3 | 41.28 | 33.94 | -3.99 | 7.34 | orig | p95 |
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15656 | 34.6 | 28.22 | 28.53 | 6.38 | -0.3 | orig | backlog |
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15657 | 60.73 | 35.44 | 32.52 | 25.29 | 2.92 | orig | backlog |
| E1_Verizon_walk | S21MN_UL_S20UPM_r331 | 21.77 | 20.48 | 20.2 | 1.28 | 0.28 | orig | backlog |
| E1_Verizon_walk | S21MN_UL_S20UPM_r69 | 50.12 | 32.36 | 31.23 | 17.76 | 1.13 | orig | backlog |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s0 | 26.35 | 14.72 | 19.47 | 11.63 | -4.75 | orig | backlog |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s1 | 21.43 | 24.07 | 24.94 | -2.64 | -0.87 | orig | backlog |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s2 | 16.51 | 16.7 | 20.11 | -0.19 | -3.41 | orig | backlog |
| E1_Verizon_walk | S21MN_UL_S20UPM_r77 | 49.33 | 34.21 | 34.73 | 15.12 | -0.52 | orig | backlog |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20075 | 52.89 | 36 | 39.53 | 16.89 | -3.53 | orig | backlog |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20076 | 50.97 | 37.24 | 39.58 | 13.74 | -2.35 | orig | backlog |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20077 | 47 | 35.97 | 41.08 | 11.02 | -5.1 | orig | backlog |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20085 | 38.78 | 34.38 | 32.89 | 4.41 | 1.49 | orig | backlog |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20086 | 40.85 | 43.84 | 41.93 | -2.98 | 1.9 | orig | backlog |
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15656 | 20.44 | 25.22 | 25.28 | -4.78 | -0.06 | gain | p95 |
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15657 | 32.79 | 28.4 | 32.25 | 4.39 | -3.85 | gain | p95 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r331 | 15.15 | 12.81 | 17.87 | 2.34 | -5.05 | gain | p95 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r69 | 31.27 | 33.86 | 31.35 | -2.59 | 2.51 | gain | p95 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s0 | 11.52 | 10.12 | 11.19 | 1.4 | -1.07 | gain | p95 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s1 | 10.89 | 14.1 | 16.54 | -3.22 | -2.44 | gain | p95 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s2 | 11.32 | 13.9 | 9.79 | -2.58 | 4.12 | gain | p95 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r77 | 28.1 | 29.85 | 31.33 | -1.74 | -1.49 | gain | p95 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20075 | 28.04 | 30.61 | 31.56 | -2.57 | -0.95 | gain | p95 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20076 | 30.97 | 30.44 | 27.26 | 0.53 | 3.18 | gain | p95 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20077 | 25.6 | 32.43 | 27.03 | -6.82 | 5.4 | gain | p95 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20085 | 27.04 | 32.71 | 31.67 | -5.68 | 1.05 | gain | p95 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20086 | 28.16 | 26.25 | 27.72 | 1.92 | -1.48 | gain | p95 |
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15656 | 29.36 | 36.84 | 37.74 | -7.48 | -0.9 | gain | backlog |
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15657 | 44.41 | 40.24 | 43.52 | 4.17 | -3.27 | gain | backlog |
| E1_Verizon_walk | S21MN_UL_S20UPM_r331 | 29.55 | 22.82 | 27.01 | 6.72 | -4.19 | gain | backlog |
| E1_Verizon_walk | S21MN_UL_S20UPM_r69 | 45.08 | 47.45 | 45.9 | -2.37 | 1.55 | gain | backlog |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s0 | 19.35 | 22.01 | 24.06 | -2.65 | -2.06 | gain | backlog |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s1 | 27.26 | 28.46 | 28.25 | -1.2 | 0.21 | gain | backlog |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s2 | 24.81 | 26.43 | 24.51 | -1.61 | 1.92 | gain | backlog |
| E1_Verizon_walk | S21MN_UL_S20UPM_r77 | 42.28 | 44.37 | 44.72 | -2.09 | -0.35 | gain | backlog |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20075 | 46.17 | 45.55 | 43.75 | 0.62 | 1.8 | gain | backlog |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20076 | 44.75 | 45.23 | 44.68 | -0.48 | 0.55 | gain | backlog |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20077 | 43.36 | 44.93 | 41.64 | -1.57 | 3.29 | gain | backlog |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20085 | 42 | 45.46 | 43.16 | -3.46 | 2.29 | gain | backlog |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20086 | 41.79 | 40.6 | 39.75 | 1.19 | 0.85 | gain | backlog |
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15656 | 36.45 | 54.76 | 41.96 | -18.31 | 12.79 | load | p95 |
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15657 | 25.54 | 26.95 | 39.19 | -1.42 | -12.24 | load | p95 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r331 | 42.61 | 103.9 | 80.92 | -61.33 | 23.01 | load | p95 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r69 | 31.67 | 29.08 | 32.5 | 2.58 | -3.42 | load | p95 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s0 | 48.67 | 25 | 25.83 | 23.67 | -0.83 | load | p95 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s1 | 39.17 | 31.67 | 36.67 | 7.5 | -5 | load | p95 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s2 | 21.48 | 33.1 | 18.5 | -11.62 | 14.6 | load | p95 |
| E1_Verizon_walk | S21MN_UL_S20UPM_r77 | 31.67 | 39.17 | 43.33 | -7.5 | -4.17 | load | p95 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20075 | 40 | 33.33 | 33.33 | 6.67 | 0 | load | p95 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20076 | 20.33 | 23.33 | 20 | -3 | 3.33 | load | p95 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20077 | 26.67 | 20 | 16.67 | 6.67 | 3.33 | load | p95 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20085 | 37.5 | 27.5 | 30 | 10 | -2.5 | load | p95 |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20086 | 40.83 | 39.17 | 42.5 | 1.67 | -3.33 | load | p95 |
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15656 | 44.25 | 75 | 60.11 | -30.75 | 14.89 | load | backlog |
| E1_Verizon_walk | S21MN_UL_ELDERBERRY_374_r15657 | 38.88 | 40.35 | 44.57 | -1.47 | -4.23 | load | backlog |
| E1_Verizon_walk | S21MN_UL_S20UPM_r331 | 48.44 | 83.16 | 69.31 | -34.71 | 13.85 | load | backlog |
| E1_Verizon_walk | S21MN_UL_S20UPM_r69 | 27.29 | 24.53 | 26.01 | 2.76 | -1.47 | load | backlog |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s0 | 29.16 | 24.48 | 22.71 | 4.69 | 1.77 | load | backlog |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s1 | 25.11 | 25.65 | 25.06 | -0.54 | 0.59 | load | backlog |
| E1_Verizon_walk | S21MN_UL_S20UPM_r70_s2 | 28.68 | 28.37 | 24.5 | 0.3 | 3.88 | load | backlog |
| E1_Verizon_walk | S21MN_UL_S20UPM_r77 | 28.88 | 26.27 | 26.11 | 2.61 | 0.16 | load | backlog |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20075 | 22.93 | 20.57 | 21.24 | 2.36 | -0.67 | load | backlog |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20076 | 18.1 | 18.03 | 17.69 | 0.06 | 0.34 | load | backlog |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20077 | 18.33 | 16.95 | 17.44 | 1.37 | -0.49 | load | backlog |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20085 | 31.38 | 26.79 | 27.51 | 4.59 | -0.72 | load | backlog |
| E3_TMoNSA_walk | S21MN_UL_S20UPM_r20086 | 26.77 | 23.4 | 22.33 | 3.37 | 1.07 | load | backlog |
