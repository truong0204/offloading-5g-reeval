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

## Sửa đổi v1.5 (2026-11-22) — S1b: trả lời phản biện S2 (`00_plan/REVIEW_S2.md`), trước mọi lần chạy S1b

Nguồn: phản biện S2 (18 câu) và prompt S1b (`00_plan/PROMPT_S1b_ClaudeCode.md`). Luật cũ giữ nguyên.
- Mọi mục dưới đây được khoá **trước** khi chạy bất kỳ lượt nào trên đoạn test, và trước mọi cửa sổ test i.i.d.
- Code: `05_experiments/s1b.py`; `06_device/`; `h24/lyenv.py` (`iid_rician_h`, `r_ref`, `s_max`, `arrivals`, `q0/y0`); `h24/oracle.py` (`solve` có phục vụ một phần, `service_capacity`).
- Chạy thử khô chỉ trên vùng huấn luyện hoặc instance tổng hợp nhỏ: `test_segment` bị thay bằng 60 frame cuối của nửa huấn luyện, và dùng 60 frame huấn luyện. Thử khô không sinh ra con số kết quả nào.
- Thứ tự chạy: S1b-1 → analyze1 (cổng) → S1b-2 (nếu cổng cho phép) → S1b-3 → S1b-4. Ước tính khoảng 13 h trên 9 tiến trình.
- Mọi bảng mới có cột "giờ test".

### S1b-1 (câu 3, 4): đối chứng trên kênh gốc, và nhánh học tiếp khi test

- **Kênh.**
  - IID: kênh gốc của LyDROO, `racian_mec(h0, 0.3)·CHFACT`, i.i.d. giữa các frame và các WD, với h0 và khoảng cách như `LyDROO.py` (`lyenv.iid_rician_h`, generator riêng).
  - TRACE: ánh xạ trace UL của pha A (R_REF = 50).
- **CSI.**
  - Bảng 2x2 chính dùng **genie**, tức kênh của frame hiện tại đã biết. Đây là giả định của bài gốc và của `LyDROO.py`.
  - Lý do không dùng causal: với fading i.i.d., h(t−1) không mang thông tin gì về fading của h(t). Chạy "causal như pha A" trên IID khiến mọi chính sách lập kế hoạch bằng một mẫu kênh độc lập, nên bảng sẽ thoái hoá. Đây là sai khác có chủ ý so với chữ "đúng pipeline pha A" trong prompt S1b.
  - Causal được báo ở các ô phụ, cho cả IID và TRACE.
- **Cửa sổ test.**
  - TRACE: đoạn test của pha A, tức 40 % cuối của 23 trace tập chính.
  - IID: 23 cửa sổ, cửa sổ k có độ dài bằng đoạn test của trace thứ k (theo thứ tự `trace_id`). Kênh của cửa sổ k lấy từ seed 40 000 + k, cố định qua các seed, giống như trace cố định qua các seed.
  - Arrivals test lấy từ seed 90 000 + seed, như pha A. Hàng đợi đầu cửa sổ rỗng, như pha A.
- **Huấn luyện.**
  - IID: 10 000 frame IID (kênh seed 30 000 + seed, arrivals rng(seed)).
  - TRACE-ST: như pha A, 10 000 frame lặp nửa đầu của chính trace.
  - TRACE-LEO: như pha A, 4 tập nguồn; kết quả theo (trace, seed) lấy trung bình qua các nguồn.
  - DRL dùng 10 seed, `new_actor(seed)`.
- **Hai nhánh DRL**, cùng một actor đã huấn luyện:
  - (a) **đóng băng**: `learn=False`, như pha A;
  - (b) **học tiếp**: `learn=True` trong lúc test, như thuật toán gốc. Mỗi cửa sổ test bắt đầu từ một bản sao của actor vừa huấn luyện. Bộ giải mã OPN dùng `np.random.seed(50 000 + seed)` trước mỗi cửa sổ.
  - K thích nghi chạy ở cả hai nhánh, như pha A.
- **Heuristic.**
  - H2 = CD-DPP V = 20.
  - H3 = CD-DPP với V* chọn trên 2 000 frame đầu của tập huấn luyện, theo đúng quy tắc `job_tune` của pha A. Với IID, tập huấn luyện là 2 000 frame IID (kênh seed 20 000, arrivals seed 10 000).
- **Chỉ số.** p95 và trễ trung bình theo lô (fluid FIFO như pha A); backlog chuẩn hoá = tổng backlog / (T_test · N), đơn vị Mbit trên WD·frame; công suất trung bình.
- **Điểm cuối chính.**
  - Δ_p95 = (DRL − H2)/H2, ghép cặp theo (cửa sổ hoặc trace, seed), trung bình qua trace của trung bình qua seed.
  - Bốn ô genie: {IID, TRACE-ST} × {đóng băng, học tiếp}.
  - CI 95 % bằng bootstrap 10 000 lần. TRACE phân tầng môi trường → trace → seed. IID phân tầng cửa sổ → seed, vì IID không có môi trường.
  - Holm trên 4 ô, p hai phía bootstrap.
  - Báo thêm Δ_mean, Δ so với H3, và hiệu Δ_TRACE − Δ_IID theo từng nhánh. Hiệu này có CI từ hai bootstrap độc lập.
- **Ô phụ (mô tả, có CI, không đưa vào Holm):** TRACE-ST causal, TRACE-LEO causal, TRACE-LEO genie, IID causal, mỗi ô cho cả hai nhánh. Kèm bảng theo từng môi trường (câu 12).
- **Kiểm tái lập.** Nhánh (a) của TRACE-ST causal phải trùng với giá trị DRL của pha A, vì cùng seed và cùng code mặc định. Nếu lệch thì báo.
- **Điều kiện dừng (từ prompt S1b).**
  - Nếu ở IID-genie, với **ít nhất một** nhánh DRL, có Δ_p95 ≥ 0,20 và cận dưới CI > 0, thì báo "khoảng cách không đặc thù cho trace thật" và **không chạy S1b-2**.
  - S1b-3, S1b-4, S1b-5 độc lập với câu hỏi này nên vẫn chạy. Đây là cách tôi hiểu phạm vi của chữ "DỪNG" trong prompt; nếu người dùng muốn dừng hết thì dừng.

### S1b-2 (câu 2): pha A2 dưới LEO và DR (chỉ chạy nếu S1b-1 không kích hoạt điều kiện dừng)

- Actor huấn luyện ở môi trường khác: LEO (4 tập nguồn) và DR (các tập DR của pha A), 10 seed, causal, 10 000 frame, như pha A.
- Test giống hệt A2:
  - B ∈ {2, 4, 10, 20}, `fixed_K = B/2`, V = 20;
  - `np.random.seed(50 000 + seed)` trước mỗi lượt; arrivals 90 000 + seed;
  - đóng băng.
- Ghép cặp theo (trace, seed, B) với DRL-trained (ST) và DRL-untrained của A2 (`results/t6/phase_a2/`). Với LEO, lấy trung bình qua các nguồn.
- **Điểm cuối chính:** G_B = (p95_LEO − p95_ST)/p95_ST ở B = 4 và B = 10. Họ Holm gồm 2 phép.
- **Thứ cấp:** G_B ở B = 2 và 20; DR ở mọi B; (p95_LEO − p95_untrained)/p95_untrained ở mọi B. Họ Holm riêng cho toàn bộ phần thứ cấp.
- CI, bootstrap và p như A2.
- **Diễn giải đăng ký trước:**
  - G_4 > 0 hoặc G_10 > 0 có ý nghĩa: có gap tổng quát hoá ở vùng mà actor có ích.
  - Cả hai CI chứa 0: không phát hiện gap, và báo cận trên của CI như mức gap lớn nhất còn tương thích với dữ liệu.

### S1b-3 (câu 6, 7, 8): sửa oracle và làm lại pha D

- **Oracle.** DP chọn cả lượng phục vụ b ∈ {0..min(q, c_u)}. Với mỗi b chỉ cần hành động rẻ nhất (bao dưới g*_t(b)).
  - Lý do chọn sửa DP thay vì cấm clip ở online: phục vụ một phần là hành động vật lý hợp lệ, như chạy local ở tần số thấp hơn hay phát ngắn hơn. Cấm nó chỉ làm yếu các chính sách online.
  - Test vét cạn có phục vụ một phần đã qua, gồm phản ví dụ của S2: J* = 3 = J_online. Cận Lagrange cũng đổi sang cho phép phục vụ một phần.
  - Bản cũ được giữ lại dưới tên `solve_full_service`, chỉ để kiểm hồi quy.
- **Lưới.**
  - λ ∈ {0,5; 1,0; 1,5; 3,0} Mbps (arrivals của WD 0 = rng(90 000 + seed).exponential(1)·λ, cùng số ngẫu nhiên cho mọi λ); Δ ∈ {1,0; 0,5; 0,25} Mbit; seed 0–4; τ ≤ 0,1 như v1.1.
  - **Lưới năng lượng ε = 0,002 J** cho mọi Δ, thay cho 0,04 J của v1.1.
  - Lý do (tự phát hiện khi chuẩn bị S1b): năng lượng được làm tròn lên mỗi frame, nên phần năng lượng bị "đánh thuế" tối đa là ε/γ ngân sách. Với ε = 0,04 J con số này là 50 % (!); với 0,002 J còn 2,5 %. Đây là một lỗi của pha D v1.1 mà S2 chưa nêu.
- **Cửa sổ.**
  - Chia đoạn test của 23 trace thành các cửa sổ 120 frame liên tiếp, không chồng nhau. Phần dư dưới 120 frame bị bỏ, trừ khi cả đoạn ngắn hơn 120 frame, khi đó cả đoạn là một cửa sổ.
  - Ngân sách E_max tính theo từng cửa sổ. Lý do chia cửa sổ: giới hạn trạng thái DP ở ε mịn hơn.
- **Chính sách.**
  - DPP causal và DPP genie, V chọn trên lưới {5, 10, 20, 40, 80} cho từng (λ, Δ). Tiêu chí là tổng J nhỏ nhất trên các cửa sổ 120 frame của nửa đầu cùng trace, arrivals seed 10 000.
  - All-local, all-offload.
  - Mọi chính sách chạy trên đúng mô hình rời rạc của oracle.
- **Ổn định.** Với mỗi cửa sổ, tính năng lực phục vụ hindsight dưới ngân sách: [C_lo, C_hi] = `service_capacity`, có cận đối ngẫu.
  - "Không ổn định được" khi tổng dữ liệu đến > C_hi: mọi chính sách đều để backlog tăng.
  - "Ổn định được" khi tổng dữ liệu đến ≤ C_lo. Giữa hai mức là "chưa xác định".
  - Một λ được gọi là ổn định nếu ≥ 80 % số cửa sổ "ổn định được".
- **Gap.** Báo **cả hai**: (J − J*)/J* và (J − J*)/J. Lấy trung vị qua trace của trung bình qua (cửa sổ, seed); CI bootstrap phân tầng như pha D. Assert J ≥ J* cho mọi lượt.
- **Quy tắc đăng ký trước.** Nếu ở mọi λ ổn định, với Δ = 0,25, gap (J − J*)/J* của DPP genie < 5 %, thì nói thẳng và đưa pha D xuống phụ lục.
- Kết quả pha D v1.1 được giữ nhưng đánh dấu **không hợp lệ** làm "khoảng cách tới tối ưu", vì hai lý do: oracle sai phạm vi (câu 6) và ε quá thô.

### S1b-4 (câu 13, 14, 15): độ nhạy

- **R_REF.** R_REF ∈ {25, 100} và "trung vị môi trường". R_REF của môi trường e là trung vị tốc độ trên **60 % đầu** của mọi trace thuộc e: đây là vùng không phải test, nên không dùng thống kê test.
  - Chạy ST causal, DRL đóng băng, H2, H3 (V* chọn lại trên 2 000 frame đầu của nửa huấn luyện với cùng ánh xạ), 10 seed, 23 trace.
  - Báo Δ_p95 (DRL − H2)/H2 và (DRL − H3)/H3 theo từng giá trị và từng môi trường.
  - Báo % frame có SNR > 1e6 theo môi trường cho mỗi ánh xạ. Đây là thống kê mô tả trên đoạn test, không dùng để chọn gì. Hiện ở R_REF = 50 con số là 0,4 % (E1), 0,2 % (E3), 0 % (E4).
  - **Chặn tràn số** (phát hiện khi chạy thử khô trên vùng huấn luyện): ở R_REF = 25, SNR lên tới khoảng 1e44, vượt float32 ở đầu vào actor, nên actor ra NaN. Mọi nhánh S1b-4 vì vậy chặn SNR ở S_CAP = 1e30. Ngưỡng này không có tác dụng ở R_REF = 50, vì SNR lớn nhất ở đó khoảng 1e22, nên nhánh 50 lấy thẳng từ S1b-1. Báo % frame test bị chặn.
- **Trạng thái đầu.** Chạy trong các job TRACE-ST causal của S1b-1.
  - "Kế thừa" nghĩa là chạy cùng chính sách (DRL đóng băng, H2, H3) qua đoạn đệm [0,5T; 0,6T) của chính trace, với arrivals seed 95 000 + seed. Đoạn này không dùng để huấn luyện hay tinh chỉnh ở ST.
  - Q và Y cuối đoạn đệm được mang sang làm trạng thái đầu cửa sổ test; arrivals test giữ nguyên. Chỉ số chỉ tính trên frame test.
  - Báo Δ_p95 kế thừa so với rỗng.
- **Giờ test** của tập chính: 1,728 h (E1 0,806 h; E3 0,592 h; E4 0,331 h). Cột này xuất hiện trong mọi bảng S1b.

### S1b-5 (câu 5): T7 đo thiết bị (chỉ chuẩn bị script)

