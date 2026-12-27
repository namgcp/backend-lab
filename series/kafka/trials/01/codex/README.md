# Kafka 01 — Một đơn phở đi tới bếp

Bản thử Codex: 8 cảnh, 54,133 giây, đồ họa chuyển động tự vẽ bằng Pillow, giọng Hải Đăng tạo local. Không nhạc, không dùng kho ảnh/video hay dịch vụ trả phí.

## Sản phẩm

- `artifacts/video.mp4`: 1080×1920, 30 fps, H.264, AAC mono 48 kHz.
- `artifacts/subtitles.vi.srt`: 21 câu phụ đề, khớp cùng timeline dùng để đốt chữ lên video.
- `artifacts/storyboard.jpg`: 8 khung hình trích từ MP4 cuối.
- `story.json`: kịch bản, hướng hình ảnh, cấu hình giọng đọc và tham chiếu bằng chứng.
- `artifacts/narration-hai-dang.wav`: lời đọc đã cân âm lượng.
- `artifacts/validation.json`, `artifacts/decode.log`, `REVIEW.md`: kiểm tra kỹ thuật và ghi chú rà soát.

## Dựng lại

Chạy từ gốc repository, dùng môi trường và model cache đã có sẵn. Không cần cài gói, không gọi Docker, không chạy lại lab.

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B series/kafka/trials/01/codex/generate_voice.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B series/kafka/trials/01/codex/render_video.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B series/kafka/trials/01/codex/verify_media.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B series/kafka/trials/01/codex/review_audio.py
```

`render_video.py --preview` chỉ dựng storyboard, PNG và phụ đề. `verify_media.py` thay storyboard bằng ảnh giải mã từ MP4. Font Arial dùng từ hệ thống macOS hiện tại. VieNeu được khóa phiên bản 3.9.2, ONNX FP32, preset Hải Đăng; không thay giọng. Mỗi câu được tạo riêng, giữ khoảng nghỉ, giảm tốc 10% bằng `atempo` không đổi cao độ. Kết quả tạo giọng được cache trong thư mục này.

## Nguồn và phạm vi

Đọc `../BRIEF.md`, `../evidence.json`, `../../../labs/01-intro/order.py` và `kitchen.py`. Tham khảo cách gọi VieNeu/FFmpeg trong `episodes/001-kafka-double-charge/` nhưng không sửa các file đó. Toàn bộ mã dựng và sản phẩm ghi trong thư mục `codex/`.

Hai dòng log trên video lấy nguyên văn từ `evidence.json`, phần tử `log[1]` và `log[2]`, lần chạy `e7d642e5`. Số giây hiển thị là thời gian tương đối của bằng chứng, không phải thời gian phát video. Mã DH-001 và món Phở bò trong hình minh họa cũng lấy từ bằng chứng này. Không tạo log, mã đơn hoặc thời gian giả. Không hiển thị mã nguồn ứng dụng trên video. Không tiết lộ kết quả thử tắt bếp ở tập này.

Các cảnh cơ chế gắn nhãn “SƠ ĐỒ MINH HỌA”; cảnh bằng chứng gắn nhãn “TRÍCH LOG CHẠY THẬT”. Tờ đơn chuyển động là biểu diễn khái niệm, không phải mô phỏng độ trễ mạng thực tế. Không khẳng định Kafka luôn tốt hơn gọi trực tiếp hoặc dữ liệu không bao giờ mất.
