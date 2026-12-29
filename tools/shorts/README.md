# Dựng video ngắn từ dữ liệu

Dùng `.venv` sẵn có, chạy từ gốc repo. Mỗi video chỉ cần `story.json`; nguồn evidence/code được tham chiếu bằng đường dẫn tương đối với thư mục video. Bộ dựng không thực thi code nguồn, không chạy lại lab, không dùng mạng hay nhạc.

## Tạo video mới

1. Tạo thư mục video mới, sao chép và sửa [story mẫu](../../series/kafka/videos/01-kafka-la-gi/story.json). Không sao chép script dựng. Sửa đường dẫn `evidence`/`source` cho đúng vị trí mới.
2. Duyệt nội dung, lời đọc, phụ đề và bằng chứng trước khi dựng. Phân biệt nhãn minh họa với log/code thật.
3. Xem nhanh bố cục, rồi chạy bản đầy đủ:

```sh
.venv/bin/python tools/shorts/make.py series/kafka/trials/01/codex/v2 --preview
.venv/bin/python tools/shorts/make.py series/kafka/trials/01/codex/v2
```

Lệnh đầy đủ tự kiểm tra story → tạo giọng → phụ đề/khung hình → ASR local → MP4 → giải mã toàn bộ/đo AAC → storyboard trích từ MP4. `artifacts/validation.json` có `passed: true` nghĩa là file video đạt kiểm tra kỹ thuật, chưa phải đã nghe duyệt. Lỗi trả mã thoát khác 0, có thông báo bước bị lỗi và `artifacts/failure.json` nếu đã bắt đầu dựng; sửa story rồi chạy lại. Các sản phẩm trong `artifacts/` của video đó được tạo lại, trừ cache giọng còn hợp lệ.

`--preview` không tải model, tạo giọng, ASR hoặc mã hóa MP4. Ảnh nằm trong `artifacts/preview/`, không thay bản MP4/storyboard đã kiểm tra. Thời gian preview chỉ là ước lượng. Muốn dựng sạch từ đầu, xóa riêng `artifacts/` của video rồi chạy lệnh đầy đủ; giọng sẽ được tạo lại hoàn toàn.

## Cấu trúc story

Các trường gốc: `title`, `brand`, `strapline`, `episode` (chuỗi), `scenes`; tùy chọn `voice`, `evidence`, `checks`. Xem mẫu để lấy cấu trúc chính xác. Trường lạ bị từ chối để bắt lỗi gõ sai.

Mỗi cảnh có `id` duy nhất, `type`, `label`, `title` (1–2 dòng), `tag`, `beats`, `visual`. Mỗi beat có `text` để đọc, `subtitle` tùy chọn (mặc định bằng `text`), `pause` tùy chọn tính bằng giây. Phụ đề dài quá hai dòng bị từ chối; tách câu thay vì giảm chữ.

| `type` | Nội dung và cấu hình `visual` |
|---|---|
| `flow` | Sơ đồ luồng. `mode=pair`: hai `actors`, `note`; lần lượt nhấn bên thứ nhất, thứ hai, rồi câu hỏi trao đổi dữ liệu. `mode=send`: ba `nodes`, ba `steps`, `focus` chứa chỉ số nút 0–2 cần nhấn cho **từng beat**. `mode=store`: `label`, `sub`, `payload`, `note` cho hình cuốn sổ. `mode=read`: hai `nodes`, `payload`, `request`, `retained`; giữ bản lưu khi bản đọc đi tới bên nhận. |
| `direct_error` | Gọi trực tiếp thất bại: hai `actors` (bên thứ hai có icon `shop` đang tắt), `error`, `note`. Luôn đặt `tag` rõ là sơ đồ minh họa. |
| `log` | Hai log thật: `indices` (chỉ số từ 0 trong evidence), `labels` (hai nhãn), `highlight_word` (chỉ số từ từ 0 trong log đầu, phải có ở cả hai dòng), `source_label`, `run_label`. Ba beat nên lần lượt nói bên gửi, bên nhận, đối chiếu. Dòng thứ hai hiện ở beat thứ hai; beat thứ ba nối phần giống nhau. |
| `code` | `source` trỏ tới file thật, `start_line`/`end_line` tính từ 1, bao gồm cả hai đầu; thêm `source_label`. Hiển thị nguyên văn 1–10 dòng, nhấn lần lượt theo beat, hoặc theo `focus` tùy chọn: chỉ số dòng (từ 0) cho từng beat. Không chấp nhận nội dung code nhập tay. |
| `recap` | Ghi nhớ bằng sơ đồ ba nút; dùng cấu hình `mode=send` và `focus` như trên. |
| `question` | Câu hỏi kết: hai `actors` (bên đầu có icon `shop` hoặc `kafka` đang tắt), `question`, `next`. |

