# Bên trong Kafka: vì sao một cuốn sổ có tới ba dòng mười lăm?

Góc mở: đồng nghiệp nhắn "xem giúp cái đơn ở dòng mười lăm", bạn mở sổ ra và thấy ba dòng mười lăm, của ba khách khác nhau.

## 1 · ba-dong-muoi-lam · Dòng 15 nào?
Hình: Tin nhắn hiện lên. Sổ mở ra, ba thẻ đơn cùng mang số dòng 15: bánh mì bàn 30, cơm tấm bàn 21, phở bò bàn 23.
Quán vừa xong giờ trưa thì có người trong nhóm nhắn bạn: xem giúp mình cái đơn ở dòng mười lăm với, khách đang hỏi.
Việc này dễ. Đơn của quán ghi hết vào một cuốn sổ, dòng nào cũng có số. Bạn mở sổ, tìm dòng mười lăm, và thấy một ổ bánh mì của bàn ba mươi.
Định nhắn lại thì bạn thấy thêm một dòng mười lăm nữa. Cơm tấm, bàn hai mươi mốt. Kéo xuống chút nữa, lại dòng mười lăm. Lần này là phở bò, bàn hai mươi ba.
Ba dòng cùng một số, ba món, ba người khách đang ngồi ở ba bàn khác nhau. Mà người kia chỉ hỏi có một đơn.
Bạn trả lời sao đây?

## 2 · hom-truoc-chi-mot · Hôm trước chỉ có một
Hình: Cuốn sổ một quyển, số dòng tăng từ 0. Dải đánh dấu của bếp kẹp giữa sổ. Đồng hồ quay ngược về đầu buổi trưa.
Nếu bạn chưa nghe bài trước thì chuyện là thế này. Quán ăn có một ứng dụng cho khách đặt món. Nó không gọi thẳng cho bếp, mà ghi đơn vào một cuốn sổ chung, bếp tự tới đọc rồi nấu. Phần mềm giữ cuốn sổ đó là Kafka.
Mỗi dòng trong sổ có một con số, tính từ không, gọi là offset. Đơn mới luôn ghi vào cuối. Bếp đọc tới đâu thì có dải đánh dấu kẹp ở đó.
Một cuốn sổ như vậy thì chỉ có thể có một dòng mười lăm thôi. Mấy hôm trước đúng là như thế thật. Nhắn nhau một con số là đủ hiểu.
Vậy ở giữa đã có chuyện gì. Chuyện bắt đầu từ một buổi trưa mà bếp nấu không kịp.

## 3 · mot-bep · Một bếp, 240 đơn
Hình: Phát lại lượt chạy thật buổi một. Đơn đổ vào sổ, một bếp sáng, hàng chờ dài tới 132.
Quán đông lên. Mình dựng một buổi trưa thu nhỏ rồi cho chạy thật: hai trăm bốn mươi đơn dồn trong sáu giây, tức là mỗi giây bốn chục đơn.
Bếp thì chỉ có một, nhanh lắm cũng được hai chục đơn một giây. Khách gọi nhanh gấp đôi bếp nấu, nên khỏi chạy cũng đoán được kết cục.
Hàng chờ cứ thế dài ra, có lúc lên tới một trăm ba mươi hai đơn. Khách ngừng gọi rồi mà bếp vẫn còn cắm cúi. Gần mười ba giây mới nấu xong hết, và người gọi sau cùng phải chờ hơn bảy giây.
Bảy giây nghe chẳng là bao, nhưng nhớ là cả giờ trưa ở đây chỉ dài có sáu giây. Người đó chờ lâu hơn cả một buổi trưa.
Sếp nhìn hàng chờ rồi nói đúng câu mà sếp nào cũng sẽ nói: thuê thêm người đi.

## 4 · them-hai-bep · Thuê thêm hai bếp
Hình: Phát lại lượt chạy thật buổi hai. Ba bếp cùng nhìn một cuốn sổ, chỉ một bếp sáng. Ba bộ đếm: 240, 0, 0.
Thế là có ba bếp. Cùng một phần mềm, bật lên ba bản, đứng sẵn trước giờ trưa. Vẫn cuốn sổ đó, vẫn hai trăm bốn mươi đơn trong sáu giây.
Nhẩm thử nhé. Mỗi bếp hai chục đơn một giây, ba bếp là sáu chục, mà khách chỉ gọi bốn chục. Dư sức.
Chạy xong, mình nhìn con số tổng. Mười hai phẩy chín giây. Y như hồi có một bếp.
Mình tưởng bật nhầm, phải mở ra xem từng bếp đã làm được bao nhiêu. Một bếp nấu đủ hai trăm bốn mươi đơn. Bếp thứ hai không đơn nào. Bếp thứ ba cũng không.
Hai người kia vẫn khỏe mạnh, vẫn đứng ngay trước cuốn sổ, và ngồi không từ đầu tới cuối buổi. Tiền thuê vẫn trả đủ.

