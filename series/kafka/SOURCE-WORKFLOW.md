# Cập nhật source theo từng tập và liên kết với YouTube

## Nguyên tắc

Source là căn cứ kiểm chứng và tài liệu tự thực hành đi kèm. Video chia sẻ/hướng dẫn không nhúng source, IDE hoặc file cấu hình; khi cần chỉ nhắc ngắn cách triển khai. Kiểm tra source kỹ không đồng nghĩa đưa source lên hình. Quy tắc trình bày hiện tại nằm ở `PRESENTATION-POLICY.json`.

Source cho định dạng bài dài mới chỉ dùng Java với Spring Boot và Spring for Apache Kafka, Maven và test Java. Cả công cụ tạo tải/gây lỗi minh họa cũng dùng Java/Spring. Không chuyển nguyên log hoặc kết luận phụ thuộc client từ lab cũ sang; phải triển khai và chạy lại bản Spring. Ghi đủ JDK, Spring Boot, Spring Kafka, kafka-clients và broker, cùng giá trị cấu hình có hiệu lực. Chốt phiên bản tương thích trước khi lấy bằng chứng.

Một repo cho chuỗi Kafka. Làm tới tập nào thì bổ sung source, cấu hình, giải thích và kết quả của tập đó. Các tập được phát hành dần theo playlist; không chờ hoàn thành cả khóa mới đưa source lên.

`main` chứa các tập đã duyệt, `develop` chứa tiến độ mới nhất. Mỗi video đã phát hành dẫn tới đúng commit của tập đó; có thêm tag dễ nhớ `kafka-01`, `kafka-02`, ... để người xem tìm và chạy lại. Tag đã công bố được giữ nguyên, cùng SHA commit đầy đủ trong hồ sơ phát hành.

Repo quản lý theo git flow tại máy, chưa có remote GitHub. Nhánh, tag và lệnh phát hành nằm ở [WORKFLOW.md](../../WORKFLOW.md); khi khác nhau, áp dụng file đó.

## Cấu trúc dự kiến

```text
README.md                         Mục lục tập đã có, link video và hướng dẫn bắt đầu
series/kafka/ROADMAP.md            Toàn bộ lộ trình, phân biệt tập dự kiến và đã có
series/kafka/labs/01-intro/        Source / cấu hình / README của tập 01
series/kafka/labs/02-run-local/    Source / cấu hình / README của tập 02
series/kafka/labs/...              Bổ sung dần khi sản xuất
```

Có thể dùng chung helper hoặc môi trường, nhưng từng tập phải chỉ rõ lệnh chạy và phiên bản áp dụng. Link commit cố định giữ source chung đúng thời điểm quay video.

POC trừ tiền lặp hiện ở `episodes/001-kafka-double-charge/`; tiếp tục giữ đường dẫn đã gửi, dùng làm tư liệu phần ứng dụng. Không đổi nhãn thành tập 01 của khóa học.

## Một vòng sản xuất

Các bước dưới đây chỉ bắt đầu sau khi người dùng duyệt master plan. Hoàn thiện nội dung từng tập và chờ người dùng duyệt content trước khi tạo audio hoặc dựng video. Chi tiết tại [APPROVAL-WORKFLOW.md](APPROVAL-WORKFLOW.md).

1. Chọn tập tiếp theo từ lộ trình và xác định phần source cần bổ sung so với tập trước.
2. Làm trên nhánh ngắn hạn, ví dụ `episode/kafka-01`; bổ sung source, README, dependency và cấu hình đã ghim phù hợp.
3. Chạy POC, lưu artifact và ghi điều kiện thí nghiệm. Thử lệnh hướng dẫn từ môi trường sạch khi cần để xác minh khả năng tái hiện.
4. Hoàn thiện commit source, ghi lại SHA. Dựng video từ kết quả chạy đúng source này.
5. Khi sửa source sau lúc dựng, kiểm tra lại phần hình/lời/kết luận bị ảnh hưởng; chạy và dựng lại khi cần.
6. Sau khi duyệt, cập nhật `main`, tạo tag `kafka-NN` trỏ đúng commit source. Chỉ công bố link sau khi source đã được push và kiểm tra truy cập được.
7. Điền source permalink, README đúng tập, môi trường và playlist vào metadata video. Liên kết README của repo ngược về video sau khi video có URL thật.
8. Cập nhật mục lục và trạng thái tập. Mỗi tập phát hành có hồ sơ source/video/POC tương ứng.

Chưa có quy định phải dùng Pull Request cho repo một người. Chọn thao tác Git đơn giản phù hợp; phần bắt buộc là giữ đúng phiên bản source đã dùng và đối chiếu được với video.

## Thông tin cần giữ cho một tập

- Số tập và tiêu đề.
- Trạng thái source/video.
- SHA commit source đầy đủ, tag và đường dẫn POC.
- Phiên bản Kafka, SDK, client và topology.
- Lệnh chạy, artifact hoặc kết quả thực nghiệm.
- URL source permalink đã xác minh.
- URL video và playlist sau khi tồn tại.

Khi sửa lỗi cho tập đã phát hành, thêm ghi chú sửa lỗi và một commit/tag mới, ví dụ `kafka-01.1`. Giữ tag gốc và chỉ rõ khác biệt để người xem video cũ vẫn kiểm chứng được hành vi tại thời điểm quay.

## Dẫn người xem từ YouTube tới repo

- Mục liên kết trên hồ sơ kênh: đặt tên dễ tìm như `Source code Kafka` và trỏ repo/mục lục khi repo đã công khai.
- Với Shorts: lời kết có thể nói “Source của tập này ở liên kết trên trang kênh, tìm Kafka 01”. Mô tả ghi số tập và địa chỉ source để người xem có thể sao chép.
- Với video thường: đặt source permalink của tập ở phần đầu mô tả; có thể bổ sung ở bình luận ghim sau khi được phép đăng bình luận.
- Repo README có bảng số tập, chủ đề, source đúng phiên bản và video để người xem đi theo cả hai chiều.

YouTube hiện không cho bấm URL trong mô tả/bình luận Shorts; liên kết hồ sơ kênh có thể bấm. Liên kết ngoài trong mô tả/bình luận video thường yêu cầu quyền truy cập tính năng nâng cao. Nguồn: [YouTube Help — Sharing links with your audiences](https://support.google.com/youtube/answer/13748639?hl=en).

Đây là kế hoạch gắn liên kết; chưa thay đổi kênh, đăng bình luận hay phát hành video.
