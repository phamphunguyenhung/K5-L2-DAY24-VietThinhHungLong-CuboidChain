# Báo cáo thành viên v0

## Long (L4 · T; K1 trên L3 của Hung; K2 trên L2 của Thinh)

**Đã làm ở vòng 1 (lượt T trên L4):** sửa pre-label 6 frame `s04f00`–`s04f50`, từ 81 hộp (`r0_L4.csv`) thành 102 hộp (`r1_L4_T.csv`): thêm 22 (`E5`), xóa 1 (`E6`), quay lại 9 hộp ngược đầu (`E1`), đổi lớp 2 (`E4`), chỉnh đáy 6 (`E2`) và chiều dài 4 (`E3`), bật `occluded` cho 33 (`E8`). Sau đó chạy hạ đáy 2 hộp `E2` (`5976`, `5980`) theo cờ K1 của Hun (`r1_L4_K1.csv`) và nạp bản sửa K2 cho 8 hộp (`r1_L4_K2.csv`, giữ nguyên 102 hộp) sau khi đối chiếu bản nháp của Viet bằng LiDAR + camera (5 `E2`, 1 `E1` ngược 180° trên Truck `6021`, 1 `E3`/`E7` trên Bus `6026`, 1 `E8` trên `5984`; loại trừ các cờ nhiễu `partial-visibility` và xác nhận `5984`, `5980`, `6010` là vật thật).

**Đã làm ở lượt K1 (L3 của Hung):** kiểm `r1_L3_T.csv` bằng LiDAR và ảnh chiếu camera, xuất `r1_L3_K1.csv` (83 hộp) và ghi 31 dòng `luot=2` trong `audit_log_r1.csv` (thêm các vật bị sót `E5`, sửa hướng ngược `E1`, hạ đáy `E2`, sửa chiều dài `E3`, xóa hộp ma trên bụi cây/cột `E6`).

**Đã làm ở lượt K2 (L2 của Thinh):** kiểm `r1_L2_K1.csv` (75 hộp) bằng LiDAR và camera, xuất `r1_L2_K2.csv` (79 hộp) và ghi 15 dòng `luot=3` trong `audit_log_r1.csv`: thêm 6 vật bị sót (`E5`), xóa 2 hộp ma trên bụi cây (`E6`), sửa 5 ca hướng (`E1`), đổi lớp 1 (`E4`), chỉnh kích thước 1 (`E3`).

**Dùng AI:** Claude Code / Antigravity hỗ trợ dựng ảnh chiếu camera, BEV, Side/Front view, đo LiDAR và nạp bản sửa vào CVAT/snapshot. Ở lượt T vòng 1 Long chưa soi tay kỹ toàn bộ đáy hộp và hướng xe làn ngược chiều nên còn sót 7 lỗi `E2` và 1 lỗi `E1` (180°). Ở lượt K2 đã đối chiếu trực tiếp cả ảnh chiếu 3D lên camera lẫn Side/Front view cho từng ca trước khi sửa.

**Thay đổi sẽ thử ở vòng 2:** trước khi chuyền `r2_L4_T.csv`, bắt buộc chạy cổng QC `ket-qua/checks.py` v1 (`R_DAY` + `R_HEADING`), soi Side/Front view đối chiếu mặt đường liền kề cùng làn (`CR-01`) để xử lý triệt để hộp lơ lửng > 0,30 m, và kiểm camera đèn pha/kính lái cho mọi xe ở làn ngược chiều (`CR-02`).

**Chỉ số:** số lỗi `E1` + `E2` mà K1 và K2 tìm thấy trên 10 hộp của `r*_L4_T.csv`.

**Số nền vòng 1:** 8 lỗi (7 `E2`: 2 ở K1 + 5 ở K2; 1 `E1` ở K2 trên Truck `6021`) trên 102 hộp của `r1_L4_T.csv`, tương đương **0,78 lỗi mỗi 10 hộp**.