- `06_device/bench.py` đo thời gian của một lần gọi `Algo1_NUM`, một lượt actor forward, và OPN decode (K ∈ {1, 2, 5, 10}). Đầu vào lấy từ trạng thái thật của một lượt huấn luyện, không phải đoạn test.
  - n ≥ 10 lần chạy × ≥ 1 000 lần gọi; báo p50, p99, trung bình; độ bất định mở rộng U = 2·s/√n (k = 2).
  - Ghi nvpmodel, xung nhịp, JetPack và phiên bản thư viện.
- `06_device/power_jetson.sh` lấy mẫu tegrastats (công suất VDD_IN) song song với `bench.py`, rồi trừ công suất nền đo khi máy rảnh.
- Đầu ra: với T_f ∈ {10 ms, 100 ms, 1 s}, B_max = ⌊(T_f − t_actor − t_decode)/t_call⌋, đặt cạnh đường cong A2.
- **Chỉ chạy trên Orin Nano khi người dùng báo thiết bị sẵn sàng.** Trên laptop được chạy thử để kiểm script; con số laptop được báo riêng.

### S1b-M (câu 10, 11): MRLCO trên trace, **chỉ thiết kế, chưa được phép chạy**

- **Mô hình gốc.** `bandwidth_up/dl` là hằng số của `ResourceCluster`, dùng cho mọi task của mọi DAG trong một môi trường. Quan sát của policy (chi phí truyền đã chuẩn hoá) cũng được tính từ hằng số này.
  - Fig. 8 của bài MRLCO coi mỗi tốc độ hằng (4–22 Mbps, test 5,5/8,5/11,5) là một "learning task".
  - Cho tốc độ đổi giữa các task **trong một DAG** là **sửa mô hình hệ thống** (luật 4), nên không phải phương án chính.
- **Phương án chính (giữ mô hình).** Mỗi DAG nhận một tốc độ hằng, lấy từ trace UL theo thời gian: DAG thứ j dùng tốc độ trung bình của trace trên khoảng thời gian dự kiến của nó. Đây vẫn là mô hình gốc. Khác Fig. 8 ở ba điểm:
  - (i) tốc độ lấy từ phân phối đo, không phải lưới 3 Mbps;
  - (ii) thứ tự thời gian và tương quan giữa các DAG liên tiếp được giữ;
  - (iii) có leave-environment-out theo môi trường đo.
- **Phương án phụ (sửa mô hình, ghi rõ là sửa).** Tốc độ đổi theo thời điểm bắt đầu upload của từng task.
- **Chi phí.** Khoảng 16,5 h CPU Kaggle mỗi seed theo setting gốc. Số seed và lịch chạy chờ người dùng quyết.
- Sẽ được khoá thành một prereg riêng **sau khi** người dùng xác nhận.

## Sửa đổi v1.6 (2026-11-22) — S1b-M: MRLCO trên trace UL đo được

Người dùng cho phép chạy ngày 2026-11-22 ("chạy MRLCO trên trace đi"). Mục này khoá thiết kế **trước** mọi lượt chạy MRLCO có dùng trace. Chỉ chạy **phương án chính** của S1b-M; phương án phụ (tốc độ đổi trong một DAG, tức sửa mô hình) không chạy ở v1.6.

### M-0. Điều đã kiểm trong code gốc (trước khi viết mục này)

- Trong `meta_trainer.py`, các "learning task" là **19 tập DAG** khác nhau, đều ở cùng một tốc độ 7 Mbps hằng. Thí nghiệm Fig. 8, coi tốc độ là task, không có trong repo. v1.6 giữ cấu trúc meta-training của code: vẫn 19 tập DAG, vẫn 2 000 vòng, chỉ đổi kênh.
- Tốc độ vào mô hình ở 4 chỗ: chi phí truyền, `calculate_max_min_runningcost` (chuẩn hoá reward), `prioritize_tasks` (thứ tự task) và `encode_point_sequence_with_cost` (quan sát của policy). Cả 4 chỗ đều lấy tốc độ của DAG đang xét. Như vậy policy **thấy** tốc độ của DAG, tương đương CSI genie, và greedy cũng dùng đúng tốc độ đó.
- G3 không giữ checkpoint cuối, nên cả mô hình "const" cũng phải train lại.

### M-1. Kênh

- **1 DAG ↔ 1 giây trace.** 1 s xấp xỉ latency greedy của một DAG ở 7 Mbps (0,80 s). Một tập 100 DAG ↔ một khối 100 s liên tục, nên thứ tự thời gian và tương quan giữa các DAG liên tiếp được giữ. Tốc độ là hằng trong một DAG, nên vẫn là mô hình gốc.
- **DL = UL** (mô hình gốc giả định link đối xứng 7/7; không có trace DL cùng phiên). Đây là giới hạn và sẽ được ghi.
- **Sàn tốc độ:** r ← max(r, 0,01 × median train). Trace có mẫu 0 Mbps (mất sóng): E1 có 42 mẫu trong phần train, E3 có 65.
- **Chuẩn hoá (kênh chính "tr"):** r × s với s = 7 / median(mọi giây phần train) = 7 / 70,3. Cách này giữ điểm hoạt động 7 Mbps của bài và chỉ thay động học của kênh. Hệ số tính chỉ trên phần train.
- **Kênh phụ "raw":** Mbps gốc (s = 1), chỉ dùng khi đánh giá.
- **Đơn vị dữ liệu:** các trace UL không bị "đốt" của tập chính (giống S1b). Gồm E1 (8 trace), E3 (5), E4 (10).

### M-2. Chọn khối (tất định; `04_code/repro/mrlco/make_trace_inputs.py`)

- **Train: 19 khối**, gán cho 19 tập DAG theo đúng thứ tự trong `meta_trainer.py`.
  - Ứng viên là các khối 100 s căn lề trong [0, ⌊0,5T⌋) của mỗi trace.
  - Môi trường xoay vòng E1, E3, E4 (7/6/6 khối); rút không hoàn lại với rng seed 20261122.
- **Test: 12 khối**, mỗi môi trường 4 khối, trên tập DAG test `offload_random20_12` của G3.
  - Ứng viên là các khối căn lề trong [⌈0,6T⌉, T); rút với rng seed 20261123.
  - Chỉ kernel đánh giá nhận các khối test. Kernel huấn luyện chỉ nhận khối train; script đã kiểm điều này.
- Danh sách khối nằm ở `05_experiments/results/mrlco/trace_inputs/blocks_manifest.json` (commit cùng mục này).
- Tốc độ từng giây nằm ở `rates.json`, git-ignore vì là dữ liệu dẫn xuất từ trace thô. SHA256 của nó là `eb0876d1a1dc8d31a04935e48d0def365816c4f10521c7dac13c3c73404d462f`.
- `rates.json` chỉ được gửi vào các kernel Kaggle **private**.
  - Rủi ro: license của SIGCOMM21 artifact vẫn đang chờ email.
  - Dữ liệu không được công bố lại ở đâu.

### M-3. Mô hình, seed, đánh giá

- **Hai mô hình, mỗi mô hình 10 seed (0–9):**
  - **const**: train ở 7 Mbps, y hệt G3. Seed 0–2 đồng thời là phép kiểm tái lập G3.
  - **trace**: train với 19 khối train, kênh "tr".
- **Huấn luyện:** 2 000 meta-iteration, chia 2 phiên × 1 000 như v1.2a. Không đổi siêu tham số nào.
- **Đánh giá:** mỗi mô hình × seed chạy `meta_evaluator.py` gốc (21 vòng tinh chỉnh PPO, vòng 0–20) dưới 25 điều kiện:
  - `const`: 7 Mbps, = G3;
  - `tr_b0..11`: 12 khối test, chuẩn hoá;
  - `raw_b0..11`: 12 khối test, Mbps gốc.
  - Mỗi điều kiện bắt đầu lại từ meta-policy đã train. RNG (python, numpy, TF) được seed lại bằng seed của mô hình.
- **Chỉ số:** latency trung bình trên 100 DAG ở vòng 20 (L20, như G3), và ở vòng 0 (L0, zero-shot, phụ).
  - Greedy, all-remote và all-local lấy từ chính lượt evaluator đó, trên cùng tốc độ từng DAG. Greedy là dòng `task_finish_time_batch`, như G3.
  - Δ = (L20 − greedy) / greedy.
- **Kiểm baseline:** điều kiện `const` phải cho greedy = 802,46 ở mọi lượt. Nếu sai thì DỪNG phân tích và tìm lỗi.

### M-4. Kiểm định (`05_experiments/mrlco_v16_analyze.py`)

- Bootstrap phân tầng env → khối → seed, 10 000 mẫu. Với điều kiện `const` (không có khối) thì chỉ lấy lại seed. Ước lượng là trung bình theo khối của trung bình theo seed.
- **Chính, Holm trên 3:**

  | Test | Đại lượng | Ghép cặp |
  |---|---|---|
  | M1 | Δ(const, tr) | |
  | M2 | Δ(const, tr) − Δ(const, const) | theo seed |
  | M3 | Δ(trace, tr) − Δ(const, tr), tức khoảng tổng quát hoá do lệch kênh huấn luyện | theo seed × khối |

- **Phụ, Holm trong họ:** M1–M3 với kênh raw; M1, M3 ở vòng 0; Δ(trace, const) − Δ(const, const); MRLCO so với all-remote trên tr.
- **Báo thêm:** bảng 2x2 (train const/trace × test const/tr, thêm cột raw), bảng theo môi trường, và tái lập G3 cho seed 0–2 (chênh L20 so với 661,3/653,1/699,6; chỉ báo, không kiểm định).
- **Cách đọc:**
  - M1 có CI hoàn toàn < 0 thì "lợi thế của MRLCO so với greedy còn giữ trên trace". Không dùng từ tuyệt đối.
  - M2 lượng hoá mức suy giảm khi đổi kênh. M3 lượng hoá giá trị của việc train trên trace.

### M-5. Chạy thử khô, chi phí, điều kiện dừng

- **Chạy thử khô (smoke):** 3 kernel `h24-mrlco-v16-smoke-*`, 4 vòng (2 + 2), kênh trace. Phần "test" được thay bằng khối train 0–1, và chỉ chạy 3 điều kiện đầu. Kết quả smoke không được phân tích.
- **Chi phí:** 20 lần train × khoảng 16,5 h cộng 20 lần đánh giá × khoảng 1,5 h, tức khoảng 360 h CPU Kaggle. Chạy tối đa 5 pipeline song song (`v16_pipeline.sh`), nên mất khoảng 3–5 ngày wall-clock.
- **Dừng hoặc thiếu:**
  - Kernel lỗi thì chạy lại đúng kernel đó, không đổi thiết kế.
  - Nếu đến hạn mà chưa đủ 10 seed, báo với số seed hiện có, ghi rõ là bản một phần, kiểm định giữ nguyên.
  - Mọi thay đổi thiết kế cần sửa đổi v1.7 trước khi chạy tiếp.

## Sửa đổi v1.7 (2026-11-24) — S1c: S1b-2, S1b-6, đo thời gian trên laptop (trước mọi lần chạy trên đoạn test)

Nguồn: quyết định của Cowork `00_plan/DECISIONS_S2b.md` (24-11, đọc tại `d611b47`); người dùng yêu cầu làm theo file này (24-11). Luật cũ giữ nguyên. Code: `05_experiments/s1b.py` (`run2 --v17`, `analyze2`, `run6`, `analyze6`), `06_device/bench.py` (không đổi).

### Hai ghi chú nguyên văn phải xuất hiện trong bài

- **D1.** Cổng S1b-1 đã kích hoạt ở 0,2001. S1b-2 được chạy như một **sai lệch có chủ đích so với v1.5**, theo quyết định của Cowork ngày 24-11, và sẽ được báo như vậy trong bài.
- **D2.** Số chính đổi từ R_REF = 50 sang **chuẩn hoá theo trung vị từng môi trường**. Lựa chọn này được đổi **sau khi** đã thấy kết quả S1b-4, theo hướng thận trọng hơn (+23 % thay vì +38 %). Lý do không phụ thuộc dữ liệu: không dùng hằng số tuỳ ý, và giữ đúng điểm vận hành của bài gốc. Bên cạnh số chính luôn in kết quả R_REF = 50 (giá trị đã đăng ký ở v1) và đường cong R_REF ∈ {25, 50, 100}.

### Chuẩn hoá theo trung vị (dùng chung cho S1b-2 và S1b-6)

- Như "median" của S1b-4: trung vị_e = trung vị tốc độ trên 60 % đầu của **mọi** trace thuộc môi trường e (vùng không phải test). Giá trị: E1 65,0; E2 27,3; E3 62,9; E4 84,0 Mbps.
- Mỗi trace được ánh xạ bằng trung vị của **chính môi trường của nó**, kể cả khi trace đó là nguồn huấn luyện LEO/DR. Chặn SNR ở S_CAP = 1e30 như S1b-4.
- Ghi chú: với LEO, trung vị của môi trường bị giữ lại được tính từ 60 % đầu của nó. Đây là hiệu chỉnh điểm vận hành, áp như nhau cho mọi chính sách, không dùng frame test. Nhánh R_REF = 50 không có hiệu chỉnh này nên là đối chứng.

### S1b-2 (câu 2): thiết kế như v1.5, chạy ở hai ánh xạ

- **Không đổi thiết kế so với v1.5:** B ∈ {2, 4, 10, 20}, `fixed_K = B/2`, V = 20, causal, đóng băng; `np.random.seed(50 000 + seed)` trước mỗi lượt; arrivals 90 000 + seed; actor LEO (4 tập nguồn, lấy trung bình qua nguồn) và DR, 10 seed, 10 000 frame.
- **Ánh xạ "med" (số chính).**
  - Tốc độ được nhân với 50 / trung vị_e rồi ánh xạ với R_REF = 50 và S_CAP. Cách này tương đương r_ref = trung vị_e (chênh tương đối ≤ 3e-15 trong chạy thử khô), và cho phép một luồng DR trộn nhiều môi trường.
  - Mốc tham chiếu ST (DRL-trained) và DRL-untrained được **chạy lại** ở cùng ánh xạ, đúng như job của `phase_a2.py` (230 job, chỉ hai chính sách DRL).
