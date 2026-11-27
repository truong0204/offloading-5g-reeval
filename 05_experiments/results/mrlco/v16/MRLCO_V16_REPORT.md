# MRLCO trên trace UL đo được (prereg v1.6, S1b-M)

Seed có kết quả: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]; thiếu: không.
Kiểm baseline điều kiện const (greedy = 802,46 ở mọi lượt): True.

## Bảng 2x2: Δ = (MRLCO vòng 20 − greedy) / greedy, CI 95 % bootstrap phân tầng env → khối → seed

| Train \ Test | n | Δ | CI 95 % | latency MRLCO (ms) | greedy (ms) |
|---|---|---|---|---|---|
| const → const | 10 | -13.9 % | [-17.2 %, -9.4 %] | 690.7 | 802.5 |
| const → tr | 120 | -3.7 % | [-14.4 %, +17.4 %] | 826.7 | 831.0 |
| const → raw | 120 | +99.6 % | [+64.9 %, +130.0 %] | 353.6 | 189.5 |
| trace → const | 10 | -12.5 % | [-17.3 %, -4.8 %] | 702.5 | 802.5 |
| trace → tr | 120 | -9.3 % | [-13.8 %, -1.7 %] | 763.5 | 831.0 |
| trace → raw | 120 | +2.0 % | [-6.3 %, +9.9 %] | 187.6 | 189.5 |

test: const = 7 Mbps hằng (G3); tr = trace đã chuẩn hoá (median train → 7 Mbps); raw = trace Mbps gốc.

## Kiểm định

| Họ | Test | n | ước lượng | CI 95 % | p | p Holm |
|---|---|---|---|---|---|---|
| primary | M1 | 120 | -3.7 % | [-14.3 %, +17.6 %] | 0.5962 | 0.8656 |
| primary | M2 | 120 | +10.2 % | [-0.5 %, +31.4 %] | 0.0776 | 0.2328 |
| primary | M3 | 120 | -5.6 % | [-19.6 %, +1.4 %] | 0.4328 | 0.8656 |
| secondary | S_M1_raw | 120 | +99.6 % | [+65.2 %, +129.2 %] | 0.0000 | 0.0000 |
| secondary | S_M2_raw | 120 | +113.5 % | [+78.5 %, +143.4 %] | 0.0000 | 0.0000 |
| secondary | S_M3_raw | 120 | -97.6 % | [-122.2 %, -70.4 %] | 0.0000 | 0.0000 |
| secondary | S_M1_itr0 | 120 | +1.7 % | [-11.9 %, +31.1 %] | 0.9942 | 1.0000 |
| secondary | S_M3_itr0 | 120 | -7.6 % | [-28.8 %, +2.1 %] | 0.5344 | 1.0000 |
| secondary | S_trace_on_const | 10 | +1.5 % | [-0.7 %, +4.8 %] | 0.4044 | 1.0000 |
| secondary | S_const_vs_remote_tr | 120 | -35.7 % | [-42.4 %, -30.1 %] | 0.0000 | 0.0000 |

## Theo môi trường (trung bình)

| model | kind | env | delta | L20 | greedy | remote | local |
|---|---|---|---|---|---|---|---|
| const | raw | E1_Verizon_walk | 0.693 | 376.713 | 248.388 | 247.208 | 1478.057 |
| const | raw | E3_TMoNSA_walk | 1.029 | 344.063 | 169.836 | 167.308 | 1478.057 |
| const | raw | E4_private_static | 1.265 | 340.050 | 150.127 | 160.224 | 1478.057 |
| const | tr | E1_Verizon_walk | 0.139 | 1120.244 | 939.495 | 2093.406 | 1478.057 |
| const | tr | E3_TMoNSA_walk | -0.107 | 725.768 | 812.616 | 1120.710 | 1478.057 |
| const | tr | E4_private_static | -0.144 | 634.068 | 741.007 | 903.967 | 1478.057 |
| trace | raw | E1_Verizon_walk | -0.056 | 225.187 | 248.388 | 247.208 | 1478.057 |
| trace | raw | E3_TMoNSA_walk | 0.014 | 172.038 | 169.836 | 167.308 | 1478.057 |
| trace | raw | E4_private_static | 0.102 | 165.449 | 150.127 | 160.224 | 1478.057 |
| trace | tr | E1_Verizon_walk | -0.034 | 925.885 | 939.495 | 2093.406 | 1478.057 |
| trace | tr | E3_TMoNSA_walk | -0.115 | 719.545 | 812.616 | 1120.710 | 1478.057 |
| trace | tr | E4_private_static | -0.130 | 644.988 | 741.007 | 903.967 | 1478.057 |

## Tái lập G3 (model const, kênh const, seed 0–2)

| seed | L20 | greedy | remote | local | G3_L20 | diff |
|---|---|---|---|---|---|---|
| 0.0 | 661.3 | 802.5 | 1052.0 | 1478.1 | 661.3 | -0.0 |
| 1.0 | 653.1 | 802.5 | 1052.0 | 1478.1 | 653.1 | 0.0 |
| 2.0 | 698.6 | 802.5 | 1052.0 | 1478.1 | 699.6 | -1.0 |
