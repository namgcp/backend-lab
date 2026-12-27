# Backend Lab — video ngắn có POC

Các video nối tiếp thành một chuỗi học công nghệ từ cơ bản tới nâng cao, từ lý thuyết tới thực hành, ứng dụng, kiến trúc và vận hành. Mỗi chuỗi được tổ chức thành một playlist YouTube có thứ tự học rõ ràng.

Chuỗi đầu tiên: [Kafka từ cơ bản đến vận hành — lộ trình 45 tập](series/kafka/ROADMAP.md).

**Master plan v3 đã duyệt chặng 1 (tập 01–11); các chặng sau mới duyệt khung.** [Quy trình mỗi ngày một video](WORKFLOW.md): soạn và chấm nhiều bản → người dùng duyệt nội dung → dựng → người dùng duyệt video → đăng YouTube.

Source được cập nhật theo từng tập. Mỗi tập đã phát hành gắn với commit/tag cố định; repo có mục lục dẫn tới video, còn metadata video dẫn tới đúng source. Xem [quy trình cập nhật repo và gắn link YouTube](series/kafka/SOURCE-WORKFLOW.md).

[Phân tích hành trình người xem và đề xuất triển khai](series/kafka/AUDIENCE-STRATEGY.md) bổ sung cách người xem gặp một tập bất kỳ, học theo playlist và chuyển sang chạy source. Đây là giả thuyết cần kiểm chứng bằng phản hồi/Analytics sau khi phát hành.

Tiêu chuẩn cho mọi video:

1. Có source code POC, lệnh chạy và phiên bản dependency.
2. Mỗi tập giải thích một ý chính và có thực nghiệm phù hợp: quan sát một khái niệm, so sánh cấu hình hoặc tái hiện/sửa lỗi. Kết quả phải lấy từ lần chạy thật.
3. Dùng log/kết quả chạy thật trong hình minh họa; phân biệt rõ sơ đồ với bằng chứng.
4. Ghi giới hạn của POC và nguồn tài liệu kỹ thuật.
5. Lời đọc tiếng Việt: VieNeu local, preset Hải Đăng. Phụ đề giữ đúng tên kỹ thuật; văn bản đọc có thể diễn đạt lại để dễ nghe.

Tập sau kế thừa kiến thức và môi trường của tập trước; mở đầu nhắc ngắn kiến thức cần có, kết thúc nối sang một câu hỏi của tập tiếp theo. Video lý thuyết có ví dụ chạy được; video thực hành giải thích cơ chế đằng sau kết quả.

Bản thử đã dựng: [Kafka — một yêu cầu, hai lần trừ tiền](episodes/001-kafka-double-charge/README.md). Nội dung này thuộc phần ứng dụng, làm tư liệu cho tập 31–32 trong lộ trình mới. Đường dẫn cũ được giữ để các link đã gửi vẫn mở được; đây chưa phải tập 01 của playlist.