**Mục tiêu:** vòng 2 giảm ít nhất 50%, còn **≤ 0,39 lỗi mỗi 10 hộp**.

## Hung (L3 · T; K1 trên L2 của Thinh; K2 trên L3)

**Đã làm ở vòng 1 (lượt T):** sửa pre-label 6 frame `s03f00`–`s03f50`, từ 70 hộp (`r0_L3.csv`) thành 68 hộp (`r1_L3_T.csv`): thêm 5 (`E5`): Bus ở `s03f30`, Cyclist xe máy ở `s03f40`, van ở `s03f10`, Truck (minibus) ở `s03f20` và hộp van 72242 ở `s03f00` (đã chỉnh dài 4,7 m và đảo hướng); xóa 7 hộp ma nằm trên bụi cây hoặc lan can (`E6`); đảo hướng 2 xe ngược 180° (`E1`, 72194 và 72220); hạ nguyên khối 11 hộp lơ lửng hơn 0,3 m (`E2`).

**Đã làm ở lượt K1 (L2 của Thinh):** nạp `r1_L2_T.csv` vào task CVAT riêng, so LiDAR và camera từng hộp. Chỉ giữ 7 thay đổi có bằng chứng: xóa 1 hộp ma (`E6`) và hạ 6 hộp lơ lửng 0,3–0,8 m (`E2`), xuất `r1_L2_K1.csv` và ghi 7 dòng vào `audit_log_r1.csv`.

**Đã làm ở lượt K2 (L3):** nạp `r1_L3_K1.csv` của Long, soi camera cả 15 hộp Long thêm (`6104`–`6118`): giữ lại hết. Ba hộp xe nằm sau chiếc Mercedes (`6105`, `6108`, `6118`) chỉ thấy nóc xe bằng LiDAR (27–68 điểm), đánh dấu cần phân xử. Sửa 4 chỗ K1 bỏ sót: đảo hướng 72220 (`E1`), xóa 72240 và 72241 (`E6`), hạ 72202 (`E2`). Xuất `r1_L3_K2.csv` (81 hộp) và ghi 4 dòng `luot=3`.

**Dùng AI:** Claude Code dựng ảnh BEV và chiếu camera, đề xuất hộp và nạp vào CVAT. Mỗi hộp xóa, thêm hoặc đảo hướng đều soi lại ảnh camera. Một công cụ tự sửa (kẹp kích thước vào Bảng 4.3, dời tâm theo điểm nhìn thấy) làm nhãn tệ hơn trên Bus, Cyclist và xe nhìn đuôi. Đã hoàn tác và ghi vào `edgecases.md`. Không dùng tự động cho kích thước, tâm, hướng nữa.

**Thay đổi sẽ thử ở vòng 2:** thêm luật `rule_heading` vào `checks.py` bắt `E1` ngược 180° (xe cùng làn phải cùng hướng, xe ở phía trước quay mặt về ego), và trước khi chuyền soi camera hướng đầu của mọi xe ở làn ngược chiều.

**Chỉ số:** số lỗi `E1` mà K1 và K2 tìm thấy trên 10 hộp của `r1_L3_T.csv`.

**Số nền vòng 1:** 6 lỗi `E1` (5 do Long ở K1, 1 do Hưng ở K2) trên 70 hộp, tức 0,86 lỗi mỗi 10 hộp.

**Mục tiêu:** vòng 2 giảm ít nhất 50%, còn ≤ 0,43 lỗi mỗi 10 hộp.


## Viet (L1 · T; K1 trên L5 của Hun; K2 trên L4 của Long)

