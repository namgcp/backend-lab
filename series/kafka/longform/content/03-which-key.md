# Bài 03 — Chọn key thế nào để giữ đúng thứ tự sự kiện?

Trạng thái: đã có thí nghiệm và đề bài (`reviews/03/v1/DE-BAI.md`); chưa có kịch bản, chưa duyệt, chưa có giọng và hình.

## Người học mang về

- Kafka chỉ giữ thứ tự trong một partition. Key là cách nói với Kafka "những dòng này phải đi cùng nhau".
- Chọn key bằng câu hỏi nghiệp vụ: những việc nào bắt buộc phải theo thứ tự với nhau? Lấy nhóm nhỏ nhất thỏa câu đó.
- Key quá to thì dồn vào một partition: một bếp ngập, khách chung partition bị vạ lây.
- Key trống không phải xoay vòng từng dòng. Client giữ một partition cho tới khi đủ một loạt.
- Tăng số partition khi đang chạy thì phần lớn key đổi chỗ, dòng cũ không được dời, và đơn đang dở có thể bị đọc ngược.

## Thí nghiệm

`make keys` trong `labs/03-which-key`: chín buổi trưa, mỗi buổi một topic mới ba partition, bếp làm mỗi dòng 50 ms. Java 21, Spring Boot 4.2.1, Spring Kafka 4.2.1, Kafka 4.4.0, một broker. Bằng chứng: lượt 1 (`videos/03-which-key/keys.json`); lượt 2 để đối chiếu (`artifacts/run2.txt`, `artifacts/keys-run2.json`, không vào git). `reviews/03/v1/numbers.py` đếm lại từ JSON, độc lập với phần tổng kết của Java, và dừng nếu hai bên lệch.

**a) 240 đơn, mỗi đơn đặt / thêm / hủy, 40 dòng một giây, ba bếp** (lượt 1 / 2)

| Buổi | Lạc nhiều partition | Sai thứ tự | Hủy đọc trước đặt, món vẫn ra | Mỗi partition | Xong sau |
| --- | --- | --- | --- | --- | --- |
| key trống, 1 producer | 39 / 26 | 39 / 26 | 39 / 26 | 132, 324, 264 / 0, 456, 264 | 24,3 / 25,6 giây |
| key trống, 3 producer | 180 / 163 | 82 / 97 | 43 / 51 | 388, 111, 221 / 0, 375, 345 | 20,7 / 21,8 giây |
| key mã đơn, 3 producer | 0 / 0 | 0 / 0 | 0 / 0 | 258, 177, 285 (cả hai) | 19,0 / 19,0 giây |

**b) 240 suất trong 6 giây, 100 suất của một công ty, năm tầng, một producer**

| Key của công ty | Mỗi partition | Công ty chờ lâu nhất | Khách lẻ chung partition / partition khác | Suất công ty bị suất đặt sau vượt: cả công ty; trong cùng tầng | Xong sau |
| --- | --- | --- | --- | --- | --- |
| mã công ty | 152, 37, 51 | 2,93 / 2,68 giây | 2,91 / 2,66 và 0,28 / 0,25 giây | 0; 0 | 8,6 / 8,3 giây |
| mã đơn | 86, 59, 95 | 0,24 / 0,22 giây | 0,27 / 0,24 và 0,24 / 0,23 giây | 29 / 22; 9 / 7 | 6,1 / 6,1 giây |
| mã công ty + tầng | 52, 95, 93 | 0,55 / 0,45 giây | 0,51 / 0,41 và 0,49 / 0,25 giây | 44 / 44; 0 | 6,2 / 6,1 giây |

**c) Quá tải, 80 dòng một giây, key mã đơn, bốn bếp đứng sẵn, tăng 3 lên 4 partition ở dòng 361 trong 720**

| Buổi | Key đổi partition | Sai thứ tự | Món vẫn ra | Xong sau |
| --- | --- | --- | --- | --- |
| giữ ba partition | | 0 / 0 | 0 / 0 | 15,6 / 15,2 giây |
| thêm ngay | 180 trong 240 | 8 / 9 | 8 / 8 | 15,6 / 13,9 giây |
| ngừng nhận, làm hết, thêm, nhận lại | 180 trong 240 | 0 / 0 | 0 / 0 | 16,9 / 16,7 giây, gồm 5,6 giây ngừng nhận |

## Giới hạn

- Số đơn sai khi key trống đổi theo từng lượt (client chọn partition ngẫu nhiên). Chỉ nói "vài chục đơn" hoặc nêu rõ là lượt nào.
- Sai thứ tự cần hai điều cùng lúc: các dòng của một đơn nằm khác partition, và hàng chờ chênh nhau nhiều hơn khoảng cách giữa hai dòng. Buổi ba producer có 180 đơn lạc nhưng chỉ 82 đơn sai.
- "Bị vượt" tính theo lúc bếp làm xong. Con số phụ thuộc máy; điều chắc chắn là trong một partition thì bằng 0.
- Theo tầng: năm tầng rơi vào hai trong ba partition, không vào partition 0. Chia nhỏ key không bảo đảm chia đều.
- Buổi b chỉ có một producer. Nhiều producer cùng gửi một key thì Kafka giữ thứ tự ghi vào partition, không phải thứ tự khách bấm trên các máy.
- Ba buổi c đặt `metadata.max.age.ms` 2 giây; mặc định 5 phút. Sau khi tăng, producer còn dùng số partition cũ khoảng 1,5 giây ở cả hai lượt.
- Thêm partition không cứu được ngay: bếp thứ tư 6,4 / 5,4 giây sau mới có partition, và dòng cũ vẫn nằm ở ba partition cũ. Lượt 1 xong không sớm hơn (15,6 so với 15,6), lượt 2 sớm hơn 1,3 giây.
- Chưa thử: consumer hoặc producer chết, retry, partitioner tự viết, `partitioner.ignore.keys`, bảng đơn biết giữ lại dòng "hủy" tới sớm, chuyển sang topic mới.
- Các bếp và các máy chủ ứng dụng là consumer/producer riêng trong một tiến trình, khác bài 02 (mỗi bếp một tiến trình).
