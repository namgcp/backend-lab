# Kafka: vì sao một yêu cầu có thể bị trừ tiền hai lần?

POC dùng **Kafka thật và PostgreSQL thật**. Consumer chạy trong tiến trình riêng, dừng đột ngột bằng `os._exit(23)` đúng ở điểm lỗi rồi khởi động lại cùng consumer group. Đây là ví thử nghiệm trong database, không gọi ngân hàng hay thu tiền thật.

## Chạy POC

Cần Docker đang chạy, Docker Compose v2+, `make`, và [uv](https://docs.astral.sh/uv/). Hai cổng local `19092`, `15432` phải còn trống. Chạy trong thư mục chứa README này:

```sh
make demo
```

Lệnh tạo môi trường Python 3.13 riêng, cài hai dependency đã ghim phiên bản, bật Kafka/PostgreSQL và chạy toàn bộ kiểm tra. Hai Docker image cũng ghim digest trong `compose.yaml`. Lần đầu cần mạng để tải dependency/image. Mỗi lượt tạo topic, consumer group, tài khoản và mã thanh toán mới; không reset dữ liệu của lượt trước.

Nếu đang đứng ở thư mục gốc project:

```sh
cd episodes/001-kafka-double-charge
make demo
```

## Kết quả cần thấy

Mỗi case bắt đầu với 1.000.000đ; chỉ gửi một record yêu cầu trừ 100.000đ.

| Mốc | Code cũ | Bản sửa |
| --- | ---: | ---: |
| Trước xử lý | 1.000.000đ | 1.000.000đ |
| DB đã commit, consumer chết | 900.000đ | 900.000đ |
| Kafka committed next offset ở thời điểm chết | 0 | 0 |
| Khởi động lại, nhận lại record offset 0 | 800.000đ | 900.000đ |
| Số dòng ledger cuối cùng | 2 | 1 |
| Kafka committed next offset sau xử lý thành công | 1 | 1 |

`offset` trong log `received` là vị trí record hiện tại; `committed_next_offset` là vị trí lần đọc tiếp theo. POC chủ động lưu checkpoint 0 trước lượt xử lý đầu, nên không dựa vào trường hợp chưa có checkpoint.

Kết thúc phải có `14 checks passed`. Bằng chứng có cấu trúc nằm ở `artifacts/evidence.json`, gồm topic/partition/offset, payment_id, log hai tiến trình và số dư đọc từ PostgreSQL. Video lấy dữ liệu từ file này; không tự tạo số liệu minh họa.

## Đọc source

- `consumer.py`: tắt auto commit và auto offset store; DB thành công rồi mới commit `offset + 1`. Điểm crash ở ngay giữa hai bước.
- `payment.py`: `safe=False` luôn trừ tiền; `safe=True` giành khóa nghiệp vụ bằng `INSERT … ON CONFLICT DO NOTHING RETURNING`.
- `run_demo.py`: tạo topic, gửi record, chạy/crash/restart consumer, đọc checkpoint và số dư, đối chiếu kết quả.
- `compose.yaml`: Kafka KRaft một broker và PostgreSQL riêng của tập này; cổng chỉ bind loopback.

Bản sửa ghi `processed_payments.payment_id` (primary key), cập nhật ví và ghi ledger **trong cùng transaction PostgreSQL**. Nếu khóa đã tồn tại với cùng account/amount thì bỏ qua debit. Cùng khóa nhưng payload khác bị từ chối. Không dùng kiểu `SELECT xem có chưa` rồi mới `INSERT` vì hai yêu cầu có thể chạy đồng thời.

Mã thanh toán giữ nguyên qua mọi lần retry. POC kiểm tra cả trường hợp cùng mã được publish lại ở **Kafka offset mới**, nên cơ chế chống lặp không phụ thuộc vào topic/partition/offset. Producer đã bật idempotence; điều đó không ngăn consumer chạy lại thao tác database.

## Những gì đã được kiểm tra

Tám kiểm tra cho hai nhánh: debit đã bền vững nhưng checkpoint chưa đổi; nhận lại cùng record sau restart; số dư/ledger đúng; checkpoint tăng sau xử lý. Sáu kiểm tra bổ sung:

1. Cùng payment_id xuất hiện ở offset mới vẫn chỉ debit một lần.
2. Chết trước DB commit: khóa, debit và ledger cùng rollback.
3. Retry sau rollback xử lý thành công đúng một lần.
4. Tám lời gọi DB đồng thời cùng payment_id chỉ có một lời gọi debit.
5. Từ chối cùng key nhưng đổi amount.
6. Payload bị từ chối không làm thay đổi số dư.

Kiểm tra đồng thời ở tầng DB là kiểm tra ràng buộc unique và transaction, không giả là tám Kafka consumer cùng sở hữu một partition.

## Giới hạn cần hiểu

POC mô phỏng trừ số dư **nội bộ PostgreSQL**. Nếu consumer gọi cổng thanh toán bên ngoài, transaction DB này không bao trùm cuộc gọi đó; cần thiết kế idempotency theo hợp đồng của nhà cung cấp, trạng thái retry và đối soát. Kafka transaction cũng không tự gộp PostgreSQL vào transaction Kafka.

Một broker, một partition, replication factor 1 phục vụ tái hiện lỗi, không phải cấu hình triển khai production. POC không kiểm tra failover broker, độ bền khi mất disk, DLQ hay throughput. Bản `commit trước DB` chỉ được giải thích bằng sơ đồ trong video, không được ghi là một case đã chạy.

Phạm vi đảm bảo: cùng payment_id, cùng account/amount và khóa vẫn còn trong DB thì nghiệp vụ debit chỉ thành công một lần. POC không xóa khóa; nếu production có TTL hoặc nhiều tenant, phải thiết kế vòng đời và phạm vi key tương ứng. Không tuyên bố giao nhận message exactly-once.

## Dựng lại video

Chạy `make demo` trước để có evidence, rồi:

```sh
make video
```

Lệnh cài VieNeu 3.9.2, Pillow và FFmpeg nhúng; tải model v3 Turbo/codec vào cache Hugging Face ở lần đầu; sinh giọng **Hải Đăng / ONNX / FP32 / 6 luồng** rồi dựng MP4 1080×1920, 30fps. Không có nhạc nền. Không gọi API TTS trả phí.

- `story.json`: kịch bản hiển thị và lời đọc riêng; thuật ngữ trên màn hình giữ đúng chính tả.
- `generate_voice.py`: tạo từng đoạn WAV, nối lời đọc và ghi thời lượng đo được vào `voice-metadata.json`.
- `render_video.py`: đồ họa, SQL trích từ source và log chọn trường từ evidence, phụ đề, MP4.
- Output: `artifacts/kafka-double-charge-hai-dang.mp4`, `subtitles.vi.srt`, `storyboard.jpg`, `narration-hai-dang.wav`, `production.json`.

Các mốc cảnh bám độ dài WAV; mốc phụ đề trong mỗi cảnh được chia gần đúng theo số từ, chưa phải forced alignment. Cần nghe duyệt trước khi đăng. ASR có thể hỗ trợ tìm chỗ đáng nghe lại, không chứng minh TTS đọc đúng/sai:

```sh
uv pip install --python .venv/bin/python faster-whisper==1.2.1
.venv/bin/python review_voice.py
```

Model v3/codec được SDK tải từ revision `main`; SHA thực tế được ghi trong `voice-metadata.json`. File dependency ghim SDK, chưa khóa toàn bộ trọng số về một SHA khi tải lại. Sinh giọng có lấy mẫu, không hứa WAV giống bit-for-bit ở máy khác.

## Dừng môi trường của tập này

```sh
make down
```

Lệnh chỉ dừng/xóa container và network của compose project `backend-lab-ep001`. Artifact và source vẫn ở máy. Dữ liệu bên trong container của POC có thể mất khi container bị xóa.

## Nguồn kỹ thuật

- [Apache Kafka 4.1 — Message Delivery Semantics](https://kafka.apache.org/41/design/design/#message-delivery-semantics): cửa sổ lỗi giữa xử lý và lưu vị trí, cùng giới hạn khi ghi ra hệ thống bên ngoài.
- [PostgreSQL 17 — INSERT / ON CONFLICT / RETURNING](https://www.postgresql.org/docs/17/sql-insert.html): unique conflict và nhận biết hàng thực sự được chèn.
- [VieNeu-TTS — SDK và preset voices](https://github.com/pnnbao97/VieNeu-TTS): backend local và preset Hải Đăng.