- **Ánh xạ "r50".** Đúng như v1.5. Mốc tham chiếu lấy từ pha A2 (`results/t6/phase_a2/`).
- **Kiểm định:** mỗi ánh xạ có họ chính {G_LEO_B4, G_LEO_B10}, Holm trên 2 phép, và một họ thứ cấp riêng như v1.5. CI và bootstrap như A2.
- Diễn giải giữ như v1.5.
- **Điều kiện 2 của D6** được xét trên họ chính của ánh xạ med: đạt khi CI 95 % của G_4 hoặc G_10 không chứa 0. Báo kèm p Holm và kết quả r50; nếu hai ánh xạ cho kết luận khác nhau thì nêu rõ.

### S1b-6 (mới): tách cấu trúc thời gian khỏi điểm vận hành

- **Thiết lập:** chuẩn hoá theo trung vị, dùng đúng code của S1b-4 (r_ref = trung vị_e, S_CAP). CSI causal và genie; giao thức ST; DRL đóng băng; tham chiếu H2 (V = 20); 23 trace tập chính × 10 seed.
- **Ba kênh cho mỗi trace:**
  - (T) trace thật.
  - (S) cùng trace, **xáo trộn thứ tự frame**.
    - Hoán vị cố định theo (trace, seed): `default_rng([60 000 + seed, crc32(trace_id)])`. Rút hoán vị của nửa huấn luyện trước, rồi đến hoán vị của đoạn test.
    - Hai đoạn được xáo riêng nên không có frame nào chuyển giữa train và test.
    - Phân phối biên giữ nguyên, tự tương quan bị xoá.
    - Huấn luyện và test đều trên bản xáo của chính đoạn đó. Sau khi xáo, pipeline giữ nguyên: lặp nửa huấn luyện đến 10 000 frame, dịch vòng theo từng WD trong `trace_to_h`.
  - (I) i.i.d. Rician gốc: lấy từ S1b-1 (ST, DRL đóng băng so với H2, genie và causal), không chạy lại.
- **Điểm cuối:**
  - Δ_a = (p95_DRL − p95_H2)/p95_H2 với a ∈ {T, S}.
  - d = Δ_T − Δ_S, ghép cặp theo (trace, seed); trung bình qua trace của trung bình qua seed.
  - Ba tầng: gộp (23 trace), động (E1 + E3, 13 trace), tĩnh (E4, 10 trace).
  - CI 95 % bằng bootstrap phân tầng môi trường → trace → seed, 10 000 lần; p hai phía bootstrap.
  - Holm trên {gộp, động, tĩnh} trong từng CSI. **Causal là họ chính**, vì số chính (+23,1 %) là causal; genie là họ thứ cấp.
- **Báo thêm:** Δ_T và Δ_S kèm CI theo từng tầng; Δ_I; bảng theo môi trường; tự tương quan lag-1 và CV của từng trace (miền tốc độ, nửa huấn luyện và đoạn test, T và S), để người đọc thấy (S) khác (T) ở đâu.
- **Ghi chú về causal.** Với causal, xáo trộn còn làm h(t−1) không còn dự báo được h(t), và điều này tác động lên cả DRL lẫn H2. Vì vậy d ở causal gồm cả giá trị của CSI cũ. Genie tách riêng phần cấu trúc không đi qua CSI. Cả hai được báo.
- **Luật đọc ghi trước (nguyên văn Cowork), áp cho từng CSI:** nếu CI của Δ_T − Δ_S chứa 0 ở cả ba tầng, kết luận là "khoảng cách không phụ thuộc cấu trúc thời gian của trace đo; nó là hàm của điểm vận hành".
- **Điều kiện 1 của D6:** CI 95 % của d ở tầng động, causal, không chứa 0. Báo kèm genie và dấu của d.
- **Kiểm tái lập:** nhánh T causal phải trùng với job "median" của S1b-4 (cùng code, cùng seed). Nếu lệch thì báo.

### Đo thời gian trên laptop (S1b-5, phần laptop)

- `06_device/bench.py` không đổi: 1 luồng torch, 10 lần chạy × 1 000 lần gọi (decode: 10 × 100), đầu vào là trạng thái huấn luyện trên kênh i.i.d. gốc.
- Chạy **trước** khi khởi động pool S1b-2/S1b-6, khi máy không có job tính toán cục bộ nào khác (MRLCO chạy trên Kaggle). Ghi platform, CPU và phiên bản thư viện.
- Báo t_call, t_actor, t_decode(K) với p50, p99, trung bình và U (k = 2); B_max(T_f) với T_f ∈ {10 ms, 100 ms, 1 s}; đặt cạnh đường cong A2.
- Đây là số của laptop, không phải thiết bị biên. Orin vẫn hoãn.
- Điều kiện 3 của D6 được ghi là "đạt mức tối thiểu (laptop)", vì theo Cowork laptop là tối thiểu.

### Dữ liệu trên Kaggle (D5)

- Khi MRLCO v1.6 xong: tải đủ kết quả về và kiểm, chạy phân tích, rồi **xoá** mọi kernel và dataset Kaggle chứa tốc độ từng giây của SIGCOMM21.
- Ghi danh sách đã xoá vào STATUS.

### Thứ tự và chạy thử khô

- **Thứ tự:** commit v1.7 → bench laptop → `run2 --v17` → `analyze2` → `run6` → `analyze6` → MRLCO v1.6 (khi Kaggle xong) → `00_plan/HANDOFF_S1c_to_Cowork.md` → DỪNG.
- **Chạy thử khô (24-11)**, theo quy tắc của v1.5: vùng huấn luyện, 60 frame, 3 trace × 2 seed, đầu ra ở scratchpad.
  - Mọi job mới và cả hai bước phân tích đều chạy qua; hoán vị tất định và đúng là hoán vị.
  - Phân bố trace tập chính: E1 8, E3 5, E4 10.
  - Thử khô không sinh ra con số kết quả nào.
- **Ước tính:** S1b-2 khoảng 390 job, S1b-6 920 job, tổng khoảng 95 h CPU, tức khoảng 11 h trên 9 tiến trình.

## Sửa đổi v1.8 (2026-11-24) — S1d: L1 (số WD) và L3 (xáo theo khối), trước mọi lần chạy trên đoạn test

Nguồn: `00_plan/DECISIONS_S2c.md` (Cowork, 24-11). Người dùng đồng ý chạy v1.8 song song với MRLCO (24-11). Luật cũ giữ nguyên. Code: `05_experiments/s1d.py`; `h24/lyenv.py` (`set_N`, bộ đếm lần gọi critic); `06_device/bench.py` (`--N`, đo CD đầy đủ).

### Thay đổi code chung (không đổi kết quả ở N = 10)

- **`set_N(n)`** gán lại N, λ_i = 30/N (tổng tải 30 Mbps như Bảng II của Bi et al. 2021) và trọng số 1,5/1 xen kẽ. Khoảng cách các WD chia đều trong [120, 255] m (`h0_original`, như bài). `set_N(10)` cho lại đúng hằng số gốc (λ_i = 3).
- **Bộ đếm lần gọi critic** (`CALLS`, `EpisodeLog.calls`) chỉ ghi sổ.
- **Kiểm hồi quy:** chạy lại 6 job S1b-6 thử khô với `lyenv` mới cho kết quả trùng từng bit (0 dòng khác). 191 unit test qua.

### L2 và D-c3 (không cần prereg, đã làm và commit `3d03ec7`)

- **L2.** Bài gốc đặt T = 1 "without loss of generality". Câu cụ thể duy nhất về độ dài frame là "time frame is 5 seconds" (§VI). Bảng II: LyCD 0,27 / 2,57 / 8,02 s và LyDROO 0,021 / 0,108 / 0,156 s ở N = 10 / 20 / 30.
- **D-c3.** Biến động 1 s của E4 là lượng tử hoá theo khối ghi 1,25 MiB phía sender của iPerf3, không phải động học kênh.

### Bench laptop theo N (đã chạy trước khi khoá; không phải dữ liệu test)

- `bench.py --N n`, n ∈ {10, 20, 30}, Apple M5, 1 luồng. Ngoài các đại lượng của v1.5, bench còn đo **trực tiếp** một lần CD đầy đủ (`mode_coordinate_descent`, tức H2) trên trạng thái huấn luyện và đếm số lần gọi của nó.
- File: `06_device/results/laptop_apple_m5_N{10,20,30}.json`.
- Kết quả:
  - t_call p50 = 0,51 / 0,65 / 0,65 ms.
  - Số lần gọi của CD đầy đủ (trung bình) = 30,6 / 59,2 / 88,2. Cận 1 + 3N (31 / 61 / 91) đạt ở ≥ 50 % số frame.
  - Thời gian CD đầy đủ p50 = 11,3 / 29,4 / 46,6 ms; p99 = 12,3 / 36,3 / 57,0 ms.
- **Ghi chú quan trọng cho Cowork:** H2 của H24 dừng sau tối đa 3 vòng quét (`max_iter = 3`, có từ prereg v1, không đổi), và cận này gần như luôn đạt. LyCD của bài gốc có thể chạy tới hội tụ, đó là một giải thích khả dĩ cho 0,27 s so với khoảng 11 ms. Đây là lựa chọn cài đặt của H24 và phải được nêu trong bài.

### L1: A2 rút gọn theo N

- **Thiết lập:** N ∈ {10, 30}, 23 trace tập chính × 10 seed; ST, causal; chuẩn hoá theo trung vị (đường code `med` của S1b-2: tốc độ × 50/trung vị_e, S_CAP).
  - Actor: `new_actor(seed)` với net [3N, 256, 128, N], huấn luyện 10 000 frame, K thích nghi, K_init = N.
  - Arrivals test 90 000 + seed; `np.random.seed(50 000 + seed)` trước mỗi lượt DRL.
- **Chính sách test**, B ∈ {N, 2N}:
  - DRL-trained, `fixed_K = B/2`, đóng băng;
  - CD-budget(B);
  - H2 (CD đầy đủ, V = 20);
  - DRL-adaptive (đóng băng, K thích nghi như pha A);
  - thêm B = 10 ở N = 30 (DRL-trained và CD-budget). Đây là ngân sách chẵn lớn nhất vừa T_f = 10 ms ở p99 trên laptop.
- **Điểm cuối:**
  - S_B = (p95_DRL-trained(B) − p95_CD-budget(B)) / p95_CD-budget(B);
  - F_B = (p95_DRL-trained(B) − p95_H2) / p95_H2.
  - CI 95 % bootstrap phân tầng môi trường → trace → seed, 10 000 lần; p hai phía bootstrap.
- **Họ kiểm định:**
  - **Họ chính:** N = 30, {S_30, S_60, F_30, F_60}, Holm trên 4 phép.
  - **Họ thứ cấp** (Holm riêng): N = 10 {S_10, S_20, F_10, F_20}; S_10 và F_10 ở N = 30; F_adaptive ở cả hai N.
- **Thời gian quyết định mỗi frame:**
  - = số lần gọi của frame × t_call p50 (bench của cùng N), cộng t_decode p50 với DRL (K = B/2; với DRL-adaptive lấy cận trên K = N).
  - Một chính sách "vừa" T_f ∈ {10 ms, 100 ms, 1 s} khi p99 qua các frame ≤ T_f.
- **Luật đọc ghi trước (N = 30).** Với mỗi T_f và mỗi B, "DRL thắng CD trong ngân sách khả thi" khi DRL-trained(B) vừa T_f và:
  - nếu H2 không vừa: CI của S_B < 0;
  - nếu H2 vừa: CI của F_B < 0.
  - Nếu điều này đúng ở ít nhất một (T_f, B) thì báo và câu chuyện thành "điểm giao phụ thuộc N và T_f". Nếu không thì báo rằng ở N = 30, với cài đặt Python này, CD đầy đủ vẫn vừa và thắng ở mọi T_f mà DRL vừa.
- **Kiểm tái lập:** DRL-trained ở N = 10, B ∈ {10, 20} phải trùng với S1b-2 `s1b2_med_st` (cùng đường code; đã trùng trong thử khô).
- **Ghi chú bắt buộc (L2 của Cowork):**
  - Thời gian đo trên cài đặt Python gốc (`Algo1_NUM`); một cài đặt C sẽ dời ngưỡng.
  - Vùng T_f ≤ 100 ms nằm ngoài độ phân giải 1 s của trace. Đó là ngoại suy, giả định bài toán từng frame không đổi khi frame ngắn lại.

### L3: xáo theo khối (liều–đáp ứng), tầng động

- **Thiết lập:** như S1b-6 (trung vị, code S1b-4, DRL đóng băng so với H2), chỉ E1 + E3 (13 trace) × 10 seed, causal và genie.
- **Độ dài khối L ∈ {1, 5, 20, ∞}:**
  - L = 1 lấy từ nhánh S của S1b-6 (xáo từng frame), L = ∞ lấy từ nhánh T. Không chạy lại.
  - L ∈ {5, 20} là mới (520 job). Nửa huấn luyện và đoạn test được cắt thành các khối L frame liên tiếp; khối cuối có thể ngắn hơn. Thứ tự khối được hoán vị bằng `default_rng([60 000 + seed, crc32(trace_id), L])`, rút hoán vị cho train trước rồi test.
- **Thống kê:**
  - Δ_L = (p95_DRL − p95_H2)/p95_H2.
  - Với mỗi (trace, seed), slope là hệ số bình phương tối thiểu của Δ_L theo hạng của L (1, 2, 3, 4).
  - Báo kèm các bước tăng Δ_5 − Δ_1, Δ_20 − Δ_5, Δ_∞ − Δ_20 và Δ_∞ − Δ_1, mỗi đại lượng có CI bootstrap phân tầng.
  - **Causal là họ chính** (một phép, không cần Holm); genie thứ cấp.