## 5 · vi-sao-ngoi-khong · Sao không cùng đọc?
Hình: Tưởng tượng: hai bếp cùng chạm vào một dòng phở, hai tô bốc lên. Quay lại thực tế: cả cuốn sổ được trao cho một bếp.
Lạ nhỉ, sổ mở ra đó, sao họ không xúm vào mà đọc?
Bạn thử hình dung họ xúm vào thật. Dòng kế tiếp là một tô phở. Hai bếp cùng nhìn thấy, cùng quay vào nấu, bàn kia nhận hai tô.
Ba bếp này tới đọc với cùng một cái tên, vì họ làm chung một việc. Kafka gọi đó là một consumer group. Đã chung tên thì Kafka phải lo sao cho họ đừng giẫm chân nhau, và nó chọn một cách rất dứt khoát: cuốn sổ này giao cho một người. Hai người còn lại chờ.
Bài trước mình để lại câu hỏi, làm sao để ba bếp không cùng nấu một tô phở. Thì đây, không ai nấu trùng. Chỉ là cũng không ai được giúp.
Vậy muốn cả ba cùng có việc thì phải sửa cái gì? Thêm bếp thứ tư chắc chắn là không rồi. Thứ đang thiếu là sổ.

## 6 · ba-quyen · Chia sổ làm ba quyển
Hình: Cuốn sổ tách thành ba quyển mỏng đánh số 0, 1, 2, chung một bìa. Mỗi quyển trượt tới trước một bếp.
Buổi trưa thứ ba, quán mở một cuốn sổ mới, và lần này chia sẵn thành ba quyển mỏng. Đơn nào tới thì ghi vào một trong ba quyển. Mỗi bếp ôm một quyển, cứ quyển của mình mà nấu.
Tô phở nằm ở quyển nào thì chỉ bếp giữ quyển đó thấy. Khỏi cần ngó sang nhau, khỏi cần hỏi: ông nấu tô này chưa?
Mỗi quyển như vậy, Kafka gọi là một partition. Còn cái tên chung in trên bìa, sổ đơn, vẫn là topic như trước giờ. Hóa ra bấy lâu mình nói một topic là một cuốn sổ, thật ra nó là một bộ, có thể một quyển, có thể nhiều quyển. Hai buổi trước quán dùng bộ một quyển, nên chẳng ai để ý.
Các quyển được đánh số từ không. Ba quyển thì là quyển số không, quyển số một, quyển số hai. Dân lập trình mà.

## 7 · buoi-thu-ba · Ba bếp cùng nấu
Hình: Phát lại lượt chạy thật buổi ba. Ba bếp cùng sáng, ba dải đánh dấu trượt song song, hàng chờ chỉ nhấp nhô dưới 7.
Cho chạy lại. Vẫn từng ấy đơn, vẫn ba cái bếp hôm qua.
Lần này cả ba sáng đèn. Hàng chờ nhích lên vài đơn rồi lại tụt xuống, lúc dài nhất cũng chỉ có bảy. Người chờ lâu nhất buổi mất gần ba phần mười giây. Buổi trước là gần bảy giây.
Khách gọi xong ở giây thứ sáu, bếp cũng xong ở khoảng sáu phẩy một. Giờ bếp phải đợi khách gọi mới có cái mà nấu.
Mình đếm lại sổ. Đủ hai trăm bốn mươi đơn, không đơn nào nấu hai lần. Đó là khi các bếp chạy bình thường. Có bếp gục giữa chừng thì chuyện khác, để dành một bài riêng.
Nói thêm là mấy con số giây này chỉ để bạn thấy ai đang ngồi không, đừng lấy nó mà đo tốc độ của Kafka.

