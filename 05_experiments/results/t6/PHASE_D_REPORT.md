# Phase D: exact single-WD hindsight optimum (prereg v1 + v1.1)

Traces = 23, seeds = 5, frames per trace (median) = 133. Gap = (J_policy - J*) / J_policy, J = sum of backlog; median over traces of the per-trace mean over seeds; 95 % CI stratified bootstrap (environment -> trace -> seed), 10 000 resamples.

| scope | policy | n_traces | n_seeds | median_gap | ci_lo | ci_hi |
|---|---|---|---|---|---|---|
| all | dpp_causal | 23 | 5 | 0.307 | 0.274 | 0.431 |
| all | dpp_genie | 23 | 5 | 0.144 | 0.101 | 0.151 |
| all | all_local | 23 | 5 | 0.542 | 0.508 | 0.654 |
| all | all_offload | 23 | 5 | 0.443 | 0.314 | 0.52 |
| dynamic (E1,E3) | dpp_causal | 13 | 5 | 0.396 | 0.237 | 0.446 |
| dynamic (E1,E3) | dpp_genie | 13 | 5 | 0.123 | 0.086 | 0.149 |
| dynamic (E1,E3) | all_local | 13 | 5 | 0.545 | 0.488 | 0.685 |
| dynamic (E1,E3) | all_offload | 13 | 5 | 0.473 | 0.426 | 0.554 |
| static (E4) | dpp_causal | 10 | 5 | 0.286 | 0.261 | 0.317 |
| static (E4) | dpp_genie | 10 | 5 | 0.146 | 0.134 | 0.158 |
| static (E4) | all_local | 10 | 5 | 0.542 | 0.505 | 0.579 |
| static (E4) | all_offload | 10 | 5 | 0.315 | 0.292 | 0.345 |

## Ghi chú thăm dò (NGOÀI prereg) — độ nhạy theo lưới

Ở E4 (tĩnh, CV kênh ≈ 0,06), DPP causal vẫn cách J* 28,6 % (genie 14,6 %). Kiểm tra: năng lực offload ở P_max luôn = 2 đơn vị, nhưng ở hai mức công suất thấp, năng lực **dự báo ≠ thật ở 40–42 % số frame** (TGX r1, r5), vì τ·R ≈ 2,56 Mbit nằm sát ranh giới đơn vị Δ = 1 Mbit. Ở SIGCOMM21 (r77, r20085) tỉ lệ này là 71–77 %.
→ Phần "thua do CSI cũ" của pha D ở môi trường tĩnh **bị phóng đại bởi lượng tử hoá**. Kết luận định lượng của pha D phải kèm phân tích độ nhạy theo Δ (ví dụ Δ = 0,25 Mbit), cần một bản sửa đổi prereg trước khi chạy. Kết luận định tính "DPP causal ≫ DPP genie > 0 so với J*" chưa bị ảnh hưởng ở môi trường động.
