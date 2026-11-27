# S1e · Tiêu chí ghi trước cho bước 2 của `DECISIONS_S2d.md` (trước khi tính)

**Ngày:** 25-11-2026. Commit file này **trước** khi chạy `05_experiments/s1e_diag.py`. Không phần nào ở đây đọc đoạn test bằng mô phỏng mới. Riêng D-d3 đọc chuỗi tốc độ của đoạn test, nhưng chỉ để đếm độ dài đoạn và chỉ ghép với Δ đã có của S1b-6. Mọi kết quả của file này là **mô tả / thăm dò**, trừ hai cổng A và B, vốn chỉ quyết định có chạy v1.9 hay không.

## M1. Xáo trộn và lệch phân phối train–test

- **Trả lời từ mã:** `s1b.shuffle_perms` (S1b-6, L = 1) và `s1d.block_perms` (L3, L ∈ {5, 20}) trả về **hai hoán vị độc lập**, một cho nửa huấn luyện (`rate[:0.5T]`) và một cho đoạn test (`rate[0.6T:]`). Áp dụng trong `s1b.job_s6` và `s1d.job_l3` là `x, seg = x[px], seg[ps]`. Tức là xáo **trong từng đoạn**, sau khi cắt.
- **Kiểm bằng số:** với mỗi trace tầng động và mỗi L ∈ {1, 5, 20, ∞}, tính KS hai mẫu giữa phân phối biên của chuỗi huấn luyện và của đoạn test (seed 0–9). Kỳ vọng theo mã: giá trị KS giống hệt nhau ở mọi L.

## Cổng A. Ổn định hàng đợi ở N = 30, λ_i = 3 (tổng 90 Mbps)

- **Dữ liệu:** chỉ **nửa huấn luyện** của 23 trace tập chính, chuẩn hoá trung vị (`s1b.med_units`), lặp thành 10 000 frame (`t6.stream`), như luồng huấn luyện của L1.
- **Chính sách:** H2 (CD 3 vòng quét, V = 20, causal); arrivals `default_rng(seed)`, seed 0; hàng đợi rỗng lúc đầu.
- **Đại lượng:** backlog tổng Σ_i Q_i(t). r = trung bình trên frame [7 500, 10 000) chia trung bình trên [5 000, 7 500).
- **Một trace "ổn định"** khi r ≤ 1,25.
- **Cổng A đạt** khi ≥ 21/23 trace ổn định **và** trung vị r qua 23 trace ≤ 1,10.
- Báo kèm cùng đại lượng ở λ_i = 1 (thiết kế L1) và λ_i = 3 ở N = 10 để đối chiếu.

## Cổng B (M3). Actor ở N = 30, λ_i = 3 có hội tụ không

- **Huấn luyện chẩn đoán:** như L1 (ST, causal, chuẩn hoá trung vị, `new_actor(seed)`, 10 000 frame, K thích nghi, K_init = N), chỉ trên nửa huấn luyện.
- **Đơn vị:** 6 trace (2 trace đầu của mỗi môi trường E1, E3, E4 theo thứ tự `units_main`) × seed {0, 1}.
- **Ghi lại mỗi frame:** K (= số lần gọi / 2), chỉ số m của ứng viên tốt nhất trong 2K ứng viên OPN, m* = m mod K (như phương trình (28) của bài gốc); và lịch sử loss (`cost_his`).
- **Tiêu chí, mỗi lượt:**
  - (B1) loss bình nguyên: trung bình 10 % lần cập nhật cuối ≤ 1,10 × trung bình 10 % liền trước.
  - (B2) actor dẫn đúng: trong 2 000 frame huấn luyện cuối, tỉ lệ frame có m* = 0 (ứng viên đầu tiên của nhánh không nhiễu hoặc có nhiễu là tốt nhất) ≥ 0,50.
- **Cổng B đạt** khi ≥ 9/12 lượt đạt cả B1 và B2.
- **Mô tả (không thuộc cổng):**
  - quỹ đạo K và phân phối m*;
  - so với bài gốc: "a small M_t (e.g., less than 5 when N = 30) suffices" (§IV), tức K ≤ 2; lưu ý code gốc dùng `K = min(max(m*) + 2, N)`, nên K tối thiểu là 2;
  - cùng phép đo ở N = 30 λ_i = 1 (điểm của L1), N = 10 λ_i = 3, và trên kênh i.i.d. gốc (N = 10, λ_i = 3; N = 30, λ_i = 1; seed {0, 1}).
- Nếu cổng B **không** đạt: theo `DECISIONS_S2d.md` §5 bước 2, sửa huấn luyện trên nửa train / đoạn val trước (không đụng test), và báo Cowork trước khi tính tới v1.9.

## D-d3. Độ dài đoạn kênh xấu (thăm dò)

- **Ngưỡng cố định trước khi nhìn Δ:** frame "xấu" khi tốc độ < 0,5 × trung vị môi trường (`s1b.env_medians`, 60 % đầu của mọi trace trong môi trường). Đoạn xấu = chuỗi frame xấu liên tiếp tối đa.
- **Báo:**
  - với tầng động (13 trace), đoạn test, L ∈ {1, 5, 20, ∞} (hoán vị đúng như S1b-6 / L3, seed 0–9): tỉ lệ frame xấu, độ dài đoạn trung bình (có trọng số theo frame), tỉ lệ frame nằm trong đoạn ≥ 5, ≥ 10, ≥ 20 frame;
  - Spearman theo trace (n = 13): độ dài đoạn trung bình có trọng số ở L = ∞ so với Δ_∞ − Δ_1 (causal, trung bình 10 seed, từ JSON của S1b-6).
- Không có kiểm định xác nhận.

## D-d4. CD tới hội tụ (bench, chỉ thời gian và số đếm)

- Trạng thái: như `06_device/bench.py` (huấn luyện trên kênh i.i.d. gốc, không dùng trace), N ∈ {10, 20, 30}.
- So `mode_coordinate_descent(max_iter = 3)` với `max_iter = 100` (dừng khi một vòng quét không cải thiện).
- **Báo:**
  - số vòng quét tới hội tụ, số lần gọi, ms p50 / p99;
  - tỉ lệ trạng thái mà nghiệm 3 vòng khác nghiệm hội tụ;
  - chênh lệch giá trị mục tiêu tương đối.
- Không tính p95 trên đoạn test, nên không cần prereg.

## D-d1. Thước đo liên tục (mô tả, hậu nghiệm)

Từ JSON đã có của L1: backlog chuẩn hoá trung bình và độ trễ trung bình theo chính sách ở N = 30 và N = 10, in cạnh p95. Không có kiểm định.
