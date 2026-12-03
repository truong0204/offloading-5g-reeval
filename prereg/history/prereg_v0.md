# H24 · Pre-registration (v0, 2026-11-21)

Trạng thái: **v0 — khoá phần G3 và phần P (pilot)**. Phần M (thực nghiệm đầy đủ T6) là **bản nháp**; phải được sửa thành v1 và commit (hash ghi vào `STATUS.md`) **trước** khi chạy bất kỳ thứ gì của T6 trên nhóm test.
Commit chứa file này phải có trước mọi lần chạy trên đoạn/nhóm test. Hash: xem `STATUS.md`.

## G3 — Ngưỡng tái lập (khoá)

- Chỉ số tái lập là **chỉ số chính mà bài gốc báo cáo**, trên **setting gốc**, bằng **code gốc** (không sửa file nguồn; chỉ runner, xem `04_code/third_party/PATCHES.md`), 10 seed.
- **Ngưỡng: lệch tương đối ≤ 10 %** giữa trung bình 10 seed và con số trong bài. Nếu bài chỉ cho một cận ("over 99.5 %"), điều kiện là trung bình tái lập thoả cận đó trong phạm vi 10 % của khoảng cách tới giá trị lý tưởng.
- Nếu bài chỉ cho kết quả **định tính / qua hình**, các tiêu chí định lượng sau thay thế, công bố trước:
  - LyDROO (Fig. 5, λ=3 Mbps, γ=0,08 W, 10 000 frame): (i) công suất TB mỗi WD trong 2 500 frame cuối ≤ 0,08 × 1,10 W; (ii) tốc độ xử lý TB mỗi WD trong 2 500 frame cuối trong ±10 % của λ; (iii) độ dốc hồi quy tuyến tính của hàng đợi TB trong 2 500 frame cuối < 1 % λ mỗi frame (0,03 Mb/frame).
- Chính sách không đạt, hoặc không chạy được / không có con số gốc để so → **ra khỏi bảng chính**, vào phụ lục kèm lý do.

## P — Pilot T4 (khoá)

**Mục đích:** cổng G2 (có hiệu ứng đáng viết không). Kết quả pilot **không** được dùng để chọn thiết kế/siêu tham số cho T6 ngoài quyết định G2.

**Dữ liệu:** SIGCOMM21 MN-Wild UL (TCP backlogged), loader `h24.traces` (khoảng trống ≤ 5 s giữ bậc thang).
- Nhóm GV = Verizon DEFAULT, 2021-01-20: run 197, 199. Nhóm GT = T-Mobile SA, 2021-01-24: run 20078, 20079.
- **4 run này bị "đốt" (burned)**: trong T6, mọi kết quả trên nhóm test phải báo cả hai bản: (a) đủ 6 phiên, (b) bỏ 2 phiên Verizon-2021-01-20 và T-Mobile-SA-2021-01-24. Bản (b) là bản chính.
- Trước commit này, chỉ 400 frame đầu của run 197 và 20079 (thuộc vùng huấn luyện same-trace) đã được dùng để smoke-test; không frame nào của đoạn test (≥ 0,6 T) đã được chạy.

**Mô hình hệ thống:** LyDROO gốc (Bi et al. 2021), chỉ thay quá trình kênh, xem `04_code/src/h24/lyenv.py`:
- R_i(t) = R̄_i · r(t + o_i) / 50 Mbps; s_i = 2^{R_i v_u / W} − 1; h_i = s_i N0 / P_max; SNR sàn 1e−3; o_i = i·⌊T/N⌋ (dịch vòng).
- Nhân quả: mọi chính sách lập kế hoạch với ĥ(t) = h(t−1); bit thực tế dùng h(t) với công suất/thời lượng đã lập.
- Lý do chọn DRL = LyDROO thay vì DROO: DROO gốc (WPMEC) không có hàng đợi, nên không có latency/năng lượng mỗi task. Actor của LyDROO chính là DROO (MemoryDNN + quantization + critic).

**Giao thức:** với mỗi trace test B (4 trace), **đoạn test cố định** = frame [0,6T, T) của B.
- ST: huấn luyện trên [0, 0,5T) của B (đệm [0,5T, 0,6T) ≥ cửa sổ trạng thái 1 frame).
- LTO: huấn luyện trên cả 2 trace của nhóm còn lại.
- DRL: học online 10 000 frame (lặp dữ liệu huấn luyện), rồi **đóng băng** khi test. H2: V=20. H3: V ∈ {5,10,20,40,80} chọn trên dữ liệu huấn luyện (min p95 với công suất TB ≤ 0,084 W).
- Seed: 10 (khởi tạo actor + arrivals huấn luyện). Arrivals test của seed k dùng chung cho mọi chính sách và cả hai giao thức (common random numbers).

**Chỉ số:** p95 trễ mỗi lô dữ liệu đến (FIFO lỏng trên hàng đợi từng WD; "task" = lô đến trong một frame của một WD; lô chưa xong ở cuối đoạn test nhận trễ kiểm duyệt T − t), năng lượng mỗi Mbit xử lý.
Δp95_rel = (p95_LTO − p95_ST) / p95_ST, ghép cặp theo (trace, seed). CI 95 %: bootstrap phân tầng (trace rồi seed trong trace), 10 000 lần.

**Luật G2 (khoá):** DỪNG nếu, với **cả 3** chính sách, |Δp95_rel| < 5 % **và** CI 95 % chứa 0. Ghi chú công bố trước: H2 không học nên Δ ≡ 0 theo cấu trúc; điều kiện G2 thực chất do DRL và H3 quyết định.

## M — Thực nghiệm đầy đủ T6 (BẢN NHÁP, chưa khoá)

- Chính sách: P1 DROO, P2 LyDROO, P3 MRLCO, P4 DEAT (nếu qua G3); H1 EWMA, H2, H3, H4 (luôn local / luôn offload); O oracle DP.
- Giao thức: ST, leave-session-out (6 phiên; bản chính bỏ 2 phiên pilot), leave-config-out (3 cấu hình), domain randomization (huấn luyện trên mọi nhóm trừ nhóm test).
- 10 seed DRL; ≥ 5 seed cho arrivals.
- R1: Kendall τ giữa xếp hạng ST và LTO, CI bootstrap phân tầng. R2: oracle gap theo trace; chỉ số dự báo trước triển khai, Spearman ρ có CI (G4).
- So sánh cặp: Holm.
- Việc phải chốt ở v1: hằng số R_REF, cách gán trace cho N WD, chế độ test (đóng băng vs học online như giao thức gốc của DROO), định nghĩa task cho từng mô hình hệ thống.
