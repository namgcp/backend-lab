# Bản C: Bài toán kiến trúc: tách gửi đơn khỏi lúc bếp hoạt động

Dự kiến 15 phút; các khoảng thao tác gồm thời gian đọc code và đối chiếu log. Chưa tạo giọng.

1. [diagram] Tiêu đề: Bên đặt món có cần chờ bếp đang mở?
   - Giả sử chương trình đặt món chỉ làm việc được khi chương trình bếp đang mở.
   - Khi bếp bảo trì, bạn muốn thông tin đơn được giữ lại để xử lý sau.
   - Kafka là một cách tổ chức luồng dữ liệu có tầng nhận và lưu ở giữa; nó không phải lựa chọn duy nhất cho mọi hệ thống.
   - Bài này sẽ biến câu hỏi đó thành hai ứng dụng Spring Boot và một Kafka local.
   - Ta sẽ tự gửi đơn, dừng bên nhận rồi dừng chính Kafka để phân biệt lợi ích và giới hạn.
   - Sơ đồ mở đầu là tình huống minh họa, còn kết quả sẽ lấy từ lần chạy thật.
2. [diagram] Tiêu đề: Ba vai trò trong một luồng đơn hàng
   - Hãy đi theo một đơn phở.
   - Chương trình đặt món tạo ra thông tin đơn và gửi đi.
   - Trong luồng này nó đóng vai producer, nghĩa là bên tạo và gửi dữ liệu vào Kafka.
   - Tên producer là một vai trò, không phải tên một loại máy riêng.
   - Ở giữa là một tiến trình Kafka, gọi là broker.
   - Nó nhận và lưu record vào nơi chứa dữ liệu mà ta đã chọn.
   - Bên bếp là chương trình consumer: nó kết nối tới Kafka để đọc.
   - Bếp trong thí nghiệm không phải một quán ăn thật; đó là một ứng dụng Spring Boot đang chạy trên máy.
   - Hai ứng dụng không gọi trực tiếp vào nhau trong luồng này.
   - Producer biết địa chỉ Kafka và tên topic cần gửi; consumer cũng biết Kafka và topic cần đọc.
   - Ta sẽ lần lượt nhìn từng bên trên terminal, thay vì chỉ tin vào mũi tên trên sơ đồ.
3. [diagram] Tiêu đề: Tầng nhận và lưu giải quyết phần nào?
   - Trước khi chạy, hãy tách hai nhu cầu: giữ được thông tin đã nhận và thực hiện xong việc của bên bếp.
   - Kafka cho ta một luồng có nơi nhận, lưu và đọc lại dữ liệu theo cấu hình.
   - Nó không tự chứng minh món đã được nấu xong hay một giao dịch database đã thành công.
   - Đưa thêm Kafka vào giữa cũng thêm một thành phần cần cấu hình, quan sát và vận hành.
   - Bài này dùng thí nghiệm để xem sự tách thời điểm gửi và đọc có ý nghĩa gì.
   - Việc chọn Kafka thay cho phương án khác của hệ thống sẽ cần yêu cầu cụ thể ở phần kiến trúc sau.
4. [diagram] Tiêu đề: Bài này làm được gì — và thử trong điều kiện nào?
   - Cuối bài, bạn cần tự làm được ba việc: bật môi trường local, gửi một mã đơn để bên nhận đọc được, rồi lặp lại khi bên nhận đang tắt.
   - Mình cũng sẽ tắt chính Kafka để bạn thấy đó là một tình huống khác.
   - Môi trường chỉ có một broker và một bản sao dữ liệu.
   - Khi tắt consumer, broker vẫn phải chạy.
   - Khoảng dừng ngắn trong lần thử không chứng minh dữ liệu được giữ mãi, cũng không chứng minh hệ thống chịu được mất ổ đĩa hoặc mất điện.
   - Những giới hạn đó sẽ theo suốt cách mình đọc kết quả.
   - Ta dùng Java với Spring Boot và Spring Kafka cho toàn bộ ứng dụng.
   - Bài này chưa có database, thanh toán hay HTTP API.
   - Consumer chỉ in đơn ra log; đọc được một dòng chưa có nghĩa nghiệp vụ ngoài đời đã hoàn thành.
