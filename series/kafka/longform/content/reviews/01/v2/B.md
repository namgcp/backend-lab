# Bản v2 B: Bắt đầu từ một lượt thành công rồi thử thay đổi

Không nhúng source vào video; 20 cảnh, dự kiến15phút.

1. [evidence] Tiêu đề: Một mã đơn, hai kết quả cần đối chiếu
   - Bên gửi ghi nhận một mã đơn, bên nhận đọc được cùng mã đó.
   - Đây là một lượt chạy thật của lab Java với Spring.
   - Ta sẽ lấy kết quả nhỏ này làm điểm xuất phát, rồi thay đổi trạng thái từng bên để hiểu vì sao hệ thống hoạt động như vậy.
   - Bạn có thể làm theo hướng dẫn đi kèm hoặc theo dõi trước để hiểu nguyên lý.
   - Phần chia sẻ sẽ dùng sơ đồ và kết quả ngắn; source là nơi kiểm chứng cách triển khai, không phải thứ cần chép từ video.
2. [journey] Tiêu đề: Ba vai trò, một đường đi
   - Theo dõi một đơn phở từ trái sang phải.
   - Ứng dụng đặt món tạo thông tin rồi gửi vào Kafka.
   - Trong luồng này nó giữ vai producer, tức bên tạo và gửi dữ liệu.
   - Producer là một vai trò, không phải tên một loại máy đặc biệt.
   - Ở giữa là broker Kafka.
   - Nó nhận và lưu record vào luồng dữ liệu được chọn.
   - Trong ví dụ, một record mang thông tin một đơn hàng.
   - Bạn chưa cần nhớ cách Kafka chia dữ liệu bên trong ở bước này; hãy nhớ ai đang giữ thông tin giữa hai ứng dụng.
   - Bên phải là consumer, ứng dụng kết nối tới Kafka để đọc.
   - Mình gọi nó là chương trình bếp.
   - Hai ứng dụng không gọi trực tiếp vào nhau trong luồng đang thử.
   - Cả hai làm việc với Kafka, mỗi bên có trách nhiệm riêng.
   - Khi đọc sơ đồ, hãy nói thành ba động từ: gửi, lưu, đọc.
   - Việc đọc được một record sẽ cần phân biệt với làm xong nghiệp vụ; ta sẽ trở lại điểm đó ngay sau hành trình đầu tiên.
3. [guide] Tiêu đề: Tự thử bằng lab đi kèm
   - Nếu muốn làm cùng, source và hướng dẫn nằm ở repo hiện trên hình.
   - Bạn cần Docker đang hoạt động và làm phần chuẩn bị trong README của bài.
   - Thư mục lab có sẵn môi trường và các lệnh ngắn; không cần chép code từ video.
   - Bản triển khai dùng Java và Spring Boot: một ứng dụng gửi, một ứng dụng nhận.
   - Đó là cách thí nghiệm hiện thực ba vai trò vừa thấy.
   - Bạn có thể mở source để kiểm tra cách làm khi cần; phần hình chính của bài sẽ tiếp tục bám vào luồng dữ liệu và điều quan sát được.
   - Lần đầu tải môi trường có thể mất vài phút.
   - Video sẽ ghi rõ khi rút gọn thời gian chờ.
   - Nếu bạn chỉ muốn hiểu nguyên lý, vẫn có thể theo dõi các lần thử và quay lại tự chạy sau.