## 8 · bep-thu-tu · Bếp thứ tư thì sao?
Hình: Bếp thứ tư bước vào, ba quyển đã có chủ, bếp đó tối. Bên cạnh, thống kê có ba dải đánh dấu riêng trên cả ba quyển.
Vậy tuần sau đông nữa, thuê bếp thứ tư nhé?
Thuê thì được, nhưng ba quyển đã có chủ cả rồi. Người thứ tư lại đứng nhìn, giống hai người hôm nọ. Số quyển chính là số bếp tối đa có việc làm cùng lúc. Lần sau thấy bật thêm máy mà hàng chờ không ngắn lại, bạn đếm số quyển trước đã.
Ngược lại, ít bếp hơn số quyển thì vẫn ổn. Một bếp ôm hai ba quyển cũng được, chỉ là bận hơn.
Còn bên thống kê thì sao, họ có phải xin một quyển không? Không. Họ tới với tên khác, tức là một nhóm khác, có dải đánh dấu của riêng họ. Họ vẫn đọc đủ cả ba quyển, bếp chẳng bị ảnh hưởng gì.
Ngoài đời, các quyển thường được rải ra nhiều máy chủ, để một máy khỏi phải gánh hết. Trong buổi trưa của mình thì cả ba nằm chung một máy.

## 9 · moi-quyen-dem-rieng · Mỗi quyển đếm từ 0
Hình: Ba quyển mở song song, số dòng chạy cùng lúc từ 0. Tới 15, cả ba cùng sáng lên với ba đơn ở cảnh đầu.
Bếp hết ngồi không, khách hết phải chờ. Ai cũng vui, cho tới lúc có người nhắn: xem giúp cái đơn ở dòng mười lăm.
Bạn đoán ra rồi đó. Ba quyển thì mỗi quyển tự đánh số dòng của mình, quyển nào cũng bắt đầu từ không. Kafka không giữ một bộ đếm chung cho cả ba.
Nên dòng mười lăm của quyển đầu là ổ bánh mì. Dòng mười lăm của quyển giữa là đĩa cơm tấm. Còn của quyển cuối là tô phở bò. Chẳng dòng nào sai cả. Giống ba tòa nhà trong một khu, tòa nào cũng có phòng mười lăm, mà người giao hàng chỉ được dặn đúng số phòng.
Người thì còn biết khựng lại rồi hỏi: tòa nào vậy chị? Phần mềm thì không hỏi. Và quán có một cái phần mềm đang tin rằng số dòng là đủ.

## 10 · man-hinh · Màn hình chỉ còn 95
Hình: Màn hình theo dõi. Trái, sổ buổi hai: lưới 240 ô đầy. Phải, sổ buổi ba: 95 ô sáng, 145 ô trống. Không có dấu báo lỗi.
Đó là cái màn hình theo dõi đơn, treo ngay quầy. Người viết nó cần một mã cho mỗi đơn, thấy số dòng trong sổ có sẵn, không dòng nào trùng dòng nào, liền lấy luôn làm mã đơn.
Hợp lý mà. Mình cho nó đọc lại sổ của buổi thứ hai, buổi còn dùng một quyển. Hiện đủ hai trăm bốn mươi đơn, không thiếu gì.
Rồi vẫn phần mềm đó, không đổi một chữ, mình cho đọc sổ của buổi thứ ba. Màn hình hiện chín mươi lăm đơn.
Một trăm bốn mươi lăm đơn còn lại không thấy đâu. Mở nhật ký ra, không có lỗi nào. Phần mềm đọc đủ từng dòng, ghi đủ từng dòng, và tin là mình đã làm xong việc.
Trong khi đó bếp nấu đủ hai trăm bốn mươi món. Vậy chúng biến đi đâu?

## 11 · ghi-de · 145 đơn bị ghi đè
Hình: Một ô mang số 15. Ba thẻ bánh mì, cơm tấm, phở bò giành nhau một chỗ, cuối cùng còn đơn 46. Sau đó nhãn đổi thành quyển + dòng, ba ô tách ra.
Cứ nhìn dòng mười lăm là hiểu. Màn hình chỉ có một ô cho số mười lăm, mà có tới ba đơn cùng mang số đó. Đơn đọc sau đè lên đơn đọc trước. Cuối cùng trong ô còn lại tô phở, là đơn bốn mươi sáu. Bánh mì với cơm tấm coi như chưa từng có ai gọi.
Các dòng khác cũng thế, cứ trùng số là đè nhau. Còn vì sao lại đúng chín mươi lăm? Vì quyển dài nhất có chín mươi lăm dòng. Màn hình có được từng ấy số khác nhau, nên giữ được từng ấy đơn.
Sửa thì nhanh thôi. Đừng nhớ mỗi số dòng, nhớ cả số quyển đi kèm. Mình đổi đúng chỗ đó rồi cho đọc lại, đủ hai trăm bốn mươi.
Cái đáng sợ là ngày trước nó chạy đúng. Lúc sổ có một quyển, chẳng ai nhìn ra được lỗi này. Nó nằm im chờ tới hôm quán đông, chia sổ ra, rồi mới lộ.