- **Luật đọc ghi trước:**
  - "Có xu hướng" khi CI của slope > 0.
  - "Tăng đơn điệu" khi có xu hướng **và** ước lượng điểm của cả ba bước tăng đều > 0. Khi đó (causal) kết luận cơ chế là "các đoạn kênh xấu kéo dài".
  - Nếu không, K2 chỉ được báo như một tương phản.
- Báo thêm lag-1 trung bình của đoạn test theo L.

### Phân tích thăm dò (ghi rõ là KHÔNG xác nhận)

- Khoảng cách DRL − H2 theo mức backlog của H2. Dữ liệu là các lượt đã có của S1b-4 (R_REF 25/100/median) và S1b-6 (T/S, causal/genie).
- Báo Spearman ρ và bảng theo ngũ phân vị backlog. Các lượt không độc lập; không có kiểm định.

### Thứ tự, chi phí

- **Thứ tự:** commit v1.8 → `run3` → `analyze3` → `run1` → `analyze1` → `explore` (`05_experiments/s1d_chain.sh`, 9 tiến trình). MRLCO v1.6 vẫn chạy trên Kaggle.
- **Ước tính:** L3 khoảng 30 h CPU; L1 khoảng 41 h CPU (một job N = 30 khoảng 7–8 phút). Tổng khoảng 8 h trên 9 tiến trình.
- **Chạy thử khô (24-11):** vùng huấn luyện, 60 frame. Mọi job và phân tích đều chạy qua; hoán vị khối đúng; không sinh con số kết quả nào.

## Sửa đổi v1.9 (2026-11-26) — S1f K3′: K thích nghi của code LyDROO gốc (trước mọi lượt chạy K3′)

Theo `00_plan/DECISIONS_S2e.md` §3. Số hiệu v1.9 trước đây dành cho bản L1 rút gọn của DECISIONS_S2d; bản đó **không** được soạn và không chạy (cổng A/B của S1e không đạt). Nay v1.9 là K3′. Thí nghiệm chỉ dùng **kênh i.i.d. Rician gốc** của `LyDROO.py`, không đụng trace hay đoạn test nào.

**Đã thấy trước khi viết mục này** (S1e §4.3, mô tả): code gốc với cấu hình code, N = 30, 10 000 frame, seed 0–1 cho K ≈ 29, top-1 ≈ 3 %. Luật đọc dưới đây vì vậy hai chiều và do Cowork đặt.

### K-0. P4: quy tắc K trong bài và trong code (đọc code + bài trước khi viết mục này)

- **Bài, §IV-B:** "Denote m_t ∈ [0, M_t − 1] as the index of the best action", m*_t = mod(m_t, M_t/2), và (28): M_t = 2·min(max(m*_{t−1}, …, m*_{t−δM}) + 1, N). Chỉ số tính **từ 0**. Viết theo K = M_t/2 thì K = min(max m* + 1, N).
- **Code** (`LyDROO.py` dòng 120–126, có chú thích "index counts from 0"): `max_k = max(k_idx_his[-Delta:-1] % K) + 1; K = min(max_k + 1, N)`, tức K = min(max m* + 2, N).
- **Kết luận P4:** giả thuyết "nhầm chỉ số" của Cowork không đúng, vì bài ghi rõ chỉ số từ 0. Code lệch phương trình (28) đúng +1. Nhưng bài viết ngay sau (28): "The additional 1 … allows M_t to increase over time". Với m* tính từ 0, max m* + 1 ≤ K, nên (28) theo nguyên văn **không bao giờ tăng** K. Chỉ bản +2 của code mới cho K tăng. Vậy (28) mâu thuẫn với chính lời giải thích của bài, còn code làm đúng lời giải thích.
- **Quyết định:** dùng quy tắc của **code** ở cả hai cấu hình. (28) nguyên văn làm K không tăng, nên sẽ thiên về "K co" theo cấu trúc, và không được kiểm ở đây. Khác biệt nhỏ còn lại (code lấy Δ − 1 frame t−Δ … t−2, bài lấy t−1 … t−δM) giữ như code.
- Trong bài, sẽ ghi đây là "chỗ không nhất quán của (28) so với lời giải thích", không phải "code sai bài".

### K-1. Hai cấu hình

| Tham số | code (giữ như repo) | paper (theo bài) | Nguồn trong bài |
|---|---|---|---|
| lớp ẩn | 256 / 128 | **120 / 80** | §VI |
| δ_T (chu kỳ huấn luyện) | 20 | **10** | Bảng I |
| \|S_t\| (batch) | 128 | **32** | Bảng I |
| bắt đầu huấn luyện | ngay từ đầu | **sau khi có > q/2 = 512 mẫu** | §IV-C |
| q (bộ nhớ) | 1024 | 1024 | Bảng I (trùng) |
| δ_M (chu kỳ cập nhật K) | 32 | 32 | Bảng I (trùng) |
| V, ν, γ_i | 20, 1000, 0,08 | như code | Bảng I (trùng) |

- **Sai lệch so với S2e:** S2e viết "cấu hình bài (120/80)". Tôi mở rộng thành mọi thiết lập huấn luyện bài nêu mà code không dùng. Lý do: S2e đòi chuẩn chứng cứ cao; nếu chỉ đổi lớp ẩn, phản biện có thể nói "chưa chạy đúng cấu hình bài".
- **Bài không nêu, giữ như code ở cả hai cấu hình:** learning rate 0,01; Adam với betas (0,09; 0,999), weight decay 1e-4, optimizer tạo lại ở mỗi lần học; BCE loss; decoder OPN với nhiễu N(0, 1). Bài cũng chỉ nói "Adam". Các điểm này được liệt kê, không đổi.
- **Cài đặt:** wrapper `05_experiments/s1f_k3.py` exec khối `__main__` gốc, chỉ thay text (mỗi chuỗi assert duy nhất). Cấu hình paper thay 3 dòng (`net`, `training_interval`, `batch_size`). Phần khởi động q/2 là một bọc `MemoryDNN.learn` trong bộ nhớ, bỏ qua lần học khi số mẫu ≤ 512.
- **Instrumentation** ở cả hai cấu hình (không đổi tính toán): ghi K đầu mỗi frame, đo thời gian mỗi frame bằng `perf_counter` quanh thân vòng lặp. Tắt savemat và đồ thị.

### K-2. Tham số phụ thuộc N trong script

| Tham số | Giá trị | Giữ / đổi |
|---|---|---|
| `N` | 10 hoặc 30 | đổi (thiết kế) |
| `arrival_lambda` | 30/N mỗi WD (tổng 30 Mbps) | đổi, theo Bảng II của bài (repo: 3) |
| `K` khởi đầu | N (M_1 = 2N) | giữ |
| `net` | [3N, …, N] | giữ dạng; lớp ẩn theo cấu hình |
| `dist_v` | linspace(120, 255, N) | giữ (trùng mô tả Bảng II) |
| `energy_thresh`, `w` | 0,08 J; 1,5 / 1 xen kẽ, độ dài N | giữ |
| cận trên của quy tắc K | N | giữ |
| `Memory`, `Delta`, `CHFACT`, `nu`, `V` | không phụ thuộc N | giữ |
| `n` | 30 000 frame | đổi (thiết kế; repo 500, bài 10 000) |

### K-3. Thiết kế, điểm cuối, luật đọc

- **Lượt chạy:** cấu hình {code, paper} × N {10, 30} × seed 0–4 = **20 lượt**, mỗi lượt 30 000 frame. Seed numpy và torch = seed; 1 luồng torch mỗi lượt.
- **Điểm cuối** (đọc ở mốc 30 000; ở mốc 10 000 là phụ, frame 8 000–10 000):
  - K trung bình trong 2 000 frame cuối;
  - tỉ lệ frame có m* = 0 (top-1);
  - loss trung bình 10 % đầu → 10 % cuối của các lần học;
  - thời gian mỗi frame (ms, trung bình và trung vị), đo đầu–cuối trong vòng lặp;
  - ΣQ trung bình (mô tả).
- **Luật đọc ghi trước** (DECISIONS_S2e §3; N = 30, mốc 30 000):
  - "K không co": K ≥ N/2 = 15 ở ≥ 4/5 seed.
  - "K co như bài": K < 5 ở ≥ 4/5 seed.
  - Còn lại: "không kết luận".
  - Nếu K không co ở **cả hai** cấu hình → K3′ đứng; venue JNCA.
  - Nếu K co ở cấu hình paper → kết quả có lợi cho bài gốc, phải báo. Cần kiểm độ nhạy của K1 với cấu hình paper (kênh i.i.d.) trước khi viết; venue JNSM.
  - Mọi trường hợp khác → JNSM.
- N = 10 và mốc 10 000 chỉ là mô tả. Không có bootstrap: điểm cuối là đếm theo seed.
- **Thời gian mỗi frame chỉ để mô tả:** nhiều lượt chạy song song trên laptop, nên thời gian bị nhiễu bởi tải. Không so trực tiếp với ms của Bảng II.

### K-4. Chạy thử khô, chi phí, dừng

- **Chạy thử khô (26-11, trước commit này):** mỗi cấu hình 1 lượt, N = 30, 600 frame, chỉ để kiểm wrapper và chi phí. Kết quả: cả hai chạy qua; cấu hình paper học 9 lần (đúng ngưỡng q/2); khoảng 40 ms mỗi frame khi K = 30. K và top-1 của lượt thử không được xem.
- **Chi phí:** một lượt N = 30 khoảng ≤ 20 phút, N = 10 ngắn hơn; tổng ≤ 5 h CPU. Chạy `uv run python 05_experiments/s1f_k3.py all 8` (8 tiến trình, N = 30 trước), rồi `analyze`. Máy cắm điện, mở nắp.
- **Dừng hoặc lỗi:** lượt lỗi thì chạy lại đúng lượt đó. Mọi thay đổi thiết kế cần v1.10 trước khi chạy tiếp.
- **Kết quả:** `results/s1f/K3_REPORT.md`, `k3_verdict.csv`, `k3_runs.csv` được commit. JSON từng lượt (`results/s1f/k3/`) chỉ chứa thống kê của kênh tổng hợp, không có dữ liệu trace, cũng được commit.

## Sửa đổi v1.10 (2026-11-26) — S1g: vì sao K không co (trước mọi lượt chạy S1g)

Theo `00_plan/DECISIONS_S2f.md` §2. Toàn bộ chạy trên **kênh i.i.d. Rician gốc**, trừ một nhánh có điều kiện (S1b-6 tầng động với actor A1), nhánh này dùng đúng thiết kế đã đăng ký ở v1.7. Script: `05_experiments/s1g.py`.

### G-0. Biến thể actor (vá lớp `MemoryDNN` gốc trong bộ nhớ, không sửa file)

- **code:** như repo.
- **adamfix (A1):** `learn()` giữ nguyên mọi dòng, trừ hai điểm: Adam betas (0,9; 0,999) thay cho (0,09; 0,999), và **một** optimizer giữ qua mọi lần học thay cho tạo lại mỗi lần. lr 0,01, weight decay 1e-4, BCE và cách lấy mẫu batch giữ nguyên, nên luồng RNG giống hệt.
- **paper:** như cấu hình "paper" của v1.9 (120/80, δ_T = 10, |S| = 32, học sau > 512 mẫu).
- **Quy tắc K theo (28) như in (A2):** thay `K = min(max_k +1, N)` bằng `K = min(max_k, N)`. Ở đây max_k = max m* + 1, nên K = min(max m* + 1, N), đúng (28) với chỉ số từ 0.

### G-1. Các nhánh K (`LyDROO.py` gốc, wrapper như v1.9)

| Nhánh | Thay đổi so với code | N | Seed | Frame |
|---|---|---|---|---|
| A0 | không; **chạy lại** vì JSON của S1f thiếu regret. Phải tái lập K và top-1 của S1f | 10, 30 | 0–4 | 30 000 |
| A1 | adamfix | 10, 30 | 0–4 | 30 000 |
| A2 | quy tắc K theo (28) như in | 10, 30 | 0–4 | 30 000 |
| A3 | A1 + A2 | 30 | 0–4 | 30 000 |

Tổng cộng 35 lượt, λ_i = 30/N, 1 luồng torch, 8 tiến trình.

- **Điểm cuối** (2 000 frame cuối của mốc 30 000; mốc 10 000 chỉ là phụ):
  - K trung bình; top-1 (m* = 0);
  - ΣQ; tốc độ tính Σ_i r_i và Σ_i w_i r_i;
  - **regret** của ứng viên 0 (đầu ra làm tròn của actor) so với ứng viên tốt nhất trong 2K ứng viên, tính bằng (v_best − v_0) / |v_best| theo mục tiêu của (P2) mỗi frame. Báo trung vị, p95, trung bình và tỉ lệ frame có regret = 0. Lưu ý: "tốt nhất" là tốt nhất trong danh sách ứng viên, không phải tối ưu thật;
  - loss theo 10 % số lần học.
- **Thời gian tuần tự:** chạy lại 7 lượt (seed 0): A0–A3 ở N = 30 và A0–A2 ở N = 10. Mỗi lượt chạy **một mình**, không có job nào khác, sau khi 35 lượt song song xong. Đây là số thời gian duy nhất được dùng. Kiểm thêm: K của lượt tuần tự phải trùng lượt song song.

### G-2. K1 với actor khác (nhánh IID của S1b-1, prereg v1.5)

- **K1-paper (không điều kiện, S2f §2 "Thêm"):** như `job_iid` của S1b-1, gồm 10 seed × {genie, causal}, cùng cửa sổ, cùng RNG, nhưng actor là "paper". Chỉ chạy các hàng DRL (frozen và learn).
  - Hàng H2 lấy từ JSON của S1b-1. H2 không phụ thuộc actor, cùng cửa sổ và cùng RNG, nên kết quả giống hệt.
  - Kiểm đường chạy: thêm 1 job actor code, seed 0, genie, phải tái lập các hàng DRL của S1b-1.
