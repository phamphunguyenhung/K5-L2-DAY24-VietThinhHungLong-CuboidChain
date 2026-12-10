# Báo cáo thành viên v1 · Day 24

## Bảng tổng hợp mức đạt cải thiện toàn nhóm (7 điểm cải thiện)

| Thành viên | Phần việc (T) | Chỉ số đo (cùng định nghĩa & đơn vị) | Vòng 1 | Mục tiêu vòng 2 | Vòng 2 | Tỷ lệ đạt mục tiêu |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| **Viet** | L1 (`88 → 87` hộp) | Số lỗi `E2 + E6` trên 10 hộp T | `0,23` (`2/88`) | `≤ 0,11` | `0,00` (`0/87`) | **100%** (`1,00`) |
| **Thinh** | L2 (`76 → 79` hộp) | Số lỗi `E2` trên 10 hộp T | `0,79` (`6/76`) | `≤ 0,39` | `0,00` (`0/79`) | **100%** (`1,00`) |
| **Hung** | L3 (`70 → 81` hộp) | Số lỗi `E1` trên 10 hộp T | `0,86` (`6/70`) | `≤ 0,43` | `0,00` (`0/81`) | **100%** (`1,00`) |
| **Long** | L4 (`102 → 102` hộp) | Số lỗi `E1 + E2` trên 10 hộp T | `0,78` (`8/102`) | `≤ 0,39` | `0,00` (`0/102`) | **100%** (`1,00`) |
| **Hun** | L5 (`59 → 56` hộp) | Số hộp ma `E6` xác nhận trên L5 T | `3` hộp (`0,51/10`) | `≤ 1` hộp | `0` hộp (`0,00/10`) | **100%** (`1,00`) |
| **Trung bình nhóm** | 30 frame (`402` hộp v1) | Trung bình tỷ lệ đạt của 5 thành viên | — | — | — | **100% (7,0 / 7,0 điểm)** |

---

## Thinh (L2 · T, L5 · K1, L1 · K2)

**Đã làm trên L2.** Dùng bản K2 vòng 1 làm đầu vào cho lượt T vòng 2 (`r2_L2_T.csv`, 79 hộp). Đã đối chiếu 13 cờ của `checks.py` v1, bật `occluded=1` cho Car `6193` ở `s02f10` theo ảnh cam01/cam03. Bốn cờ `E2` (`72277`, `72279`, `72281`, `72301`) đều có độ hở dưới ngưỡng `0,30 m` (`0,08–0,26 m`). Ở lượt K1 (Long) và K2 (Hung), xác nhận **0 lỗi `E2`** (chỉ xóa 3 hộp `Cyclist` là xe máy đỗ trống không người `72291`–`72293` ở `s02f20`, lỗi `E6`, xuất `r2_L2_K2.csv` 76 hộp).

* **Kết quả chỉ số `E2` trên L2:** giảm từ `6/76 = 0,79` lỗi/10 hộp (vòng 1) xuống `0/79 = 0,00` lỗi/10 hộp (vòng 2), đạt **100%** mục tiêu (`≤ 0,39`). Vai kiểm đổi thứ tự giữa Hưng và Long; mẫu số đổi từ 76 lên 79 hộp nên so trên cùng đơn vị lỗi/10 hộp.
* **Kiểm chéo vòng 2:** Hoàn tất khóa `r2_L5_K1.csv` (56 hộp, 0 cờ hình học/hướng) và `r2_L1_K2.csv` (87 hộp, 0 cờ hình học/hướng). *(Ghi chú: máy tổng hợp không có raw LiDAR `sequence_01`/`05`, đã kiểm hình học/hướng và kế thừa kiểm CVAT vòng 1).*

## Long (L4 · T, L2 · K1, L3 · K2)

**Đã làm trên L4 (lượt T vòng 2).** Dùng `r1_L4_K2.csv` (102 hộp) làm đầu vào, áp dụng `guideline_v1.md` (`CR-01`, `CR-02`) và chạy cổng QC `checks.py` v1 trước khi chuyền. Soi toàn bộ hướng xe làn ngược chiều trên camera và độ hở đáy cục bộ: sửa trước khi chuyền 5 hộp gồm đảo ngược 180° Car `5989` (`s04f30`, `cam09` thấy đèn hậu đi `+y`, đổi `yaw` `272° → 92°`), chỉnh hướng và hạ đáy Car `6016` (`s04f10`, `yaw` `57° → 87°`, hạ `-0,22 m`), hạ đáy 3 xe sát ngưỡng (`5938`, `5943`, `5997`, độ hở `0,24–0,29 m`). Cổng QC trên `r2_L4_T.csv` còn đúng 5 cờ nhiễu đã xác minh (`6010`, `5967`, `5970`, `5978`, `5969`). Cả K1 (Viet) và K2 (Hun) xác nhận **0 lỗi mới**, khóa `r2_L4_K2.csv` (102 hộp).

