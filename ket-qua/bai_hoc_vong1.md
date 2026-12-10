# Bài học vòng 1 · chất lượng nhãn · cách làm nhanh hơn

Cập nhật 17:50, ngày 10/12/2026, nhánh `main`. Người viết: Hưng (với sự hỗ trợ của Claude Code).

## 1. Học được gì

1. **Camera quyết định, cờ của script chỉ gợi ý.** Pre-label đặt nhiều hộp lên bụi cây, lan can và giàn chống. LiDAR thấy "có điểm" nhưng camera thấy không có xe. Đã xóa theo cách này: 7 hộp ở L3, 1 hộp ở L1, 1 hộp ở L2.
2. **Lỗi ngược hướng 180° chỉ camera bắt được.** `R_YAW_PCA` dùng trục chính của cụm điểm nên không phân biệt đầu và đuôi xe. L3 có 2 xe quay mặt về LiDAR nhưng hộp hướng ngược (72194, 72220). Long tìm thêm 5 ca E1 ở K1.
3. **Sửa tự động kích thước hoặc tâm làm nhãn tệ hơn.** Công cụ `refine_boxes.py` hạ Bus cao 3,3 m (điểm LiDAR cũng cao 3,3 m) xuống 2,6 m và kéo Cyclist xuống 1,2 m. Đã hoàn tác. Chỉ giữ việc hạ đáy hộp khi điểm LiDAR cho thấy bánh xe nằm dưới đáy hộp từ 0,25 m.
4. **Cờ E7 trên xe chỉ thấy mặt đuôi là cờ nhiễu.** Mỗi snapshot có 18 đến 35 cờ E7. Dời tâm theo điểm nhìn thấy làm hộp lệch về phía LiDAR.
5. **K2 có giá trị vì K1 bỏ sót.** Trên L3, K2 tìm thêm 4 lỗi mà K1 bỏ sót (1 ngược hướng, 2 hộp ma, 1 hộp lơ lửng). Trên L1, K2 tìm thêm 1 hộp ma.
6. **Pre-label bỏ sót vật gần xe ego hoặc bị che.** Long thêm 15 hộp ở L3 (xe tải nhỏ, người qua đường, người đi xe máy). Hưng thêm Bus 12,2 m đậu sát xe ego. Ba hộp sau chiếc Mercedes chỉ có LiDAR thấy nóc xe, cần phân xử.
7. **Git cũng sinh lỗi dữ liệu.** Một lần merge ghi đè `audit_log_r1.csv` và làm mất 38 dòng. Quy tắc: `git pull` trước khi push, gộp theo dòng khi xung đột, kiểm bằng `scripts/check_repo.py`.

## 2. Nhãn đã ổn tới đâu

Số liệu từ `checks.py` trên snapshot mới nhất của từng phần việc. "Cờ ngoài E7" là hộp bị cờ E1, E2, E3 hoặc E6.

| Phần việc | Snapshot | Số hộp | Hộp có cờ ngoài E7 | Cờ E7 |
|---|---|---|---|---|
| L1 | `r1_L1_K2` | 87 | 9 (10%) | 26 |
| L2 | `r1_L2_K2` | 79 | 11 (14%) | 26 |
| L3 | `r1_L3_K2` | 81 | 6 (7%) | 21 |
| L4 | `r1_L4_K1` (chưa có K2) | 102 | 9 (9%) | 35 |
| L5 | `r1_L5_T` (chưa có K1, K2) | 59 | 7 (12%) | 18 |

**Đọc số liệu này cho đúng**
- Chưa có Gold, nên **chưa biết độ chính xác thật**. Cờ ít không có nghĩa là nhãn đúng, và cờ nhiều không có nghĩa là sai.
- Với L1 và L3, các cờ ngoài E7 còn lại đã được soi: phần lớn là cờ nhiễu hoặc chưa có bằng chứng để sửa. L2 vừa có K2 của Long nên chưa có ai soi lại các cờ.
- L4 và L5 chưa đủ chuỗi T, K1, K2. Đây là phần rủi ro cao nhất.
- Mức tin cậy cao nhất: các hộp đã bị xóa, thêm hoặc đảo hướng có ghi bằng chứng camera trong `audit_log_r1.csv`.

## 3. Cách làm nhanh hơn

| Cách | Tác dụng | Lệnh hoặc công cụ |
|---|---|---|
| **Chỉ soi hộp mới thêm và hộp bị cờ** | Không phải xem lại toàn bộ 80 hộp | `scripts/contact_sheet.py --flagged` hoặc `--new-vs <snapshot T>` |
| **Bảng ảnh camera, 8 hộp mỗi ảnh** | Phân biệt xe, người, bụi cây trong vài giây mỗi hộp. Soi 15 hộp Long thêm chỉ cần 2 ảnh | `scripts/contact_sheet.py --ids ...` |
| **Sửa hàng loạt bằng JSON** | Xóa, đảo yaw, hạ đáy nhiều hộp trong một lệnh, thay cho kéo chuột từng hộp | `scripts/cvat_apply_fixes.py --fixes file.json` |
| **Kiểm trước khi push** | Bắt lỗi cột, ID trùng, `luot` sai trong vài giây | `python scripts/check_repo.py` |
| **Ưu tiên theo rủi ro** | Xe lớn gần xe ego, người, xe ở làn ngược chiều: soi trước | Xem `edgecases.md` |

Không nên làm: tự động sửa kích thước, tâm hoặc hướng theo cờ (đã gây lỗi ở mục 1).

## 4. Màn hình CVAT bạn gửi

Ảnh chụp task 84 (K2 trên L1), job 120, frame `s01f10`, 13 đối tượng, đang chọn hộp 34 (Truck, dài 6,2 m, rộng 2,2 m, cao 1,98 m).

Những gì thấy trên màn hình có thể dùng để làm nhanh:
- **Ba ảnh camera bên phải** hiển thị hộp chiếu lên ảnh. Soi hộp trên camera trước khi kéo chuột là cách nhanh nhất để biết hộp nằm trên xe hay trên bụi cây.
- **Ba góc nhìn Top, Side, Front ở dưới** cho biết ngay hộp có ôm cụm điểm không (hộp 34 ôm cụm điểm dài khoảng 6 m).
- **Thanh công cụ có Overview, Edit, Cam, QC và AUTO L0 đến L3; tab "Inspect & Fit"** là các tính năng của phiên bản CVAT mới. Tôi **chưa dùng thử** nên chưa biết chắc AUTO L1 đến L3 làm gì. Cách thử an toàn: chọn một hộp, bấm thử, so với điểm LiDAR, không đúng thì Undo, và chỉ giữ nếu kết quả khớp điểm và camera.

Claude Code không chụp được cửa sổ Cốc Cốc của bạn. Thay vào đó `scripts/contact_sheet.py` tạo ảnh camera quanh từng hộp ngay từ snapshot, không cần mở CVAT.