**Đã làm ở vòng 1 (lượt T trên L1):** nhận 84 hộp pre-label của 6 frame `s01f00`–`s01f50` (`r0_L1.csv`). Sau khi sửa còn 88 hộp (`r1_L1_T.csv`). 37 dòng ở [ghi chú sửa pre-label L1](l1_prelabel_changes.csv) ghi lại: xóa 7 hộp thừa (`E6`), thêm 11 hộp thiếu (`E5`), sửa hướng 8 hộp (`E1`), sửa kích thước 6 hộp (`E3`), đổi lớp 2 hộp (`E4`), lệch tâm 3 hộp (`E7`). Thinh ghi 1 lỗi `E2` ở lượt K1 (`6743`, `s01f00`).

**Kiểm chéo vòng 1:**
- **Trên L1:** K1 (Thinh) có 88 hộp, K2 (Hưng) có 87 hộp. Hưng ghi 1 lỗi trên lượt T: hộp `6748` (`E6`), hộp ma trên bụi cây ở `s01f10`, đã xóa (Thinh bỏ sót). Hộp `6748` trước đó được sửa hướng 180° từ pre-label, nhưng kết luận cuối theo ảnh camera là hộp ma cần xóa.
- **Lượt K1 trên L5 của Hun:** rà soát các cờ trên `r1_L5_T.csv`, đối chiếu ảnh camera xóa 3 hộp ma nằm trên bụi cây (`17956`, `17986`, `17976`, lỗi `E6`), xuất `r1_L5_K1.csv` (56 hộp) và ghi 3 dòng `luot=2` vào `audit_log_r1.csv` (các ghi chú kiểm chứng chưa xác nhận lỗi chuyển sang `l5_review_notes.csv`).
- **Lượt K2 trên L4 của Long:** lập bản nháp kiểm chứng LiDAR + camera cho 46 cờ L4, cùng Long đối chiếu ảnh chiếu 3D lên camera + Side/Front view để chốt `r1_L4_K2.csv` (102 hộp) và ghi 9 dòng `luot=3` (5 `E2`, 1 `E1` trên Truck `6021`, 1 `E3`/`E7` trên Bus `6026`, 1 `E8` trên `5984`).

**Dùng AI:** Claude Code tạo task CVAT 3D, chuyển LiDAR sang PCD, gắn ảnh camera, nạp pre-label, xuất snapshot, soạn bản nháp audit từ ghi chú sửa tay và đặt `rx, ry` về 0 cho 4 hộp bị nghiêng nhẹ (`6812`, `6813`, `6772`, `6821`). Ở vòng 1, các ca hộp ma sát bụi cây và đáy hộp chưa soi lại đầy đủ bằng cổng QC nên còn sót 1 `E2` và 1 `E6`.

**Thay đổi sẽ thử ở vòng 2:** trước khi chuyền `r2_L1_T.csv`, chạy cổng QC `checks.py` v1 để kiểm tra đồng nhất hướng theo làn (`CR-02`), soi đáy hộp bằng Side/Front view (`CR-01`) và chiếu toàn bộ hộp sát hàng cây/dải phân cách lên ảnh camera để loại hộp ma (`CR-05`).

**Chỉ số:** số lỗi `E2` + `E6` mà K1 và K2 tìm thấy trên 10 hộp của `r*_L1_T.csv`.

**Số nền vòng 1:** 2 lỗi (1 `E2` trên `6743` do Thinh ở K1, 1 `E6` trên `6748` do Hưng ở K2) trên 88 hộp của `r1_L1_T.csv`, tương đương **0,23 lỗi mỗi 10 hộp**.

**Mục tiêu:** vòng 2 giảm ít nhất 50%, còn **≤ 0,11 lỗi mỗi 10 hộp** (tức 0 lỗi trên ~87 hộp).

## Thinh (L2 · T; K1 trên L1; K2 trên L5)

**Vòng 1, lượt T trên L2.** Tạo task CVAT 3D và chỉnh 6 frame. Snapshot gốc có 74 hộp, bản T có 76 hộp và bản K2 của Long có 79 hộp. Cả ba bản đã có trên GitHub.

