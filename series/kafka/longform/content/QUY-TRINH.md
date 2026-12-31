# Quy trình một bài dài (cho AI)

Khuôn mẫu là bài 02: `labs/02-three-books`, `content/reviews/02/`, `videos/02-three-books`, `tools/longform/party.py`. Luật chung ở `AGENTS.md`.

## 1. Thí nghiệm (`labs/NN-ten`)

- Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, broker `apache/kafka:4.4.0`; chép khuôn compose, pom, Makefile của bài 02. Compose đặt tên `kafka-series-longNN`, không mở cổng ra máy. Không ngôn ngữ nào khác.
- Mỗi sự kiện có thật được ghi thành JSON (`EventLog`): mốc ms, mã đơn, partition, offset, bếp. Hình trong video phát lại đúng các sự kiện này.
- Chạy hai lượt trọn vẹn. Lượt 1 chép vào `videos/NN-ten/<ten>.json`; lượt 2 giữ ở `artifacts/run2.txt` để đối chiếu. Điều gì hai lượt khác nhau thì không được kể như điều chắc chắn.
- Kịch bản không tái hiện được thì ghi là không tái hiện được. Không sửa số.
- Xong thì `make down`. Không đụng container không thuộc `kafka-series-…`. Mỗi lúc chỉ một thí nghiệm chạy.

## 2. Đề bài (`content/reviews/NN/v1/DE-BAI.md`)

Theo đúng các mục của `reviews/02/v1/DE-BAI.md`: bài trước kể gì và câu treo cuối bài, người nghe mang về gì, số liệu thật, giới hạn phải tôn trọng, yêu cầu lời, hình, cách ghi. Chỉ số liệu nằm trong đề bài mới được vào kịch bản.

## 3. Kịch bản

Ba bản A, B, C khác góc mở, ba agent viết riêng. Bốn góc nhìn (`nguoi_moi`, `ky_su`, `nguoi_luot`, `bien_tap`) chấm riêng, không thấy ý kiến nhau. Lấy bản được bầu, ghép phần hay của bản kia thành FINAL, chấm lại tới khi hết lỗi phải sửa. Điểm và phiếu ghi đúng như agent trả về vào `content/reviews/NN.json`.

Điều đã học từ bài 01 và 02:

- Quán ăn là thế giới chung của cả series. Bài sau trả lời câu treo của bài trước.
- Mỗi cảnh trả lời một câu hỏi. Đoạn liệt kê khái niệm liền nhau là chỗ người xem bỏ đi.
- Viết cho tai: tránh chữ gần âm đứng gần nhau ("bếp giữ" và "bếp giữa"), "từ không" (viết "từ số không"), số đứng sát chữ "một" ("dòng mười, một nồi bún"), câu cụt ba bốn chữ.
- Không so hai con số đo bằng hai đồng hồ khác nhau.

## 4. Hình (`tools/longform/<ten>.py`)

- Vẽ bằng bộ nét của `diner.py` và `party.py`; mỗi cảnh một hàm, bám `p.q` (vị trí theo câu, đếm từ 0). Không quá 18 từ một khung.
- Lỗi hay gặp: số hiện trước khi lời nói tới; đồng hồ chạy lùi; bếp bốc khói khi không có việc; nhãn bị che; hình trái với câu đang đọc.
- Xem bảng khung hình hai ô mỗi câu cho mọi cảnh trước khi chấm.

## 5. Giọng và video

Thu giọng, cho máy nghe lại từng câu, đọc lại câu khó thành vài lượt rồi chọn (`voice-takes.json`), sau đó mới dựng hình bằng `make.py`. Kiểm khung hình và phụ đề của MP4.

Giọng Hải Đăng đọc khoảng 0,216 giây một từ, cộng nhịp nghỉ: 3.067 từ ra 13 phút. Muốn 12,5–14 phút thì viết 3.000–3.300 từ.