4. [guide] Tiêu đề: Bật môi trường, mở bếp, gửi một mã mới
   - Sau khi hoàn thành phần chuẩn bị, bước đầu là bật Kafka bằng lệnh ngắn trong hướng dẫn.
   - Môi trường của bài đợi broker sẵn sàng và tạo topic don-hang.
   - Topic này là nơi ứng dụng gửi vào và consumer đọc ra.
   - Bước hai, mở chương trình consumer, tức bên bếp.
   - Đây là tiến trình chờ đọc dữ liệu.
   - Bước ba, chạy bên gửi với mã DH-001.
   - Tham số mã đơn hiện trong lệnh để bạn biết thông tin nào sẽ được tìm ở hai đầu.
   - Những chi tiết cài đặt khác đã có trong tài liệu, không cần đọc hết trước khi nhìn thấy luồng chạy.
   - Đừng vội chạy sang bước tiếp nếu môi trường chưa sẵn sàng.
   - Nếu lệnh bật báo lỗi, hãy xem hướng dẫn và trạng thái Kafka trước.
   - Khi làm theo trên máy, bạn có thể dừng video ở từng bước.
   - Trong video, phần chờ tải sẽ được rút gọn có nhãn, còn thao tác và kết quả cần đối chiếu vẫn được giữ.
5. [evidence] Tiêu đề: Đối chiếu lần gửi và nhận đầu tiên
   - Đây là kết quả lấy từ lượt chạy thật.
   - Phía gửi ghi nhận DH-001 đã được gửi thành công.
   - Phía consumer đọc được cùng mã đó, cùng tên món.
   - Mình tách hai kết quả cạnh nhau để bạn nhìn được ai xác nhận điều gì.
   - Trong dữ liệu gốc còn có topic, partition và offset.
   - Chúng giúp đối chiếu vị trí record.
   - Ở bài đầu, bạn chưa cần thuộc những khái niệm này; chỉ cần biết mình đã kiểm tra thêm chúng để không nhầm hai record khác nhau có phần chữ giống nhau.
   - Lượt bình thường này xác nhận môi trường đã nối được từ đầu tới cuối.
   - Nó là điểm bắt đầu cho các thử nghiệm tiếp theo.
   - Nếu ngay từ đây chưa thấy kết quả, ta cần sửa bước chuẩn bị trước, thay vì gây thêm lỗi rồi không biết nguyên nhân nằm ở đâu.
6. [decision] Tiêu đề: Bếp tạm nghỉ, thông tin đơn đi đâu?
   - Hãy tưởng tượng một chương trình nhận đơn và một chương trình phụ trách bếp.
   - Lúc cả hai hoạt động, người đặt món gửi thông tin và bên bếp xử lý.
   - Nhưng nếu bếp tạm dừng để bảo trì, bạn muốn thông tin đã tiếp nhận được giữ ở đâu, và ai sẽ tiếp tục đọc khi bếp quay lại?
   - Đây là câu hỏi về cách tổ chức luồng dữ liệu.
   - Bạn có thể chọn nhiều phương án cho từng hệ thống; Kafka là một phương án có nơi nhận và lưu dữ liệu ở giữa.
   - Trong bài này, mình không khẳng định mọi ứng dụng đặt món đều cần Kafka.
   - Ta dùng tình huống nhỏ để hiểu nó giúp tách hai thời điểm như thế nào.
   - Bếp trên hình là cách gọi cho một chương trình, không phải một quán ăn thật.
   - Hình ở đây minh họa bài toán.
   - Những kết quả sắp đối chiếu sẽ lấy từ thí nghiệm đã chạy, để câu trả lời có căn cứ.
7. [journey] Tiêu đề: Một đơn đi qua hệ thống như thế nào?
   - Một mã đơn giúp ta bám theo cùng một thông tin.
   - Ở ví dụ sắp chạy, mã đơn là key, còn tên món là value.
   - Bạn có thể hình dung key giúp nhận diện đơn trong phần đối chiếu này; cấu trúc đầy đủ của record sẽ được mở ra ở bài tiếp theo.
   - Ứng dụng gửi đưa record vào topic.
   - Topic là tên luồng dữ liệu mà producer gửi tới và consumer chọn để đọc.
   - Cứ tạm xem đó là ngăn dữ liệu có tên, không cần học hết cấu trúc partition và offset ngay trong bài đầu.
   - Khi đối chiếu kết quả, ta sẽ tìm cùng mã ở phía gửi và phía nhận.
   - Đó là cách tránh nhìn một dòng nhận được bất kỳ rồi cho rằng mọi thứ đã đúng.
   - Sơ đồ đang cho thấy hành trình cần kiểm tra; nó không thay thế kết quả chạy thật.
