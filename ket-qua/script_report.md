# Báo cáo script · Day 24

## Vòng 1 · Toàn nhóm (L1–L5)

Đã chạy chín luật trong `checks.py` (`R_DAY`, `R_SIZE`, `R_PTS`, `R_DUP`, `R_GROUND_ONLY`, `R_YAW_PCA`, `R_HEADING`, `R_CENTER`, `R_COVERAGE`) trên đủ 10 snapshot `r1_L1..L5_{T,K1}` bằng `scripts/script_eval.py`.

| Chỉ số | Kết quả |
| --- | ---: |
| Lỗi audit đối chiếu được | 40 |
| Cờ script | 159 |
| Cờ khớp audit | 20 |
| Recall toàn phần | 20/40 = 50,0% |
| Precision tối thiểu theo audit | 20/159 = 12,6% |
| Recall / Precision `E1` (`R_HEADING` + `R_YAW_PCA`) | 9/11 = 81,8% / 9/55 = 16,4% |
| Recall / Precision `E2` (`R_DAY`) | 10/15 = 66,7% / 10/59 = 16,9% |
| Recall / Precision `E3` (`R_SIZE` + `R_COVERAGE`) | 1/2 = 50,0% / 1/29 = 3,4% |
| Recall / Precision `E4` | 0/1 = 0,0% / `null` (script không sinh cờ `E4`) |
| Recall / Precision `E6` (`R_PTS` + `R_DUP` + `R_GROUND_ONLY`) | 0/11 = 0,0% / 0/4 = 0,0% |
| Recall / Precision `E7` (`R_CENTER`) | `null` (không có lỗi E7 đã xác nhận) / 0/12 = 0,0% |

Tám ghi chú L5 chưa xác nhận hoặc chưa chốt nằm trong [l5_review_notes.csv](l5_review_notes.csv). Có 24 dòng ngoài tập đối chiếu (`E5 = 21` dòng thiếu hộp, `E6 = 3` dòng của L3 có `box_id` nằm trong bản T cũ). Precision là cận dưới vì các cờ chưa ghi trong audit có thể chứa lỗi thật chưa được K1/K2 ghi hết. Với `E4`, precision là `null` do mẫu số số cờ bằng 0.

### Minh họa luật mới & tinh chỉnh
- **Luật mới `R_HEADING` (`E1`):** Bắt xung đột hướng ngược nhau > 135° giữa các xe cùng làn, đạt `8/46 = 17,4%` precision tối thiểu và nâng recall `E1` lên `9/11 = 81,8%` (ví dụ: bắt đúng ca ngược đầu `72363` ở `s03f20` trong `r1_L3_K2.csv`).
- **Tinh chỉnh `R_CENTER` (`E7`):** Nâng ngưỡng phủ điểm lên 75% giúp giảm cờ nhiễu `E7` trên toàn tập xuống còn 12 cờ.
- **Luật `R_DAY` (`E2`):** Khớp đúng ca `6743` (`s01f00`, đáy cao 0,32 m); sau khi K1 hạ hộp, cờ `E2` biến mất.

Số đo vòng 2 sẽ chạy lại khi đủ bộ snapshot `r2_L1..L5_{T,K1}` và `audit_log_r2.csv`.

## Chuẩn bị vòng 2 · L2

Chạy script trên bản K2 của L2 có 79 hộp và nhận 37 cờ (bản v0), gồm 4 cờ E2, 5 cờ E3, 2 cờ E6 và 26 cờ E7; sau khi áp dụng `checks.py` v1 chỉ còn 13 cờ. Đã đối chiếu bốn cờ E2 bằng LiDAR và camera: ba hộp `72277`, `72279` và `72301` lệch khoảng 0,18–0,23 m so với trung vị các điểm nền lân cận đã chọn; hộp `72281` thiếu điểm nền sát vật nên chưa đủ bằng chứng chỉnh đáy theo ngưỡng 0,30 m.

## Cổng QC vòng 2 · L2 tác giả

Bản `r2_L2_T.csv` có 79 hộp trên 6 frame. Dựa trên cam01/cam03, bật `occluded=1` cho Car `6193` ở `s02f10`, do bị xe lân cận và lan can che khuất. Cổng QC v1 còn 13 cờ sau khi xuất bản T.

