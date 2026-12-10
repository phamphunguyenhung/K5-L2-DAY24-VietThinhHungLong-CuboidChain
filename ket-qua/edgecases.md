# Edge case · cờ `checks.py` không phải lỗi nhãn (L2 K1, L3 T · vòng 1)

Căn cứ: đối chiếu LiDAR + ảnh camera trên `r1_L3_T.csv` và `r1_L2_K1.csv`. Mọi hộp dưới đây **giữ nguyên** dù `checks.py` còn báo cờ.

| # | Tình huống | Cờ báo | Vì sao không sửa | Cách xử lý |
|---|---|---|---|---|
| 1 | Xe chỉ thấy mặt đuôi/mặt hông (cung điểm ở mép gần LiDAR) | `E7` `R_CENTER` (khoảng 20 hộp/snapshot) | Dời tâm theo điểm nhìn thấy làm hộp lệch về phía LiDAR. Hộp gốc có mép gần khớp cung điểm nên đúng hơn (R-V0-05: vật lớn chỉ có điểm ở mặt gần) | Giữ hộp, ghi `ghi_chu` "partial-visibility". Chỉ dời tâm khi điểm phủ ≥ 80% chiều dài/rộng |
| 2 | Xe ở xa 36–42 m, ít hơn 5 điểm nhưng thấy rõ trên camera | `E6` `R_PTS` (L3 72220, L2 72304) | R-V0-07 chỉ coi là hộp ma khi vừa ít điểm vừa không thấy vật trên camera | Giữ hộp |
| 3 | Đuôi xe cho cung điểm cong, PCA ra trục sai | `E1` `R_YAW_PCA` (L3 72194) | PCA đối xứng 180° và nhầm trên cung điểm. Hướng đã xác nhận bằng đèn pha/kính lái trên camera | Giữ hộp; hướng lấy từ camera |
| 4 | Cyclist sát lan can/bụi cây, camera bị xe gần che (L2 72288, 72293) | `E1` `R_YAW_PCA` | Chưa đủ bằng chứng để đổi hướng hoặc xóa | Giữ nguyên, chuyển K2/phân xử (`ambiguous_pending=yes` theo R-V0-08) |
| 5 | Xe quay đầu về phía LiDAR bị gán ngược 180° (L3 72194, 72220) | **không có cờ** | PCA không phân biệt đầu/đuôi nên không bắt được E1 nặng | Bắt buộc soi camera cho mọi xe ở làn ngược chiều; đã đảo yaw +π |
| 6 | Cụm điểm nằm trong hàng cây/dải cây ven đường có hình dáng xe (L3 72195, 72196, 72240; L2 72247) | thường chỉ `E2`/`E7` | Cờ hình học không chứng minh được hộp ma; camera mới cho thấy không có xe | Xóa hộp, ghi `E6` |
| 7 | Cụm điểm sát bờ rào/vách trạm (L3 s03f30: 72225, 72226 là Cyclist giả) | `E3`/`E7` | Trụ, vách trạm xe buýt và hàng cây có tỉ lệ giống Cyclist | Xóa hộp, ghi `E6` |
| 8 | Xe buýt đỗ sát xe ego chỉ lộ một mặt (L3 s03f30) | không (thiếu hộp) | Pre-label bỏ sót, nằm trong cụm điểm lớn gần LiDAR | Thêm `Bus` thủ công, ghi `E5` |
| 9 | Bus/xe tải cao 3,0–3,4 m, hộp của tác giả khớp điểm LiDAR (L2 6205/6207, L3 72243) | `E3` `R_SIZE`/`R_COVERAGE` | Hộp đã trùng độ cao điểm (điểm cao 3,3–3,4 m); hạ h về 2,6 m làm hộp **thấp hơn vật thật** | Giữ nguyên kích thước; không kẹp theo khoảng Bảng 4.3 khi điểm LiDAR xác nhận |
| 10 | Hộp có l/w "đảo" so với yaw nhưng ôm đúng cụm điểm (L2 6222) | `E3` `R_SIZE` (w = 4,14 m) | Nhìn BEV hộp phủ đúng vết xe; chỉ tên chiều bị đảo | Không đổi kích thước; ghi chú để K2 chuẩn hóa l/w + yaw |
| 11 | Cyclist/Pedestrian nhỏ (l 0,85–1,0 m) sát lan can | `E3` | Không có bằng chứng để kéo dài thành 1,38 m; chưa phân biệt được người đi bộ dắt xe hay Cyclist | Giữ nguyên, chuyển K2/phân xử |

