# Phase B: DROO on its original WPMEC model (prereg v1.3)

Main set: 23 traces; DROO 10 seeds; CD/all-local/all-offload deterministic.
Qhat = per-frame computation rate / per-frame hindsight optimum (enumeration of 2^10 modes, true channel).

## Mean Qhat

| csi | protocol | DROO | CD | all_local | all_offload |
|---|---|---|---|---|---|
| causal | DR | 0.9848 | 0.985 | 0.3357 | 0.9235 |
| causal | LEO | 0.986 | 0.985 | 0.3357 | 0.9235 |
| causal | ST | 0.9851 | 0.985 | 0.3357 | 0.9235 |
| genie | LEO | 0.9956 | 1 | 0.3357 | 0.9235 |

## E1-B

| comparison | n_traces | tau_b | ci_lo | ci_hi |
|---|---|---|---|---|
| ST vs LEO | 23 | 1 | 0.667 | 1 |
| ST vs DR | 23 | 0.667 | 0.667 | 1 |

## E2-B (dQ = Qhat_DROO − Qhat_CD; Holm over causal {ST, LEO, DR})

| protocol | csi | n_traces | n_seeds | dQ_mean | ci_lo | ci_hi | p_boot | p_holm |
|---|---|---|---|---|---|---|---|---|
| ST | causal | 23 | 10 | 0.0001 | -0.0023 | 0.0031 | 0.9368 | 1 |
| LEO | causal | 23 | 10 | 0.0009 | -0.0005 | 0.0032 | 0.2308 | 0.6924 |
| DR | causal | 23 | 10 | -0.0002 | -0.0008 | 0.0003 | 0.5218 | 1 |
| LEO | genie | 23 | 10 | -0.0044 | -0.0104 | -0.0002 | 0 | nan |

## Diễn giải (2026-11-21)

- Trên mô hình WPMEC gốc của DROO, với fading từ trace đo, **DROO ≈ CD**: Q̂ 0,985 cả hai, dưới mọi giao thức. Hiệu ΔQ̂ ∈ [−0,0002; +0,0009], CI chứa 0, Holm p ≥ 0,69. **Không có khác biệt có ý nghĩa** theo prereg v1.3.
- E1-B: τ_b = 1,0 (ST vs LEO); 0,667 (ST vs DR). Giá trị 0,667 chỉ do DROO và CD đổi chỗ khi cách nhau 0,0002, không mang ý nghĩa thực tế.
- Mất mát do CSI cũ ≈ 1,5 % Q̂ cho mọi chính sách (causal 0,985 so với genie: CD 1,000, DROO 0,996). Nhánh genie nằm ngoài họ kiểm định; ở đó DROO thấp hơn CD 0,0044 [−0,0104; −0,0002].
- Mô hình WPMEC giải mỗi frame độc lập, không có hàng đợi, nên tính động theo thời gian của trace gần như không ảnh hưởng xếp hạng. Đây là lý do kết quả pha B khác pha A: ở pha A, quyết định phải cân nhắc hàng đợi và năng lượng qua nhiều frame.
