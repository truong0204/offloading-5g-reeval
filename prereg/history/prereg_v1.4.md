# H24 · Pre-registration (v1, 2026-11-21)

Trạng thái: **v1** — v0 (commit 9df1618) khoá G3 và pilot P; **v1 khoá pha A và pha D của T6** (mục M). Pha B (DROO trên mô hình WPMEC gốc) và pha C (MRLCO trên Kaggle/Colab) sẽ được khoá bằng bản sửa đổi riêng trước khi chạy.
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

## M — Thực nghiệm đầy đủ T6 (v1, KHOÁ cho pha A và D)

Quyết định nền: `00_plan/DECISIONS_S1.md` (Q1–Q4), Q5 = có (MRLCO trên Kaggle/Colab), Q6 = (c).
Code: `05_experiments/t6.py` (pha A), `04_code/src/h24/{lyenv,relax,oracle}.py`. Mọi hằng số dưới đây là giá trị trong code tại commit khoá.

### Dữ liệu và đơn vị test
- UL backlogged: SIGCOMM21 MN-Wild + TARGET-X/WZL. Đơn vị test = đoạn trace ≥ 250 s → **33 trace** trong 4 môi trường:
  E1 Verizon-đi bộ (12), E2 T-Mobile SA-đi bộ (6), E3 T-Mobile NSA+LTE-đi bộ (5), E4 private-tĩnh (10).
- **Tập chính = 23 trace** không thuộc 2 phiên bị đốt (Verizon 2021-01-20; T-Mobile SA 2021-01-24). Hệ quả: E2 không có trace test trong tập chính (chỉ làm nguồn huấn luyện). Tập đủ 33 trace báo như kiểm tra độ vững.
- Đoạn test của mỗi trace cố định: frame [0,6T, T). Không chuẩn hoá theo thống kê nào; ánh xạ kênh R_REF = 50 Mbps cố định.

### Giao thức (tập huấn luyện → các trace test được đánh giá)
- **ST**: [0, 0,5T) của chính trace → trace đó.
- **LEO (leave-environment-out, chính)**: toàn bộ trace của **một** môi trường nguồn e → mọi trace test thuộc môi trường ≠ e. Giá trị LEO của một trace test = trung bình qua các môi trường nguồn ≠ môi trường của nó.
- **DR**: ghép các khúc 100 s của mọi trace thuộc môi trường ≠ e, thứ tự xáo cố định (seed 0) → các trace test của e.
- DRL: luồng huấn luyện = tập huấn luyện lặp/cắt đúng 10 000 frame; test **đóng băng**.
- H1/H3 tinh chỉnh và chọn "heuristic tốt nhất" trên **2 000 frame đầu của tập huấn luyện** (hoặc toàn bộ nếu ngắn hơn), arrivals seed 10 000, không phụ thuộc seed DRL:
  H1 α ∈ {0,2; 0,5; 0,8} (EWMA trên miền tốc độ), H3 V ∈ {5, 10, 20, 40, 80}; tiêu chí: p95 nhỏ nhất với công suất TB ≤ 0,084 W.
  Heuristic tốt nhất = argmin p95 trên dữ liệu huấn luyện trong {H1(α*), H2, H3(V*), H4a, H4b}, ưu tiên các ứng viên đạt trần công suất.

### Chính sách
DRL = LyDROO (actor DROO; MemoryDNN gốc, OPN, K thích nghi), H1 EWMA-DPP (V=20), H2 persistence-DPP (V=20), H3 persistence-DPP (V*), H4a luôn local, H4b luôn offload. Tất cả dùng bộ cấp phát `Algo1_NUM` gốc.

### CSI
- Chính: **causal**, ĥ(t) dự báo từ H[0..t] (persistence hoặc EWMA).
- Độ nhạy: **genie** (thấy h(t)), chỉ cho LEO, mọi chính sách (DRL huấn luyện cũng dưới genie). Không vào họ kiểm định.

### Seed và chỉ số
10 seed (khởi tạo actor + arrivals huấn luyện = seed; arrivals test = seed 90 000 + k, chung cho mọi chính sách/giao thức).
Chỉ số mỗi (trace, seed, chính sách, giao thức): p95 trễ mỗi lô (FIFO, kiểm duyệt cuối đoạn), tổng backlog Σ Q, năng lượng/Mbit, công suất TB, tỉ lệ lô chưa phục vụ, tỉ số năng lượng WD lớn nhất / ngân sách.

