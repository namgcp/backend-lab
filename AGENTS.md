# Hướng dẫn cho AI làm việc trong repo này

Repo làm series tiếng Việt "Kafka từ cơ bản đến vận hành", mỗi tập có thí nghiệm chạy thật. Lộ trình v4 trong `series/kafka/LONGFORM-PLAN.json` đã được người dùng duyệt bằng lời “Nội dung oke nhé”: 24 bài Java/Spring, khoảng 15 phút (12–18 phút), khung hình 16:9, làm lại từ tập 01. Vùng sản xuất mới là `series/kafka/longform/`; 45 chủ đề và các bản ngắn v3 là tư liệu cũ. Lời duyệt lộ trình không phải lời duyệt kịch bản chi tiết hay video mới. Trả lời người dùng bằng tiếng Việt.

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
11. **Video chia sẻ và hướng dẫn, không nhúng source.** Người dùng bác hình v1 và yêu cầu source chỉ làm bằng chứng/tài liệu đi kèm. Không đưa IDE, source, pom.xml hoặc file cấu hình thành hình chính; nếu cần chỉ nhắc ngắn cách triển khai Java/Spring. Dùng tình huống, sơ đồ có diễn biến, trạng thái, thẻ dữ liệu, thao tác và kết quả thật. Không thay code bằng bảng chữ đặc. Lệnh tự thử chỉ hiện ngắn từng bước, tối đa một lệnh mỗi nhịp. Quy tắc hiện tại nằm ở `series/kafka/PRESENTATION-POLICY.json`.
12. **Ít chữ, hình làm việc.** Người dùng tiếp tục bác v2 vì nhiều chữ, không hấp dẫn. Không dùng tiêu đề dài, bảng, thẻ giải thích hoặc khung chốt ý trên video. Chỉ giữ vài từ khóa/mã đơn cần đối chiếu, phần giải thích để lời đọc. Bộ hình v3 giới hạn 18 từ/khung, thực tế 5–13; trang duyệt mở bằng hình, lời đọc và tài liệu để trong mục mở riêng.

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

