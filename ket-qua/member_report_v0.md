# Báo cáo thành viên v0

## Long (L4)

**Đã làm ở vòng 1 (lượt T):** sửa pre-label 6 frame `s04f00`–`s04f50`, từ 81 hộp (`r0_L4.csv`) thành 102 hộp (`r1_L4_T.csv`): thêm 22 (`E5`), xóa 1 (`E6`), quay lại 9 hộp ngược đầu (`E1`), đổi lớp 2 (`E4`), chỉnh đáy 6 (`E2`) và chiều dài 4 (`E3`), bật `occluded` cho 33 (`E8`).

**Dùng AI:** Claude Code đề xuất và nạp toàn bộ bản sửa lượt T vào CVAT. Đã kiểm lại bằng `checks.py` và ảnh chiếu camera do AI thực hiện. Long chưa soi tay từng hộp. Một số hộp thêm (xe ở xa, hộp bị che, người không có điểm LiDAR) là ước lượng, cần K1/K2 phân xử.

**Thay đổi sẽ thử ở vòng 2:** trước khi chuyền, soi riêng hai việc trên từng frame: hướng đầu xe bằng camera cạnh bên (`E1`) và vật bị sót bên kia hàng rào, sau xe khác (`E5`).

**Chỉ số:** số lỗi `E1` + `E5` mà K1 và K2 tìm thấy trên 10 hộp của `r*_L4_T.csv`.

**Mục tiêu:** vòng 2 giảm ít nhất 50% so với vòng 1. Số nền vòng 1 điền sau khi có `audit_log_r1.csv`.

## Hung (L3 · T; K1 trên L2 của Thinh; K2 trên L3)

**Đã làm ở vòng 1 (lượt T):** sửa pre-label 6 frame `s03f00`–`s03f50`, từ 70 hộp (`r0_L3.csv`) thành 68 hộp (`r1_L3_T.csv`): thêm 5 (`E5`): Bus ở `s03f30`, Cyclist xe máy ở `s03f40`, van ở `s03f10`, Truck (minibus) ở `s03f20` và hộp van 72242 ở `s03f00` (đã chỉnh dài 4,7 m và đảo hướng); xóa 7 hộp ma nằm trên bụi cây hoặc lan can (`E6`); đảo hướng 2 xe ngược 180° (`E1`, 72194 và 72220); hạ nguyên khối 11 hộp lơ lửng hơn 0,3 m (`E2`).

**Đã làm ở lượt K1 (L2 của Thinh):** nạp `r1_L2_T.csv` vào task CVAT riêng, so LiDAR và camera từng hộp. Chỉ giữ 7 thay đổi có bằng chứng: xóa 1 hộp ma (`E6`) và hạ 6 hộp lơ lửng 0,3–0,8 m (`E2`), xuất `r1_L2_K1.csv` và ghi 7 dòng vào `audit_log_r1.csv`.

**Đã làm ở lượt K2 (L3):** nạp `r1_L3_K1.csv` của Long, soi camera cả 15 hộp Long thêm (`6104`–`6118`): giữ lại hết. Ba hộp xe nằm sau chiếc Mercedes (`6105`, `6108`, `6118`) chỉ thấy nóc xe bằng LiDAR (27–68 điểm), đánh dấu cần phân xử. Sửa 4 chỗ K1 bỏ sót: đảo hướng 72220 (`E1`), xóa 72240 và 72241 (`E6`), hạ 72202 (`E2`). Xuất `r1_L3_K2.csv` (81 hộp) và ghi 4 dòng `luot=3`.

**Dùng AI:** Claude Code dựng ảnh BEV và chiếu camera, đề xuất hộp và nạp vào CVAT. Mỗi hộp xóa, thêm hoặc đảo hướng đều soi lại ảnh camera. Một công cụ tự sửa (kẹp kích thước vào Bảng 4.3, dời tâm theo điểm nhìn thấy) làm nhãn tệ hơn trên Bus, Cyclist và xe nhìn đuôi. Đã hoàn tác và ghi vào `edgecases.md`. Không dùng tự động cho kích thước, tâm, hướng nữa.

**Thay đổi sẽ thử ở vòng 2:** thêm luật `rule_heading` vào `checks.py` bắt `E1` ngược 180° (xe cùng làn phải cùng hướng, xe ở phía trước quay mặt về ego), và trước khi chuyền soi camera hướng đầu của mọi xe ở làn ngược chiều.

**Chỉ số:** số lỗi `E1` mà K1 và K2 tìm thấy trên 10 hộp của `r1_L3_T.csv`.

**Số nền vòng 1:** 6 lỗi `E1` (5 do Long ở K1, 1 do Hưng ở K2) trên 70 hộp, tức 0,86 lỗi mỗi 10 hộp.

**Mục tiêu:** vòng 2 giảm ít nhất 50%, còn ≤ 0,43 lỗi mỗi 10 hộp.