`nodes` gồm `{ "label": "…", "sub": "…" }`. `actors` chọn icon có sẵn: `phone` cần `label`, `screen`, `button`; `shop` và `kafka` cần `label`, `off`. Nhãn và tên các bên đều lấy từ story. Icon giữ mô-típ điện thoại/quầy hàng của bản thử; đây chưa phải bộ icon cho mọi chủ đề.

Evidence có dạng `{ "run": "…", "log": [{ "giay": 0.249, "dong": "…" }] }`. Log và code luôn đọc từ nguồn lúc dựng, không nhập nội dung vào story. `indices`/đường dẫn sai, log quá dài hoặc code vượt bố cục đều làm lệnh dừng. SHA-256 của nguồn, story, bộ dựng và sản phẩm được lưu để đối chiếu.

## Giọng, cache và kiểm tra

`voice` mặc định VieNeu 3.9.2, ONNX, FP32, Hải Đăng; chỉ dùng model đã có trong máy. `speed=1.0` là tốc độ gốc, không đi qua bộ đổi tốc. Có thể chỉnh `speed` (0.5–2), `pause` (mặc định 0.12 giây), `scene_pause` (0.22), `trim_start` (0.035), `trim_end` (0.055) và `seed` (17). Hai trường trim là phần im lặng giữ lại ở mép câu; không cắt khoảng ngắt bên trong lời đọc. Pause riêng của beat ưu tiên hơn mặc định.

Cache ở `artifacts/voice-cache/`, khóa bằng nội dung câu + cấu hình giọng + phiên bản xử lý, không dùng số thứ tự hay ID cảnh. Chuyển cảnh không làm nhầm clip. Các file âm thanh, cache chạy, PNG và log đều ở `artifacts/`; model gốc đọc từ cache Hugging Face có sẵn.

`checks.duration` mặc định `[45,90]` giây; `checks.terms` liệt kê các tên cần ASR nhận đủ số lần (ví dụ trong story mẫu). ASR dùng Whisper small/int8 local, không mồi bằng transcript. Câu nào nhận dạng dưới 60% hoặc thiếu tên cần kiểm tra được tự đọc lại tối đa hai lần. Nếu vẫn chưa rõ, video vẫn được dựng và lệnh in dòng `CẦN NGHE KỸ` kèm mốc giây; danh sách nằm ở `listen_again` trong `validation.json`. ASR hay nghe nhầm nên không tự chặn video; người nghe quyết định. Kết quả đầy đủ ở `asr-review.json`. MP4 phải giải mã đủ khung, đúng 1080×1920/30 fps/H.264/AAC mono 48 kHz, phụ đề đúng timeline, không clipping, âm lượng −18…−14 LUFS.

Kiểm tra logic nhanh, không tải model:

```sh
.venv/bin/python -B -m unittest discover -s tools/shorts -p 'test_*.py'
```

Giới hạn: font Arial của macOS, bố cục dọc cố định, tối đa 12 cảnh; log không tự xuống dòng, code không tự rút gọn. ASR có thể nhầm từ hoặc bỏ sót lỗi. **Nội dung cần được duyệt trước; người dùng phải nghe duyệt toàn bộ và xem trên điện thoại trước khi đăng.** Không coi kiểm tra tự động là nghe duyệt.
