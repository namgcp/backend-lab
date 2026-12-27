# Đăng YouTube tự động

Sau khi bạn duyệt video, `upload.py publish N` đăng video, thêm vào playlist và gắn phụ đề. Lệnh chỉ đăng đúng file đã duyệt, đúng kênh đã ghi nhận, và không tự đăng lần hai nếu lần trước dừng giữa chừng.

## Bạn làm một lần

1. **Tạo kênh.** Đăng nhập YouTube bằng tài khoản Google bạn muốn dùng: ảnh đại diện → Cài đặt → Tài khoản → Tạo kênh.
2. **Bật API.** Trong [Google Cloud Console](https://console.cloud.google.com/), tạo project và bật **YouTube Data API v3**.
3. **Tạo quyền đăng nhập.** Cấu hình màn hình xin quyền OAuth (loại External), rồi tạo OAuth client loại **Desktop app** và tải file JSON.
4. **Chuyển app sang In production.** Nếu để ở trạng thái Testing, quyền đăng hết hạn sau 7 ngày.
5. **Cất file vừa tải** ở `~/.config/videosngan/client_secret.json`. File này nằm ngoài repo; không gửi vào chat.
6. **Kết nối kênh.** Chạy lệnh dưới, rồi tự đăng nhập và cấp quyền trong trình duyệt:

```sh
.venv/bin/python tools/youtube/upload.py login
```

Lệnh in tên kênh đã kết nối và ghi vào `channel.json`. Quyền truy cập lưu ở `~/.config/videosngan/token.json`, chỉ tài khoản của bạn đọc được.

## Cấu hình

`channel.json`: `privacy` (`public`, `unlisted`, `private`) và `source_url` (địa chỉ GitHub khi repo đã công khai; để `null` thì mô tả không có link source). Mỗi tập có `youtube.json` cạnh `story.json`: tiêu đề, mô tả, thẻ.

```sh
.venv/bin/python tools/youtube/upload.py publish 1 --dry-run
.venv/bin/python tools/youtube/upload.py publish 1
.venv/bin/python -B -m unittest discover -s tools/youtube -p 'test_*.py'
```

Cài thư viện trên máy khác: `uv pip install --python .venv/bin/python -r tools/youtube/requirements.txt`.

## Chưa kiểm chứng

Các kiểm thử dùng API giả. Chưa có lần đăng thật nào cho tới khi bạn kết nối kênh, nên hãy xem kỹ video đầu tiên sau khi đăng.
