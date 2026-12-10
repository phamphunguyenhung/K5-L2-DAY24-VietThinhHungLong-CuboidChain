# Báo cáo script · Day 24

## Vòng 1 · Kết quả tạm thời

Đã chạy tám luật trong `checks.py` trên bản T và K1 của L1–L4. Phép đo dùng audit sau khi chuyển 37 dòng sửa pre-label L1 sang ghi chú lượt T. L5 còn chờ snapshot K1.

| Chỉ số | Kết quả |
| --- | ---: |
| Lỗi audit đối chiếu được | 37 |
| Cờ script | 303 |
| Cờ khớp audit | 12 |
| Recall | 12/37 = 32,4% |
| Precision tối thiểu theo audit | 12/303 = 4,0% |
| Recall của luật kiểm đáy E2 | 10/15 = 66,7% |
| Precision tối thiểu của cờ E2 | 10/55 = 18,2% |

Có 24 dòng ngoài tập đối chiếu, gồm 21 dòng E5 thiếu hộp và 3 dòng E6 của L3 có ID nằm trong phiên bản T cũ. Precision là cận dưới vì các cờ chưa ghi trong audit có thể chứa lỗi thật. Với E4, precision là `null` vì script không sinh cờ E4 trong mẫu này.

Ví dụ cờ đúng là hộp Car `6743` ở `s01f00`. Đáy cao khoảng 0,32 m so với các điểm mặt đường lân cận. Sau khi hạ hộp trên bản K1, cờ E2 hết. Các trường hợp cờ lệch tâm khi chỉ thấy một mặt xe được ghi trong [edgecases.md](edgecases.md).

Kết quả toàn nhóm cần chạy lại sau khi có K1 của L5 và chốt audit. Số đo vòng 2 cần các snapshot T/K1 và audit vòng 2.

## Chuẩn bị vòng 2 · L2

Chạy script trên bản K2 của L2 có 79 hộp và nhận 37 cờ, gồm 4 cờ E2, 5 cờ E3, 2 cờ E6 và 26 cờ E7. Đã đối chiếu bốn cờ E2 bằng LiDAR và camera. Ba hộp `72277`, `72279` và `72301` lệch khoảng 0,18–0,23 m so với trung vị các điểm nền lân cận đã chọn. Hộp `72281` thiếu điểm nền sát vật. Bốn ca này chưa đủ bằng chứng để chỉnh đáy theo ngưỡng 0,30 m. Đây là số liệu trước lượt T vòng 2.
