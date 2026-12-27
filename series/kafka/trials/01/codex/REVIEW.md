# Rà soát bản cuối

## Hình ảnh và chữ

Đã xem storyboard 8 cảnh trước khi mã hóa, xem riêng khung bằng chứng ở kích thước đầy đủ, sau đó xem lại storyboard lấy từ MP4 cuối và khung kết ở kích thước đầy đủ. Không thấy chữ bị cắt, chồng hoặc tràn hộp. Tăng chữ log từ 38 lên 42 px sau bản nháp; phụ đề 46 px, tối đa hai dòng. Chữ chính nằm trong vùng x=64…926, y=100…1618, để trống mép phải và phần đáy cho giao diện Shorts. Mã dựng kiểm tra bounding box của mọi đoạn chữ trong cả 1.624 khung hình, không chỉ khung đại diện.

Đồ họa có tờ đơn di chuyển, mũi tên đọc/nhận, hiệu ứng bấm đặt món, đơn đi vào cuốn sổ, gạch chân mã đơn và thanh tiến trình. Nhãn minh họa/bằng chứng được giữ rõ. Không dùng ảnh, cảnh quay hay âm nhạc lấy từ bên ngoài.

## Giọng và phụ đề

Đúng VieNeu 3.9.2 / ONNX / FP32 / Hải Đăng. Đã bỏ cách ghi phiên âm thủ công tên Kafka vì bước ASR ban đầu nhận thành “ca APK”; bản cuối dùng phát âm nguyên bản của model và ASR nhận đúng Kafka. Giảm tốc 10% mà không đổi cao độ, nới khoảng nghỉ. Phụ đề lấy từ kịch bản, đặt theo độ dài từng câu đã xử lý; không lấy văn bản ASR làm phụ đề.

Đã chạy nhận dạng giọng nói local trên toàn bộ lời đọc cuối, đối chiếu với kịch bản: không thấy thiếu câu hoặc sinh thêm đoạn; vẫn có vài nhận dạng không chắc như “thẳng/thảm”, “cùng/cũng”, “tập/thập”. Đây là kiểm tra tự động, không phải nghe duyệt thủ công. Công cụ xuất audio không cung cấp âm thanh có thể nghe trong phiên này, nên không khẳng định đã nghe kiểm chứng phát âm bằng tai.

## MP4 cuối

- Giải mã toàn bộ video và audio bằng FFmpeg với `-xerror -err_detect explode`: đạt, không lỗi.
- 1.624 khung hình, 30 fps, 54,133 giây; 1080×1920, H.264, yuv420p.
- Audio AAC mono, 48.000 Hz; đo trên AAC đã mã hóa: −16,73 LUFS, true peak −1,36 dBTP, không clipping.
- 21 câu SRT, nội dung khớp kịch bản, timeline liên tục; chênh thời lượng hình/tiếng dưới một khung hình.
- Hai dòng log, mã đơn, thời gian và run ID khớp bằng chứng đã cung cấp.
- `artifacts/validation.json` có SHA-256 của MP4, phụ đề, story và evidence; `artifacts/decode.log` lưu tiến trình giải mã.

## Giới hạn

Chưa nghe duyệt thủ công, chưa xem trên thiết bị điện thoại thật hoặc trong ứng dụng Shorts. Khung an toàn dùng bố cục phổ biến; giao diện từng ứng dụng có thể khác. Bằng chứng là file được cung cấp, không phải lần chạy lab mới trong phiên này. Không thay đổi Docker, không cài gói hệ thống, không commit/push, không đọc hai thư mục bị cấm.
