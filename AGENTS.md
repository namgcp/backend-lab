# Hướng dẫn cho AI làm việc trong repo này

Repo làm series tiếng Việt "Kafka từ cơ bản đến vận hành", mỗi tập có thí nghiệm chạy thật. Người dùng đã yêu cầu chuyển sang video khoảng 15 phút và làm lại từ tập 01. Lộ trình v4 đang được đề xuất trong `series/kafka/LONGFORM-PLAN.json`: 24 bài, khoảng 12–18 phút, khung hình 16:9. Số bài, cách gộp và khung hình đang chờ duyệt; 45 chủ đề và các bản ngắn v3 là tư liệu cũ. Trả lời người dùng bằng tiếng Việt.

## Bắt đầu mỗi phiên

```sh
git status -sb
.venv/bin/python -B tools/workflow/flow.py status
```

Rồi đọc [WORKFLOW.md](WORKFLOW.md) và làm đúng bước `status` nêu. `status` ghi CHỜ NGƯỜI DÙNG thì dừng và hỏi; không tự làm tiếp tập khác nếu người dùng chưa bảo.

## Luật không được bỏ qua

1. **Hai cửa duyệt.** Chưa duyệt nội dung thì chưa tạo giọng, chưa dựng video. Chưa duyệt video thì chưa đăng. Duyệt là lời thật của người dùng về đúng bản đó, truyền nguyên văn vào `flow.py`. Không tự viết lời duyệt.
2. **Không gửi bản làm một lần.** Ít nhất ba kịch bản khác góc mở, bốn góc nhìn chấm độc lập, sửa và chấm lại tới khi hết lỗi phải sửa. Bốn góc nhìn chạy bằng bốn subagent riêng; không có subagent thì chạy bốn lần `codex exec` riêng, không cho thấy ý kiến của nhau. Không tự bịa điểm.
3. **Người dùng đọc trang HTML, không đọc `.md`.**
4. **Log và kết quả trong video phải lấy từ lần chạy thật.** Không nói quá điều thí nghiệm chứng minh.
5. Không sửa tay `MASTER-PLAN.json`; chỉ đổi qua `flow.py` và `upload.py`.
6. Repo trên GitHub **công khai**. Không commit bí mật, email riêng, đường dẫn máy cá nhân. Giữ `git config user.email` hiện tại (email ẩn danh). Chỉ đẩy `main`, `develop` và tag đã duyệt; không đẩy nhánh `episode/…`.
7. Không đổi video hay danh sách phát sang công khai nếu người dùng chưa nói rõ.
8. Container không thuộc `kafka-series-…` là của dự án khác, không đụng tới. Chạy xong thí nghiệm thì `make down`.
9. Mỗi lúc chỉ một AI sửa repo này. Thấy thay đổi chưa commit không phải của mình thì hỏi trước.
10. **Source bài học chỉ dùng Java/Spring.** Người dùng yêu cầu: “Source code sử dụng spring nhé. Đừng dùng ngôn ngữ khác”. Source ứng dụng, test, bộ tạo tải và gây lỗi minh họa cho bài dài dùng Java, Spring Boot và Spring for Apache Kafka. Không đưa ngôn ngữ lập trình khác vào source bài mới. Các lab cũ chỉ là tư liệu; phải viết và chạy lại bản Spring để lấy bằng chứng. Ghim JDK, Spring Boot, Spring Kafka, kafka-clients và broker sau khi xác minh tương thích. Phân biệt config Kafka Java client với Spring listener container; không bê mặc định hay cơ chế client cũ sang.

## Việc cần công cụ riêng

| Việc | Khi không có công cụ |
| --- | --- |
| Cập nhật trang trên claude.ai (`publish_files`, chỉ Claude có) | Chạy `page.py` rồi `open review/index.html`. Báo người dùng rằng link claude.ai là bản cũ. Không chạy `page.py --published`. |
| Tải lên YouTube bằng Chrome | `upload.py publish N` nếu người dùng đã kết nối API. Chưa thì đưa đường dẫn MP4, tiêu đề, mô tả (`upload.py publish N --dry-run`) để họ tự tải lên ở chế độ riêng tư, rồi chạy `upload.py record`. |
| Docker, mạng, ghi `.git` bị sandbox chặn | Xin quyền chạy lệnh đó; không bỏ qua thí nghiệm hay giả kết quả. |

## Kiểm tra trước khi commit

```sh
for d in shorts workflow youtube; do .venv/bin/python -B -m unittest discover -s tools/$d -p 'test_*.py' || break; done
```

## Bàn giao ngày 28/12/2026 (xóa từng dòng khi xong)

- Đang chuyển định dạng trên `feature/kafka-longform`, tách từ `episode/kafka-02` để giữ đủ công cụ đang có. Các sửa đổi công cụ của nhánh tập 02 vẫn chưa vào `develop`; chưa gộp hoặc đẩy trong lúc duyệt lộ trình mới. Các sửa công cụ mới làm trên nhánh `feature/…`.
- Người dùng chọn “Làm lại từ tập 01”. Đang chờ duyệt lộ trình v4 trên trang HTML; không lấy lời duyệt nội dung/video ngắn cũ làm lời duyệt cho bản dài. `flow.py status` ưu tiên yêu cầu chuyển định dạng; các lệnh sản xuất/đăng bản cũ bị chặn trong lúc chuyển. Giữ nguyên MP4, evidence, lịch sử duyệt và YouTube riêng tư; chưa có video dài. Sau khi duyệt lộ trình phải triển khai vùng sản xuất và bộ dựng bài dài riêng trước khi dựng, không ghi đè thư mục video ngắn cũ.
- **Tập 01**: đã duyệt, đã lên YouTube ở chế độ riêng tư. Người dùng chưa chọn công khai luôn hay sửa trước. Đề xuất sửa đã nêu với người dùng, **chưa được đồng ý**: cảnh 3 giải thích "Kafka là hệ thống nhận và lưu dữ liệu" ngay đầu cảnh; cảnh 5 bỏ câu "Đọc không có nghĩa là xóa đơn" vì trùng ý; cảnh 7 đổi câu cuối thành "Đọc xong, dữ liệu vẫn còn đó"; hiện địa chỉ `github.com/namgcp/backend-lab` trong hình. Nếu họ đồng ý, sao lưu `artifacts/video.mp4` trước khi dựng bản mới; video mới phải tải lên thành video khác.
- Kênh YouTube chưa xác minh và chưa kết nối API.