### Điểm cuối và thống kê (trên tập chính)
- **E1**: xếp hạng 6 chính sách theo p95 trung bình (trace × seed); Kendall τ_b giữa ST và LEO, và giữa ST và DR. CI 95 % bootstrap phân tầng (môi trường → trace → seed), 2 000 lần. Báo cáo, không kiểm định.
- **E2**: Δ = (p95_DRL − p95_best)/p95_best ghép cặp theo (trace, seed), best chọn trên dữ liệu huấn luyện của cùng giao thức. Trung bình, CI 95 % bootstrap phân tầng 10 000 lần, p hai phía bootstrap. **Họ Holm: {E2-ST, E2-LEO, E2-DR}**, α = 0,05. Phụ (ngoài họ): E2 tách động (E1, E3) vs tĩnh (E4).
- **R2 oracle gap (N = 10)**: (Σ Q_policy − LB)/Σ Q_policy với LB = cận dưới LP (`relax.lower_bound`, K = 24, b_max = 1e4, ngân sách = 1,05 · 0,08 W · T mỗi WD). Chỉ báo cho các lượt có tỉ số năng lượng ≤ 1,05 (lượt vượt được đếm và báo riêng). Ghi rõ: **cận dưới, không phải oracle chính xác**.

### Pha D — oracle chính xác cho mô hình 1 WD (Q6 phần a)
- 23 trace tập chính × seed 0–4. WD 0 (d = 120 m) của ánh xạ kênh trên đoạn test; arrivals = cột 0 của lượt rút arrivals test.
- Lưới: Δ = 1 Mbit, ε = 0,04 J; local f ∈ {0, 100, 200, 300} MHz; offload p ∈ {0,025; 0,05; 0,1} W; E_max = ⌊0,08 T / ε⌋.
- J* = DP chính xác (`oracle.solve`). Chính sách online trên **cùng mô hình rời rạc**: DPP-1WD causal (ĥ = h(t−1); mỗi frame chọn hành động cực đại (Q + 1,5V)·b̂ − Y·ĝ, Y là hàng đợi năng lượng ảo; không cho phép hành động vượt ngân sách còn lại), V chọn trên vùng ST-train của cùng trace; DPP-1WD genie; H4a, H4b. Báo (J − J*)/J*, trung vị qua trace, CI bootstrap.
- Ghi chú: với N = 1, DROO/LyDROO chỉ còn so 2 mode bằng critic, trùng với DPP-1WD, nên pha D **không** đo riêng DRL.

### Không được thay đổi sau khi khoá
Tập trace, đoạn test, lưới siêu tham số, seed, chỉ số, họ kiểm định. Mọi thay đổi → bản sửa đổi có ngày, commit trước khi chạy lại, và báo cả hai kết quả.

## Sửa đổi v1.1 (2026-11-21) — pha D, trước mọi lần chạy pha D trên đoạn test

Lý do: chạy thử khô **chỉ trên vùng ST-train** (không chạm đoạn test) cho thấy pha D như khoá ở v1 bị suy biến: một WD với λ = 3 Mbps có toàn bộ thời gian phát (tốc độ offload 10–40 Mbps ≫ tải), nên kênh không bao giờ ràng buộc. J* trùng nhau giữa các trace (356 ở cả TARGET-X và SIGCOMM21), và "luôn offload" đạt đúng tối ưu.
Thay đổi:
1. Thời gian phát của WD bị giới hạn **τ ≤ 1/N = 0,1 s mỗi frame** (phần chia công bằng của nó trong khung TDMA N = 10 của LyDROO). λ, P_max, γ, f_max giữ nguyên.
2. Rời rạc hoá arrivals bằng **làm tròn tích luỹ** (a_t = ⌊ΣA/Δ⌋ − ⌊ΣA_{<t}/Δ⌋), bảo toàn tổng dữ liệu (sai lệch < 1 đơn vị). v1 không nêu cách làm tròn.
Phần còn lại của pha D giữ nguyên v1. Pha A không bị ảnh hưởng.