* **Kết quả chỉ số `E1 + E2` trên L4:** giảm từ `8/102 = 0,78` lỗi/10 hộp (vòng 1: 7 `E2`, 1 `E1`) xuống `0/102 = 0,00` lỗi/10 hộp (vòng 2), đạt **100%** mục tiêu (`≤ 0,39`). Vai kiểm đổi từ Hun→Viet sang Viet→Hun trên cùng 102 hộp và 6 frame `s04f00`–`s04f50`.
* **Kiểm chéo vòng 2:**
  * **K1 trên L2 (`r2_L2_K1.csv`):** Soi đủ 13 cờ + xe làn cắt bằng ảnh chiếu 3D lên camera + BEV/Side view `sequence_02`; xác nhận 0 lỗi `E2`, xóa 3 xe máy đỗ trống không người `72291`–`72293` (`s02f20`, `E6`), ghi 3 dòng vào `audit_log_r2.csv` (`79 → 76` hộp).
  * **K2 trên L3 (`r2_L3_K2.csv`):** Soi đủ 3 cờ trên `r2_L3_K1.csv` (81 hộp) bằng LiDAR + camera `sequence_03` (`72348`, `72405` là cờ `R_YAW_PCA` nhiễu; `72388` là Bus đúng theo `CR-04`); xác nhận 0 lỗi `E1`/`E2`, khóa `r2_L3_K2.csv` (81 hộp).

## Viet (L1 · T, L4 · K1, L5 · K2)

**Đã làm trên L1 (lượt T vòng 2).** Dùng `r1_L1_K2.csv` (87 hộp — đã sửa đáy `6743` và xóa hộp ma `6748`) làm đầu vào, chạy kiểm tra `R_SIZE`, `R_DUP`, `R_HEADING` và đồng nhất hướng làn (`CR-02`). Phát hiện và đảo hướng 180° cho 4 hộp Car pre-label bị ngược so với toàn bộ xe cùng làn: `72422` (`s01f00`), `72449` (`s01f20`), `72470` (`s01f40`), `72491` (`s01f50`). Bản `r2_L1_T.csv` (87 hộp) đạt **0 cờ** hình học/hướng; K1 (Hung) và K2 (Thinh) khóa `r2_L1_K2.csv` (87 hộp, 0 lỗi `E2`/`E6`).

* **Kết quả chỉ số `E2 + E6` trên L1:** giảm từ `2/88 = 0,23` lỗi/10 hộp (vòng 1) xuống `0/87 = 0,00` lỗi/10 hộp (vòng 2), đạt **100%** mục tiêu (`≤ 0,11`). Vai kiểm đổi từ Thinh→Hung sang Hung→Thinh; mẫu số đổi từ 88 xuống 87 sau khi xóa hộp ma `6748`.
* **Kiểm chéo vòng 2:** Rà soát `r2_L4_T.csv` (102 hộp) bằng LiDAR `sequence_04`, xuất `r2_L4_K1.csv` (0 lỗi mới); khóa `r2_L5_K2.csv` (56 hộp, 0 cờ hình học/hướng) và cùng Long, Hun hoàn thiện hồ sơ QC 5.

## Hung (L3 · T, L1 · K1, L2 · K2)

**Đã làm trên L3 (lượt T vòng 2).** Dùng `r1_L3_K2.csv` (81 hộp) làm đầu vào, bổ sung luật `R_HEADING` vào `checks.py` v1, duyệt 5 đề xuất `CR-01`..`CR-05` và ban hành `guideline_v1.md`. Trước khi chuyền `r2_L3_T.csv`, sửa 4 hộp còn lại gồm đảo hướng `72363` (`s03f20`, ngược 180°) và hạ đáy 3 hộp (`72333`, `72362`, `72371`). Bản `r2_L3_T.csv` (81 hộp) chỉ còn 3 cờ nhiễu (`72348`, `72388`, `72405`). K1 (Hun) và K2 (Long) xác nhận **0 lỗi `E1`**, khóa `r2_L3_K2.csv` (81 hộp).

* **Kết quả chỉ số `E1` trên L3:** giảm từ `6/70 = 0,86` lỗi/10 hộp (vòng 1) xuống `0/81 = 0,00` lỗi/10 hộp (vòng 2), đạt **100%** mục tiêu (`≤ 0,43`). Vai kiểm đổi từ Long→Hun sang Hun→Long; mẫu số đổi từ 70 lên 81 sau khi bổ sung vật bị sót vòng 1.
* **Kiểm chéo vòng 2:** Khóa `r2_L1_K1.csv` (87 hộp, 0 cờ hình học/hướng) và `r2_L2_K2.csv` (76 hộp, xác nhận đủ 10 cờ còn lại là cờ nhiễu theo `CR-01`, `CR-03`, `CR-04`, `CR-05`).

## Hun (L5 · T, L3 · K1, L4 · K2)

**Đã làm trên L5 (lượt T vòng 2).** Dùng `r1_L5_K2.csv` (56 hộp — đã xóa 3 hộp ma `E6`: `17956`, `17986`, `17976` từ vòng 1) làm đầu vào cho `r2_L5_T.csv`. Chuẩn hóa bề rộng 2 hộp Truck vượt ngưỡng Bảng 4.3 (`17908` ở `s05f00` và `17983` ở `s05f10`: `w` `3,23 → 2,60 m`, xóa sạch 2 cờ `R_SIZE`). Bản `r2_L5_T.csv` (56 hộp) còn **0 cờ** hình học/hướng và **0 hộp ma `E6`** ở K1 (Thinh) và K2 (Viet), khóa `r2_L5_K2.csv` (56 hộp).

* **Kết quả chỉ số `E6` trên L5:** giảm từ `3` hộp ma (vòng 1) xuống `0` hộp ma (vòng 2), đạt **100%** mục tiêu (`≤ 1` hộp). Vai kiểm đổi từ Viet→Thinh sang Thinh→Viet.
* **Kiểm chéo vòng 2:** Khóa `r2_L3_K1.csv` (81 hộp, 0 lỗi mới trên `sequence_03`) và `r2_L4_K2.csv` (102 hộp, 0 lỗi mới trên `sequence_04`), cùng Viet và Long lập nghiệm thu QC 5 (`Release`).
