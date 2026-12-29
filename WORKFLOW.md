# Quy trình sản xuất series Kafka

## Bài học khoảng 15 phút — lộ trình đã duyệt

Người dùng đã duyệt lộ trình v4 bằng lời “Nội dung oke nhé”, ghi nguyên văn qua `flow.py format-approve`: 24 bài gộp đủ 45 chủ đề cũ, mục tiêu 15 phút (khoảng 12–18 phút), hình ngang 16:9, Java/Spring, làm lại từ tập 01. Đây là duyệt lộ trình; kịch bản chi tiết và video mới chưa được duyệt. Trang HTML duy nhất hiển thị lộ trình và phần đang làm, kèm tư liệu ngắn cũ.

Source bài học đã được người dùng yêu cầu dùng Spring, không dùng ngôn ngữ lập trình khác: Java, Spring Boot, Spring for Apache Kafka, Maven và test Java. Ứng dụng gửi dùng `KafkaTemplate`, nhận dùng `@KafkaListener`; các bài commit/retry phải làm rõ vai trò của listener container, `AckMode`, error handler và Kafka Java client. Kiểm tra phiên bản thực tế và BOM Spring Boot khi triển khai; không lấy mặc định, số đo hoặc log từ client cũ làm bằng chứng cho Spring.

**Điều chỉnh hình theo góp ý mới:** video chia sẻ và hướng dẫn, không đọc/nhúng source. Source Spring, cấu hình và log đầy đủ nằm ở tài liệu kiểm chứng đi kèm; trên video chỉ nhắc triển khai ngắn khi cần. Ưu tiên tình huống, sơ đồ, trạng thái và kết quả; không dùng IDE hoặc bảng chữ đặc làm nội dung hình. Lệnh tự thử chỉ hiện một lệnh ngắn mỗi nhịp. `PRESENTATION-POLICY.json` là quy tắc hình hiện hành, thay cho hướng đặt code/terminal làm phần chính trong đề xuất cũ. Preview có ba trạng thái mỗi cảnh để duyệt diễn biến, chưa phải video chuyển động.

V3 sửa tiếp theo lời “nhiều chữ quá không hấp dẫn chút nào.”: bỏ tiêu đề dài, bảng, thẻ giải thích và khung chốt ý. Hình dùng hành động/vật thể, chỉ vài từ khóa và mã đơn; bộ dựng chặn trên18 từ/khung. Trang review ưu tiên gallery hình, lời đọc và tài liệu thu gọn. Không lấy việc giảm số từ làm bằng chứng video đã hấp dẫn; người dùng vẫn duyệt đúng bản hình mới.

`format-approve` lưu lịch sử cũ vào `series/kafka/archive/shorts-v3/plan.json` và khởi tạo tất cả bài dài ở trạng thái chưa duyệt nội dung/video. Source, nội dung, kết quả chấm và story mới nằm lần lượt trong `series/kafka/longform/labs/`, `content/`, `content/reviews/` và `videos/`. Các file lab/MP4 cũ giữ nguyên. Không dùng lại lời duyệt hoặc tag của bản ngắn. Nhánh bài dài: `episode/kafka-long-NN` từ `develop`; tag mới sau duyệt video: `kafka-long-NN`.

Bộ dựng `tools/shorts/` hiện chỉ dành cho tư liệu ngắn, không dùng nó để kéo dài thành bài 15 phút. Bộ dựng bài dài dùng sơ đồ ngang theo quy tắc hình hiện hành, timeline theo chương, mã hóa từng đoạn để có thể dựng lại phần sửa. Giữ giọng Hải Đăng; không tự thêm nhạc. Nội dung mới vẫn qua ít nhất ba kịch bản và bốn agent độc lập. Góc `nguoi_luot` đổi thành người học video dài, xem nhịp học, điểm bỏ dở và khả năng làm theo; các điểm đã chấm cho bản ngắn là lịch sử.