## Sửa đổi v1.2 (2026-11-21) — pha C: G3 cho MRLCO (trước khi có bất kỳ kết quả MRLCO nào)

- Chạy trên Kaggle/Colab (Q5) bằng `04_code/repro/mrlco/H24_MRLCO_G3.ipynb` + `run_mrlco.py`: Python 3.7, TF 1.15.5 (code dùng `tf.contrib.seq2seq`, không chạy được trên TF 2). Setting gốc của repo: `meta_trainer.py` (n_itr = 2000, meta batch 10), rồi `meta_evaluator.py` (21 vòng tinh chỉnh trên `offload_random20_12`, 7 Mbps).
- Bài gốc chỉ báo số trên hình (Fig. 6–8) và nhận định định tính (Sec. 5: "Overall, the Greedy algorithm has the highest latency, while the MRLCO obtains the lowest latency"). Không có bảng số để so ±10 %, nên **tiêu chí G3 thay thế** cho MRLCO:
  (i) latency TB của MRLCO ở vòng tinh chỉnh cuối < latency greedy do chính evaluator in ra;
  (ii) < all-local và < all-remote;
  (iii) điều kiện (i)–(ii) đúng với trung bình qua seed **và** đúng ở ≥ 2/3 seed.
  Báo thêm mức giảm so với greedy (%) để đặt cạnh "up to 25%" của abstract, nhưng **không** dùng làm điều kiện.
- Seed: **3** (0, 1, 2) cho G3, do chi phí chưa biết. Bước timing 5 meta-iteration chạy trước; nếu chi phí cho phép, phần trace-driven (v1.3, chưa viết) sẽ dùng 10 seed như luật 6.
- Thiết kế trace-driven của MRLCO (thay `bandwidth_up` hằng bằng trace) **chỉ** được viết và khoá ở v1.3 **sau khi** G3 của MRLCO qua.

## Sửa đổi v1.3 (2026-11-21) — pha B: DROO trên mô hình WPMEC gốc (trước mọi lần chạy pha B trên đoạn test)

- Lý do: luật 4 (giữ mô hình hệ thống của từng bài). DROO gốc không có hàng đợi; chỉ số gốc là computation rate chuẩn hoá Q̂. Code: `04_code/src/h24/wpmec.py`, `05_experiments/phase_b.py`.
- Kênh: h_i(t) = h̄_i · r(t + o_i) / 50 Mbps, h̄_i = trung bình cột i của `data_10.mat` gốc; sàn 1e−3·h̄_i; o_i = i·⌊T/N⌋. (Giả định: độ lợi công suất tỉ lệ thuận với tốc độ đo; ghi trong Limitations.)
- Chỉ số: Q̂(t) = Q(m_t, h(t)) / max_m Q(m, h(t)), mẫu số = vét cạn 2¹⁰ mode với kênh thật (tối ưu hindsight theo từng frame). Causal: quyết định với h(t−1); genie: với h(t).
- Tập test: **chỉ tập chính** (23 trace). Tập huấn luyện như pha A (ST 23, LEO 4, DR 3). DROO: 10 seed, 10 000 frame, đóng băng khi test, các tham số khác như `mainPyTorch.py`. Genie: chỉ LEO.
- Chính sách so sánh (tất định, không cần seed): CD (coordinate descent trên `bisection` gốc, chính benchmark DROO dùng), luôn local, luôn offload.
- **E1-B:** xếp hạng {DROO, CD, all-local, all-offload} theo Q̂ trung bình; Kendall τ_b ST vs LEO, ST vs DR; CI bootstrap phân tầng 2 000 lần.
- **E2-B:** ΔQ̂ = Q̂_DROO − Q̂_CD (hiệu tuyệt đối) ghép cặp theo (trace, seed); CI bootstrap phân tầng 10 000 lần; **họ Holm riêng của pha B** {ST, LEO, DR}.
- Không đổi gì của pha A, C, D.

## Sửa đổi v1.2a (2026-11-21) — pha C: chia huấn luyện MRLCO thành 2 phiên (trước mọi lần chạy đủ của MRLCO)

