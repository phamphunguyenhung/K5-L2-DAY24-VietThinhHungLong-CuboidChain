# Guideline v0 · Gán & Kiểm Cuboid 3D (Day 24)

**Phạm vi:** 5 nhãn chuẩn (`Car`, `Truck`, `Bus`, `Cyclist`, `Pedestrian`) dạng **Cuboid Shape** (không dùng Track) trong bán kính **≤ 50 m** tính từ tâm LiDAR `(0, 0)`. Mọi điều chỉnh quy tắc phải gửi qua `cr_form.csv` và chỉ áp dụng sau khi có trạng thái `da_duyet`.

## 1. Quy tắc đo được (8 Rule ID)

| Rule ID | Mã lỗi | Mức | Điều kiện & Tiêu chí đo được | Cách kiểm & Hành động xử lý |
|---|---|---|---|---|
| **R-V0-01** | `E4` | `nang` / `chinh` | Đúng 5 lớp chuẩn. Bán tải/van có chiều dài > 5,3 m hoặc thùng hàng rời → `Truck`. Người ngồi/đạp/dắt xe 2 bánh → 1 hộp `Cyclist` bao cả người + xe; đi bộ thuần → `Pedestrian`. Nhầm `Pedestrian ↔ Cyclist` = `nang`; `Car/Truck/Bus` = `chinh`. | Đối chiếu ảnh camera gần nhất + kích thước điểm LiDAR. Nếu sai lớp → đổi nhãn trực tiếp trên CVAT và ghi mã `E4`. |
| **R-V0-02** | `E1` | `nang` / `chinh` | Mũi tên hướng đầu hộp khớp đầu vật thể: sai lệch **≤ 30°** đạt chuẩn. Lệch **30°–90°** = `E1` (`chinh`); lệch **> 90°** (ngược đầu) = `E1` (`nang`). Xe đỗ lấy theo đầu xe (đèn pha/kính lái); người đi bộ lấy theo hướng mặt/di chuyển. | Bắt buộc soi ảnh camera (đèn pha vs đèn hậu), không suy diễn hướng chỉ từ hình dạng cụm điểm. Xoay bằng chấm xanh ở góc nhìn **Top**. |
| **R-V0-03** | `E2` | `chinh` | Đáy hộp (`z - h/2`) chạm hàng điểm mặt đường cục bộ quanh hộp. Mục tiêu Gold **≤ 0,20 m**; ngưỡng ghi lỗi `E2` khi lơ lửng hoặc chìm **> 0,30 m** so với mặt đường. | Soi góc nhìn **Side** & **Front**. Kéo **trong lòng hộp** để hạ/nâng nguyên khối (không kéo riêng cạnh đáy làm biến dạng chiều cao `h`). |
| **R-V0-04** | `E3` | `chinh` | Kích thước `(l, w, h)` nằm trong Bảng 4.3 ±15% (`Car`: 3,8–5,3 × 1,7–2,1 × 1,4–2,1 m; `Truck`: 2,0–16,0 × 1,5–2,6 × 0,8–4,1 m; `Bus`: 10,0–18,5 × 2,5–3,1 × 3,0–3,5 m; `Cyclist`: 1,6–3,5 × 0,5–1,5 × 1,4–2,0 m; `Pedestrian`: 0,3–0,9 × 0,3–0,9 × 0,9–1,95 m) và sai lệch **≤ 15%** so với thân vật thật. | Ôm sát cụm điểm thực, không cắt thân xe và không chừa khoảng rỗng lớn. Nới/co bằng chấm góc ở **Top/Front/Side**, kiểm lại tâm sau khi chỉnh. |
| **R-V0-05** | `E7` | `chinh` | Tâm hộp `(x, y)` trùng tâm hình học vật thể, độ lệch **≤ 0,30 m** (BEV-IoU ≥ 0,70). Lệch > 0,30 m (hoặc BEV-IoU ∈ [0,50; 0,70) khi so Gold) = `E7`. | Soi góc **Top** đối chiếu 4 mép hộp với cụm điểm và camera (lưu ý vật lớn chỉ có điểm ở mặt gần LiDAR). Dời nguyên khung để căn lại tâm. |
| **R-V0-06** | `E5` | `nang` / `chinh` | Mọi vật thuộc 5 lớp trong **≤ 50 m** có ≥ 5 điểm LiDAR hoặc thấy rõ trên camera đều phải được gán hộp. Thiếu ở **≤ 30 m** = `E5` (`nang`); **30–50 m** = `E5` (`chinh`). | Quét lần lượt 7 góc camera kết hợp BEV từ gần ra xa. Vẽ thêm cuboid Shape mới và ghi `E5` (để trống `box_id` nếu lỗi nằm trên snapshot trước). |
| **R-V0-07** | `E6` | `chinh` | Không tồn tại hộp ma (< 5 điểm LiDAR và không thấy vật trên camera, hoặc chỉ chứa điểm nền/tường/cây) và không trùng hộp (2 hộp trên cùng 1 vật có **BEV-IoU > 0,30**). | Kiểm tra mật độ điểm và ảnh camera tương ứng. Xóa hộp ma/hộp thừa và ghi `E6` kèm bằng chứng cụ thể. |
| **R-V0-08** | `E8` | `nhe` | Bật `occluded=1` khi vật bị che khuất **≥ 15–20%** diện tích trên camera/LiDAR; ngược lại `occluded=0`. Ca mơ hồ/thiếu bằng chứng: giữ nguyên trạng thái an toàn, ghi rõ quan sát vào `ghi_chu` và chuyển phân xử (không tự đoán). | Đối chiếu ảnh camera; cập nhật cờ `occluded` nếu sai. Khi QC5 còn ca chờ phân xử, đánh dấu `ambiguous_pending=yes` → lô `Hold`. |

## 2. Quy trình chuyền & Ghi nhật ký (T → K1 → K2)

1. **Bất biến `r0`**: Không sửa `r0_L<n>.csv`. Xuất snapshot ngay sau mỗi lượt (`r1_L<n>_T/K1/K2.csv`) trước khi chuyền máy.
2. **Ghi audit ngay khi kiểm**: Mỗi lỗi ghi 1 dòng đủ cột (`ma_loi`, `muc`, `da_sua`, `nguon_loi` ∈ `{T, K1, PL}`, `ghi_chu` có số đo/góc nhìn). Đạt **≥ 90%** dòng đủ bằng chứng.
3. **Vai K2**: Soi lại cả hộp T và hộp K1 sửa; nếu K1 làm hỏng hộp đúng → ghi `nguon_loi=K1`.