Hai cửa duyệt nội dung và video bên dưới vẫn áp dụng; mọi lời duyệt phải thuộc đúng bản dài mới. Các lệnh `flow.py … N` tự dùng vùng sản xuất đang hoạt động. Preview bài dài dùng `tools/longform/make.py … --preview`; không truyền `--preview` sẽ tạo giọng Hải Đăng local, video ngang Full HD và phụ đề rời. `flow.py video-build N` gọi bộ dựng này sau khi kiểm tra cửa duyệt nội dung. Hình thay đổi theo lời đọc, các thẻ đơn chuyển động giữa vị trí; MP4 có chương và không đốt phụ đề vào hình. Mỗi cảnh được lưu đệm để dựng lại; giọng có kiểm tra ASR và video được giải mã toàn bộ trước khi gửi duyệt. Các ví dụ đường dẫn/nhánh/tag v3 bên dưới là lịch sử; thay bằng vùng `longform/`, nhánh và tag `kafka-long-NN` khi sản xuất bài dài.

Mỗi ngày làm tiếp một tập. Có hai chỗ dừng chờ người dùng; hai chỗ này lặp lại không giới hạn số lần cho tới khi người dùng nói duyệt.

```text
POC chạy thật → ba bản kịch bản → bốn góc nhìn chấm, bỏ phiếu → sửa bản thắng, chấm lại
      → [CỬA 1: người dùng duyệt nội dung] ⟲ góp ý thì sửa, chấm lại, gửi lại
      → dựng video
      → [CỬA 2: người dùng duyệt video] ⟲ góp ý thì sửa, dựng lại, gửi lại
      → gộp vào main, gắn tag → tự tải lên YouTube (riêng tư) → người dùng cho phép thì công khai
```

Xem việc tiếp theo bất cứ lúc nào:

```sh
.venv/bin/python tools/workflow/flow.py status
```

Trạng thái nằm trong `series/kafka/MASTER-PLAN.json`. Chỉ đổi bằng `flow.py`, không sửa tay.

## Trang cho người dùng

