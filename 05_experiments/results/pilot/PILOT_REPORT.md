# Pilot T4: kết quả (prereg v0, commit 9df1618)

Dữ liệu: SIGCOMM21 MN-Wild UL, 4 trace (run 197, 199 | 20078, 20079), tổng 1,18 h; đoạn test cố định = 40 % cuối mỗi trace (≈ 0,47 h, 4 × ~420 frame).
Seed: 10 (DRL) · arrivals test dùng chung giữa các chính sách. CI 95 %: bootstrap phân tầng (trace → seed), 10 000 lần.
Trung bình p95 qua (trace, seed). Mô hình: LyDROO, kênh từ trace, nhân quả ĥ(t)=h(t−1). Thời gian mỗi job: trung vị 6,3 phút.

## Bảng chính (đã đăng ký trước)

| Chính sách | p95 trễ ST (s) | p95 trễ LTO (s) | Δp95 tương đối [CI] | Năng lượng ST (J/Mbit) | Năng lượng LTO (J/Mbit) | Δ năng lượng [CI] |
|---|---|---|---|---|---|---|
| DRL (LyDROO) | 69,6 [43,2; 90,8] | 71,7 [45,6; 94,1] | **+3,3 %** [+0,5; +5,8] | 0,0297 | 0,0302 | +1,4 % [−0,3; +3,1] |
| H2 (greedy-DPP, V=20) | 55,3 [31,3; 74,6] | 55,3 [31,3; 74,6] | 0 (theo cấu trúc) | 0,0291 | 0,0291 | 0 |
| H3 (Lyapunov, V chọn trên train) | 53,8 [29,6; 74,2] | 53,5 [29,3; 73,6] | −0,4 % [−1,8; +1,3] | 0,0288 | 0,0287 | −0,3 % [−0,8; +0,1] |

**Luật G2 (prereg):** DỪNG nếu cả 3 chính sách có |Δp95| < 5 % và CI chứa 0.
DRL: |Δ| = 3,3 % < 5 % nhưng CI [0,5 %; 5,8 %] **không** chứa 0 → điều kiện DỪNG không thoả → **G2 PASS theo đúng chữ**.
Về thực chất: hiệu ứng của DRL **nhỏ hơn ngưỡng 5 %** và chỉ dựa trên 4 trace; H3 không có hiệu ứng.

## Phân tích thăm dò (NGOÀI prereg, không dùng để ra quyết định G2)

| So sánh p95 (ghép cặp trace × seed) | ST | LTO |
|---|---|---|
| DRL so với H2 | +32 % [+21; +51], DRL kém hơn ở 40/40 | +37 % [+25; +57], 40/40 |
| DRL so với H3 | +39 % [+22; +66], 40/40 | +44 % [+28; +73], 40/40 |

Xếp hạng H3 < H2 < DRL giống hệt nhau ở cả hai giao thức (không đảo xếp hạng; τ = 1 trên 3 chính sách).
10,7 % lô dữ liệu chưa được phục vụ hết trước cuối đoạn test (tối đa 22 %). p95 của các lô đó là cận dưới bị kiểm duyệt, nên hệ thống đang gần ngưỡng mất ổn định trên trace T-Mobile SA.

File: `runs.csv`, `paired.csv`, `summary.csv`, `exploratory_drl_vs_heuristics.csv`, `meta.json`.
