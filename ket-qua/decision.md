# Quyết định Nghiệm thu QC 5 · Day 24

## 1. Thông tin lô đã khóa (bản nhãn v1)
- **Mã lô & Nhóm:** `K5-L2-DAY24-VietThinhHungLong-v1`
- **Nguồn manifest:** `ket-qua/schedule_r2.csv` (30 frame, 5 phần việc `L1`–`L5`, mỗi phần việc 6 frame)
- **Bộ snapshot v1 đã khóa:** `ket-qua/snapshots/r2_L1_K2.csv` (87), `r2_L2_K2.csv` (76), `r2_L3_K2.csv` (81), `r2_L4_K2.csv` (102), `r2_L5_K2.csv` (56) — **tổng 402 cuboid** (`311 Car`, `46 Cyclist`, `27 Pedestrian`, `10 Bus`, `8 Truck`).
- **Phiên bản Guideline áp dụng:** `guideline_v1.md` (`R-V1-01`..`R-V1-08`, đã duyệt `CR-01`..`CR-05` trong `cr_form.csv`)
- **Nhóm nghiệm thu QC 5:** `Viet`, `Long`, `Hun` · **Thời điểm:** `2026-12-10 22:10 UTC+7`
- **Đối chiếu phiên bản & phạm vi (`≤ 50 m`):** Đã đối chiếu (`yes`)

## 2. Tổng hợp số liệu từ `qc5.csv` và `qc5-frames.csv`

| Hạng mục QC 5 | Giá trị thực đo | Hạn ngạch / Ngưỡng | Trạng thái |
| --- | ---: | --- | --- |
| Tổng số frame trong lô | 30 | 30 (6 frame × 5 phần việc) | Đạt |
| Số cuboid duy nhất đã kiểm ([qc5.csv](qc5.csv)) | **65** | ≥ 60 | Đạt |
| Phần việc ít mẫu nhất (`minPart`) | **13** (`13` hộp × 5 phần việc) | ≥ 10 | Đạt |
| Cuboid trong nhóm bẫy (`occluded`, `30–50 m`, `Truck/Bus`) | **62** | ≥ 6 | Đạt |
| Độ phủ `Truck`/`Bus` và dải `30–50 m` | **16** `Truck/Bus`, **50** hộp `30–50 m` | Có đủ (`yes`) | Đạt |
| Lỗi nặng trong mẫu cuboid (`severeBoxes`) | **0** | 0 | Đạt |
| Lỗi chính trong mẫu cuboid (`majorBoxes`) | **0 / 65 (0,0%)** | ≤ 5% (khoảng tin cậy Wilson 95%: `0,0%–5,6%`) | Đạt |
| Lỗi nhẹ trong mẫu cuboid (`minorBoxes`) | **0** | Ghi nhận | Đạt |
| Cuboid chờ phân xử (`pendingBoxes`) | **0** | 0 để `Release` | Đạt |
| Số frame quét `E5` ([qc5-frames.csv](qc5-frames.csv)) | **10 / 10** (2 frame mỗi phần việc) | ≥ 1 frame/phần việc, đủ 100% danh sách | Đạt |
| Frame có `E5` xác minh (`e5Frames`, `severeE5`, `majorE5`) | **0** (`0` nặng, `0` chính, `0` chờ) | `severeE5 = 0` | Đạt |

## 3. Phân bổ mẫu theo phần việc và bằng chứng
- **L2 (`s02f00`–`s02f50`, 13 mẫu, 2 frame quét `s02f10`, `s02f20`):** Đối chiếu trực tiếp LiDAR + camera `sequence_02`; đã loại 3 xe máy đỗ trống `72291`–`72293` ở K1 vòng 2; toàn bộ 13 mẫu (gồm 3 Bus) đạt `R-V1-01`..`08`.
- **L3 (`s03f00`–`s03f50`, 13 mẫu, 2 frame quét `s03f10`, `s03f30`):** Đối chiếu trực tiếp LiDAR + camera `sequence_03`; 0 lỗi `E1`/`E2` trên toàn bộ 81 hộp, gồm Bus `72388` và 3 Truck.
- **L4 (`s04f00`–`s04f50`, 13 mẫu, 2 frame quét `s04f20`, `s04f30`):** Đối chiếu trực tiếp LiDAR + camera `sequence_04`; đã sửa `6021` (`E1`), `6026` (`E3`/`E7`), `5989` (`E1`), 5 `E2` ở K2 vòng 1 và 3 đáy sát ngưỡng ở T vòng 2.
- **L1 (`s01f00`–`s01f50`, 13 mẫu, 2 frame quét `s01f00`, `s01f40`) & L5 (`s05f00`–`s05f50`, 13 mẫu, 2 frame quét `s05f00`, `s05f30`):** Kế thừa bộ K2 vòng 1 đã kiểm CVAT trên máy tác giả (`r1_L1_K2`, `r1_L5_K2`), kiểm tra lại toàn bộ hình học/kích thước/trùng hộp/đồng nhất hướng làn vòng 2 (`0` cờ `R_SIZE`/`R_DUP`/`R_HEADING` sau khi đảo 4 xe ngược làn L1 và chuẩn hóa bề rộng 2 Truck L5). *Ghi chú minh bạch:* máy thực hiện tổng hợp QC 5 không lưu sẵn gói raw LiDAR/camera của `sequence_01` và `sequence_05`; nhóm đã rà kỹ phần hình học và lưu ý Hưng/Hùng đối chiếu lại nhanh 4 ca hướng L1 và 2 Truck L5 trên máy có dữ liệu trước khi khóa cuối.

## 4. Kết luận quyết định
> **QUYẾT ĐỊNH: `Release`** — Đủ hạn ngạch mẫu (`65` cuboid, `minPart = 13`, `62` ca bẫy, đủ `Truck/Bus` & `30–50 m`), quét đủ `10/10` frame phủ cả 5 phần việc, **0 lỗi nặng**, **0/65 lỗi chính (`0,0% ≤ 5%`, Wilson 95% CI: `0,0%–5,6%`)**, **0 ca chờ phân xử**. Bộ snapshot `r2_L1..L5_K2.csv` (402 cuboid) sẵn sàng bàn giao đối chiếu Gold.
