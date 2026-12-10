# Guideline v1 · Gán & Kiểm Cuboid 3D (Day 24)

**Phạm vi:** 5 nhãn chuẩn (`Car`, `Truck`, `Bus`, `Cyclist`, `Pedestrian`) dạng **Cuboid Shape** (không dùng Track) trong bán kính **≤ 50 m** tính từ tâm LiDAR `(0, 0)`. Bản v1 áp dụng cho toàn bộ **Vòng 2** và **Nghiệm thu QC 5**.

## 1. Changelog v0 → v1 (từ đề xuất đã duyệt trong `cr_form.csv`)

| Mã ĐX | Rule ID | Thay đổi áp dụng ở v1 | Người duyệt |
|---|---|---|---|
| **CR-01** | `R-V0-03` (`E2`) | Giữ ngưỡng `0,30 m`; bắt buộc xác nhận mặt đường liền kề cùng làn từ góc nhìn ngang trước khi nâng/hạ `z`. Vùng lề/cây thiếu điểm nền → chuyển phân xử. | Hung |
| **CR-02** | `R-V0-02` (`E1`) | Bổ sung kiểm tra nhất quán hướng theo làn: xe cùng làn phải cùng hướng; xe ở làn ngược chiều quay mặt về ego. Soi camera đèn pha/đèn hậu mọi xe làn đối diện trước khi chuyền. | Hung |
| **CR-03** | `R-V0-05` (`E7`) | Không dời tâm theo cụm điểm khi xe lớn/xe chỉ thấy 1 mặt (đuôi/hông). Chỉ chỉnh tâm khi điểm phủ **≥ 75%** chiều dài/rộng hoặc có bằng chứng camera; ghi chú `partial-visibility`. | Hung |
| **CR-04** | `R-V0-04` (`E3`) | Cấm sửa/kẹp kích thước và tâm tự động hàng loạt. Bus/Truck có điểm LiDAR cao 3,0–3,4 m giữ nguyên theo điểm thật + camera. | Hung |
| **CR-05** | `R-V0-07` (`E6`) | Hộp sát hàng cây/lan can/vách trạm bắt buộc chiếu lên camera đối chiếu trước khi xóa `E6` hoặc giữ hộp. | Hung |

## 2. Quy tắc đo được (8 Rule ID · Cập nhật v1)

| Rule ID | Mã lỗi | Mức | Điều kiện & Tiêu chí đo được | Cách kiểm & Hành động xử lý |
|---|---|---|---|---|
| **R-V1-01** | `E4` | `nang` / `chinh` | Đúng 5 lớp chuẩn. Bán tải/van dài > 5,3 m hoặc thùng hàng rời → `Truck`. Người ngồi/đạp/dắt xe 2 bánh → 1 hộp `Cyclist`; đi bộ thuần → `Pedestrian`. Nhầm `Pedestrian ↔ Cyclist` = `nang`; `Car/Truck/Bus` = `chinh`. | Đối chiếu ảnh camera gần nhất + kích thước điểm LiDAR. Sai lớp → đổi nhãn trực tiếp trên CVAT và ghi `E4`. |
| **R-V1-02** | `E1` | `nang` / `chinh` | Sai lệch hướng **≤ 30°** đạt chuẩn; **30°–90°** = `E1` (`chinh`); **> 90°** = `E1` (`nang`). Xe cùng làn phải cùng hướng; xe làn ngược chiều quay mặt về ego. | Bắt buộc soi đèn pha/kính lái trên camera (không tin PCA 100%). Xoay bằng chấm xanh ở góc nhìn **Top**. |
| **R-V1-03** | `E2` | `chinh` | Đáy hộp (`z - h/2`) chạm mặt đường cục bộ liền kề cùng làn. Mục tiêu Gold **≤ 0,20 m**; ghi `E2` khi lệch **> 0,30 m**. | Soi **Side/Front** đối chiếu mặt đường cùng làn. Kéo trong lòng hộp để hạ/nâng nguyên khối; thiếu điểm nền ở lề/cây → chuyển phân xử. |
| **R-V1-04** | `E3` | `chinh` | Kích thước `(l, w, h)` trong Bảng 4.3 ±15% và lệch **≤ 15%** vật thật. **Không tự động kẹp kích thước**: Bus/Truck cao 3,0–3,4 m giữ theo điểm LiDAR thật. | Ôm sát cụm điểm thực, kiểm tra trên camera. Nới/co bằng chấm góc, kiểm lại tâm sau khi chỉnh. |
| **R-V1-05** | `E7` | `chinh` | Tâm `(x, y)` lệch **≤ 0,30 m** (BEV-IoU ≥ 0,70). Xe chỉ thấy 1 mặt (đuôi/hông) không tự dời tâm vào cụm điểm gần LiDAR. | Chỉ chỉnh tâm khi điểm phủ ≥ 75% hoặc có ảnh camera chứng minh. Ca 1 mặt giữ nguyên và ghi `partial-visibility`. |
| **R-V1-06** | `E5` | `nang` / `chinh` | Mọi vật thuộc 5 lớp trong **≤ 50 m** có ≥ 5 điểm LiDAR hoặc thấy rõ trên camera đều phải có hộp. Thiếu ở **≤ 30 m** = `nang`; **30–50 m** = `chinh`. | Quét đủ 7 góc camera kết hợp BEV từ gần ra xa. Vẽ thêm cuboid Shape mới và ghi `E5`. |
| **R-V1-07** | `E6` | `chinh` | Không có hộp ma (< 5 điểm và không thấy trên camera, hoặc chỉ là cây/tường/lan can) và không trùng hộp (**BEV-IoU > 0,30**). | Chiếu tâm hộp lên ảnh camera (đặc biệt vùng sát cây/lan can) trước khi xóa `E6` kèm bằng chứng. |
| **R-V1-08** | `E8` | `nhe` | Bật `occluded=1` khi vật bị che **≥ 15–20%** trên camera/LiDAR; ngược lại `0`. Ca mơ hồ giữ nguyên trạng thái an toàn, ghi quan sát và chuyển phân xử. | Đối chiếu ảnh camera; cập nhật `occluded`. Ca chờ phân xử tại QC 5 đánh dấu `ambiguous_pending=yes` → lô `Hold`. |

## 3. Quy trình chuyền & Cổng QC Vòng 2

1. **Cổng QC trước khi chuyền:** Tác giả chạy `ket-qua/checks.py` trên bản `r2_L<n>_T.csv`, xử lý hoặc ghi chú giải trình cho các cờ hợp lệ trước khi giao K1.
2. **Đổi K1/K2 theo `schedule_r2.csv`:** K1 và K2 vòng 2 là 2 người khác vòng 1; xuất snapshot ngay sau mỗi lượt và ghi `audit_log_r2.csv` đạt **≥ 90%** dòng đủ `ma_loi`, `muc`, `nguon_loi`, `ghi_chu`.