5. [diagram] Tiêu đề: Chuẩn bị để làm theo
   - Bạn cần Docker đang hoạt động, Git và Make.
   - Code là Java 21, Spring Boot bốn chấm hai chấm một.
   - Maven chạy trong container đã ghim phiên bản, nên phần build của các lệnh bên dưới không cần Maven trên máy.
   - Bộ chạy thí nghiệm tự động cần JDK 21 trên máy; còn các bước thủ công của bài đều có thể chạy bằng Docker.
   - Mình giả định bạn đã biết Java cơ bản và biết cách một ứng dụng Spring Boot khởi động.
   - Nếu chưa cài Docker hoặc chưa clone repo, hãy dừng video để làm phần chuẩn bị trong README trước.
   - Bài không tính thời gian tải toàn bộ image và dependency vào một đoạn thao tác ngắn.
   - Mở repo ở thư mục lab của bài một trong nhánh source đi kèm.
   - Kiểm tra bạn đang đứng cạnh file compose và pom.
   - Các lệnh make sau đây phải chạy tại thư mục này.
   - Nếu lần tải đầu mất vài phút, phần chờ trên video sẽ được rút gọn và có nhãn, còn lệnh và kết quả cuối vẫn hiện đủ.
6. [code] Tiêu đề: Một project, hai ứng dụng Spring Boot
   - Project nhỏ này có một file pom, một file cấu hình và ba phần code cần chú ý: điểm khởi động, bên gửi và bên nhận.
   - Cùng một file jar được chạy thành hai tiến trình, mỗi tiến trình chọn vai trò qua biến môi trường.
   - Việc dùng chung jar chỉ để giữ bài gọn; producer và consumer vẫn là hai chương trình đang chạy độc lập.
   - Trong pom, parent Spring Boot quản lý bộ phiên bản tương thích.
   - Dependency starter Kafka kéo theo phần thư viện và tự cấu hình cần thiết.
   - Mình không tự ghim một Kafka client khác với bộ đã xác minh chỉ vì thấy số phiên bản của broker.
   - Phiên bản thực tế sẽ được chương trình in ra khi chạy.
   - Chạy make build.
   - Lệnh dùng Maven trong Docker để biên dịch Java, chạy test và đóng gói jar.
   - Một test kiểm tra ứng dụng tạo được KafkaTemplate; test kia bảo đảm future gửi bị lỗi không bị báo là gửi thành công.
   - Hai test này hỗ trợ kiểm tra code, còn việc gửi và nhận thật vẫn cần Kafka ở bước tiếp theo.
7. [code] Tiêu đề: Kafka ở đâu trong môi trường này?
   - Trong compose, service Kafka là broker của lab.
   - Hai service ứng dụng là bên gửi và bên nhận.
   - Container đặt dữ liệu Kafka trong volume của riêng project, để việc dừng rồi bật lại cùng môi trường không đồng nghĩa xóa dữ liệu.
   - Một bước khởi tạo cấp quyền ghi cho volume trước khi broker chạy.
   - Hai ứng dụng chạy trong mạng Docker nên dùng địa chỉ kafka, cổng chín không chín hai.
   - Tên kafka ở đây là tên service trong compose.
   - Nếu bạn chạy Java trực tiếp trên máy, địa chỉ của lab là localhost, cổng ba chín không chín hai.
   - Localhost bên trong container không trỏ sang container Kafka.
   - Kafka còn trả địa chỉ kết nối lại cho client qua cấu hình advertised listeners.
   - Vì thế, chỉ mở đúng một cổng chưa đủ nếu địa chỉ Kafka trả lại không dùng được từ nơi client chạy.
   - Bài này đã cấu hình riêng hai đường trong Docker và từ máy bạn.
   - Chưa cần thuộc toàn bộ cấu hình; hãy nhớ mình đang đứng ở phía nào.
