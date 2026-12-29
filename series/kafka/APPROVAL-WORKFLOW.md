# Duyệt master plan, nội dung và sản xuất

**Ưu tiên hiện tại:** người dùng đã duyệt lộ trình v4 bằng lời “Nội dung oke nhé”: 24 bài Java/Spring, khoảng 15 phút, hình ngang 16:9, làm lại từ tập 01. Vùng sản xuất mới là `longform/`. Đây là duyệt lộ trình; từng kịch bản chi tiết và video mới vẫn cần duyệt riêng. Các lời duyệt v3 được giữ trong lịch sử bản ngắn, không áp dụng cho bài dài. Chưa tạo giọng trước khi có kịch bản dài cụ thể đã được người dùng duyệt.

Các bước và lệnh cụ thể mỗi ngày nằm ở [WORKFLOW.md](../../WORKFLOW.md). File này giữ nguyên tắc duyệt.

Quy trình do người dùng yêu cầu: đọc và duyệt master plan trước; sau đó làm chi tiết từng tập; người dùng duyệt content rồi mới sản xuất video.

## 1. Duyệt master plan

Master plan hiện tại là bản v3, 45 tiêu đề theo 6 chặng, trạng thái **đã duyệt chặng 1 (tập 01–11), chặng 2–6 mới duyệt khung**. Số lượng tập và thứ tự được sửa ở bước này nếu người dùng góp ý. Thiết kế thí nghiệm nằm trong [POC-CATALOG.md](POC-CATALOG.md). `MASTER-PLAN.json` lưu danh sách và trạng thái; bản trình bày trực quan dùng cùng danh sách.

Chưa có duyệt master plan thì dừng tại master plan. Không tự viết kịch bản chi tiết, tạo giọng đọc hoặc dựng các tập tiếp theo.

## 2. Làm nội dung từng tập

Sau khi người dùng duyệt master plan, làm từng tập theo thứ tự; bắt đầu từ tập 01. Bản nội dung gửi duyệt gồm:

- Một câu hỏi chính, mục tiêu và kiến thức cần có.
- Outline lý thuyết, thuật ngữ và phạm vi.
- Thiết kế POC, source/config thay đổi và cách kiểm chứng; chuẩn bị/chạy POC khi cần để bảo đảm nội dung đúng.
- Ít nhất ba bản kịch bản, được bốn góc nhìn chấm và bỏ phiếu; bản gửi duyệt là bản thắng đã sửa và chấm lại, kèm kết quả chấm.
- Kịch bản lời đọc, chữ trên màn hình và cảnh minh họa dự kiến.
- Kết luận, giới hạn và câu nối sang tập sau.
- Phiên bản nội dung để biết chính xác bản nào được duyệt.

Ở bước này chưa tạo audio, chưa dựng video. Hoàn thiện một bản nội dung cụ thể trước khi xin người dùng duyệt.

## 3. Duyệt content

Người dùng có thể góp ý để sửa hoặc duyệt bản nội dung cụ thể. Lưu trạng thái duyệt, phiên bản và căn cứ là lời xác nhận thật của người dùng. Không suy ra duyệt từ việc chỉ xem trang, mở một chặng, để nguyên lựa chọn, im lặng hoặc yêu cầu sửa một phần.

## 4. Sản xuất video

Chỉ tạo giọng Hải Đăng và dựng video của tập khi nội dung tập đó đã được duyệt. Dùng đúng source/kết quả tương ứng. Nếu cần đổi ý chính, kết luận hoặc phạm vi nội dung sau duyệt thì gửi lại phần thay đổi để người dùng duyệt trước.

Sau khi dựng, gửi video cho người dùng xem/nghe duyệt. Theo yêu cầu của người dùng ngày 2026-12-27, video được duyệt thì tự động đăng YouTube. Công khai repo và thêm liên kết chỉ thực hiện trong phạm vi người dùng đã yêu cầu, trên tài khoản/repo được xác định; không coi việc duyệt content là xác nhận đã đăng.

## Trạng thái hiện tại

- Master plan v3: chặng 1 (tập 01–11) đã duyệt, chặng 2–6 duyệt khung, ngày 2026-12-27. Lời xác nhận: “Duyệt chặng 1. Duyệt tập 01–11 và khung các chặng sau”.
- Trạng thái từng tập: chạy `flow.py status`.
- Video trừ tiền lặp đã dựng trước đây: tư liệu thử nghiệm, không phải tập 01 đã được duyệt của playlist.

Quy trình này bổ sung điểm duyệt vào `EPISODE-TEMPLATE.md` và `SOURCE-WORKFLOW.md`; khi có khác biệt, áp dụng thứ tự duyệt do người dùng yêu cầu ở đây.
