# H24 · Tái lập chính sách trên setting gốc (T3, cổng G3)

Cập nhật: 2026-11-21. Ngưỡng và tiêu chí: `prereg.md` mục G3 (commit `9df1618`). Code gốc không sửa; runner và shim: `04_code/third_party/PATCHES.md`.
Máy: Apple M5, 10 nhân, macOS 26.6 arm64; Python 3.12.16, numpy 2.2.6, torch 2.7.1 (CPU). Dữ liệu thô: `05_experiments/results/repro_summary.csv`.
Con số "gốc" lấy từ **bản arXiv**. **Đã đối chiếu bản xuất bản (2026-11-22)**: DROO TMC §1, LyDROO TWC §VI-B, MRLCO TPDS abstract và Bảng 3; cả ba câu trích khớp nguyên văn (`01_lit/fulltext_notes.md`). Lưu ý: bài LyDROO xuất bản dùng mạng 120/80 neuron, xác nhận lệch repo↔bài ở ghi chú 2.

| Chính sách | Repo @ commit | Setting gốc | Chỉ số gốc (nguồn, trích) | Tái lập (10 seed) | Lệch | G3 |
|---|---|---|---|---|---|---|
| P1 DROO | revenol/DROO @ 563d6c7 | N=10, 30 000 frame, `data_10.mat`, test 20 % | Q̂ so với CD: "on average the DROO algorithm achieves over 99.5% of the computation rate of the existing near-optimal benchmark method" (arXiv 1808.01977 v1, Sec. 1) | Q̂ = **0,99953** (SD 0,00004; min 0,99944; max 0,99959) | thoả cận > 0,995 ở mọi seed | **PASS** |
| P2 LyDROO | revenol/LyDROO @ d1084ab | N=10, λ=3 Mbps, γ=0,08 W, V=20, 10 000 frame (Sec. VI, Fig. 5) | Chỉ định tính/hình: hàng đợi ổn định, đạt ràng buộc công suất 0,08 W; "converges … after around t = 7,500" (arXiv 2010.01370, Sec. VI-B) | công suất TB 2 500 frame cuối **0,0790 W** (SD 0,0003); tốc độ xử lý/WD **3,007** vs đến 3,004 Mbps; độ dốc hàng đợi **−0,004 Mb/frame** (SD 0,007); hàng đợi TB 69,2 Mb (min 42,7, max 176,9) | 10/10 seed đạt cả 3 tiêu chí prereg | **PASS (theo tiêu chí định tính đã đăng ký)**. Chưa so được độ dài hàng đợi với Fig. 5 vì không có số |
| P3 MRLCO | linkpark/metarl-offloading @ a55094f | DAG 20 task, seq2seq, `bandwidth_up = 7.0` Mbps hằng; Kaggle CPU, py3.7/TF 1.15.5; 2 000 meta-iter chia 2 phiên | "reduce the latency by up to 25 percent compared to three baselines" (TPDS abstract); tiêu chí thay thế prereg v1.2 | latency sau 20 vòng tinh chỉnh trên tập test `offload_random20_12`: **661,3 / 653,1 / 699,6 ms** (3 seed), TB 671,3; greedy 802,46, all-remote 1 052, all-local 1 478 | −12,8 đến −18,6 % so với greedy (TB −16,3 %) | **PASS** (3/3 seed và trung bình) — `results/mrlco/G3_REPORT.md` |
| P4 DEAT | huzheyuan740/DEAT @ 55396b1 | `config.py`: 25 000 episode × 4 thuật toán × 20 cấu hình JSON | `[Cần tìm trích dẫn thực tế về con số chính của DEAT]` — bài TMC closed, OpenAlex không có bản OA/arXiv | **không chạy** | — | **BLOCKED**: không có con số gốc để so; chi phí ước lượng lớn. Repo không LICENSE |
| P5 Causal RL (Xu 2025) | — | — | — | — | — | **LOẠI**: không xác nhận được code công khai (`01_lit/fulltext_notes.md`) |

## Ghi chú cho G3

1. DROO đạt nhưng **không cho thông tin về tính tổng quát**: test 20 % lấy cùng phân phối kênh i.i.d. với tập train, và script gốc **vẫn học tiếp trên frame test** (`mem.encode` chạy cả ở pha test).
2. LyDROO: lệch repo↔bài về cấu trúc mạng (bài: 120/80 neuron; repo: 256/128) và `n` (repo 500, bài 10 000). Chúng tôi giữ mạng của repo, đặt `n` theo bài (ghi ở PATCHES.md).
3. Với cả hai, thời gian mỗi frame trên máy này: DROO ≈ 2,6 ms/frame (in bởi script gốc), LyDROO ≈ 13 ms/frame (133,7 s / 10 000 frame, seed 0). Không so với con số CPU trong bài (khác phần cứng).
4. Kết luận cho bảng chính hiện tại: chỉ **P1, P2** đủ điều kiện. Bài audit với 2 chính sách cùng nhóm tác giả (DROO ⊂ LyDROO) là **mỏng** — xem câu hỏi gửi anh/chị.
