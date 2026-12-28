# Hướng dẫn cho AI làm việc trong repo này

Repo làm series video ngắn tiếng Việt "Kafka từ cơ bản đến vận hành", 45 tập, mỗi tập có thí nghiệm chạy thật. Trả lời người dùng bằng tiếng Việt.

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

- Đang ở nhánh `episode/kafka-02`. Nhánh này còn chứa các sửa đổi công cụ chưa có trên `develop`; chúng vào `develop` khi tập 02 được duyệt và gộp. Đây là ngoại lệ một lần; từ tập 03 sửa công cụ trên `feature/…`.
- **Tập 01**: đã duyệt, đã lên YouTube ở chế độ riêng tư. Người dùng chưa chọn công khai luôn hay sửa trước. Đề xuất sửa đã nêu với người dùng, **chưa được đồng ý**: cảnh 3 giải thích "Kafka là hệ thống nhận và lưu dữ liệu" ngay đầu cảnh; cảnh 5 bỏ câu "Đọc không có nghĩa là xóa đơn" vì trùng ý; cảnh 7 đổi câu cuối thành "Đọc xong, dữ liệu vẫn còn đó"; hiện địa chỉ `github.com/namgcp/backend-lab` trong hình. Nếu họ đồng ý, sao lưu `artifacts/video.mp4` trước khi dựng bản mới; video mới phải tải lên thành video khác.
- **Tập 02**: nội dung v1 chờ người dùng duyệt. Khi dựng, thêm địa chỉ `github.com/namgcp/backend-lab` vào nhãn hình cảnh 4, vì người dùng muốn người xem biết thí nghiệm chạy thật. Chỉ là nhãn nên không phải duyệt lại nội dung; nếu đổi lời đọc hoặc phụ đề thì phải duyệt lại.
- Kênh YouTube chưa xác minh và chưa kết nối API.