## 12 · dia-chi · Tên sổ, quyển, dòng
Hình: Hai bộ sổ cạnh nhau: đơn và thanh toán. Cùng quyển 0, dòng 15, bên này đơn 47, bên kia đơn 62.
Vậy số quyển với số dòng là chỉ trúng rồi? Gần trúng.
Khách đặt qua app thì trả tiền trước, và chuyện trả tiền được ghi vào một bộ sổ khác, tên là thanh toán. Bộ này cũng có ba quyển, cũng đếm từ không.
Mình mở quyển số không, dòng mười lăm, của cả hai bộ. Bên sổ đơn là ổ bánh mì, đơn bốn mươi bảy. Bên sổ thanh toán là tiền của đơn sáu mươi hai. Cùng số quyển, cùng số dòng, mà là chuyện của hai người chẳng liên quan gì nhau.
Nên muốn chỉ đúng một dòng trong Kafka thì phải nói đủ: sổ nào, quyển mấy, dòng mấy. Tức là topic, partition, offset. Thiếu một cái là người nghe phải đoán.
Bạn nhắn lại cho đồng nghiệp: dòng mười lăm của sổ nào, quyển mấy vậy? Một lát sau có trả lời. Sổ đơn, quyển một.

## 13 · mo-dung-dong · Mở đúng một dòng
Hình: Kính lúp đi thẳng tới sổ đơn, quyển 1, dòng 15, không lật các dòng trước. Dòng mở ra thành thẻ: key, value, giờ, header.
Giờ thì khỏi phải lật từ trang đầu. Có đủ địa chỉ, bạn bảo Kafka mở thẳng chỗ đó, và nó đưa ra đúng một dòng.
Một dòng như vậy, Kafka gọi là một record. Từ nãy tới giờ mình nhìn nó từ xa, tiện tay thì mở ra xem trong đó có gì.
Phần to nhất là nội dung: cơm tấm, bàn hai mươi mốt. Kafka gọi phần này là value. Đứng trước nó là một cái nhãn, ghi đơn năm mươi, gọi là key. Có giờ gửi. Và có một mẩu giấy ghi chú kẹp bên ngoài, gọi là header, ghi rằng đơn này đến từ app. Ai chỉ cần biết đơn từ đâu tới thì liếc mẩu giấy là đủ, khỏi mở nội dung.
Vậy đơn cần tìm là đơn năm mươi, cơm tấm. Bạn mà trả lời ngay từ đầu bằng ổ bánh mì kia, thì khách nhận câu trả lời của người khác.

## 14 · kafka-khong-hieu · Kafka không biết cơm tấm
Hình: Thẻ đơn 50 đi qua tay Kafka thành khối kín. Kafka đóng số quyển, số dòng lên ngoài. Tới bếp mở ra lại thành cơm tấm.
Có một chỗ dễ lầm. Bạn nhìn vào thấy cơm tấm, còn Kafka thì không. Với nó, nội dung chỉ là một chuỗi byte. Bên gửi gói lại, bên nhận mở ra. Gói sai món thì Kafka vẫn cất cẩn thận cái món sai đó cho bạn.
Cái giờ trên dòng cũng vậy. Mặc định đó là giờ do bên gửi đóng vào. Máy bên gửi mà chạy sai giờ thì trong sổ cũng sai theo.
Còn số quyển với số dòng thì thuộc về cuốn sổ, chúng chỉ nói dòng này đang nằm ở đâu. Đơn năm mươi là đơn năm mươi, vì lúc khách bấm đặt, quán đã gọi nó như thế. Mai mốt có chép nó sang một cuốn sổ khác, chỗ nằm có thể đổi, chứ tên nó thì không.
Cho nên mã đơn thì ứng dụng của bạn tự đặt lấy. Đừng mượn số dòng, như cái màn hình ở quầy.

## 15 · ai-chon-quyen · Ai chọn quyển?
Hình: Điện thoại đặt món cầm từng thẻ, nhìn mã đơn, thả vào một trong ba quyển. Ba chồng cao dần tới 86, 59, 95.
Nhưng khoan. Đơn năm mươi sao lại nằm ở quyển một, mà không phải hai quyển kia? Ai chọn?
Bên gửi chọn. Trước khi gửi, ứng dụng đặt món lấy cái key, ở đây là mã đơn, tính ra một con số, rồi từ đó ra số quyển. Cùng một key, với chừng ấy quyển, thì lần nào tính cũng ra quyển đó.
Bạn có thể nghĩ nó sẽ chia lần lượt, một hai ba rồi quay lại. Không phải. Đơn một vào quyển một, đơn hai vào quyển hai, tới đơn ba lại vào quyển một, đơn bốn cũng quyển một.
Cuối buổi đếm lại, quyển đầu được tám mươi sáu đơn, quyển giữa năm mươi chín, quyển cuối chín mươi lăm. Bếp giữ quyển cuối nấu nhiều hơn bếp giữ quyển giữa hơn ba chục món. Lệch thế này quán vẫn chịu được, vì bếp nào cũng còn dư sức.
Có điều, cái giá thật sự của việc chia sổ lại nằm ở chỗ khác.