- **Báo cáo:** Δ = (DRL − H2) / H2 trên p95, với CI bootstrap như S1b-1, đặt cạnh số của S1b-1. Chỉ mô tả, không có Holm.
- **K1-A1 (có điều kiện):** chạy nếu G-a kích hoạt (mục G-3). Thiết kế giống K1-paper, với actor adamfix.
- **S1b-6 tầng động với A1 (có điều kiện):** chạy nếu K1-A1 thay đổi so với S1b-1, tức Δ(DRL_frozen) ở genie hoặc causal **đổi dấu** hoặc **đổi hơn 10 điểm %**.
  - Thiết kế giữ nguyên v1.7: E1 + E3 (13 trace), 10 seed, {causal, genie}, nhánh T và S, chuẩn hoá trung vị; tổng 520 job, khoảng 28 h CPU.
  - Kiểm định: d = Δ_T − Δ_S, bootstrap như S1b-6. Holm trong họ {causal, genie} của nhánh này.

### G-3. Luật đọc ghi trước (S2f §2)

- **G-a:** nếu ở A1, N = 30, có ≥ 4/5 seed thoả top-1 ≥ 20 % **hoặc** K < 15, thì kết luận "thiết lập Adam của code là nguyên nhân" và bắt buộc chạy K1-A1. Sau đó chạy S1b-6 tầng động với A1 nếu K1-A1 đổi như ở G-2.
- **G-b:** nếu ở A2, N = 30, có ≥ 4/5 seed với K < 5:
  - nếu ΣQ trung bình (theo seed) của A2 ≤ 1,05 × của A0, thì câu trong bài là "claims reproduce under (28) as printed; not under the released code";
  - nếu không, thì câu là "K co nhưng trả giá bằng chất lượng", và báo cả hai số (ΣQ và tốc độ tính).
- **G-c:** báo regret trung vị và p95; không có ngưỡng, chỉ mô tả.
- **Venue không đổi theo v1.10.** Ngoại lệ duy nhất: nếu K1-A1 cho DRL **thắng** CD, tức CI của Δ(DRL_frozen) hoàn toàn < 0 ở genie hoặc causal, thì DỪNG và báo Cowork trước mọi bước tiếp theo.

### G-4. Chạy thử khô, chi phí, thứ tự

- **Chạy thử khô (26-11, trước commit này):**
  - A1 và A3: N = 30, 700 frame. Lượt thử in ra K của 700 frame đầu (A1 28,9; A3 27,0). Đây là những con số duy nhất đã thấy, ở giai đoạn đầu, không phải điểm cuối.
  - K1-paper: 700 frame huấn luyện, 1 cửa sổ. Đường chạy đúng: mạng 120/80, δ_T = 10, batch 32, H2 lấy từ S1b-1.
- **Chi phí:**
  - 35 lượt K khoảng 12 h CPU, cộng 21 job K1 khoảng 3 h CPU, tổng khoảng 2 h thực trên 8 tiến trình;
  - phần thời gian tuần tự khoảng 1,5 h;
  - phần có điều kiện: K1-A1 khoảng 3 h CPU; S1b-6-A1 khoảng 28 h CPU.
- **Thứ tự:** `k3` và `k1` (8 tiến trình) → `timing` (tuần tự) → `analyze` → (G-a) `k1a1` → `analyze` → (K1-A1 đổi) `s6a1` → `analyze`. Máy cắm điện, mở nắp.
- **Lỗi:** lượt lỗi thì chạy lại đúng lượt đó. Mọi thay đổi thiết kế cần v1.11.
- **Commit kết quả:** `results/s1g/S1G_REPORT.md`, các file CSV, và JSON từng lượt của nhánh K và K1 (thống kê kênh tổng hợp). JSON của S1b-6-A1 chứa thống kê của trace nhưng không chứa tốc độ từng giây; chúng không được commit, giống S1b-6.

## Sửa đổi v1.11 (2026-11-27) — S1h: K2 với actor "paper" (DECISIONS_S2g §2, §3), trước mọi lượt chạy S1h

Lý do (S2g §2): đổi cấu hình huấn luyện làm K1 dịch 12 điểm % ở genie (S1g), ngang độ lớn của K2 (+11,1 điểm %). Câu hỏi: K2 có còn khi dùng actor theo thiết lập bài nêu không. Script: `05_experiments/s1h.py`.

### H-0. Actor

- "paper", giống hệt K1-paper của v1.10 (G-0, G-2): `MemoryDNN(net=[3N, 120, 80, N], lr 0,01, training_interval 10, batch 32, memory 1024)`, chỉ học khi đã có > q/2 = 512 mẫu (`s1g.patch_memory('paper')`). Adam và quy tắc K giữ như bản công bố.
- Cách cài: thay `L.new_actor` trong tiến trình của job, đúng như `s1g.k1_job`. Không sửa file nào của LyDROO hay `h24`.

### H-1. Thiết kế

- Mỗi job gọi `s1b.job_s6` **không đổi** (v1.7): chuẩn hoá trung vị theo môi trường, huấn luyện trên nửa đầu (10 000 frame), đoạn test như S1b-6, nhánh T = trace đo, nhánh S = cùng hoán vị cố định theo (trace, seed) như S1b-6, DRL frozen và H2 (V = 20).
- Tầng động (E1 + E3): 13 trace × 10 seed × **causal** × {T, S} = **260 job**. Không chạy genie, tầng tĩnh, hay xáo theo khối (S2g §2).
- Kiểm đường chạy: 1 job thêm với actor công bố (trace đầu theo thứ tự tên, seed 0, causal, T), phải tái lập các hàng của S1b-6. Thêm nữa, hàng H2 được tính lại trong mọi job và phải trùng S1b-6 (H2 không phụ thuộc actor).

### H-2. Điểm cuối và thống kê

- d_paper = Δ_T − Δ_S, với Δ = (DRL_frozen − H2) / H2 trên p95, ghép cặp theo (trace, seed); trung bình theo trace của trung bình theo seed.
- CI 95 %: bootstrap phân tầng env → trace → seed, 10 000 lần, đúng seed của ô causal/dynamic trong S1b-6 (T 10, S 11, d 12). Một kiểm định duy nhất, không có họ Holm.
- Giá trị tham chiếu: S1b-6 causal, tầng động, d = +11,10 điểm % [5,79; 16,88] (`results/s1b/s1b6_tests.csv`), được tính lại trong cùng script.

### H-3. Luật đọc (chép từ S2g §2)

- CI của d_paper không chứa 0 → "K2 holds under both training settings"; báo cả hai giá trị. *Làm rõ của Claude Code:* chỉ áp khi CI nằm hoàn toàn > 0 (cùng dấu S1b-6). Nếu CI nằm hoàn toàn < 0 thì rơi vào trường hợp thứ ba.
- CI chứa 0 nhưng ước lượng điểm ≥ nửa giá trị S1b-6 (dùng số chưa làm tròn, ≈ 5,55 điểm %) → "same direction, not significant under the paper-stated settings".
- Còn lại → "K2 phụ thuộc cấu hình"; viết đúng như vậy trong abstract.
- Luật venue không đổi. Nếu rơi vào trường hợp thứ ba, Cowork sẽ khuyên người dùng cân nhắc JNSM; người dùng quyết định.

### H-4. Mô tả (không phải kiểm định)

- Δ_T, Δ_S theo môi trường, cho cả hai actor.
- Chênh d_paper − d_released ghép theo (trace, seed), có CI bootstrap (seed 13). Chỉ mô tả.
- Quỹ đạo K của A2/A3 (S2g §3, sửa 1): đọc `K_by_1000` từ JSON v1.10 đã có, không chạy thêm; báo K ở 10k/20k/30k, độ dài đoạn K không đổi cuối cùng, và K giảm bao nhiêu trong 5 000 frame cuối.

### H-5. Chạy thử khô, chi phí, thứ tự, commit

- **Chạy thử khô (27-11, trước commit này):** 1 job actor "paper" với 700 frame huấn luyện (trace thứ nhất trong danh sách, seed 0, causal, T), chỉ để kiểm đường chạy. In ra: tên các hàng (DRL_frozen, H2), mạng [30, 120, 80, 10], δ_T 10, batch 32, thời gian 18,8 s. Không in p95. Đồng thời liệt kê job: 261 = 260 + 1, 13 trace.
- **Quỹ đạo K của A2** (H-4) đã được xem lướt trước commit này, khi chuẩn bị mục này. Đó là số mô tả của v1.10 và không ảnh hưởng thiết kế S1h.
- **Chi phí:** khoảng 3 phút CPU mỗi job (như S1b-6), tức khoảng 13–14 h CPU, khoảng 2 h thực trên 8 tiến trình.
- **Thứ tự:** `s1h.py run 8` → `s1h.py analyze`. Máy cắm điện, mở nắp. Lượt lỗi thì chạy lại đúng lượt đó; mọi thay đổi thiết kế cần v1.12.
- **Commit kết quả:** `results/s1h/S1H_REPORT.md` và các CSV. JSON từng job chứa thống kê trace nên **không** commit, giống S1b-6.

## Sửa đổi v1.12 (2026-11-27) — S3f phần B: phân tích HẬU NGHIỆM theo phản biện nội bộ R2, trên kết quả đã lưu (trước mọi phép tính của phần B)

**Bản chất:** hậu nghiệm, mô tả. Không huấn luyện lại, không chạy đánh giá mới trên đoạn test. Chỉ dùng JSON từng job và CSV đã lưu. Quy tắc đọc dưới đây do Cowork viết trước khi thấy số (`07_paper/PROMPT_S3f_ClaudeCode.md`) và được chép nguyên văn. Claude Code chỉ báo quy tắc nào kích hoạt, không tự sửa nhận định. Mục nào cần dữ liệu chưa từng lưu thì ghi "không có", không chạy bù. Script: `05_experiments/s3f_posthoc.py`; kết quả: `05_experiments/results/s3f/`.

### Định nghĩa vận hành chung (Claude Code, ghi trước khi tính)

- **Ước lượng:** trung bình theo trace của trung bình theo seed. **CI:** bootstrap phân tầng env → trace → seed, 10 000 lần, như `s1b.boot_cell`. Seed bootstrap của S3f bắt đầu từ 300.
- **Tầng đi bộ:** E1 + E3, 13 trace × 10 seed.
- **Released:** JSON từng job của S1b-6 (`results/s1b/s1b6/`), causal và genie. **Paper-stated:** JSON của S1h (`results/s1h/s6_paper/`), chỉ causal. Paper-stated genie chưa từng chạy → "không có".

### B1. p95 tuyệt đối ở hai nhánh (cho M1)

- Với π ∈ {H2, LyDROO (DRL_frozen)}: p95 trung bình ở T và ở S; c_π = (p95_T − p95_S)/p95_S, ghép cặp theo (trace, seed); hiệu c_LyDROO − c_H2.
- Quy tắc đọc (CSI trễ, cấu hình released là chính):
  - R1: c_H2 < 0 (CI không chứa 0) và c_LyDROO ≥ c_H2 với CI của hiệu không chứa 0 → "H2 hưởng lợi từ thứ tự thời gian nhiều hơn LyDROO". C2 phải viết lại theo hướng này.
  - R2: c_LyDROO > 0 (CI không chứa 0) và CI của c_H2 chứa 0 → "thứ tự thời gian làm LyDROO tệ đi, H2 không đổi". C2 giữ.
  - R3: cả hai cùng dấu dương, LyDROO tăng nhiều hơn → "cả hai tệ đi, LyDROO tệ hơn". C2 giữ, thêm bảng.
  - Khác: mô tả, C2 ghi "không tách được".
- *Làm rõ (Claude Code):* "cả hai cùng dấu dương" ở R3 hiểu là CI của c_H2 và của c_LyDROO đều nằm hoàn toàn > 0, và "tăng nhiều hơn" là CI của hiệu nằm hoàn toàn > 0. Nếu dấu dương nhưng CI của hiệu chứa 0 thì tính là "Khác". Quy tắc được áp theo thứ tự R1, R2, R3.

### B2. Actor có được huấn luyện đủ trên trace không (cho M2)

- Từ code: số frame huấn luyện mỗi lượt ở ST, LEO, DR, T/S; số vòng lặp qua dữ liệu huấn luyện; so với kênh gốc.
- Bằng chứng hội tụ từ log đã lưu (`results/s1e/m3*`: K, top-1 của 2 000 frame cuối, cờ loss ổn định), trên trace so với kênh gốc. Không có thì "không có".
- Quy tắc đọc: nếu số frame huấn luyện trên trace nhỏ hơn 1/5 số frame trên kênh gốc **và** không có bằng chứng hội tụ → bài phải thêm mục hạn chế "actor trên trace có thể chưa hội tụ", và mọi câu "LyDROO is x % worse on traces" phải kèm điều kiện này. Cowork viết câu.

### B3. Metric phụ (cho M3)

- Với bảng 3 (S1b-1 nhánh IID và K1-paper), số chính trên trace (S1b-4, ánh xạ trung vị, causal, ST) và d của bảng 4 (S1b-6, S1h):
  - delay trung bình (`mean_delay_s`);
  - backlog trung bình (`backlog_norm`);
  - computation rate (`throughput_Mbps` = tổng Mbit xử lý mỗi frame, **không trọng số**; mục tiêu bài gốc có trọng số w_i, nên đây là đại lượng gần nhất đã lưu).
- Cùng định dạng Δ = (DRL − H2)/H2 và CI. Với computation rate, Δ > 0 nghĩa là DRL xử lý nhiều hơn, tức tốt hơn.
- Chỉ tính nếu đã lưu.
- Quy tắc đọc: nếu dấu của d hoặc của Δ ở bảng 3 đảo ở bất kỳ metric nào → báo riêng, in đậm trong handoff. "Đảo" so sánh theo chiều "DRL tệ hơn": với delay và backlog là Δ > 0; với computation rate là Δ < 0.