8. [outcome] Tiêu đề: Đã gửi chưa có nghĩa là đã xử lý xong
   - Giả sử phía gửi báo thành công.
   - Câu đó cần được đọc trong phạm vi thao tác mà ứng dụng đang xác nhận.
   - Với lab này, nó là kết quả gửi vào Kafka theo cấu hình đã đặt.
   - Nó không phải một tờ xác nhận rằng bếp đã nấu xong món.
   - Ở phía consumer, thí nghiệm chỉ in thông tin đã đọc ra log.
   - Ta chưa gửi email, chưa trừ tiền và chưa ghi kết quả nghiệp vụ vào database.
   - Vì vậy, ngay cả khi có dòng nhận được, mình vẫn không gọi đó là hoàn thành một quy trình kinh doanh ngoài đời.
   - Phân biệt hai mốc này sẽ giúp bạn đọc các kết quả sau chính xác hơn.
   - Khi bếp tắt mà bên gửi vẫn thành công, đó không phải mâu thuẫn.
   - Hai bên đang xác nhận những việc khác nhau.
   - Hãy luôn hỏi: thành công ở bước nào, và bằng chứng nào cho bước đó?
9. [journey] Tiêu đề: Nếu bếp dừng trước thì sao?
   - Bây giờ giữ Kafka đang chạy, nhưng dừng ứng dụng bếp trước.
   - Trên sơ đồ, chỉ phía consumer chuyển sang trạng thái tạm dừng.
   - Bên gửi và nơi nhận dữ liệu ở giữa vẫn còn hoạt động.
   - Bạn đoán lần gửi tiếp theo sẽ thất bại ngay, hay vẫn có thể hoàn tất?
   - Đừng trả lời bằng cảm giác rằng cả hệ thống phải bật cùng lúc.
   - Hãy dựa vào trách nhiệm của từng bên: producer đang gửi cho ai, và nơi nào đang giữ dữ liệu?
   - Khi tự thử, hãy xác nhận consumer thực sự đã dừng.
   - Đóng hoặc ẩn cửa sổ log không đồng nghĩa chương trình bên dưới đã tắt.
   - Ta cũng sẽ dùng mã đơn mới, để lúc mở lại không nhầm một dòng cũ với điều vừa thử.
   - Hình ở đây chỉ đặt câu hỏi; kết quả sẽ được đối chiếu ở bước kế tiếp.
10. [journey] Tiêu đề: Gửi đơn khi bếp đang tạm dừng
   - Sau khi xác nhận consumer dừng, mình gửi mã DH-002.
   - Cách dùng mã mới là một phần quan trọng của thí nghiệm: ta cần biết chính đơn nào được gửi trong điều kiện bên nhận không hoạt động.
   - Kết quả của lượt chạy cho thấy phía producer vẫn gửi thành công.
   - Điều này phù hợp với luồng đang có: nó làm việc với Kafka, không cần chờ ứng dụng bếp mở tại đúng thời điểm đó.
   - Nhưng đây mới là kết quả gửi, chưa phải bếp đã đọc được đơn.
   - Giữ nguyên Kafka và dữ liệu trong cả lượt thử.
   - Đừng dọn môi trường ở giữa, vì xóa dữ liệu rồi mở lại sẽ tạo thành một thí nghiệm khác.
   - Bạn có thể hình dung thẻ đơn đang nằm ở nơi lưu giữa hai chương trình; phần nhận sẽ được kiểm tra sau khi consumer quay lại.
   - Kết luận trước mắt chỉ là: ở điều kiện vừa thử, bên gửi hoàn tất dù consumer đang dừng.
   - Mình chưa dùng kết quả đó để nói dữ liệu không bao giờ mất hay bếp chắc chắn đã xử lý xong.
