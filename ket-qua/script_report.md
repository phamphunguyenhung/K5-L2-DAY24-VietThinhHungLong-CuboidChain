# Báo cáo script · Day 24

## Vòng 1 · Toàn nhóm (L1–L5)

Đã chạy chín luật trong `checks.py` (`R_DAY`, `R_SIZE`, `R_PTS`, `R_DUP`, `R_GROUND_ONLY`, `R_YAW_PCA`, `R_HEADING`, `R_CENTER`, `R_COVERAGE`) trên đủ 10 snapshot `r1_L1..L5_{T,K1}` bằng `scripts/script_eval.py`.

| Chỉ số | Kết quả |
| --- | ---: |
| Lỗi audit đối chiếu được | 48 |
| Cờ script | 159 |
| Cờ khớp audit | 22 |
| Recall toàn phần | 22/48 = 45,8% |
| Precision tối thiểu theo audit | 22/159 = 13,8% |
| Recall / Precision `E1` (`R_HEADING` + `R_YAW_PCA`) | 9/11 = 81,8% / 9/55 = 16,4% |
| Recall / Precision `E2` (`R_DAY`) | 10/15 = 66,7% / 10/59 = 16,9% |
| Recall / Precision `E3` (`R_SIZE` + `R_COVERAGE`) | 3/4 = 75,0% / 3/29 = 10,3% |
| Recall / Precision `E4` | 0/1 = 0,0% / `null` (script không sinh cờ `E4`) |
| Recall / Precision `E6` (`R_PTS` + `R_DUP` + `R_GROUND_ONLY`) | 0/11 = 0,0% / 0/4 = 0,0% |
| Recall / Precision `E7` (`R_CENTER`) | 0/6 = 0,0% / 0/12 = 0,0% |

Có 24 dòng ngoài tập đối chiếu (`E5 = 21` dòng thiếu hộp, `E6 = 3` dòng của L3 có `box_id` nằm trong bản T cũ). Precision là cận dưới vì các cờ chưa ghi trong audit có thể chứa lỗi thật chưa được K1/K2 ghi hết. Với `E4`, precision là `null` do mẫu số số cờ bằng 0.

### Minh họa luật mới & tinh chỉnh
- **Luật mới `R_HEADING` (`E1`):** Bắt xung đột hướng ngược nhau > 135° giữa các xe cùng làn, đạt `8/46 = 17,4%` precision tối thiểu và nâng recall `E1` lên `9/11 = 81,8%` (ví dụ: bắt đúng ca ngược đầu `72363` ở `s03f20` trong `r1_L3_K2.csv`).
- **Tinh chỉnh `R_CENTER` (`E7`):** Nâng ngưỡng phủ điểm lên 75% giúp giảm cờ nhiễu `E7` trên toàn tập xuống còn 12 cờ.
- **Luật `R_DAY` (`E2`):** Khớp đúng ca `6743` (`s01f00`, đáy cao 0,32 m); sau khi K1 hạ hộp, cờ `E2` biến mất.

Số đo vòng 2 sẽ chạy lại khi đủ bộ snapshot `r2_L1..L5_{T,K1}` và `audit_log_r2.csv`.

## Chuẩn bị vòng 2 · L2

Chạy script trên bản K2 của L2 có 79 hộp và nhận 37 cờ (bản v0), gồm 4 cờ E2, 5 cờ E3, 2 cờ E6 và 26 cờ E7; sau khi áp dụng `checks.py` v1 chỉ còn 13 cờ. Đã đối chiếu bốn cờ E2 bằng LiDAR và camera: ba hộp `72277`, `72279` và `72301` lệch khoảng 0,18–0,23 m so với trung vị các điểm nền lân cận đã chọn; hộp `72281` thiếu điểm nền sát vật nên chưa đủ bằng chứng chỉnh đáy theo ngưỡng 0,30 m.