File `.md` chỉ dành cho AI. Người dùng đọc và theo dõi ở **một trang duy nhất chứa toàn bộ series**, xếp theo thứ tự học: [Kafka mỗi ngày](https://claude.ai/artifact/5bRqph3RUf4p8zTvyaoM3m). Trang lớn dần theo từng tập; không tách trang riêng cho tập hay chặng.

**Mỗi lần trạng thái, nội dung hoặc video thay đổi**, và trước mỗi lần xin duyệt:

1. Có `story.json` mới thì chạy `make.py … --preview` (hoặc dựng video) để có khung hình.
2. Chạy `.venv/bin/python -B tools/workflow/page.py`. Lệnh tạo `review/` từ `ROADMAP.md`, `POC-CATALOG.md`, `content/`, `story.json`, kết quả chấm và trạng thái, rồi in các file đã đổi (`files`) và file cần gỡ (`remove`).
3. Cập nhật đúng trang trên bằng `publish_files` của claude-artifacts: slug `253326f0-0b4c-4c9e-8caf-71a1fec643f0`, `base_version` lấy từ `get_artifact`, `mode: patch`, đúng `files` và `remove` vừa in. Không tạo trang mới, không đổi quyền xem. Đăng xong chạy `page.py --published` để lần sau chỉ gửi phần đổi.
4. Không có công cụ đó (ví dụ Codex) thì mở `review/index.html` trên máy cho người dùng, bỏ bước `--published`, và nói rõ link claude.ai đang là bản cũ.

Khi xin duyệt, đưa link trang này và tóm tắt vài dòng trong chat; không gửi file `.md` hay bắt người dùng đọc bảng dài. Người dùng góp ý trong chat theo số cảnh. Sửa giao diện ở `tools/workflow/page.html`, không sửa trong `review/`.

## 1. Soạn nội dung

1. Tạo nhánh `episode/kafka-NN` từ `develop`.
2. Làm POC trong `series/kafka/labs/NN-…/` theo [POC-CATALOG](series/kafka/POC-CATALOG.md), chạy thật, lưu `artifacts/evidence.json`.
3. Viết **ít nhất ba bản kịch bản có góc mở khác hẳn nhau**, không phải ba cách diễn đạt của một bản.
4. **Vòng 1.** Bốn người chấm độc lập (bốn agent riêng, không thấy ý kiến của nhau) chấm cả ba bản, bầu một bản và nêu câu cần sửa:

| Mã | Góc nhìn | Chấm gì |
| --- | --- | --- |
| `nguoi_moi` | Lập trình viên chưa dùng Kafka | Hiểu và nhớ được gì, câu nào rối |
| `ky_su` | Kỹ sư vận hành Kafka, đọc cả source | Câu sai hoặc nói quá bằng chứng |
| `nguoi_luot` | Người lướt Shorts | Vuốt đi ở giây nào, 3 giây đầu |
| `bien_tap` | Biên tập lời đọc | Lời tự nhiên, mạch nối, lời khớp hình |

5. Bản nhiều phiếu nhất thắng; hòa thì `ky_su` quyết định. Sửa theo góp ý, mượn ý hay của bản thua. Lỗi `ky_su` nêu về độ đúng luôn phải sửa.
6. Viết `videos/NN-…/story.json`, xem `make.py … --preview`. **Vòng 2:** bốn góc nhìn chấm lại bản đã sửa. Còn lỗi phải sửa thì sửa rồi chấm tiếp.
7. Ghi `content/NN-….md` và `content/reviews/NN.json` (mẫu: `reviews/02.json`), rồi chạy `flow.py content-ready N`. Lệnh từ chối nếu thiếu bản, thiếu góc nhìn, còn lỗi phải sửa, hoặc kịch bản đã đổi sau lần chấm cuối.
8. Cập nhật trang cho người dùng, gửi link kèm tóm tắt ngắn, rồi **dừng**.

Người chấm là agent, không phải khán giả thật. Phiếu của họ giúp lọc lỗi, không thay lời duyệt của người dùng.

## 2. Hai cửa duyệt

| Người dùng nói | Lệnh |
| --- | --- |
| Góp ý nội dung | `flow.py content-changes N "nguyên văn"` → sửa → chấm lại → `content-ready N` |
| Duyệt nội dung | `flow.py content-approve N "nguyên văn"` → `flow.py video-build N` → cập nhật trang, gửi link và file video, dừng |
| Góp ý video | `flow.py video-changes N "nguyên văn"` → sửa → `video-build N` |
| Duyệt video | `flow.py video-approve N "nguyên văn"` → phát hành (mục 3) |

- Duyệt phải là lời thật của người dùng về đúng bản đó. Im lặng, đã xem, hay ý kiến của agent không phải là duyệt.
- Sửa lời đọc, tiêu đề hoặc phụ đề sau khi duyệt nội dung thì phải quay lại cửa 1. Sửa hình, nhãn, tốc độ giọng thì chỉ cần cửa 2.
- Sau `video-build`, nếu có dòng `CẦN NGHE KỸ` thì báo người dùng đúng các giây đó.

## 3. Phát hành và git flow

| Nhánh | Chứa gì |
| --- | --- |
| `main` | Chỉ các tập đã duyệt video. Mỗi tập có tag `kafka-NN`. |
| `develop` | Công cụ, kế hoạch và các tập đã duyệt. |
| `episode/kafka-NN` | Tập đang làm. Mỗi lần gửi duyệt là một commit. |

Công cụ dùng chung sửa trên `feature/<tên>`, gộp vào `develop`. Lỗi của tập đã phát hành sửa trên `hotfix/kafka-NN`, tag mới `kafka-NN.1`; giữ nguyên tag cũ.

Khi video được duyệt, commit trạng thái trên nhánh tập rồi:

```sh
git switch develop && git merge --no-ff episode/kafka-NN
git switch main && git merge --no-ff develop && git tag -a kafka-NN -m "Kafka NN"
git switch develop
.venv/bin/python tools/youtube/upload.py publish NN
```

Sau khi đăng, commit trạng thái mới trên `develop`. Video, giọng đọc và log chạy nằm trong `artifacts/`, không đưa vào git.

**Remote công khai:** [namgcp/backend-lab](https://github.com/namgcp/backend-lab). Trước khi đăng YouTube, đẩy `main`, `develop` và tag của tập (`git push origin main develop kafka-NN`), rồi mở thử link source không đăng nhập. Không đẩy nhánh `episode/…` đang chờ duyệt. Mọi thứ đẩy lên đều công khai: không có bí mật, email riêng hay đường dẫn máy cá nhân.

## 4. YouTube

Kênh và danh sách phát đã ghi trong `tools/youtube/channel.json`. Khi chưa kết nối API, tải lên bằng YouTube Studio trong Chrome của người dùng rồi chạy `upload.py record`; xem [hướng dẫn](tools/youtube/README.md). Tập đang riêng tư chỉ chuyển công khai khi người dùng nói rõ. Đăng sai kênh, sai file hoặc file chưa duyệt đều bị chặn.
