# Đăng YouTube

Có hai đường. **Qua YouTube Studio** dùng được ngay: AI có quyền điều khiển Chrome tải lên bằng tài khoản đang đăng nhập của bạn; không có quyền đó thì bạn tự tải lên. **Tự động bằng API** chạy không cần Chrome, sau khi bạn làm một lần các bước ở dưới.

Đưa lên bằng Studio, hoặc đổi chế độ hiển thị trong Studio, thì ghi lại ngay để không bị tải lên lần hai:

```sh
.venv/bin/python tools/youtube/upload.py record 1 VIDEO_ID private
.venv/bin/python tools/youtube/upload.py record 1 VIDEO_ID public
```

Danh sách phát hiện để riêng tư. Khi công khai tập đầu tiên thì công khai cả danh sách phát.

## Tự động bằng API

Sau khi bạn duyệt video, `upload.py publish N` đăng video, thêm vào playlist và gắn phụ đề. Lệnh chỉ đăng đúng file đã duyệt, đúng kênh đã ghi nhận, và không tự đăng lần hai nếu lần trước dừng giữa chừng.

## Bạn làm một lần

1. **Kênh.** Đã có, ghi trong `channel.json`. Khi đăng nhập ở bước 6, chọn đúng kênh này.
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

Tập 01 đã đưa lên thật qua Studio (27/12/2026). Đường API mới kiểm thử bằng API giả, nên hãy xem kỹ video đầu tiên đăng bằng API.

## Link GitHub trên Shorts

Mô tả của mọi tập có link tới đúng tag source. YouTube [không cho bấm link trong mô tả và bình luận của Shorts](https://support.google.com/youtube/answer/13748639), nên địa chỉ repo cần hiện cả trong hình video.