8. [code] Tiêu đề: Bật Kafka và tạo nơi nhận đơn
   - Chạy make up.
   - Lệnh đợi Kafka vượt qua healthcheck, rồi tạo topic tên don-hang nếu chưa có.
   - Topic có thể hình dung là tên của luồng dữ liệu mình gửi vào và đọc ra.
   - Chi tiết record nằm ở partition nào, offset là gì sẽ được học trong bài hai.
   - Trong lab này topic có một partition và một replica.
   - Đừng lấy lựa chọn tối giản để học local này làm cấu hình triển khai thật.
   - Broker không tự tạo mọi topic khi có tên bị gõ sai; mình tạo topic rõ ràng ở bước chuẩn bị để dễ phân biệt lỗi cấu hình với việc chưa có nơi gửi.
   - Sau khi lệnh xong, kiểm tra service Kafka đang chạy.
   - Nếu healthcheck chưa đạt thì chưa chuyển sang gửi đơn và coi mọi thông báo tiếp theo là lỗi của producer.
   - Hãy nhìn log broker trước.
   - Mục tiêu ở bước này chỉ là có một Kafka sẵn sàng và đúng topic, chưa có đơn nào được gửi.
9. [code] Tiêu đề: Cấu hình nào thuộc Spring, cấu hình nào thuộc Kafka?
   - Trong application.yml, bootstrap servers là điểm client bắt đầu kết nối tới Kafka.
   - Biến môi trường của compose đặt nó thành địa chỉ bên trong mạng Docker.
   - Bên gửi và bên nhận cùng trỏ tới broker, nhưng có phần cấu hình riêng cho từng vai trò.
   - Key và value trong ví dụ đều là chuỗi.
   - Vì vậy hai phía dùng serializer và deserializer tương ứng để đổi chuỗi thành byte rồi đọc lại.
   - Key là mã đơn; value là tên món.
   - Mình chưa đưa JSON hay một DTO phức tạp vào bài đầu để phần chuyển đổi dữ liệu không che mất luồng gửi, lưu và đọc.
   - Consumer có tên nhóm và chế độ lưu offset do Spring container quản lý.
   - Bài này đặt rõ auto commit tắt và AckMode là record; không dựa vào một giá trị mặc định mình đoán.
   - Bạn chỉ cần biết lần khởi động lại được thiết kế có kiểm soát.
   - Bài về offset sau sẽ giải thích vì sao lưu vị trí đọc khác với hoàn thành nghiệp vụ.
10. [code] Tiêu đề: Đọc code gửi: gọi send chưa phải đã thành công
   - Trong OrderProducer, KafkaTemplate được Spring đưa vào qua constructor.
   - Lệnh send nhận tên topic, mã đơn làm key và tên món làm value.
   - Nó trả về một future, tức kết quả của thao tác có thể hoàn tất sau lời gọi ban đầu.
   - Ở lab đầu, mình chờ future tối đa mười hai giây để nhìn rõ một kết quả cuối trong terminal.
   - Đây là lựa chọn giúp quan sát, không phải lời khuyên bắt mọi hệ thống chờ đồng bộ như vậy.
   - Với ứng dụng thật, bạn có thể xử lý kết quả bất đồng bộ theo yêu cầu riêng.
   - Dòng SENT chỉ được in sau khi future hoàn tất thành công.
   - Khi đó mình lấy metadata để ghi topic, partition và offset.
   - Nó cho biết kết quả gửi theo điều kiện xác nhận đã cấu hình; nó không chứng minh chương trình bếp đã đọc hoặc đã nấu xong món.
   - Nếu thao tác ném lỗi hoặc future hoàn tất lỗi, nhánh catch in SEND_FAILED và trả mã thoát khác không.
   - Bộ thí nghiệm sẽ kiểm tra cả mã thoát lẫn log.
   - Chỉ nhìn thấy chương trình bắt đầu gọi send, hoặc in một câu trước lời gọi, sẽ không đủ để nói đơn đã gửi thành công.