### B4. Bootstrap theo phiên đo (cho M6)

- Phiên = trường `session` của `t6.units()` (nhóm provider–radio–thiết bị–ngày, `02_data/DATASETS.md` §2). Lập bảng trace → phiên → môi trường.
- CI của d (hai cấu hình, causal) và của số chính được tính lại, lấy mẫu lại theo phiên → trace → seed. Phiên được lấy mẫu có hoàn lại trong toàn tầng, không phân tầng theo môi trường. Mô tả thêm (không dùng cho quy tắc): bản phân tầng theo môi trường.
- Leave-one-session-out: ước lượng điểm của d khi bỏ từng phiên; báo min và max.
- Quy tắc đọc:
  - Tầng đi bộ có ≥ 4 phiên và CI theo phiên của d không chứa 0 → C2 giữ, bài in cả hai CI.
  - CI theo phiên chứa 0 → C2 hạ xuống "suggestive", abstract đổi. Cowork viết.
  - Tầng đi bộ có < 4 phiên → bootstrap theo cụm không có nghĩa; bài in số phiên, khoảng leave-one-session-out, và một mục hạn chế. Cowork viết.

### B5–B9 (tra cứu, không tính kiểm định)

- **B5:** kiểm xem T/S đã từng chạy ở R_ref ≠ trung vị chưa; có thì báo d và CI; chưa thì "không có".
- **B6:** mỗi trace: số frame test và số mẫu delay dùng cho p95 (= số frame × N, vì lượng đến theo phân phối mũ luôn dương); tóm tắt min, trung vị, max theo môi trường.
- **B7:** V = 20 lấy từ đâu; LyDROO và H2 có cùng V và cùng mục tiêu mỗi frame không (file, dòng).
- **B8:** giao thức đo uplink của hai bộ dữ liệu (TCP hay UDP, giới hạn bên gửi), trích nguồn.
- **B9:** file có nguồn gốc LyDROO, DROO, MRLCO trong repo phát hành và giấy phép của repo gốc.

## Sửa đổi v1.13 (2026-11-27) — S3k phần B: dữ liệu bị chặn trong metric delay (HẬU NGHIỆM, trên kết quả đã lưu; trước mọi phép tính của phần B)

**Bản chất:** hậu nghiệm, mô tả, chỉ đọc JSON đã lưu có trường `frac_unserved` (tỉ lệ lô dữ liệu còn trong hàng đợi khi đoạn test kết thúc; delay của các lô này được tính bằng cận dưới T_test − t, `lyenv.fifo_delays`). Không chạy lại mô phỏng. Họ kết quả không lưu trường này ghi "not stored": S1b-2, L1, pha A2 (thí nghiệm ngân sách). Script: `05_experiments/s3k_censored.py`; kết quả: `05_experiments/results/s3k/`. Luật đọc do Cowork viết trước (`07_paper/PATCH_S3k.md`), chép nguyên văn dưới đây.

**Khai trung thực những gì đã thấy trước amendment này:**
- Bảng trung bình `frac_unserved` theo môi trường (E1, E3, E4), chính sách (LyDROO, H2), nhánh T/S, CSI trễ, cấu hình released (JSON S1b-6) đã được in trong `HANDOFF_S3j_to_Cowork.md`.
- Cowork đã nhẩm từ bảng đó rằng hiệu tỉ lệ bị chặn giữa hai chính sách gần bằng nhau ở T và S (E1: 2,9 so với 2,7 điểm %; E3: 1,4 so với 1,0 điểm %).
- B2 theo bootstrap và B3 chưa được tính.

### B1. Bảng tỉ lệ bị chặn (mô tả)

- Bảng mới ở phụ lục E, `tab:censored`: tỉ lệ lô bị chặn, trung bình và lớn nhất theo (trace, seed), cho từng họ kết quả mà bài báo cáo p95:
  - kênh gốc (Bảng 3, bốn hàng);
  - trace theo môi trường × chính sách × nhánh T/S × trạng thái kênh (hiện tại, trễ một frame) × cấu hình (released, paper-stated);
  - thí nghiệm ngân sách (Bảng 6, theo B);
  - xáo theo khối.
- Thêm một cột: tỉ lệ run có hơn 5 % lô bị chặn. Chú thích: `Post hoc (amendment v1.13).` Kèm `\src{}`.
- Luật đọc: bảng in ra dù số thế nào. Nếu ở kênh gốc tỉ lệ trung bình dưới 1 %, thêm vào A6 câu `On the original channel the censored share is below 1\,\%.`; nếu không dưới 1 %, ghi số thật và bỏ chữ "on traces" trong A6.
- *Làm rõ (Claude Code):* "trung bình" là trung bình theo (trace hoặc cửa sổ, seed) của tỉ lệ trong từng run; "ở kênh gốc dưới 1 %" xét từng hàng của Bảng 3 (cả LyDROO và H2), tất cả phải dưới 1 %. Ngoài các hàng trên, bảng thêm hàng của số chính (S1b-4, trung vị, causal, ST) vì bài báo cáo p95 của nó.

### B2. Tỉ lệ bị chặn có lệch giữa T và S không

- Tính d_c = (c_LyDROO,T − c_H2,T) − (c_LyDROO,S − c_H2,S) trên 13 trace đi bộ, CSI trễ một frame, cùng bootstrap (môi trường → trace → seed) như d; cả hai cấu hình nếu có số. (c = tỉ lệ bị chặn của run.)
- Luật đọc, viết trước:
  - Nếu CI chứa 0, câu B2 là `The difference between the two policies' censored shares is similar on intact and shuffled traces ($d_c = \ldots$\,pp [\ldots]).`
  - Nếu CI không chứa 0, câu B2 là `The two policies' censored shares differ more on [intact/shuffled] traces ($d_c = \ldots$\,pp [\ldots]), so censoring may bias $d$; the sign of that bias is not identified.` Không diễn giải thêm.
- *Làm rõ:* câu chính dùng cấu hình released; số của paper-stated báo trong handoff. Seed bootstrap của v1.13 bắt đầu từ 500.

### B3. d trên các cặp ít bị chặn

- Một cặp (trace, seed) là "bounded" nếu cả bốn run (LyDROO và H2, T và S) có dưới 5 % lô bị chặn. Báo số cặp và số trace có ít nhất một cặp bounded, theo môi trường.
- Nếu có từ 4 trace trở lên: tính d bằng cùng ước lượng và bootstrap, chỉ trên các cặp bounded.
- Luật đọc, viết trước:
  - Dưới 4 trace: chỉ báo số đếm; câu B3 là `Only $n$ of 130 trace--seed pairs have fewer than 5\,\% censored data in all four runs, too few to estimate $d$ separately.`
  - Từ 4 trace, ước lượng điểm dương: câu B3 là `On the $n$ pairs in which all four runs have fewer than 5\,\% censored data ($m$ traces), $d = \ldots$\,pp [\ldots]; this subset is selected on an outcome and is descriptive.` Thêm một hàng vào Bảng E.9. Không sửa gì khác.
  - Từ 4 trace, ước lượng điểm ≤ 0: **DỪNG**. Không sửa abstract hay kết luận; báo Cowork kèm số theo từng trace.
- *Làm rõ:* B3 dùng cấu hình released, CSI trễ (ô của C2); paper-stated báo trong handoff.

## Sửa đổi v1.14 (2026-12-03) — S4c: phân tích hậu nghiệm trên kết quả đã lưu (A5, A7, A8, A10) và hai thí nghiệm mới (B4, B3) (viết TRƯỚC mọi phép tính của các mục này)

**Khai trung thực:** bản này được viết **sau khi đã biết mọi kết quả của bài**, sau một phản biện trước khi nộp (R3, 27-11-2026; `07_paper/PROMPT_S4a_ClaudeCode.md`) và sau khi JNCA từ chối bài ở bước sàng lọc (03-12-2026). Mọi mục dưới đây vì vậy là hậu nghiệm theo nghĩa thời điểm, dù thiết kế và luật đọc được ghi ở đây trước khi tính. Người dùng cho chạy B3 và B4 (03-12-2026, 22:00; `07_paper/PATCH_S4c.md` mục E). B1, B2, B5, B6 **không** chạy.

**Đã thấy trước bản này:** mọi số đã in trong bài và các handoff tới S4b. Một job kiểm tra (`results/s4c/smoke/`, trace `S21MN_UL_ELDERBERRY_374_r15656`, seed 0, nhánh T, ánh xạ trung vị, λ = 3) đã chạy bằng code mới để xác nhận code tái lập đúng S1b-6 (p95 103/83 s, `frac_unserved` 0,1416/0,1035, trùng JSON S1b-6). Job này dùng ánh xạ và tải cũ, không cho thông tin về B3 hay B4.

### Phân tích trên kết quả đã lưu (không chạy mô phỏng)

- **A5. Số theo trace.** Từ JSON S1b-6 (released, causal, ánh xạ trung vị): với mỗi trace trong 13 trace đi bộ, p95 trung bình theo 10 seed của LyDROO (đóng băng) và H2 ở T và S, và d của trace (trung bình theo seed của Δ_T − Δ_S). Mô tả; không kiểm định.
- **A7. Đặc trưng trace**, theo môi trường E1–E4:
  - số trace;
  - trung vị và IQR thông lượng trên mọi frame của các trace;
  - tự tương quan bậc 1 và bậc 20 của từng trace (cả trace), lấy trung vị theo trace;
  - tự tương quan ở độ trễ ⌊T_test/N⌋ với N = 10 (khoảng dịch giữa hai thiết bị kề nhau trên đoạn test), tính trên đoạn test của từng trace, lấy trung vị theo trace.

  Chuỗi ví dụ chỉ vẽ từ TARGET-X (E4). Mô tả.
- **A8. DROO và MRLCO.** Một bảng theo môi trường và chế độ huấn luyện, ước lượng và CI 95 %.
  - Chỉ số: DROO dùng dQ = Q̂_DROO − Q̂_CD; MRLCO dùng các chỉ số của `MRLCO_V16_REPORT.md`.
  - Số gộp lấy từ CSV đã lưu.
  - Số theo môi trường tính từ file theo job đã lưu, cùng bootstrap (trace → seed trong môi trường), seed bootstrap từ 900. Nếu file theo job không có đủ trường thì ghi "not stored".
  - Mô tả; không thêm kiểm định Holm.
- **A10. Seed bootstrap của Bảng E.9.**
  - Tính lại cột p95 của các hàng d bằng đúng code và seed của S1b-6 (`s1b.analyze6`, seed = 100·k + 10·j + chỉ số cột) và S1h (`s1h.py`, seed = 10 + i). Các metric phụ dùng cùng seed của hàng tương ứng.
  - Luật: nếu cột p95 tái lập đúng tới một chữ số thập phân thì bỏ câu "intervals can differ by 0.1" và cập nhật số metric phụ nếu lệch. Nếu không tái lập được thì giữ bảng cũ và báo lý do.

### B4. Twin dưới ánh xạ bảo toàn tốc độ tuyến tính (thí nghiệm mới)

- Thiết kế: giống S1b-6 (`s1b.job_s6`), chỉ đổi ánh xạ.
  - 13 trace đi bộ (E1, E3), 10 seed, nhánh T và S, cấu hình released, CSI trễ một frame.
  - LyDROO đóng băng khi test; H2 với V = 20.
- Ánh xạ: h_i(t) = h̄_i · r(t + o_i)/R_ref, với cùng độ dịch vòng như Eq. (10). R_ref là trung vị môi trường như ánh xạ trung vị (`s1b.rref_value`, 60 % đầu mỗi trace). Sàn SNR S_MIN = 10⁻³, tức h ≥ S_MIN·N₀/P_max. Script: `05_experiments/s4c.py` (`trace_to_h_linear`, `job_twin`).
- Lưu: JSON metric theo job; delay theo lô và hàng đợi theo frame của cả hai chính sách (`.npz`); trọng số actor (`.pt`); `frac_unserved`.
- Đại lượng: d theo p95 (chính), theo mean backlog và theo mean delay; tỉ lệ bị chặn theo môi trường × nhánh × chính sách. Bootstrap môi trường → trace → seed, 10 000 lần, seed từ 700.
- **Luật đọc** (nguyên văn S4a):
  - **R1:** d (p95) dương, CI không chứa 0: thêm câu vào §7.3 và mục Threats "Censored delays"; abstract không đổi.
  - **R2:** CI chứa 0 hoặc d ≤ 0: **DỪNG**, báo Cowork kèm số theo trace. Khi đó ý (ii) của abstract phải ghi "under the rate-preserving mapping".
  - **R3:** nếu p95 của H2 (nhánh T, trung bình theo seed) dưới 4 frame ở hơn nửa số trace: báo, và dùng mean backlog làm số chính của phép kiểm này.

### B3. Twin ở tải thấp hơn (thí nghiệm mới)

- Thiết kế như B4 nhưng giữ ánh xạ trung vị (Eq. (10)), chỉ đổi tải đến λ′ (Mbit mỗi frame mỗi thiết bị), dùng cho cả huấn luyện và test.
- **Chọn λ′ chỉ trên nửa huấn luyện** (`s4c.py select3`):
  - Với mỗi trace đi bộ và mỗi seed, chạy H2 (ánh xạ trung vị, CSI trễ) trên cửa sổ gồm T_test frame đầu của nửa huấn luyện. T_test là độ dài đoạn test; chỉ dùng độ dài, không đọc giá trị của đoạn test.
  - Dữ liệu đến lấy từ `default_rng(90000 + seed)`.
  - λ′ là giá trị lớn nhất trong {2,5; 2,0; 1,5} mà tỉ lệ lô bị chặn trung bình (theo trace × seed) dưới 1 %.
  - Không giá trị nào đạt thì **DỪNG**, báo Cowork, không chạy B3.
  - λ′ được ghi vào file này (bản v1.14a) và commit **trước** khi chạy đoạn test.