- Lý do: đo trên Kaggle CPU được 28,5 s/meta-iteration → 2 000 vòng gốc ≈ 16 h, vượt giới hạn phiên 12 h (`05_experiments/results/mrlco/TIMING.md`). Người dùng chọn phương án "chia 2 phiên, lưu đủ trạng thái" (2026-11-21).
- Phiên 1: vòng 0–999, rồi lưu **toàn bộ** biến TF (gồm trạng thái Adam) bằng `tf.compat.v1.train.Saver` và trạng thái RNG của python/numpy. Phiên 2: nạp lại ngay sau bước khởi tạo biến gốc, chạy vòng 1 000–1 999 (start_itr = 1000, n_itr = 2000), rồi chạy evaluator gốc.
- Sai khác duy nhất so với một lượt liền mạch: dòng ngẫu nhiên phía op của TF khởi động lại ở phiên 2. Tiêu chí G3 (v1.2) và số seed (3) giữ nguyên.
- Trước khi chạy đủ: một smoke test 2 + 2 vòng (cùng cơ chế) trên Kaggle để xác nhận lưu/nạp và evaluator chạy được; kết quả smoke không dùng cho G3.

## Sửa đổi v1.4 (2026-11-21) — pha A2: so sánh cân bằng ngân sách critic (trước mọi lần chạy pha A2)

Động cơ: phân tích **thăm dò** sau pha A (`results/t6/T6_PHASE_A_REPORT.md`, 9 lượt) gợi ý actor LyDROO đã huấn luyện ≈ chưa huấn luyện, và DRL gọi critic 20 lần/frame so với ≈ 30 của coordinate descent. Pha A2 kiểm định điều đó một cách xác nhận. Người dùng đồng ý chạy (2026-11-21). Code: `05_experiments/phase_a2.py`; chính sách mới trong `h24/lyenv.py` (`cd_budget`, `random_search`, `fixed_K`), có unit test kiểm số lần gọi critic đúng bằng ngân sách.

- **Dữ liệu:** 23 trace tập chính × 10 seed; giao thức **ST** (DRL huấn luyện trên nửa đầu của chính trace — trường hợp thuận lợi nhất cho DRL). Lưu ý: 9 lượt thăm dò trước đó (3 trace × 3 seed) nằm trong tập này; kết quả xác nhận được báo cả có và không có 3 trace đó.
- **Ngân sách critic B ∈ {2, 4, 10, 20}** lần gọi `Algo1_NUM` mỗi frame; V = 20; causal CSI; arrivals test seed 90 000 + k chung cho mọi chính sách.
  - DRL-trained: actor sau 10 000 frame huấn luyện (K thích nghi như gốc khi huấn luyện), test với K cố định = B/2 (OPN trả 2K ứng viên).
  - DRL-untrained: **cùng khởi tạo** `new_actor(seed)`, không huấn luyện, K = B/2.
  - Random: tốt nhất trong B mode ngẫu nhiên đều (rng seed 70 000 + 100k + B).
  - CD-budget: coordinate descent (cùng thứ tự lật như H2) dừng sau đúng B lần gọi.
  - Tham chiếu: H2 đầy đủ (≈ 30 lần gọi/frame).
- **Kiểm định (họ Holm, 8 phép):** với mỗi B,
  - actor_B: Δ = (p95_trained − p95_untrained)/p95_untrained (Δ < 0: huấn luyện có ích);
  - search_B: Δ = (p95_trained − p95_CD-budget)/p95_CD-budget (Δ < 0: DRL thắng CD cùng ngân sách).
  Trung bình qua trace của trung bình qua seed; CI 95 % bootstrap phân tầng (môi trường → trace → seed) 10 000 lần; p hai phía bootstrap; Holm trên 8 phép.
- **Điểm cuối chính:** actor_B20 và search_B20 (ngân sách mà LyDROO thực dùng ở pha A). Các B khác là thứ cấp nhưng nằm trong họ Holm.
- Diễn giải được đăng ký trước: nếu actor_B20 không khác 0 (CI chứa 0) và search_B20 > 0 có ý nghĩa, kết luận là "trên trace đo thật, actor đã học của LyDROO không cải thiện so với khởi tạo ngẫu nhiên ở cùng ngân sách critic, và thua tìm kiếm có cấu trúc"; nếu actor_B20 < 0 có ý nghĩa thì giả thuyết thăm dò bị bác bỏ.