11. [timeline] Tiêu đề: Mở lại bếp và tìm đúng mã đơn
   - Giờ mở lại ứng dụng consumer trong cùng môi trường.
   - Khi nó kết nối và đọc được dữ liệu, ta tìm DH-002.
   - Lượt chạy thật ghi nhận đúng mã đơn đã gửi trong thời gian consumer dừng.
   - Dòng thời gian ở đây chỉ ra thứ tự bốn việc: consumer đã dừng, đơn mới được gửi, consumer được mở lại, rồi đúng đơn đó được đọc.
   - Ta không dùng hình này để suy ra một cam kết về số giây xử lý hay độ trễ của mọi hệ thống.
   - Nếu tự làm mà chưa thấy đơn ngay ở lần xem log đầu, hãy đợi kết nối hoàn tất rồi kiểm tra lại.
   - Nhớ dùng đúng topic, nhóm đọc và mã đơn của lượt thử.
   - Chưa thấy ở giây đầu không tự động có nghĩa dữ liệu đã mất; gửi thêm nhiều lần mà không theo mã còn có thể làm bạn khó đối chiếu hơn.
12. [receipt] Tiêu đề: Vì sao mở lại vẫn đọc được?
   - Điểm khác biệt nằm ở nơi giữ thông tin.
   - Producer không đứng chờ chương trình bếp để giao trực tiếp đơn.
   - Trong luồng này, Kafka nhận và lưu record trước; consumer kết nối để đọc vào thời điểm nó hoạt động trở lại.
   - Bạn có thể hình dung một cuốn sổ có thông tin đang được giữ, còn người đọc có thể tạm rời đi rồi quay lại.
   - Đó là phép liên tưởng về vai trò, không phải mô tả cách Kafka tổ chức file bên trong.
   - Ta vẫn phải có dữ liệu còn được giữ và cấu hình đọc phù hợp.
   - Kafka không hứa giữ mọi record mãi mãi chỉ vì một consumer chưa đọc.
   - Dữ liệu chịu chính sách lưu trữ.
   - Lượt tạm dừng ngắn vừa rồi giúp ta thấy sự tách thời điểm gửi và đọc; nó không thay cho một phép thử lưu lâu, mất ổ đĩa hoặc mất điện.
13. [evidence] Tiêu đề: Nếu dừng chính Kafka thì khác gì?
   - Lần tiếp theo, mình dừng container Kafka rồi khởi chạy producer mới để gửi DH-003.
   - Lúc này nơi nhận dữ liệu ở giữa không còn hoạt động như ở lượt consumer tắt.
   - Một consumer còn đang chạy cũng không tự biến thành broker thay thế.
   - Kết quả của môi trường này là ứng dụng gửi báo lỗi.
   - Dữ liệu gốc ghi SEND_FAILED với ConfigException; cảnh báo cho biết tên kafka không phân giải được sau khi container dừng.
   - Nghĩa là producer mới lỗi lúc chuẩn bị kết nối, chưa tới bước chờ kết quả gửi.
   - Đây không phải một lần đo timeout hoặc retry.
   - Điều đáng nhớ không phải thuộc tên exception.
   - Hãy nhìn đúng chỗ đã dừng và đọc kết quả trong điều kiện đó.
   - Mình không biến chữ lỗi thành thông báo đã nhận đơn, cũng không dùng một lượt này để giải thích mọi lỗi mạng có thể xảy ra.
   - Có những lỗi gửi khác mà ứng dụng chưa biết chắc dữ liệu đã được ghi hay chưa, chẳng hạn khi mất phản hồi.
   - Những tình huống đó sẽ cần thí nghiệm riêng.
   - Ở đây, ta giữ kết luận vừa đủ với bằng chứng đang có.
