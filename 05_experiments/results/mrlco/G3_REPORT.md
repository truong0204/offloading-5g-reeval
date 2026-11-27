# MRLCO: G3 trên setting gốc (prereg v1.2 + v1.2a)

Chạy 2026-11-21 20:52 → 2026-11-22 14:16. Môi trường: Kaggle CPU, kernel private; Python 3.7.12, TF 1.15.5, numpy 1.18.5 (danh sách gói đầy đủ ở `env_*` của từng thư mục seed, đã git-ignore).
Repo gốc: linkpark/metarl-offloading @ a55094f.
- Huấn luyện: `meta_trainer.py` 2 000 meta-iteration, chia 2 phiên × 1 000 vòng, lưu và nạp lại toàn bộ biến TF cùng trạng thái RNG.
- Đánh giá: `meta_evaluator.py` 21 vòng tinh chỉnh (0–20) trên `offload_random20_12`, 7 Mbps hằng.
- Tập này **không** nằm trong 19 tập DAG huấn luyện của `meta_trainer.py` (các tập 4, 8, 12, 16, 20, 24 bị bỏ khỏi train).

Baseline do chính evaluator in ra, giống hệt nhau ở mọi seed vì dữ liệu tất định:
- Greedy 802,46 ms, theo `task_finish_time_batch`; và 808,92 ms, theo `finish_time` của chính `greedy_solution`.
- All-remote 1 052,01 ms; all-local 1 478,06 ms.
- Prereg không chỉ rõ dùng dòng greedy nào, nên **dùng giá trị chặt hơn (802,46)**.

| Seed | MRLCO, vòng 0 | MRLCO, vòng 20 (cuối) | so greedy 802,46 | so greedy 808,92 | < all-remote | < all-local |
|---|---|---|---|---|---|---|
| 0 | 677,0 | **661,3** | −17,6 % | −18,3 % | có | có |
| 1 | 673,7 | **653,1** | −18,6 % | −19,3 % | có | có |
| 2 | 724,9 | **699,6** | −12,8 % | −13,5 % | có | có |
| Trung bình | | **671,3** | **−16,3 %** | −17,0 % | có | có |

**G3 MRLCO: PASS.** Tiêu chí (i)–(iii) của v1.2 đạt ở trung bình và ở 3/3 seed.
- Mức giảm so với greedy (báo thêm, không phải điều kiện) là 12,8–18,6 %. Con số này nằm trong phạm vi "up to 25 percent" của abstract.
- Bảng 3 của bài xuất bản cho MRLCO sau 20 bước giảm 6,7–15,5 % so với Greedy trên các tập test khác. Hai bên không so trực tiếp được vì khác tập test và khác tốc độ truyền.

**Ghi chú (không ảnh hưởng tiêu chí):**
1. Trong log huấn luyện, latency của policy lấy mẫu (stochastic) trên các tập **train** ở vòng 1 999 là 959, 827 và 939 ms. Các giá trị này cao hơn greedy trên cùng tập train (843, 821 và 813 ms).
   - Con số giữa chừng ở vòng 999 (847, 1 020 và 868 ms) cũng là loại số này.
   - Đây không phải phép đo của G3. Bài gốc và evaluator báo latency sau tinh chỉnh trên tập test.
   - Dù vậy, chênh lệch này cần được nêu khi viết, vì nó cho thấy kết quả phụ thuộc vào bước tinh chỉnh và vào tập đánh giá.
2. Ngay ở vòng 0, trước tinh chỉnh, MRLCO đã thấp hơn greedy (674–725 so với 802 ms) trên tập test.
3. Sai khác duy nhất so với một lượt liền mạch: dòng ngẫu nhiên phía op của TF được khởi động lại ở phiên 2 (prereg v1.2a).
4. Thời gian: khoảng 29 600 s huấn luyện mỗi phiên mỗi seed, khoảng 216 s đánh giá.

Theo prereg v1.2, thiết kế trace-driven cho MRLCO (thay `bandwidth_up/dl` hằng bằng trace) **bây giờ mới được phép viết**, ở dạng sửa đổi prereg mới. Việc này chờ người dùng xác nhận.