11. [code] Tiêu đề: Đọc code nhận: Spring gọi listener khi có record
   - Ở phía nhận, annotation KafkaListener chỉ ra topic cần đọc.
   - Spring tạo listener container để kết nối, poll dữ liệu và gọi phương thức nhận của mình.
   - Vì vậy trong phương thức ngắn này bạn không thấy một vòng lặp tự viết, nhưng việc đọc từ Kafka vẫn do client thực hiện bên dưới.
   - ConsumerRecord mang key, value và thông tin vị trí.
   - Phương thức của lab in một dòng RECEIVED có mã đơn, tên món, topic, partition và offset.
   - Đó là cách mình đối chiếu với bên gửi.
   - Không có API hay một thao tác nấu món thật nào ẩn sau dòng log này.
   - Khi chọn vai trò consumer, ứng dụng sẽ tiếp tục chạy để đợi dữ liệu.
   - Khi chọn vai trò producer, ứng dụng gửi một đơn rồi đóng lại với mã thoát của lần gửi.
   - Hai vòng đời khác nhau này giúp ta tắt bên nhận độc lập và vẫn khởi chạy một bên gửi mới để thử.
12. [evidence] Tiêu đề: Lần một: cả Kafka và consumer cùng chạy
   - Chạy make consumer để bật chương trình bếp.
   - Sau đó gửi mã DH-001 bằng make order.
   - Bên gửi chạy thành một tiến trình mới; mình đợi nó kết thúc rồi tìm dòng SENT.
   - Ở bên nhận, mở log consumer và tìm đúng mã đó, thay vì chỉ tìm chữ nhận được nói chung.
   - Lần chạy của bài có cả SENT và RECEIVED cho DH-001.
   - So thêm topic, partition và offset trên hai dòng: đó là cùng một record trong topic của lab.
   - Mã đơn giúp nhìn theo nghiệp vụ; các tọa độ giúp đối chiếu nơi record đã được ghi và đọc.
   - Đây là lượt chuẩn để biết môi trường đã nối được từ đầu tới cuối.
   - Trước khi gây lỗi, bộ chạy còn kiểm tra vị trí đã commit của nhóm cho đơn đầu.
   - Nhờ vậy lần dừng sau có điều kiện rõ ràng, thay vì trộn lỗi chưa khởi động được với kết quả consumer tắt.
13. [evidence] Tiêu đề: Lần hai: tắt consumer trước, gửi đơn sau
   - Bây giờ thử dự đoán trước khi chạy: nếu bên bếp dừng, nhưng Kafka vẫn chạy, phía gửi có cần chờ bếp không?
   - Mình dừng service consumer và kiểm tra nó không còn nằm trong danh sách service đang chạy.
   - Đây là dừng chương trình, không phải tạm ẩn cửa sổ log.
   - Sau khi xác nhận consumer đã dừng, gửi mã mới DH-002.
   - Lần chạy này phía gửi vẫn báo SENT thành công.
   - Ở thời điểm đó bên nhận đang tắt, nên dòng gửi không thể được hiểu là bếp đã nhận hoặc xử lý xong đơn.
   - Nó là kết quả làm việc giữa producer và Kafka theo cấu hình của lab.
   - Giữ nguyên Kafka và volume dữ liệu giữa hai bước.
   - Đừng dùng make down lúc này, vì lệnh dọn môi trường sẽ xóa dữ liệu của lab và làm thành một thí nghiệm khác.
   - Mình cũng không dùng lại mã DH-001, để lát nữa không nhầm một dòng nhận cũ với đơn vừa gửi khi consumer tắt.