14. [evidence] Tiêu đề: Bật lại Kafka và kiểm tra bằng mã mới
   - Mình bật lại Kafka trong cùng môi trường và đợi trạng thái sẵn sàng.
   - Sau đó gửi mã mới DH-004.
   - Dùng mã mới giúp phân biệt lần kiểm tra phục hồi với những dòng log của lượt trước.
   - Kết quả thật có cả phía gửi ghi nhận thành công và consumer đọc được cùng record.
   - Đó là căn cứ để nói luồng của lab đã hoạt động lại.
   - Chỉ nhìn container chuyển sang chạy mà chưa kiểm tra một thông tin đi xuyên suốt sẽ chưa đủ cho kết luận đó.
   - Dữ liệu của broker được giữ giữa lúc dừng và bật lại; mình không xóa toàn bộ nơi lưu rồi coi đó là một phép thử giống hệt.
   - Hai phía cũng tự in log, nên thứ tự dòng hiện trên màn hình không phải quan hệ bắt buộc rằng dòng gửi luôn in trước dòng nhận.
   - Ta không suy độ trễ nghiệp vụ từ khoảng cách giữa hai dòng.
15. [comparison] Tiêu đề: Nhìn ba tình huống cạnh nhau
   - Hãy ghép các lượt vừa thấy thành ba điều kiện.
   - Khi cả bên gửi, Kafka và bên nhận cùng chạy, mã đầu có kết quả ở cả hai phía.
   - Đó là lượt bình thường xác nhận đường đi đã nối được.
   - Khi chỉ consumer dừng, producer vẫn gửi được DH-002 vào Kafka đang hoạt động.
   - Sau khi mở lại, consumer đọc được đơn còn lưu.
   - Hai thời điểm không cần trùng nhau trong điều kiện của phép thử này.
   - Khi container Kafka dừng, producer mới của lab báo lỗi chuẩn bị kết nối.
   - Từ chữ lỗi đó, mình không tự kết luận một nghiệp vụ ở phía consumer đã hoàn thành hay chưa.
   - Ta cần bằng chứng của từng bước, thay vì chỉ một màu xanh hoặc đỏ cho cả hệ thống.
   - Bảng này không phải khẩu hiệu đơn không bao giờ mất.
   - Cách đọc đúng là luôn nói kèm điều kiện: bên nào còn chạy, dữ liệu có còn được giữ không, và ứng dụng đã xác nhận việc gì.
   - Chỉ thay một điều kiện cũng có thể tạo ra một kết quả khác.
16. [decision] Tiêu đề: Khi nào cách tổ chức này có ích?
   - Nếu hệ thống cần nhận thông tin ở một thời điểm và để một bên khác đọc, xử lý vào thời điểm khác, mô hình vừa thử cho ta một cách tổ chức để cân nhắc.
   - Bên nhận không nhất thiết phải mở tại đúng lúc bên gửi đưa dữ liệu vào nơi lưu đang hoạt động.
   - Đổi lại, ta có thêm Kafka để cấu hình, theo dõi và vận hành.
   - Ứng dụng vẫn phải giải quyết việc đọc tới đâu, xử lý lỗi ra sao và khi đọc lại có tạo tác động lặp hay không.
   - Một tầng nhận và lưu không làm các câu hỏi nghiệp vụ tự biến mất.
   - Vì vậy, đừng thêm Kafka chỉ vì nó xuất hiện trong một sơ đồ hệ thống lớn.
   - Hãy bắt đầu từ nhu cầu: có cần tách hai thời điểm không, có cần giữ dữ liệu để đọc lại không, và mình chấp nhận phần trách nhiệm đi kèm đến đâu?
   - Phần kiến trúc sau sẽ dùng yêu cầu cụ thể để chọn phương án.
