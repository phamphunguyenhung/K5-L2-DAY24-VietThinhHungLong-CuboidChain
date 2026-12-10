# Báo cáo Đối chiếu Gold · Day 24

> **Ghi chú theo quy định (`SUBMISSION.md`):** Gold của Coach không bao giờ nằm trong fork; bảng kết quả đối chiếu Gold bên dưới để trống sẵn để điền đúng số liệu từ bảng Coach chiếu cuối buổi. Bộ số liệu v1 đã khóa trước QC 5 và dùng thống nhất khi so Gold.

## 1. Bộ nhãn v1 đã khóa trước khi so Gold (`r2_L1..L5_K2.csv`)

| Phần việc | Frames | Pre-label (`r0`) | Nhãn v1 (`r2_K2`) | Giữ | Sửa | Xóa | Thêm | Chi phí sửa | Tiết kiệm vs vẽ tay |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **L1** | `s01f00`–`s01f50` | 84 | 87 | 61 | 13 | 10 | 13 | 22,5 | 74,1% |
| **L2** | `s02f00`–`s02f50` | 74 | 76 | 45 | 10 | 19 | 21 | 31,7 | 58,3% |
| **L3** | `s03f00`–`s03f50` | 70 | 81 | 47 | 14 | 9 | 20 | 29,7 | 63,3% |
| **L4** | `s04f00`–`s04f50` | 81 | 102 | 52 | 26 | 3 | 24 | 37,9 | 62,8% |
| **L5** | `s05f00`–`s05f50` | 88 | 56 | 49 | 3 | 36 | 4 | 16,3 | 70,9% |
| **Tổng nhóm** | **30 frame** | **397** | **402** | **254** | **66** | **77** | **82** | **138,1** | **65,6%** |

### Phân bổ theo lớp trong bộ nhãn v1 (`402` cuboid)

| Lớp | L1 | L2 | L3 | L4 | L5 | Tổng v1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Car` | 58 | 56 | 60 | 86 | 51 | **311** |
| `Cyclist` | 19 | 8 | 11 | 7 | 1 | **46** |
| `Pedestrian` | 5 | 9 | 6 | 6 | 1 | **27** |
| `Bus` | 3 | 3 | 1 | 2 | 1 | **10** |
| `Truck` | 2 | 0 | 3 | 1 | 2 | **8** |
| **Tổng** | **87** | **76** | **81** | **102** | **56** | **402** |

## 2. Kết quả đối chiếu Gold (điền khi Coach chiếu bảng Gold)

| Tiêu chí chấm (23 điểm) | Số liệu Coach công bố | Ngưỡng tối đa | Điểm quy đổi |
| --- | --- | --- | --- |
| F1 `Car` (BEV-IoU ≥ 0,50) | `[Chờ Coach chiếu Gold]` | — | — |
| F1 `Truck` | `[Chờ Coach chiếu Gold]` | — | — |
| F1 `Bus` | `[Chờ Coach chiếu Gold]` | — | — |
| F1 `Cyclist` | `[Chờ Coach chiếu Gold]` | — | — |
| F1 `Pedestrian` | `[Chờ Coach chiếu Gold]` | — | — |
| **F1 trung bình theo số hộp Gold (15 điểm)** | `[Chờ Coach chiếu Gold]` | ≥ 0,85 (15/15) | `[Chờ Gold]` |
| **Số ca ngược đầu > 90° (4 điểm)** | `[Chờ Coach chiếu Gold]` | 0 ca (4/4) | `[Chờ Gold]` |
| **Sai số đáy TB / kích thước TB (4 điểm)** | `[Chờ Coach chiếu Gold]` | ≤ 0,20 m và ≤ 15% (4/4) | `[Chờ Gold]` |
| **Số cặp hình học `E7` (`0,50 ≤ IoU < 0,70`)** | `[Chờ Coach chiếu Gold]` | Ghi nhận riêng | — |

## 3. So sánh trước/sau vòng 2 và nhận định rủi ro trước khi mở Gold
- Nhóm đã chủ động loại **100% ca ngược đầu 180° đã phát hiện** trước khi khóa v1 (gồm 5 ca vòng 1 trên L2/L3, Truck `6021` và Car `5989` trên L4, Car `72363` trên L3, và 4 xe ngược làn `72422`/`72449`/`72470`/`72491` trên L1).
- Nhóm đã hạ đáy các hộp lơ lửng > 0,30 m đồng thời giữ nguyên chiều cao nóc thực tế cho các SUV/MPV/Bus (`CR-04`) để kiểm soát cả sai số đáy (≤ 0,20 m) lẫn sai số kích thước (≤ 15%).
- Điểm cần theo dõi khi Coach mở Gold: độ khớp `E5` ở dải xa `35–50 m` và 2 phần việc `L1`/`L5` chưa chạy lại LiDAR trực tiếp ở vòng 2 trên máy tổng hợp.