14. [evidence] Tiêu đề: Mở lại consumer và đối chiếu đúng đơn
   - Bật lại consumer trong cùng môi trường.
   - Mở log của nó và tìm DH-002.
   - Lần chạy thực tế ghi nhận consumer đọc đúng mã đơn đã gửi lúc nó tắt.
   - So key, tên món và tọa độ trong log để tránh nhầm với một đơn khác.
   - Trật tự quan sát ở đây rất quan trọng: consumer đã dừng, producer gửi thành công, rồi consumer được mở lại và có dòng nhận.
   - Thí nghiệm không cần chúng chạy đồng thời tại đúng thời điểm gửi.
   - Điều kiện còn lại là Kafka đã nhận và dữ liệu vẫn còn khi consumer quay lại đọc.
   - Nếu bạn làm theo mà chưa thấy đơn ngay khi vừa bật, đợi quá trình kết nối và phân công đọc hoàn tất, rồi kiểm tra đúng group, đúng topic và log hiện tại.
   - Chưa thấy ngay ở giây đầu không tự động có nghĩa dữ liệu đã mất.
   - Hãy kiểm tra lần lượt những điều kiện đó thay vì gửi lặp nhiều lần mà không đổi mã.
15. [diagram] Tiêu đề: Vì sao vẫn đọc được khi mở lại?
   - Trong luồng này, nơi giữ dữ liệu ở giữa là Kafka, không phải tiến trình producer đứng chờ bếp.
   - Khi consumer tắt, broker vẫn nhận yêu cầu gửi và lưu record.
   - Khi consumer quay lại, nó kết nối để đọc dữ liệu theo vị trí của nhóm và cấu hình đã đặt.
   - Bạn có thể hình dung một cuốn sổ để phân biệt lưu thông tin với người đang đọc sổ.
   - Đây là hình dung về vai trò, không phải mô tả cách Kafka tổ chức file bên trong.
   - Dữ liệu được giữ theo chính sách lưu trữ; Kafka không hứa giữ mọi record mãi mãi chỉ vì consumer chưa đọc.
   - Ta vừa quan sát được việc gửi và nhận tách nhau về thời điểm trong một điều kiện cụ thể.
   - Đổi lại, ứng dụng phải quan tâm vị trí đọc, lỗi xử lý, khả năng đọc lặp và vận hành Kafka.
   - Việc có một tầng lưu dữ liệu không làm mọi vấn đề của hệ thống tự biến mất.
16. [evidence] Tiêu đề: Lần ba: tắt chính Kafka
   - Giờ thay đổi đúng một phía: dừng service Kafka.
   - Consumer có thể vẫn là một tiến trình đang chạy, nhưng nó không tạo ra một broker thay thế.
   - Mình khởi chạy producer mới để gửi DH-003, với các timeout đã đặt trong cấu hình.
   - Lần này ứng dụng báo SEND_FAILED với ConfigException và lệnh trả mã lỗi.
   - Log của lần chạy cho biết tên kafka không phân giải được sau khi container dừng.
   - Producer mới lỗi ngay lúc chuẩn bị kết nối, chưa đi tới chờ future.
   - Đây là kết quả cụ thể của môi trường Docker này, không phải phép đo retry hay timeout.
   - Ở những lỗi gửi khác, chẳng hạn mất phản hồi sau lúc broker đã ghi, ứng dụng có thể không biết chắc dữ liệu đã được ghi hay chưa.
   - Vì thế mình không dùng một chữ timeout để kết luận mọi lần lỗi đều chưa hề có dữ liệu.
   - Ở đây ta chỉ khẳng định kết quả và điều kiện của lần thử.
   - Bật lại Kafka, đợi healthcheck đạt rồi gửi mã mới DH-004.
   - Lượt phục hồi có cả dòng gửi và dòng nhận.
   - Mình giữ volume giữa lúc dừng và bật lại; đây chưa phải thử mất toàn bộ dữ liệu của broker.