17. [guide] Tiêu đề: Chưa thấy đơn: kiểm tra theo đường đi
   - Nếu bạn tự làm mà chưa thấy đơn, hãy đi theo chính sơ đồ ba vai trò.
   - Đầu tiên kiểm tra môi trường đã sẵn sàng chưa.
   - Nếu Kafka chưa hoạt động, đừng vội kết luận lỗi nằm trong phần xử lý đơn của consumer.
   - Tiếp theo, tìm mã đơn ở phía gửi.
   - Có kết quả gửi thành công hay chỉ mới bắt đầu chạy ứng dụng?
   - Sau đó kiểm tra consumer thật sự đang hoạt động, đọc đúng topic và đúng nhóm của lab.
   - Phân biệt dòng hiện tại với log cũ, đặc biệt sau nhiều lần dừng và mở.
   - Nếu lần mở log đầu chưa có kết quả, hãy đợi kết nối hoàn tất rồi xem lại.
   - Hướng dẫn đi kèm có các lệnh kiểm tra cụ thể.
   - Trong video, điều cần nhớ là phương pháp: nhìn trạng thái, theo mã đơn và đọc đúng ý nghĩa kết quả, thay vì sửa nhiều chỗ cùng lúc mà không biết thay đổi nào có tác dụng.
18. [exercise] Tiêu đề: Đến lượt bạn: thử một mã đơn mới
   - Hãy dừng video và làm lại lượt consumer tắt với một mã do bạn chọn, chẳng hạn DH-TU-LAM.
   - Bắt đầu từ môi trường Kafka đã sẵn sàng.
   - Dừng consumer, xác nhận nó đã dừng, rồi gửi đúng một lần bằng mã mới.
   - Giữ nguyên Kafka và dữ liệu trong suốt lượt này.
   - Khi bên gửi có kết quả thành công, mở lại consumer và tìm đúng mã đã gửi.
   - Nếu bạn chỉ thấy một đơn cũ hoặc gửi nhiều lần cùng một mã mà không ghi lại, việc đối chiếu sẽ khó hơn.
   - Bạn hoàn thành khi chỉ ra được đủ thứ tự và kết quả: consumer dừng trước lúc gửi; Kafka còn hoạt động; phía gửi xác nhận thành công; consumer đọc đúng mã sau khi mở lại.
   - Hướng dẫn lab có lệnh cụ thể cho từng bước và phần xem log.
   - Sau đó thử giải thích cho một người khác bằng ba câu.
   - Producer làm gì?
   - Ai giữ thông tin khi consumer vắng mặt?
   - Consumer quay lại sẽ làm gì?
   - Cuối cùng thêm một điều kiện vào kết luận của mình, thay vì nói đơn không bao giờ mất.
   - Nếu muốn kiểm tra cả ba tình huống bằng một lượt tự động, source Spring có bộ chạy đi kèm.
   - Đọc lưu ý trước khi dùng vì nó bắt đầu lại dữ liệu sạch của riêng lab.
   - Hãy lưu kết quả tự làm trước, rồi mới chọn cách kiểm tra đó.
19. [guide] Tiêu đề: Kết thúc lượt thử rồi mới dọn lab
   - Khi đã lưu kết quả và hoàn thành các lượt thử, chạy lệnh dọn môi trường của bài.
   - Nó dừng, gỡ container, mạng và volume thuộc project Kafka của lab; dữ liệu lab cũng bị xóa.
   - Đừng dùng lệnh này giữa lúc gửi khi consumer tắt và lúc mở lại.
   - Cũng không dọn toàn bộ Docker trên máy, vì còn có thể có dự án khác.
   - Hướng dẫn đã giới hạn đúng project của tập một.
20. [journey] Tiêu đề: Nhớ gửi, lưu, đọc — rồi đi sâu hơn
   - Producer gửi record.
   - Broker Kafka nhận và lưu.
   - Consumer kết nối để đọc.
   - Trong lần thử, tắt consumer không ngăn bên gửi đưa đơn vào Kafka đang hoạt động; mở lại, consumer đọc được đơn còn lưu.
   - Dừng Kafka cho kết quả khác ở phía gửi.
   - Bạn đã có một mô hình để hiểu, một thí nghiệm để đối chiếu và source Java với Spring để kiểm chứng hoặc tự chạy.
   - Bài tiếp theo sẽ mở record ra, làm rõ topic, partition và offset.
   - Link source và hướng dẫn của đúng phiên bản nằm cùng video khi phát hành.