## 16 · don-sau-truoc-don-bon · Gọi sau, xong trước
Hình: Phát lại đầu buổi ba. Quyển 1: đơn 1, 3, 4. Quyển 2: đơn 2, 6, 7. Đơn 6 chuyển xanh trước đơn 4.
Hồi còn một quyển, bạn hỏi ai gọi trước, cứ nhìn số dòng là biết. Số nhỏ hơn là tới trước.
Buổi trưa ba quyển thì khác. Người gọi đơn sáu tới sau người gọi đơn bốn, vậy mà đơn sáu lại xong trước. Đơn bốn không hề bị ai bỏ quên. Nó nằm ở quyển một, trước nó còn đơn một với đơn ba. Đơn sáu nằm bên quyển hai, trước nó chỉ có mỗi đơn hai. Hai bếp khác nhau, việc ai nấy làm.
Trong từng quyển thì mọi thứ vẫn đúng thứ tự. Nhưng đem hai dòng ở hai quyển ra so số dòng thì chẳng nói được dòng nào có trước. Cả buổi trưa giờ không còn một hàng chung nữa, mà là ba hàng chạy cạnh nhau.
Mình đổi thứ tự chung lấy ba bếp cùng nấu. Với hai người khách không quen nhau thì chẳng sao, tô phở ra sớm một chút, ai cũng vui.

## 17 · hai-chuyen-mot-don · Đặt rồi hủy
Hình: Thẻ "đặt" rơi vào một quyển, thẻ "hủy" rơi vào quyển khác. Bếp đọc thẻ hủy trước, đứng ngơ ngác. Sau đó hai thẻ về chung một quyển.
Nhưng thử nghĩ tới một người khách thôi. Họ đặt cơm tấm, hai phút sau đổi ý, bấm hủy. Giờ sổ có hai dòng, một dòng đặt, một dòng hủy, cùng nói về một đơn.
Lỡ hai dòng đó rơi vào hai quyển khác nhau, do hai bếp cầm. Bếp cầm dòng hủy đang rảnh, đọc trước. Hủy đơn nào cơ, tôi có thấy đơn nào đâu. Rồi bếp kia mới tới lượt dòng đặt, và vui vẻ nấu đĩa cơm mà không còn ai ngồi chờ.
Hai dòng ấy phải nằm chung một quyển thì mới giữ được trước sau. Mà chọn quyển là việc của cái key. Dùng mã đơn, mã khách hay số bàn, mỗi cách sẽ gom những dòng khác nhau về chung một chỗ. Chọn sai thì lúc vắng khách có khi chẳng ai thấy, tới giờ trưa mới sinh chuyện.

## 18 · nhan-lai · Trả lời tin nhắn
Hình: Quay lại tin nhắn. Ba thẻ dòng 15 trở về ba quyển, thẻ cơm tấm sáng lên. Cuối cùng còn một thẻ đơn lơ lửng trên ba quyển.
Quay lại tin nhắn lúc đầu. Bạn trả lời: đơn năm mươi, cơm tấm, bàn hai mươi mốt. Lần sau nhắn mình cả tên sổ với số quyển nhé.
Người kia hỏi lại: ủa, sao một cuốn sổ mà có tới ba dòng mười lăm?
Bạn kể gọn thôi. Quán đông, một bếp nấu không kịp, thuê thêm hai bếp thì họ ngồi không, vì sổ có một quyển mà mỗi quyển chỉ giao cho một bếp. Nên sổ được chia làm ba. Ba bếp cùng nấu, không ai nấu trùng của ai. Đổi lại, mỗi quyển đếm dòng một kiểu, và thứ tự chỉ còn đúng trong từng quyển.
Bạn muốn tự tay cho hai bếp ngồi không rồi chia sổ cứu họ, cả ba buổi trưa này đều chạy lại được, hướng dẫn mình để ở phần mô tả.
Còn vị khách đặt cơm rồi bấm hủy lúc nãy, mình vẫn nợ một câu trả lời. Chọn key thế nào để chuyện của cùng một đơn luôn nằm chung một quyển, mà ba bếp vẫn đều việc? Bài sau mình kể tiếp.