- Đại lượng, bootstrap (seed từ 800) và luật R1–R3: như B4. Với B3, R2 có nghĩa là ý (ii) của abstract phải thêm điều kiện về tải.

### Không chạy

B1, B2, B5 và B6 (twin cho DROO) chỉ chạy khi người dùng nói rõ.

## Sửa đổi v1.15 (2026-12-04) — S4d: đổi tên hai ánh xạ; mô tả độ dao động của tốc độ dưới hai ánh xạ (F2) (viết TRƯỚC phép tính F2)

**Khai trung thực:** bản này được viết **sau khi đã biết kết quả B4** (d theo p95 = −1,5 pp [−3,4; 0,6]; `results/s4c/B4_REPORT.md`, commit `9e62957`) và mọi kết quả khác của bài. F2 là mô tả hậu nghiệm, không có kiểm định. Nguồn: `07_paper/PATCH_S4d.md`.

**Đổi tên (không sửa v1.14).**
- v1.14 gọi ánh xạ của B4 là "rate-preserving linear mapping", và luật R2 của B4 trích câu "under the rate-preserving mapping". Tên này sai.
- Theo kiểm tra bằng code (S4c, A4), ánh xạ **bảo toàn tốc độ là Eq. (10)**: ở công suất và thời gian tối đa, tốc độ offload bằng R̄_i·r(t + o_i)/R_ref.
- Từ bản này dùng:
  - `rate mapping` cho Eq. (10) (`lyenv.trace_to_h`; trước đây gọi là "median mapping" khi R_ref là trung vị môi trường);
  - `gain-proportional mapping` cho B4 (`s4c.trace_to_h_linear`; h_i(t) = h̄_i·r(t + o_i)/R_ref, tốc độ ở công suất tối đa là (W/ν)·log₂(1 + h_i P_max/N₀), tức hàm logarit của thông lượng đo);
  - `normalisation constant` cho lựa chọn R_ref (50 Mbit/s hay trung vị môi trường).
- Thiết kế, số và luật của v1.14 không đổi.

**F2. Độ dao động của tốc độ offload ở công suất và thời gian tối đa** (`05_experiments/s4d.py f2`).
- Tập: 13 trace đi bộ (E1, E3) của B4. Đoạn test của trace thật (nhánh T, không hoán vị), R_ref trung vị môi trường (`s1b.rref_value("median", env)`).
- Với mỗi trace và mỗi ánh xạ, dựng H (T_test × N) đúng như khi test:
  - rate mapping: `L.trace_to_h(seg, r_ref, s_max=S_CAP)`;
  - gain-proportional: `s4c.trace_to_h_linear(seg, r_ref)`.
- Tốc độ của thiết bị i: R_i(t) = (W/ν)·log₂(1 + H[t, i]·P_max/N₀).
- Đại lượng, cho từng thiết bị i (N = 10):
  - CV = độ lệch chuẩn / trung bình;
  - tỉ số phân vị 90/10;
  - tự tương quan bậc 1.
- Gộp:
  1. trung bình theo 10 thiết bị trong một trace;
  2. trung vị theo trace trong mỗi môi trường.
- Cũng in khoảng (min–max) theo trace của CV.
- **Luật đọc:**
  - in số dù thế nào; đây là mô tả, post hoc, viết sau khi biết B4; không kiểm định.
  - Nếu CV dưới gain-proportional nhỏ hơn rõ rệt (trung vị theo môi trường nhỏ hơn ở cả E1 và E3 và nhỏ hơn ít nhất một nửa), bài được viết một câu "consistent with", không viết "because".
  - Nếu không thì bài chỉ in số, không nêu cơ chế.
- Số theo trace (thống kê chuỗi) không đưa vào repo phát hành; chỉ đưa trung vị theo môi trường.

**G2 (đối chiếu số giờ, không phải phân tích kết quả).** Đếm lại số frame theo môi trường từ dữ liệu cho hai định nghĩa: tập chính `s1b.units_main()` và mọi trace của `t6.units()` (gồm trace pilot nếu có), để làm khớp §5 và Bảng 2. Không ảnh hưởng tới số nào của chính sách.

### v1.15a (2026-12-04) — bảng hai ánh xạ (viết TRƯỚC phép tính)

- Bảng mới của §8.3 (PATCH_S4d F3) cần Δ_T và Δ_S theo mean delay và mean backlog dưới rate mapping. Bài hiện chỉ in d cho hai metric này.
- Tính từ JSON đã lưu của S1b-6 (released, causal, 13 trace đi bộ, 10 seed), cùng code `s3f_posthoc.delta_by_metric` và `s1b.boot_cell` (môi trường → trace → seed, 10 000 lần). Seed bootstrap 12, là seed của hàng d tương ứng (A10).
- Hàng p95 và các giá trị d lấy nguyên từ bài (Bảng `tab:k2`, E.9), không tính lại.
- Mô tả; không kiểm định; không có luật đọc nào ngoài việc in số.

### v1.14a (2026-12-04) — λ′ của B3 (ghi TRƯỚC khi chạy đoạn test)

- `s4c.py select3` (H2, rate mapping với R_ref trung vị, CSI trễ; cửa sổ T_test frame đầu của nửa huấn luyện; 13 trace × 10 seed; arrivals `default_rng(90000 + seed)`):

  | λ | tỉ lệ bị chặn trung bình (%) | tối đa (%) | trung vị p95 (frame) |
  |---|---|---|---|
  | 2,5 | 1,618 | 5,174 | 10 |
  | 2,0 | 0,700 | 1,905 | 4 |
  | 1,5 | 0,554 | 1,619 | 2 |

- **λ′ = 2,0 Mbit mỗi frame mỗi thiết bị** (giá trị lớn nhất có tỉ lệ trung bình < 1 %). Nguồn: `results/s4c/B3_SELECT_REPORT.md`.
- Chưa đọc giá trị nào của đoạn test ở λ′. Trung vị p95 của H2 trên cửa sổ huấn luyện là 4 frame, sát ngưỡng của R3. R3 được áp đúng như v1.14, trên nhánh T của đoạn test.
- Commit này đứng sau v1.15 và v1.15a theo thời gian. Hai bản đó không liên quan tới B3.

## Sửa đổi v1.16 (2026-12-05) — S4i: CD-budget ở B = 2, 4 dưới median normalisation (HẬU NGHIỆM, mô tả; viết TRƯỚC mọi lượt chạy)

**Khai trung thực:** bản này được viết **sau khi đã biết mọi kết quả của bài**, sau khi JNCA từ chối bài ở bước sàng lọc (03-12), và theo một nhận xét bên ngoài về Hình `fig:budget` (panel trái thiếu CD-budget ở B = 2, 4). Hai ô này **nằm ngoài phạm vi đã ghi trước**: v1.7 chạy lại mốc median cho S1b-2 với chỉ hai chính sách DRL (`s1b.job_a2st_med`), còn L1 của v1.8 có CD-budget ở B ∈ {N, 2N}, tức B = 10, 20 khi N = 10. Không có lý do kỹ thuật cho việc thiếu hai ô (`00_plan/HANDOFF_S4h_to_Cowork.md` §0.1). Người dùng chọn phương án lấp hai ô (PATCH_S4i phần A, 05-12).

**Đã thấy trước bản này:** mọi số đã in trong bài, gồm cả ô CD-budget B = 10, 20 của L1 (54.0 và 27.4 s), DRL-trained, LEO và untrained ở B = 2, 4 (55.2/47.3, 60.3/49.7, 77.4/72.3 s) và CD-budget ở B = 2, 4 dưới R_ref = 50 (pha A2). Chưa chạy CD-budget ở B = 2, 4 dưới median normalisation lần nào.

- **Thiết kế:** CD-budget(B), B ∈ {2, 4}; median normalisation (`s1b.med_units`, `trace_to_h(·, s_max = S_CAP)`); N = 10 (`set_N(10)`, λ_i = 3); ST; CSI trễ một frame (causal); released settings. Đúng 23 trace tập chính (`s1b.units_main`), seed 0–9, đoạn test `t6.test_segment` và lời gọi của L1: `L.run("cd_budget", H, default_rng(90 000 + seed), budget = B, K_init = N)` như `s1d.job_l1`.
- **Đường CD-only:** không huấn luyện actor. CD-budget tất định và không dùng RNG toàn cục, nên kết quả không phụ thuộc vào các lượt DRL đứng trước nó trong job L1.
- **Kiểm tái lập (trước khi chạy B = 2, 4):** chạy cùng đường ở B = 10 và 20 và so với từng giá trị (trace, seed) của `results/s1d/l1/N10__*.json`. Phải khớp chính xác (chỉ sai khác làm tròn số thực, |Δp95| ≤ 1e-9 s). Không khớp thì DỪNG, báo độ lệch lớn nhất, không chạy B = 2, 4 và không chuyển sang job L1 đầy đủ.
- **Lưu:** `results/s1d/l1_v116/N10__<trace>__<seed>.json` (cùng định dạng hàng của L1, thêm `frac_unserved`); `results/s1d/l1_v116_means.csv`, `L1_V116_REPORT.md`. JSON theo job không commit, như JSON của L1.
- **Mục đích:** mô tả, để hoàn chỉnh `tab:a2` và Hình `fig:budget`. **Không có kiểm định mới**; số "about 36 primary tests" ở §7 giữ nguyên.
- **Luật đọc:** in kết quả dù thế nào; chỉ báo trung bình p95 như các ô khác của bảng (kèm giá trị theo trace trong handoff). Nếu trung bình p95 của CD-budget thấp hơn của DRL-trained (ST) ở B = 2 hoặc B = 4, tức mâu thuẫn rõ với câu thứ ba của mục budget: DỪNG, báo Cowork kèm số theo trace, không tự viết lại câu đó.

## Sửa đổi v1.17 (2026-12-07) — S5a: joint twin J (B7) và twin cho DROO (B6) (viết TRƯỚC mọi phép tính và lượt chạy của hai mục này)

**Khai trung thực:** bản này được viết **sau khi đã biết mọi kết quả của bài** (gồm cả ba điều kiện của `tab:conditions` và v1.16), sau khi JNCA từ chối bài ở bước sàng lọc (03-12), và theo một nhận xét trước khi nộp (vòng R4; `07_paper/PROMPT_S5a_ClaudeCode.md`). File đánh giá `00_plan/REVIEW_R4_assessment.md` mà prompt nhắc tới **không có** trong repo lúc viết bản này. Người dùng cho chạy cả B7 (ba điều kiện) và B6 (07-12, trong phiên). Chưa chạy hay tính gì của J hoặc của twin DROO.

### Cách dựng T và S hiện tại (đọc từ code, `lyenv.trace_to_h:74–90`, `s1b.shuffle_perms:734–738`, `s1b.job_s6:750–771`, `s4c.job_twin`)

Với một phần (nửa huấn luyện x độ dài n, hoặc đoạn test có độ dài n), N = 10, o_i = i·⌊n/N⌋, g là ánh xạ (rate hoặc gain-proportional), π là hoán vị của phần đó (`shuffle_perms(trace, seed)`):
- **T:** thiết bị i ở frame t nhận g(x((t + o_i) mod n)).
- **S:** g(x(π((t + o_i) mod n))): xáo chuỗi gốc **trước**, rồi dịch vòng. Khớp với giả định của prompt.
- **Huấn luyện:** chuỗi được lặp thành s(t) = x(t mod n), t = 0…10 000 (`t6.stream`, độ dài L = 10 001), rồi dịch vòng trên L với o_i = 1000·i: T nhận g(s((t + 1000i) mod L)), S làm vậy với x∘π.

### B7. Nhánh joint twin J

- **Định nghĩa:** dùng **đúng π của nhánh S** (cùng trace, seed, phần). J giữ nguyên mỗi hàng N thiết bị của ma trận T, chỉ xáo thứ tự các hàng.
  - Test: H_J = H_T[π], tức thiết bị i ở frame t nhận g(x((π(t) + o_i) mod n)).
  - Huấn luyện: lấy n hàng đầu của ma trận huấn luyện của T (mỗi vị trí gốc k = 0…n−1 đúng một lần, thiết bị i nhận g(s((k + 1000i) mod L))), xáo hàng theo π, rồi lặp lại có chu kỳ n tới 10 001 hàng.
  - Ma trận huấn luyện của T cũng có chu kỳ n, trừ các hàng chạm điểm quấn ở L. J dùng một chu kỳ, nên multiset theo thiết bị của J khớp với một chu kỳ của T. Số hàng của T bị điểm quấn làm lệch được báo.
- **Ba kiểm trước khi chạy chính sách** (mọi trace × seed; báo trung vị theo môi trường, không lưu số theo trace vào repo):
  1. multiset theo thiết bị của J bằng của T: đoạn test so với toàn bộ T, huấn luyện so với một chu kỳ;
  2. tương quan tức thời giữa hai thiết bị kề nhau (i, i+1) trên J bằng trên T (sai khác do làm tròn), và trên S gần 0;
  3. tự tương quan độ trễ 1 của từng thiết bị trên J gần 0, như S.
  Kiểm nào hỏng thì DỪNG, không chạy chính sách.
- **Kiểm đường code:** script mới chạy lại nhánh T cho một (trace, seed) ở mỗi điều kiện, phải trùng JSON đã lưu (S1b-6, `s4c/b4`, `s4c/b3`).
- **Thiết kế:** như các nhánh T và S đã có: 13 trace đi bộ × 10 seed; released settings; CSI trễ một frame; median normalisation; LyDROO huấn luyện lại trên J (`s1b.train_actor`) và đóng băng ở test; H2 (V = 20) trên J; arrivals `default_rng(90 000 + seed)` và `np.random.seed(50 000 + seed)` như T, S.
  - Ba điều kiện: (a) rate mapping, tải 3 (gốc); (b) gain-proportional, tải 3; (c) rate mapping, tải 2,0.
  - T và S lấy từ kết quả đã lưu: (a) S1b-6 causal released; (b) `s4c/b4`; (c) `s4c/b3`. Chạy (a) trước.