| Cờ | Quyết định |
| --- | --- |
| E2 · 4 | Ba ca có chênh đáy 0,18–0,23 m theo điểm nền gần. Ca 72281 thiếu điểm nền sát vật, chuyển phân xử. |
| E3 · 5 | Hai Bus 72253, 72270 có thân xe dài và ảnh chỉ thấy một phần biên. Ba Cyclist 72291–72293 nằm gần các xe khác, cần phân biệt phần điểm của từng vật trước khi chỉnh kích thước. |
| E6 · 2 | Camera có xe tại 6193 và 72304, dù số điểm LiDAR trong hộp thấp. Giữ hộp theo v1. |
| E7 · 2 | Bus 72270 và 72271 có mặt hông hoặc đuôi chiếm ưu thế trong LiDAR. Giữ tâm, ghi nhận `partial-visibility`. |

Bàn giao L2 cho Long (K1), sau đó Hưng (K2). Kết quả trên là cổng QC của bản tác giả, số lỗi E2 dùng đo cải thiện sẽ lấy từ audit K1/K2.

## Vòng 2 · Kết quả cổng QC v1 & Audit vòng 2

Đã áp dụng `checks.py` v1 (9 luật sau `CR-01`..`CR-05`) làm cổng QC trước khi chuyền và đo lại trên `r2_{L2,L3,L4}_{T,K1}` (6 snapshot có dữ liệu LiDAR `sequence_02`–`04` trên máy chạy) cùng kiểm tra hình học/hướng (`R_SIZE`, `R_DUP`, `R_HEADING`) trên `r2_{L1,L5}_{T,K1}`:

| Phần việc (vòng 2) | Hộp bản T | Cờ bản T | Hộp bản K1 | Cờ bản K1 | Lỗi audit vòng 2 | Ghi chú cổng QC |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **L1** (hình học/hướng) | 87 | 0 | 87 | 0 | 0 | Đảo 4 ca `E1` ngược 180° (`72422`, `72449`, `72470`, `72491`) ngay ở lượt T |
| **L2** (đủ 9 luật LiDAR) | 79 | 13 | 76 | 10 | 3 (`E6`) | 4 cờ `E2` đều < 0,30 m; 3 cờ `R_SIZE` (`72291`–`72293`) dẫn tới phát hiện 3 xe máy đỗ trống không người (`E6`) |
| **L3** (đủ 9 luật LiDAR) | 81 | 3 | 81 | 3 | 0 | 2 cờ `R_YAW_PCA` + 1 cờ `R_COVERAGE` Bus `72388` đều đã xác minh là cờ nhiễu |
| **L4** (đủ 9 luật LiDAR) | 102 | 5 | 102 | 5 | 0 | Đã sửa `5989` (ngược 180°), `6016`, `5938`, `5943`, `5997` trước khi chuyền; còn 5 cờ nhiễu |
| **L5** (hình học/hướng) | 56 | 0 | 56 | 0 | 0 | Chuẩn hóa bề rộng 2 Truck `17908`, `17983` (`3,23 → 2,60 m`) ngay ở lượt T |
| **Tổng L2–L4 (6 snapshot LiDAR)** | — | **21** | — | **18** | **3** | Tổng 39 cờ duy nhất (giảm mạnh so với 159 cờ vòng 1) |

* **Đánh giá Recall / Precision vòng 2 (trên tập đối chiếu L2–L4):**
  * **Khớp đúng cặp `(frame, box_id, ma_loi)`:** `0/3 = 0,0%` (precision `0/39 = 0,0%`), do 3 lỗi trong `audit_log_r2.csv` (`72291`, `72292`, `72293`) được script gắn mã **`E3` (`R_SIZE`)** vì chiều dài quá ngắn (`0,85–1,02 m`), còn khi K1 soi `cam01` xác định bản chất là hộp thừa xe máy đỗ không người nên phân loại **`E6`**.
  * **Khớp theo hộp `(frame, box_id)`:** **`3/3 = 100,0%`** (precision tối thiểu theo hộp `3/39 = 7,7%`), cho thấy cổng QC v1 chỉ ra đúng 100% hộp lỗi cần K1 soi ảnh.
  * Với `E1`, `E2`, `E4`, `E7`: số lỗi audit vòng 2 bằng `0` nên recall là `null` (mẫu số bằng 0) do tác giả đã sửa sạch trước khi chuyền nhờ cổng QC v1.