- **Bài dài 01**: nội dung v5 (trang duyệt và `flow.py` đếm là bản v4) đã duyệt 29/12/2026. Người dùng nghe thử ba cảnh đầu rồi bảo “chốt tạo full videos đi” và “xong đăng youtube luôn nhé”; lời thứ hai là lời duyệt đăng, nói **trước khi** có bản đầy đủ, nên họ chưa xem hết 18 cảnh. Đã tải lên ở chế độ riêng tư: https://www.youtube.com/watch?v=-NT9G-qYx04, có phụ đề và danh sách phát; mục “Sử dụng AI” trên YouTube để trống cho họ tự khai. Chuyển công khai khi họ nói rõ. Đọc `series/kafka/longform/content/01-spring-orders.md` trước khi đụng vào. Lời gốc ở `reviews/01/v5/FINAL.md`; không sửa tay `story.json`, `evidence.json`. Video cũ bị bác nằm ở `artifacts/versions/v1-rejected`.
- **Bài dài 02**: nội dung đã duyệt 29/12/2026 bằng lời “Dựng cả bài / Duyệt nội dung; dựng trọn 16 cảnh có giọng, chưa đăng YouTube”. Video v1 đã dựng (13:01), chờ người dùng duyệt; chưa đăng. Lời gốc ở `reviews/02/v4/FINAL.md`; `reviews/02/v4/build_story.py` sinh ra `story.json`, `evidence.json`, `pacing.json`. Đọc `series/kafka/longform/content/02-three-books.md` trước khi đụng vào. Hình 16 cảnh vẽ theo từng câu trong `tools/longform/party.py`. Nhánh `episode/kafka-long-02`, không đẩy.
- **Bài dài 03 trở đi, đêm 29/12/2026**: người dùng nói “Tôi đi ngủ làm full 1 lượt các tập đi nhé mai tôi review lại cả thể.” Nghĩa là được làm cả nội dung và video nháp trước khi duyệt; **không phải lời duyệt** nội dung hay video nào. Không chạy `content-approve`, `video-approve` cho các bài này, không tải lên YouTube. Vì `flow.py video-build` đòi nội dung đã duyệt, video nháp dựng thẳng bằng `make.py`, và trạng thái trong kế hoạch vẫn là chờ duyệt. Vẫn giữ luật 2 và 4. Bài 03: nội dung v3 qua bốn vòng chấm, video nháp 13:06 đã dựng, cả hai chờ người dùng duyệt; lời gốc `reviews/03/v3/FINAL.md`, hình `tools/longform/which_key.py`. Bài 04: nội dung v3 qua bốn vòng chấm, video nháp 13:35 đã dựng, cả hai chờ người dùng duyệt; lời gốc `reviews/04/v3/FINAL.md`, hình `tools/longform/same_name.py`. Bài 05: nội dung v3 qua bốn vòng chấm, video nháp 14:20 đã dựng, cả hai chờ người dùng duyệt; lời gốc `reviews/05/v3/FINAL.md`, hình `tools/longform/which_setting.py`. Bài 06: nội dung v3 qua bốn vòng chấm, video nháp 13:06 đã dựng, cả hai chờ người dùng duyệt; lời gốc `reviews/06/v3/FINAL.md`, hình `tools/longform/where_to_resume.py`. Bài 07: nội dung v3 qua bốn vòng chấm, video nháp 14:14 đã dựng, cả hai chờ người dùng duyệt; lời gốc `reviews/07/v3/FINAL.md`, hình `tools/longform/who_holds_the_book.py`. Bài 08: nội dung v3 qua bốn vòng chấm, video nháp 15:04 đã dựng, cả hai chờ người dùng duyệt; lời gốc `reviews/08/v3/FINAL.md`, hình `tools/longform/lost_or_twice.py`.
- **Lệnh mới 31/12/2026**: người dùng nói “optimize token nhé. làm được bài nào thì đăng lên youtube luôn”. Từ đây bài nào dựng xong và qua hết kiểm tra thì đăng luôn, không chờ duyệt từng bài; câu này thay cho đoạn “không tải lên YouTube” của đêm 29/12. Vẫn đăng **riêng tư**; công khai chỉ khi họ nói rõ. Khi chạy `content-approve`, `video-approve` thì truyền nguyên văn câu trên, và nhớ rằng họ chưa xem các bản này. Video dựng thẳng bằng `make.py` thì nhận bằng `flow.py video-ready N`, không dựng lại. Tiết kiệm token: ít agent song song, không đọc lại file dài.
- **Đã đăng riêng tư theo lệnh 31/12/2026**: bài 02–10; link nằm trong `series/kafka/MASTER-PLAN.json`. Người dùng chưa xem các bản này. Bài 09: nội dung v3 qua bốn vòng chấm, video 14:54; lời gốc `reviews/09/v3/FINAL.md`, hình `tools/longform/did_it_arrive.py`. Bài 10: nội dung v3 qua bốn vòng chấm, video 14:44; lời gốc `reviews/10/v3/FINAL.md`, hình `tools/longform/wait_for_next.py`.
- Lộ trình bài dài đã duyệt; toàn bộ nội dung/video bài dài bắt đầu với trạng thái chưa duyệt. Lịch sử bản ngắn lưu tại `series/kafka/archive/shorts-v3/plan.json`; các file source, MP4 và log cũ giữ nguyên. Nhánh bài dài dùng `episode/kafka-long-NN` từ `develop`, tag phát hành mới dùng `kafka-long-NN` để không trùng tag cũ. Không đẩy nhánh tập.
- `tools/longform/make.py VIDEO --sample 3` dựng N cảnh đầu vào `artifacts/sample`, không đụng video chính; bỏ `--sample` là dựng cả bài. `produce.py` đã hỗ trợ `diner-v1`: hình bám câu đang đọc (`p.q` = vị trí theo câu, `p.t` = giây). Cả 18 cảnh của bài 01 đã có hình theo từng câu; bài mới cũng phải làm vậy. Nhịp nghỉ theo đoạn ở `pacing.json` (sinh từ FINAL.md), lượt đọc chọn riêng ở `voice-takes.json`.
- **Tập 01**: đã duyệt, đã lên YouTube ở chế độ riêng tư. Người dùng chưa chọn công khai luôn hay sửa trước. Đề xuất sửa đã nêu với người dùng, **chưa được đồng ý**: cảnh 3 giải thích "Kafka là hệ thống nhận và lưu dữ liệu" ngay đầu cảnh; cảnh 5 bỏ câu "Đọc không có nghĩa là xóa đơn" vì trùng ý; cảnh 7 đổi câu cuối thành "Đọc xong, dữ liệu vẫn còn đó"; hiện địa chỉ `github.com/namgcp/backend-lab` trong hình. Nếu họ đồng ý, sao lưu `artifacts/video.mp4` trước khi dựng bản mới; video mới phải tải lên thành video khác.
- Kênh YouTube chưa xác minh và chưa kết nối API.