- **Điểm cuối:** Δ_J = (p95_LyDROO − p95_H2)/p95_H2 trên J, như Δ_T và Δ_S.
  - d_order = Δ_T − Δ_J; d_dep = Δ_J − Δ_S; d = d_order + d_dep. Đồng nhất thức này được kiểm bằng số theo từng (trace, seed) và trên ước lượng.
  - Báo cho p95 và mean backlog.
  - Bootstrap phân tầng môi trường → trace → seed, 10 000 lần (`s1b.boot_cell`), seed bootstrap từ 1000; 95 % CI.
- **Kiểm định:** ở điều kiện (a), theo p95, **d_order và d_dep là hai kiểm định mới, Holm trong họ v1.17**. Mọi đại lượng khác (mean backlog, điều kiện (b), (c)) là mô tả, kèm CI.
- **Luật đọc:**
  - In d_order và d_dep dù thế nào, ở mọi điều kiện đã chạy.
  - **R1:** CI của d_dep chứa 0 thì viết "the dependence between devices contributed nothing measurable", không viết "no effect".
  - **R2:** nếu ở điều kiện (a) CI của d_order (p95) chứa 0: DỪNG, báo Cowork kèm số theo trace, không sửa abstract hay bất kỳ câu nào của bài; nhận định M2 khi đó phải viết lại.

### B6. Twin cho DROO

- **Thiết kế:** như PATCH_S4c mục B6, trên mô hình WPMEC của DROO (pha B, `phase_b.py`, `h24.wpmec`):
  - giao thức ST (nửa huấn luyện của chính trace, 10 000 frame), 13 trace đi bộ × 10 seed, CSI trễ một frame (causal);
  - ánh xạ gain-proportional mà DROO dùng (`wpmec.trace_to_h`, R_ref = 50, sàn 10⁻³·h̄, như pha B); baseline CD (`wpmec.run_fixed(·, "CD")`).
  - T: nguyên trace. S: cùng π của `s1b.shuffle_perms` (train và test xáo riêng).
  - Q̂ = trung bình theo frame test của Q(chính sách)/tối ưu của frame (vét 2¹⁰ mode trên kênh thật của frame, tính lại cho từng ma trận test của mỗi nhánh).
- **Điểm cuối:** ΔQ̂ = Q̂_DROO − Q̂_CD (tuyệt đối, như E2-B) trên mỗi nhánh; d = ΔQ̂_T − ΔQ̂_S. Bootstrap như trên, seed từ 1100.
  - **Một kiểm định** (họ riêng của B6, không Holm), như cách B4, B3 được đếm.
- **Kiểm đường code:** Q̂ của DROO và CD ở nhánh T phải trùng kết quả pha B đã lưu (ST causal) theo từng (trace, seed).
- **Luật đọc:** in kết quả dù thế nào. CI của d chứa 0 thì viết đúng như vậy, không viết "không có hiệu ứng". Trong bài nói rõ DROO không có hàng đợi, nên đây là chính sách thứ hai được áp giao thức, không phải chính sách có hàng đợi thứ hai.
- **Nhánh J cho DROO** chỉ chạy nếu thời gian đo được của B6 cho thấy 130 job J mất dưới 10 phút trên 9 tiến trình. Nếu chạy thì cùng định nghĩa J như B7, chỉ mô tả.

### Đếm kiểm định

"About 36 primary tests" (v1.16) thành **39**: thêm hai phép của họ v1.17 (d_order, d_dep ở điều kiện gốc) và một phép của B6. Ngưỡng Bonferroni toàn bài khi đó là 0,05/39 ≈ 0,0013.

### Lưu

- `results/s5a/j_<điều kiện>/` và `results/s5a/droo/`: JSON theo job, **không commit** (chứa thống kê trace như S1b-6).
- Commit: `S5A_B7_REPORT.md`, `S5A_B6_REPORT.md`, các CSV kiểm định, bảng theo trace của d và ba kiểm của J theo môi trường.

### v1.17a (2026-12-07) — sửa định nghĩa J ở phần huấn luyện (ghi TRƯỚC mọi lượt chạy chính sách)

- **Phát hiện khi chạy ba kiểm của J** (`results/s5a/S5A_CHECKS.md`, chỉ dựng ma trận, chưa chạy chính sách nào): ma trận huấn luyện của T **không** có chu kỳ n.
  - Chuỗi lặp `t6.stream` dài L = 10 001 được dịch vòng theo L (o_i = 1000·i). Khi t + 1000·i ≥ L, thiết bị i bị quấn và vị trí của nó trong x lệch đi L mod n.
  - Vì vậy độ lệch giữa các thiết bị đổi theo t: trung vị 8 983 trên 10 001 hàng khác bản một chu kỳ.
  - Định nghĩa của v1.17 (n hàng đầu, xáo, lặp chu kỳ n) cho J một cấu trúc giữa thiết bị khác với T ở phần huấn luyện, đi ngược mục đích của J.
- **Định nghĩa mới cho phần huấn luyện:** J_train = H_T_train[ρ], với ρ là một hoán vị của cả L = 10 001 hàng, `default_rng([70 000 + seed, crc32(trace)]).permutation(L)`.
  - Mỗi hàng (vector N thiết bị) của T được giữ nguyên, multiset theo thiết bị trùng T chính xác, chỉ thứ tự hàng bị xáo.
  - ρ không phải π của S, vì π hoán vị n frame của phần, còn ma trận huấn luyện có L hàng. Việc ghép cặp J với S dựa trên trace, seed và đoạn test.
- **Đoạn test không đổi:** H_J = H_T[π], cùng π của S.
- **Kiểm (1) và (2) ở phần huấn luyện** nay so với toàn bộ L hàng của T.
- Mọi điều khác của v1.17 giữ nguyên.

## Sửa đổi v1.18 (2026-12-13) — S7a phần B: regret từng frame của LyDROO so với CD trên T, J, S (viết TRƯỚC mọi lượt chạy và phép tính của mục này)

**Khai trung thực:**
- Bản này được viết **sau khi đã biết mọi kết quả của bài**: tới v1.17, gồm d_order và d_dep ở ba điều kiện và twin DROO.
- Bối cảnh: bài bị Computer Networks từ chối (COMNET-D-26-10382, không có phản biện); prompt là `00_plan/PROMPT_S7a_ClaudeCode.md` (Cowork, 13-12).
- Phân tích này **mang tính thăm dò**:
  - không thuộc họ 39 phép thử chính, không Holm, không tính vào ngưỡng Bonferroni;
  - mọi khoảng tin cậy là mô tả.
- Người dùng chọn chạy cả ba điều kiện (13-12, trong phiên), với một điều kiện: phải kiểm tái lập (mục "Cổng kiểm") **trước** khi tính regret.
- Lúc viết, chưa chạy hay tính gì của mục này.

### Thiết kế

- **Phạm vi:** ba điều kiện như v1.17:
  - (a) rate mapping, tải 3;
  - (b) gain-proportional, tải 3;
  - (c) rate mapping, tải 2,0.

  Mỗi điều kiện có ba nhánh T, J, S × 13 trace đi bộ × 10 seed, tổng 1 170 lượt. Thiết lập: released settings, CSI trễ một frame, median normalisation, arrivals `default_rng(90 000 + seed)`, `np.random.seed(50 000 + seed)` trước lượt test. Chạy (a) trước.
- **Actor:**
  - Huấn luyện lại bằng đúng đường code của `s5a.job7` (`s5a.matrices`, `s1b.train_actor`) cho: (a) T, J, S; (b) J; (c) J.
  - Với (b) T, S và (c) T, S: nạp trọng số đã lưu (`results/s4c/b4/*.pt`, `results/s4c/b3/*.pt`) vào `lyenv.new_actor(seed)`, rồi test như trên.
  - Nếu nạp trọng số không tái lập đúng (xem "Cổng kiểm") thì DỪNG, không huấn luyện lại thay thế khi chưa hỏi người dùng.
- **Ghi trạng thái:** lượt test của LyDROO chạy bằng `lyenv.run("drl", …, learn=False)` **không sửa đổi**.
  - Trong lượt test, `lyenv.lyap_value` được bọc bởi một hàm ghi lại tham số (ĥ, Q, Y), mode và giá trị của mọi lần gọi rồi trả về đúng kết quả gốc. Hàm bọc không đổi quyết định nào.
  - Các lần gọi được chia theo frame bằng `log.calls`.
  - Mode LyDROO chọn ở frame t là mode có giá trị lớn nhất trong các ứng viên của frame đó (lấy cái đầu tiên khi bằng nhau, như `np.argmax` trong `run`).
- **Cổng kiểm** (yêu cầu của người dùng): trước mọi phép tính regret, với **mọi** lượt trong 1 170, so p95, mean delay và backlog_sum của LyDROO (`s1b.metrics`) với JSON đã lưu cùng (điều kiện, trace, seed, nhánh). Nguồn:
  - (a) T, S: `results/s1b/s1b6/{trace}__{seed}__causal__{arm}.json`;
  - J: `results/s5a/j_{orig,gain,load}/`;
  - (b), (c) T, S: `results/s4c/b4`, `results/s4c/b3`.

  Chỉ được đi tiếp khi mọi giá trị trùng (|hiệu| ≤ 1e-9). Có một lượt lệch thì **DỪNG và báo**, không tính regret, vì khi đó regret đo trên một chính sách khác với chính sách trong bài. Pha 1 (chạy và ghi trạng thái) không đọc hay tính G_CD.

### Định nghĩa (pha 2, chỉ chạy sau khi cổng kiểm đạt)

- **Trạng thái frame t:** s_t = (ĥ(t), Q(t), Y(t)), đúng như LyDROO thấy trong lượt của nó. Trong đó ĥ(t) = H[t] (CSI trễ một frame), Q(t) là hàng đợi dữ liệu, Y(t) là hàng đợi năng lượng ảo.
- **Hàm mục tiêu mỗi frame:** J(x; s) là phần tử đầu của `lyenv.lyap_value(x, ĥ, Q, Y, V = 20)`, tức `Algo1_NUM` của code gốc với trọng số w gốc. LyDROO (critic) và CD cùng tối đa hoá hàm này.
- **G_Ly(t) = J(x_Ly(t); s_t)**, với x_Ly(t) là mode LyDROO chọn.
- **G_CD(t) = J(x_CD(t); s_t)**, với x_CD(t) từ `lyenv.mode_coordinate_descent(ĥ, Q, Y, V = 20, max_iter = 3)` (như H2), tính tại s_t. Quỹ đạo vẫn là của LyDROO; CD không tác động lên trạng thái.
- **Regret:**
  - r_t = 100 · (G_CD(t) − G_Ly(t)) / G_CD(t) (%), cho các frame có G_CD(t) > 0;
  - frame có G_CD(t) ≤ 0 bị loại, và số frame này được báo;
  - r_t dương nghĩa là LyDROO kém hơn. r_t có thể âm, vì CD ba lượt quét không bảo đảm tối ưu.
- **Theo lượt:** R = trung bình r_t theo frame của lượt.

### Điểm cuối (mỗi điều kiện)

- **Regret trung bình theo nhánh:** R_T, R_J, R_S; trung bình theo trace của trung bình theo seed (`s1b.boot_cell`).
- **d_R = R_T − R_J**, hiệu ghép cặp theo (trace, seed). Mô tả thêm: R_J − R_S.
- **Regret theo mức hàng đợi:**
  - trong mỗi lượt, B(t) = Σ_i Q_i(t);
  - ngưỡng q1, q2 là `np.quantile(B, [1/3, 2/3])` của chính lượt đó;
  - thấp: B ≤ q1; giữa: q1 < B ≤ q2; cao: B > q2;
  - lấy trung bình r_t trong từng mức của lượt, rồi tính theo nhánh như trên. Mức nào rỗng trong một lượt thì là NaN.
- **Tỷ lệ bất đồng:** tỷ lệ frame có x_Ly(t) ≠ x_CD(t) (khác ở ít nhất một thiết bị), theo nhánh.
- **Bootstrap:** phân tầng môi trường → trace → seed, 10 000 lần, 95 % CI. Seed bootstrap từ 1200, tăng dần theo thứ tự cố định: điều kiện (a, b, c) × đại lượng (R_T, R_J, R_S, d_R, R_J − R_S, ba mức × ba nhánh, bất đồng × ba nhánh).

### Luật đọc (chép từ prompt, cố định trước)

1. CI của d_R nằm trên 0: "thứ tự thời gian làm quyết định mỗi frame kém đi" (cơ chế chất lượng quyết định).
2. CI của d_R chứa 0 trong khi d_order > 0: "quyết định mỗi frame kém như nhau trên cả hai nhánh; khoảng cách rộng ra do động học hàng đợi" (cơ chế cộng dồn).
   - "d_order > 0" nghĩa là CI của d_order theo p95 (v1.17) nằm trên 0, tức chỉ điều kiện (a).
   - Ở (b), (c), d_order không khác 0, nên luật 1–2 chỉ để mô tả.
3. R_S > 0 rõ rệt (CI nằm trên 0) ở mọi điều kiện: phần khoảng cách không cần thứ tự thời gian là do chất lượng tìm kiếm mỗi frame.
4. Kết quả mơ hồ thì viết là mơ hồ. Không thử thêm ngưỡng, định nghĩa hay biến thể sau khi thấy số.

### Lưu

- **Script:** `05_experiments/s7a.py` (lệnh `run`, `gate`, `regret`, `analyze`).
- **Không commit:** trạng thái theo lượt (`results/s7a/<cond>_<arm>/*.npz`, `*.json`).
- **Commit:** báo cáo cổng kiểm, `S7A_B_REPORT.md`, các CSV tổng hợp.
- **Thời gian ước lượng** (9 tiến trình, theo B7): khoảng 4,5–5 giờ cho 780 lượt huấn luyện lại; vài phút cho 260 lượt nạp trọng số; pha 2 vài phút.
