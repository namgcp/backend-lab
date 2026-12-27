# Đề bài chung — video thử tập 01

Hai bên, Codex và Claude, mỗi bên tự viết kịch bản và dựng một video từ cùng đề bài. Đây là bản thử để người dùng so sánh, chưa phải bản phát hành.

## Nội dung

- Tập 01 của chuỗi học Kafka tiếng Việt: “Kafka là gì? Dữ liệu đi từ nơi gửi đến nơi nhận như thế nào?”
- Người xem là lập trình viên chưa biết Kafka.
- Một ý chính: bên gửi đưa dữ liệu cho Kafka, Kafka lưu lại, bên nhận lấy từ Kafka; hai bên không gọi trực tiếp nhau.
- Bối cảnh: giao đồ ăn, một chương trình đặt món và một chương trình của bếp.
- Chưa dạy producer, consumer, broker, topic, offset, partition.
- Kết bằng câu hỏi mở: tắt bếp rồi mới đặt món thì đơn có mất không? Tập 02 người xem tự chạy và thử.

## Bằng chứng

- Log, mã đơn và thời gian chỉ lấy từ `evidence.json` cạnh file này. Code chỉ lấy từ `series/kafka/labs/01-intro/order.py` và `kitchen.py`.
- Phân biệt rõ sơ đồ minh họa với kết quả chạy thật. Không dựng log giả.
- Không nói Kafka luôn tốt hơn gọi trực tiếp, không nói dữ liệu không bao giờ mất.

## Kỹ thuật

- MP4 dọc 1080×1920, 30 fps, H.264, AAC 48 kHz, dài 45–90 giây.
- Giọng VieNeu local, preset Hải Đăng (vieneu 3.9.2, onnx, fp32). Không nhạc. Không dùng dịch vụ trả phí hoặc tài nguyên có bản quyền.
- Phụ đề tiếng Việt trên hình và file `.srt`. Chữ đọc được trên điện thoại, tránh vùng nút bấm bên phải và đáy của Shorts.
- Có sẵn Python ở `.venv` gốc repo với vieneu, Pillow, imageio-ffmpeg. Có thể tham khảo cách làm trong `episodes/001-kafka-double-charge/` nhưng không sửa thư mục đó. Tự do chọn phong cách hình ảnh.

## Sản phẩm

Mỗi bên chỉ ghi vào thư mục của mình, `trials/01/codex/` hoặc `trials/01/claude/`: source dựng, `story.json`, và trong `artifacts/`: `video.mp4`, `subtitles.vi.srt`, `storyboard.jpg`. Không đọc thư mục của bên kia và không đọc `series/kafka/content/`.

## Tiêu chí so sánh

Đúng kỹ thuật, dễ hiểu với người mới, câu mở đầu, hình ảnh và chuyển động, độ dễ đọc, nhịp lời đọc, trung thực với bằng chứng.