17. [diagram] Tiêu đề: Nếu làm theo mà chưa nhận được đơn
   - Đi từ bằng chứng gần nhất.
   - Nếu build lỗi, ứng dụng còn chưa chạy; xem kết quả Maven trước khi sửa config Kafka.
   - Nếu make up chưa đạt healthcheck, xem log broker.
   - Chỉ khi Kafka đã sẵn sàng mới kiểm tra client trỏ tới địa chỉ nào.
   - Nếu producer báo SENT mà chưa có RECEIVED, kiểm tra consumer thực sự đang chạy hay chỉ còn log cũ.
   - Sau đó đối chiếu topic, group và mã đơn.
   - Trong Docker, dùng tên service kafka; khi chạy trực tiếp trên host, dùng địa chỉ host đã mở trong compose.
   - Không copy một địa chỉ localhost giữa hai môi trường rồi nghĩ nó vẫn chỉ cùng một nơi.
   - Một vấn đề mình đã gặp khi dựng lab là volume mới chưa cho user Kafka ghi dữ liệu; compose hiện có bước khởi tạo quyền cho riêng volume của project.
   - Với Spring Boot bản đang dùng, starter Kafka cung cấp cả phần tự cấu hình cần để có KafkaTemplate.
   - Hướng dẫn đã sửa và chạy lại; bạn nên dùng đúng snapshot của bài, thay vì ghép dependency từ một ví dụ khác phiên bản.
18. [exercise] Tiêu đề: Bài tự làm: một mã đơn mới, đủ thứ tự thao tác
   - Hãy dừng video ở đây và làm lại lượt consumer tắt bằng mã DH-TU-LAM.
   - Bắt đầu từ môi trường đã bật Kafka, dừng consumer và kiểm tra trạng thái.
   - Gửi đúng một lần với mã mới, lưu kết quả gửi, rồi bật lại consumer để tìm dòng nhận.
   - Tiêu chí hoàn thành không phải chỉ có một câu in ra màn hình.
   - Bạn cần chỉ được consumer đã dừng trước lúc gửi, Kafka vẫn hoạt động, bên gửi có kết quả thành công và consumer đọc đúng mã sau khi mở lại.
   - So thêm topic, partition, offset nếu có nhiều log dễ nhầm.
   - Sau đó tự giải thích bằng ba câu: producer làm gì, broker còn làm gì khi consumer dừng, và consumer làm gì khi quay lại.
   - Thử đổi câu kết từ đơn không bao giờ mất thành một kết luận có điều kiện đúng với lần chạy của bạn.
   - Nếu muốn tự động kiểm tra toàn bộ, chạy make demo với JDK 21 trên máy.
   - Bộ điều phối cũng là Java; nó bắt đầu lại dữ liệu sạch của riêng lab, chạy ba tình huống và chỉ tạo evidence khi mọi kiểm tra đạt.
   - Vì nó dọn dữ liệu, đừng chạy giữa bài tự làm nếu bạn còn muốn giữ log để đối chiếu.
19. [code] Tiêu đề: Dọn đúng môi trường của bài
   - Chỉ khi đã xong toàn bộ lượt thử, chạy make down.
   - Lệnh dừng và gỡ các container, mạng và volume thuộc project Kafka của bài này.
   - Volume bị xóa đồng nghĩa dữ liệu lab được xóa; lần make up sau là một lượt bắt đầu mới.
   - Không dùng lệnh dọn toàn bộ Docker trên máy.
   - Máy có thể còn container của dự án khác.
   - Bộ chạy tự động của bài cũng dọn riêng project trong phần kết thúc, kể cả khi một kiểm tra bị lỗi.
   - Trước khi đóng bài, nhìn lại danh sách để chắc các container của lab đã được gỡ.
20. [diagram] Tiêu đề: Nhớ đường đi — rồi nhìn vào bên trong record
   - Producer tạo và gửi record.
   - Kafka broker nhận và lưu.
   - Consumer kết nối để đọc.
   - Trong lần chạy này, tắt consumer không ngăn producer gửi vào Kafka đang hoạt động; khi mở lại, consumer đọc được đơn còn lưu.
   - Tắt Kafka cho kết quả khác ở phía gửi.
   - Bạn đã có source Java với Spring, lệnh chạy và một cách đối chiếu log.
   - Bài hai sẽ mở record ra để xem key, value, topic, partition và offset — những thông tin vừa hiện trong kết quả gửi và nhận.
   - Source đúng phiên bản và lệnh tái hiện nằm ở repo hiển thị trên màn hình, kèm phần đầu mô tả của video khi phát hành.