## Quy tắc rút ra cho guideline v1 (đề xuất)
- `E7` cho xe chỉ thấy một mặt: không đủ để sửa hộp, cần đối chiếu camera.
- Hướng xe (`E1` nặng): không tin PCA; xe ở y > 0 quay mặt về ego phải có yaw ≈ 270° (`4.71 rad`).
- Hộp ma gần cây/bờ rào: luôn chiếu tâm hộp lên camera (`scripts/cam_project.py`) trước khi quyết.

## Bài học về sửa tự động (đã gây lỗi và đã hoàn tác)
- `scripts/refine_boxes.py` kẹp kích thước vào Bảng 4.3 và dời tâm theo điểm nhìn thấy làm nhãn **tệ hơn** trên Bus, Cyclist, xe nhìn đuôi. Chỉ phần hạ/nâng đáy hộp (E2) khi bánh xe nằm sau đáy hộp ≥ 0,25 m là có bằng chứng.
- Quy tắc: mọi thay đổi kích thước, tâm, hướng phải có bằng chứng camera/LiDAR cho từng hộp; cờ `checks.py` chỉ là gợi ý.

## Soi trước L4 K2 · 13 cờ trên 102 hộp

Nguồn là `r1_L4_K1.csv`, kiểm bằng script v1 và ảnh chiếu camera. Các ghi chú dưới đây phục vụ lượt K2 của Việt.

- **E6, 6010 ở s04f00:** cam07 thấy rõ người đi bộ ngay trong khung. Giữ hộp dù LiDAR không có điểm trong khung.
- **E2, 8 cờ:** 5939 và 5948 lệch lần lượt khoảng 0,27 m và 0,24 m so với trung vị điểm nền gần hộp. 5946 lệch khoảng 0,297 m, sát ngưỡng, và cam05/cam09 có lan can che đáy. 5931, 5967, 5970, 5974 và 5978 có tối đa 7 điểm hỗ trợ gần mức nền mà script ước lượng. Cần xác nhận lại mặt đường cùng làn trước khi chỉnh.
- **E1, 5971 ở s04f20:** trong cam06 hình chiếu hướng hộp chỉ về phía đèn hậu, nhưng khung chiếu chồng xe tiền cảnh. Ưu tiên xác nhận đúng xe trong CVAT trước khi đảo yaw. Hướng 5972 khớp đầu xe đỏ trong cam03. Xe tải 6021 bị xe khác che, cần thêm góc nhìn để kết luận.
- **E7, 6026 ở s04f30:** Bus bị lan can che và điểm LiDAR chủ yếu nằm ở mặt hông. Giữ tâm cho đến khi có thêm bằng chứng.

## Phiên bản bàn giao dùng để đối chiếu audit L3

Các ID E6 `72181`, `72195`, `72196` đều có trong `r1_L3_T.csv` ở commit `ede0348`. Bản T về sau đã bỏ `72195` và `72196` ở `b814086`, rồi bỏ `72181` ở `31c8262`. Dùng bản T lịch sử để truy lại bằng chứng của Long. Báo cáo script trên bản T hiện tại ghi ba dòng này là ngoài tập đối chiếu.

Audit K2 của L3 còn hai nhóm bốn dòng trùng cặp frame/ID và mã lỗi, một nhóm ghi Hung và một nhóm ghi Hun. Lịch ghi Hun ở K2, còn commit xuất snapshot do Hung tạo. Cần xác nhận người kiểm trước khi gộp các dòng. Khi tổng hợp số lỗi, tính một lần cho mỗi cặp frame/ID và mã lỗi.