**Lượt K1 trên L1.** Hạ hộp Car `6743` ở `s01f00` khoảng 0,32 m theo 232 điểm LiDAR lân cận. Đã xuất snapshot K1 và ghi lỗi `E2`. Codex hỗ trợ phép đo, sửa trên snapshot và chạy lại luật kiểm đáy.

**Lượt K2 trên L5.** Đối chiếu 27 cờ của bản T với LiDAR và camera. Việt đã bỏ hộp Cyclist `17956` trùng cột và dải cây cùng hai hộp khác ở K1. Chạy lại trên bản bàn giao còn 22 cờ đã gặp trên bản T. Bản K2 giữ 56 hộp của K1. Ca `17976` có xe trắng trong hình chiếu cam09 nhưng thiếu bằng chứng độ sâu để khôi phục hộp đã bỏ.

**Thay đổi đề xuất cho vòng 2.** Kiểm tra đáy hộp bằng góc nhìn ngang và các điểm mặt đường cục bộ trước khi chuyền L2. Khi cờ script xuất hiện ở đoạn có dốc, lề hoặc vật che khuất, kiểm chứng trước khi hạ hoặc nâng hộp.

**Chỉ số và mục tiêu.** Đếm lỗi `E2` được ghi nhận ở K1 và K2 trên mỗi 10 hộp của bản T cùng vòng. Số nền vòng 1 là 6 lỗi trên 76 hộp, tương đương 0,79 lỗi trên 10 hộp. Mục tiêu đề xuất cho vòng 2 là giảm ít nhất 50%, còn tối đa 0,39 lỗi trên 10 hộp khi làm tròn hai chữ số.

## Hùng (L5 · T; K1 trên L4 của Long; K2 trên L3 của Hung)

**Đã làm ở vòng 1 (lượt T trên L5):** làm 6 frame `s05f00`–`s05f50` từ gói có 88 hộp pre-label và xuất `r1_L5_T.csv`. K1 (Viet) ghi 11 nhận xét trong `audit_log_r1.csv`: 3 hộp nghi là hộp ma (`E6`), 2 hộp Truck có chiều rộng 3,23 m vượt ngưỡng 2,99 m (`E3`), và 6 nhận xét về tâm (`E7`). Trong đó 5 số đo lệch tâm dưới ngưỡng 0,30 m; hộp `17920` lệch 0,67 m nhưng cần kiểm lại trên CVAT. Các mục L5 hiện vẫn ghi `da_sua=khong`.

**Đã làm ở lượt K1 (L4 của Long):** phát hiện và sửa hai lỗi đáy hộp `E2` tại `s04f20`, IDs `5976` và `5980`; đã xuất `r1_L4_K1.csv` và ghi audit.

**Đã làm ở lượt K2 (L3 của Hung):** phát hiện bốn lỗi còn sót: xoay lại hộp `72220` (`E1`), xóa hai hộp ma `72240` và `72241` (`E6`), hạ hộp `72202` (`E2`). Đã xuất `r1_L3_K2.csv`. Cần kiểm tra cột `nguoi_kiem` trong audit: lịch phân công ghi K2 là Hun, nhưng các dòng L3 lượt 3 hiện ghi Hung.

**Vai trò QC5:** cùng Viet và Long quét frame thiếu vật thể (`E5`), kiểm tra chéo mẫu cuboid và rà checklist trước khi nộp.

**Thay đổi sẽ thử ở vòng 2:** khi rà hộp nghi nằm trên bụi cây, đối chiếu camera với LiDAR trước khi kết luận hộp ma; không dùng riêng số điểm LiDAR làm căn cứ xóa.

**Chỉ số:** số hộp ma `E6` được xác nhận trên L5 T ở lượt kiểm chéo.

**Số nền vòng 1:** 3 hộp `E6` được audit ghi nhận trên L5 T.

**Mục tiêu:** vòng 2 giảm còn tối đa 1 hộp `E6` được xác nhận trên L5 T.