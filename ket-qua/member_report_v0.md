# Báo cáo thành viên v0

## Long (L4)

**Đã làm ở vòng 1 (lượt T):** sửa pre-label 6 frame `s04f00`–`s04f50`, từ 81 hộp (`r0_L4.csv`) thành 102 hộp (`r1_L4_T.csv`): thêm 22 (`E5`), xóa 1 (`E6`), quay lại 9 hộp ngược đầu (`E1`), đổi lớp 2 (`E4`), chỉnh đáy 6 (`E2`) và chiều dài 4 (`E3`), bật `occluded` cho 33 (`E8`).

**Dùng AI:** Claude Code đề xuất và nạp toàn bộ bản sửa lượt T vào CVAT. Đã kiểm lại bằng `checks.py` và ảnh chiếu camera do AI thực hiện. Long chưa soi tay từng hộp. Một số hộp thêm (xe ở xa, hộp bị che, người không có điểm LiDAR) là ước lượng, cần K1/K2 phân xử.

**Thay đổi sẽ thử ở vòng 2:** trước khi chuyền, soi riêng hai việc trên từng frame: hướng đầu xe bằng camera cạnh bên (`E1`) và vật bị sót bên kia hàng rào, sau xe khác (`E5`).

**Chỉ số:** số lỗi `E1` + `E5` mà K1 và K2 tìm thấy trên 10 hộp của `r*_L4_T.csv`.

**Mục tiêu:** vòng 2 giảm ít nhất 50% so với vòng 1. Số nền vòng 1 điền sau khi có `audit_log_r1.csv`.
