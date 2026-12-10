# Báo cáo thành viên v1 · Day 24

## Thinh (L2 · T, L5 · K1, L1 · K2)

**Đã làm trên L2.** Dùng bản K2 vòng 1 làm đầu vào cho lượt T vòng 2. Đã đối chiếu 13 cờ của script v1 trên 79 hộp. Bật cờ che khuất cho Car `6193` ở `s02f10` theo ảnh cam01/cam03. Bốn cờ E2 đã được soi bằng LiDAR và camera, chưa có đủ bằng chứng để chỉnh đáy. Bản `r2_L2_T.csv` đã có trên repo để Long kiểm K1 và Hưng kiểm K2. [Kết quả cổng QC](script_report.md#cổng-qc-vòng-2--l2-tác-giả)

| Chỉ số E2 trên L2 | Giá trị |
| --- | --- |
| Vòng 1, lỗi E2 do K1/K2 ghi nhận | 6 trên 76 hộp T, tương đương 0,79 trên 10 hộp |
| Mục tiêu vòng 2 | Giảm ít nhất 50% theo tỷ lệ trên 10 hộp T |
| Vòng 2 | Bản T có 79 hộp. Chờ lỗi đã xác nhận trong audit K1/K2. Với 79 hộp, tối đa 3 lỗi E2 sẽ đạt mục tiêu |
| Mức đạt | Chờ đủ audit vòng 2. So tỷ lệ chưa làm tròn khi tính mức đạt |

Vòng 1 Hưng kiểm K1 và Long kiểm K2 trên L2. Vòng 2 đảo thứ tự hai người kiểm. Mẫu số đổi từ 76 lên 79 hộp, nên báo cáo dùng cùng đơn vị lỗi trên 10 hộp.

**Kiểm chéo vòng 2.** Lượt K1 trên L5 chờ bản T của Hùng. Lượt K2 trên L1 chờ bản K1 của Hưng. Cập nhật sau khi nhận và kiểm trực tiếp trên đúng bộ snapshot.

## Long (L4 · T, L2 · K1, L3 · K2)

**Đã làm trên L4 (lượt T vòng 2).** Dùng `r1_L4_K2.csv` (102 hộp) làm đầu vào, áp dụng `guideline_v1.md` (`CR-01`, `CR-02`) và chạy cổng QC `checks.py` v1 trước khi chuyền. Soi toàn bộ hướng xe làn ngược chiều trên camera và độ hở đáy cục bộ: phát hiện và sửa trước khi chuyền 5 hộp gồm đảo ngược 180° cho Car `5989` (`s04f30`, `cam09` thấy đèn hậu đi hướng `+y`, đổi `yaw` từ `272°` sang `92°`), chỉnh hướng và hạ đáy Car `6016` (`s04f10`, `yaw` `57° → 87°`, hạ `z` `-0,22 m`), và hạ đáy sát mặt đường 3 hộp sát ngưỡng (`5938` ở `s04f00`, `5943` ở `s04f10`, `5997` ở `s04f40`, độ hở `0,24–0,29 m`). Chạy lại `checks.py` v1 trên `r2_L4_T.csv` (102 hộp) còn đúng 5 cờ nhiễu đã xác minh bằng LiDAR + camera (`6010` người đi bộ thật bị xe `5939` chắn tia; `5967`, `5970`, `5978` che khuất/dốc làn thấp; `5969` cờ `R_HEADING` biên làn đã kiểm `cam06`). Bản `r2_L4_T.csv` đã có trên repo để Viet kiểm K1 và Hun kiểm K2.

| Chỉ số `E1 + E2` trên L4 | Giá trị |
| --- | --- |
| Vòng 1, lỗi `E1 + E2` do K1/K2 ghi nhận | 8 trên 102 hộp T (7 `E2`, 1 `E1`), tương đương 0,78 trên 10 hộp |
| Mục tiêu vòng 2 | Giảm ít nhất 50%, còn ≤ 0,39 lỗi trên 10 hộp T |
| Vòng 2 | Bản T có 102 hộp. Chờ kết quả kiểm K1 (Viet) và K2 (Hun) trong `audit_log_r2.csv` (tối đa 3 lỗi để đạt mục tiêu) |
| Mức đạt | Chờ đủ audit vòng 2 trên L4 |

Vòng 1 Hun kiểm K1 và Viet kiểm K2 trên L4; vòng 2 đảo vai thành Viet (K1) và Hun (K2). Số hộp T giữ nguyên 102 trên cùng 6 frame `s04f00`–`s04f50`, cùng đơn vị lỗi trên 10 hộp.

**Kiểm chéo vòng 2.**
- **K1 trên L2 của Thinh (`r2_L2_K1.csv`):** Đã soi toàn bộ 13 cờ của `checks.py` v1 và các xe làn cắt trên `r2_L2_T.csv` (79 hộp) bằng ảnh chiếu 3D lên camera + BEV/Side view. Xác nhận **0 lỗi `E2`** trên cả 4 cờ `R_DAY` (`72277`, `72279`, `72281`, `72301`, độ hở cục bộ `0,08–0,26 m` < ngưỡng `0,30 m`), giữ nguyên 3 xe buýt (`72253`, `72270`, `72271` theo `CR-03`/`CR-04`) và 2 xe ở xa (`6193`, `72304` theo `CR-05`). Xóa 3 hộp `Cyclist` (`72291`, `72292`, `72293` ở `s02f20`, có cờ `R_SIZE` `l = 0,85–1,02 m`) vì ảnh `cam01` ở 15–25 m xác nhận là xe máy đỗ trống trên vỉa hè không có người (không thỏa `R-V1-01`). Xuất `r2_L2_K1.csv` (76 hộp) và ghi 3 dòng `luot=2` vào `audit_log_r2.csv` để bàn giao Hung kiểm K2.
- **K2 trên L3 của Hung:** Đang chờ bản `r2_L3_K1.csv` từ Hun.
