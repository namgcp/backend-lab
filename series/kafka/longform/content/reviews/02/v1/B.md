# Bếp nấu đủ 240 đơn, màn hình chỉ hiện 95: bên trong một topic Kafka

Góc mở: hết buổi trưa, bếp nấu đủ hai trăm bốn mươi đơn, màn hình theo dõi chỉ hiện chín mươi lăm, không một dòng báo lỗi. Phần mềm màn hình không ai đụng vào, hôm qua vẫn đúng. Lần ngược từng thay đổi để tìm thủ phạm.

## 1 · chin-muoi-lam · 240 hay 95?
Hình: Quán vắng sau giờ trưa. Bếp hiện 240, màn hình trên tường hiện 95, đèn trạng thái vẫn xanh.
Một giờ rưỡi chiều, quán vừa qua thêm một buổi trưa đông nghẹt. Bếp nấu xong tô cuối cùng, khách ăn no về hết, không ai phàn nàn câu nào.
Sếp đi ngang cái màn hình theo dõi treo trên tường, đứng lại. Trên đó ghi: hôm nay có chín mươi lăm đơn.
Sếp quay sang bạn. Trưa nay đông thế mà có chín mươi lăm đơn thôi à em?
Bạn chạy vào bếp hỏi. Bếp đếm lại, nấu đủ hai trăm bốn mươi đơn. Vậy là một trăm bốn mươi lăm đơn có người gọi, có người nấu, có người ăn, mà trên màn hình thì chưa từng tồn tại.
Bạn mở nhật ký của màn hình ra tìm lỗi. Không có dòng nào cả. Theo như nó biết thì hôm nay mọi thứ đều ổn.

## 2 · khong-ai-dung · Không ai đụng vào
Hình: Cuốn sổ của ngày hôm qua, 240 dòng chạy qua màn hình, số trên màn hình lên đúng 240.
Câu đầu tiên ai cũng hỏi là: hôm nay có ai sửa cái màn hình không? Không ai sửa. Vẫn đúng bản hôm qua, không thiếu một dấu phẩy.
Mà hôm qua nó đúng. Bạn lấy cuốn sổ hôm qua cho nó đọc lại, nó hiện đủ hai trăm bốn mươi. Lấy cuốn sổ hôm nay cho nó đọc lại, vẫn chín mươi lăm.
Nếu bạn chưa nghe chuyện cái quán này thì cuốn sổ là thế này. Khách đặt món trên ứng dụng, ứng dụng ghi đơn vào Kafka. Cứ coi Kafka như người giữ sổ, có đơn mới thì viết thêm một dòng vào cuối. Bếp tự mở sổ ra đọc mà nấu, màn hình cũng tự mở sổ ra đọc mà đếm.
Bạn lật sổ hôm nay ra kiểm tra. Đủ hai trăm bốn mươi dòng, không mất dòng nào.
Sổ đủ, phần mềm y nguyên, mà kết quả sai. Vậy thì phải hỏi câu khác: giữa hôm qua và hôm nay, quán đã đổi cái gì?

## 3 · hom-kia · Hôm kia, một bếp
Hình: Phát lại lượt chạy thật buổi một. Một bếp, một sổ, hàng chờ dài ra tới 132.
Muốn biết thì phải lùi lại hai ngày, vì mọi chuyện bắt đầu từ một buổi trưa quá tải.
Hôm kia quán có một bếp. Mình dựng lại buổi trưa ấy ở cỡ thu nhỏ rồi cho chạy thật: hai trăm bốn mươi đơn dồn vào sáu giây, tức là mỗi giây bốn mươi đơn. Bếp thì nhanh nhất cũng chỉ làm được hai mươi đơn một giây.
Khách gọi nhanh gấp đôi bếp nấu, nên hàng chờ cứ thế dài ra, lúc đông nhất có một trăm ba mươi hai đơn nằm đợi. Khách ngừng gọi rồi, bếp vẫn phải cặm cụi trả nợ, tới gần mười ba giây mới xong. Người gọi cuối cùng chờ lâu nhất, hơn bảy giây.
Không đơn nào mất, nhưng ai cũng đói. Sếp nhìn cái bếp, rồi quyết định rất nhanh: thuê thêm hai bếp nữa.

## 4 · hom-qua · Hôm qua, ba bếp
Hình: Phát lại lượt chạy thật buổi hai. Ba bếp sáng đèn, một bếp nấu liên tục, hai bếp khoanh tay. Đồng hồ dừng ở 12,9.
Hôm qua, ba bếp đứng sẵn từ trước giờ trưa. Vẫn ngần ấy đơn, vẫn dồn trong sáu giây. Ai cũng nghĩ buổi này sẽ nhanh gấp ba.
Kết quả là mười hai phẩy chín giây. Y như hôm có một bếp.
Mình tưởng đo nhầm, chạy lại lần nữa, vẫn mười hai phẩy chín. Hàng chờ vẫn dài tới một trăm ba mươi đơn. Người cuối cùng vẫn đợi gần bảy giây.
Xem lại ai nấu gì thì mới hiểu. Một bếp nấu cả hai trăm bốn mươi đơn. Hai bếp còn lại nấu được đúng không đơn. Họ có hỏng hóc gì đâu, đèn vẫn sáng, vẫn đứng đó chờ việc suốt cả buổi, mà chẳng ai giao cho đơn nào.
Tiền thuê ba người mà việc vẫn một người làm. Sao Kafka lại để yên như vậy?

## 5 · mot-to-pho · Một tô, ba bếp
Hình: Ba bếp cùng nhìn một dòng "Phở bò", ba tô hiện ra. Rồi hai tô mờ đi, còn một bếp giữ sổ.
Thử tưởng tượng cả ba bếp cùng cúi xuống đọc một cuốn sổ. Dòng đầu ghi một tô phở. Ba người cùng thấy, ba người cùng nấu. Khách gọi một tô, bưng ra ba tô.
Bên ngoài thì họ sẽ ngẩng lên bảo nhau: tô này để tôi. Nhưng ba phần mềm chạy trên ba máy thì không liếc nhau được. Muốn hỏi nhau từng đơn một thì lại chậm.
Kafka chọn cách đơn giản hơn. Các bếp cùng tới đọc dưới một cái tên chung, gọi là consumer group. Trong một nhóm như thế, mỗi cuốn sổ chỉ giao cho đúng một bếp. Bếp nào cầm sổ thì đọc hết, hai bếp kia đứng ngoài.
Nhờ vậy hôm qua không khách nào bị nấu trùng. Cũng vì vậy mà hai bếp ngồi chơi.
Hóa ra thuê thêm người không giúp được gì, vì chỉ có một cuốn sổ để cầm. Thứ quán thiếu là sổ.

## 6 · chia-ba · Chia sổ làm ba
Hình: Bìa "đơn trưa" mở ra thành ba quyển mỏng đánh số 0, 1, 2. Ba bếp mỗi người nhận một quyển.
Thế là sáng nay, trước giờ mở cửa, bạn mở một cuốn sổ đơn trưa mới. Lần này nó được chia sẵn thành ba quyển mỏng.
Nhìn từ ngoài thì vẫn là một cuốn, vẫn một cái tên. Ứng dụng đặt món vẫn gửi vào đơn trưa như mọi ngày. Chỉ khi mở ra mới thấy bên trong có quyển số không, quyển số một và quyển số hai.
Kafka gọi cái tên chung bên ngoài là topic, còn mỗi quyển mỏng bên trong là một partition.
Thật ra topic nào cũng gồm các partition cả. Cuốn sổ hôm qua cũng thế, chỉ là nó có đúng một quyển nên mình không để ý.
Và cái luật mỗi sổ một bếp, nói cho đúng là tính theo từng quyển mỏng này: trong một nhóm, mỗi quyển chỉ một bếp đọc. Giờ có ba quyển, nên ba bếp mỗi người ôm một quyển, không ai phải nhìn sang ai.

## 7 · trua-nay · Trưa nay, ba quyển
Hình: Phát lại lượt chạy thật buổi ba. Ba bếp cùng nấu, ba thanh tiến độ 86, 59, 95. Đồng hồ dừng ở 6,1.
Rồi giờ trưa tới. Cũng hai trăm bốn mươi đơn, cũng sáu giây. Lần này ba bếp cùng đỏ lửa.
Hàng chờ lúc đông nhất cũng chỉ có bảy đơn. Người đợi lâu nhất buổi là đơn hai trăm lẻ sáu, chưa tới một phần ba giây. Khách vừa gọi xong đơn cuối thì bếp cũng gần như nấu xong, tổng cộng sáu phẩy một giây.
Bếp giữ quyển số không nấu tám mươi sáu đơn. Quyển số một, năm mươi chín đơn. Quyển số hai, chín mươi lăm đơn. Cộng lại đúng hai trăm bốn mươi, và không đơn nào bị nấu hai lần.
Đó cũng là lời giải cho chuyện ba bếp với một tô phở: tô phở chỉ nằm trong một quyển, mà quyển đó chỉ một bếp cầm. Còn nếu một bếp ngã ra giữa chừng, tay vẫn đang nấu dở, thì là chuyện của bài khác.
Khoan đã, chín mươi lăm à? Con số này mình vừa thấy ở đâu rồi.

## 8 · nghi-can · Đọc sót hai quyển?
Hình: Số 95 trên màn hình đặt cạnh số 95 của quyển 2. Bộ đếm "đã đọc" chạy tới 240, dấu hỏi trên quyển 2 biến mất.
Trên màn hình cũng ghi chín mươi lăm. Trùng khít với số đơn trong quyển số hai.
Tới đây thì ai cũng nghĩ ngay ra một kịch bản. Hôm qua có một quyển, màn hình đọc một quyển, đúng. Hôm nay có ba quyển, chắc màn hình vẫn chỉ đọc một quyển, bỏ sót hai quyển kia. Nghe hợp lý quá, gần như muốn đóng hồ sơ luôn.
Nhưng nhớ lại cái luật. Một quyển một bếp là chuyện trong cùng một nhóm. Màn hình tới đọc bằng tên riêng của nó, không chung nhóm với bếp. Nó đi một mình nên được giao cả ba quyển. Ứng dụng thống kê cũng vậy, xưng tên khác thì vẫn đọc đủ, chẳng giành của ai.
Bạn đếm thử số dòng màn hình đã đọc. Hai trăm bốn mươi, không sót dòng nào.
Nó đọc đủ hết, rồi chỉ nhớ có chín mươi lăm. Vậy một trăm bốn mươi lăm đơn kia rơi mất ở đoạn nào, giữa lúc đọc và lúc nhớ?

## 9 · dong-muoi-lam · Ba dòng số 15
Hình: Ba quyển mở cạnh nhau, dòng 15 của mỗi quyển sáng lên: đơn 47, đơn 50, đơn 46.
Đếm tổng thì không ra được gì nữa. Bạn chọn bừa một dòng để lần theo, dòng số mười lăm.
Trong Kafka, số dòng được gọi là offset, bắt đầu đếm từ số không. Sổ hôm qua chỉ có một dòng mười lăm, hỏi là ra ngay.
Còn hôm nay, mở quyển số không, dòng mười lăm là đơn bốn mươi bảy, bánh mì, bàn ba mươi. Mở quyển số một, cũng có dòng mười lăm, là đơn năm mươi, cơm tấm, bàn hai mươi mốt. Mở quyển số hai, lại một dòng mười lăm nữa, đơn bốn mươi sáu, phở bò, bàn hai mươi ba.
Ba vị khách ngồi ba bàn, gọi ba món, cùng mang một số mười lăm.
Mỗi quyển tự đánh số dòng của riêng nó, đều bắt đầu từ số không. Quyển này viết tới đâu, quyển kia không cần biết.
Bây giờ quay sang màn hình, tìm số mười lăm. Chỉ có một đơn, phở bò, bàn hai mươi ba. Bánh mì với cơm tấm đâu rồi?

## 10 · thu-pham · Số dòng làm mã đơn
Hình: Một ô số 15 trên màn hình. Ba thẻ đơn rơi vào cùng ô, thẻ sau che thẻ trước, chỉ còn phở bò.
Bạn mở phần mềm màn hình ra xem nó nhớ đơn bằng cách nào. Người viết ngày trước cần cho mỗi đơn một cái mã. Họ thấy dòng nào cũng có sẵn một con số, tăng dần, chưa bao giờ trùng, nên lấy luôn số dòng làm mã đơn. Khỏi phải nghĩ thêm.
Với sổ một quyển thì điều đó đúng. Nên nó chạy đúng, hôm qua, hôm kia, và tất cả những ngày trước đó.
Hôm nay, ba đơn cùng mang số mười lăm lần lượt đi vào cùng một ô. Đơn tới sau đè lên đơn tới trước. Màn hình không thấy có gì lạ. Với nó, đó là đơn mười lăm vừa được cập nhật, chuyện quá bình thường, việc gì phải báo lỗi.
Vì sao còn lại đúng chín mươi lăm thì giờ cũng rõ. Quyển dài nhất có chín mươi lăm dòng, nên cả buổi chỉ có chừng ấy số dòng khác nhau. Hai quyển kia ngắn hơn, số nào của chúng cũng trùng với một số trong quyển dài.
Cái nhầm này nằm đó từ lâu rồi, chỉ là tới hôm nay mới có dịp lộ ra.

## 11 · sua · Quyển nào, dòng nào
Hình: Ô 15 tách thành ba ô 0/15, 1/15, 2/15. Số trên màn hình chạy từ 95 lên 240.
Sửa thì nhanh. Thay vì nhớ dòng mười lăm, màn hình nhớ quyển số mấy, rồi mới tới dòng mười lăm.
Cho đọc lại cuốn sổ trưa nay một lượt. Hai trăm bốn mươi đơn, đủ cả, bánh mì của bàn ba mươi cũng quay về.
Đáng sợ là cái lỗi này im lặng. Nếu sếp không đi ngang, hoặc nếu quán chỉ thiếu vài đơn, có khi cả tháng sau mới có người thấy.
Mà bạn vừa sửa xong, chưa kịp uống ngụm nước, đã có người bên kế toán thò đầu vào hỏi: sổ thanh toán cũng chia quyển, đánh số dòng y vậy, thế cứ cùng quyển cùng dòng là cùng một đơn, đúng không?

## 12 · so-thanh-toan · Sổ khác, dòng 15 khác
Hình: Hai topic cạnh nhau. Quyển 0 dòng 15 của đơn trưa: đơn 47. Quyển 0 dòng 15 của thanh toán: đơn 62.
Ai đặt qua ứng dụng thì trả tiền trước. Tiền được ghi vào một topic riêng tên là thanh toán, cũng chia ba quyển.
Bạn thử luôn cho người ta xem, quyển số không, dòng mười lăm. Bên sổ đơn trưa, chỗ đó là đơn bốn mươi bảy. Bên sổ thanh toán, chỗ đó là đơn sáu mươi hai.
Cũng dễ hiểu. Hai cuốn sổ khác nhau, mỗi cuốn ghi chuyện của mình, dòng mười lăm bên này chẳng dính gì tới dòng mười lăm bên kia. Ai lấy số quyển với số dòng để ghép đơn với tiền là ghép bánh mì của người này với hóa đơn của người khác.
Nên một địa chỉ đầy đủ trong Kafka gồm sổ tên gì, quyển số mấy, dòng số mấy. Viết theo kiểu kỹ thuật là topic, partition, offset. Đồng nghiệp nhắn bạn xem giúp cái offset mười lăm, thì việc đầu tiên là hỏi lại: của topic nào, partition mấy?

## 13 · mot-dong · Một dòng có gì?
Hình: Tay lật thẳng tới đơn trưa, quyển 1, dòng 15. Dòng tách thành bốn mảnh: key, value, giờ, header.
Có đủ địa chỉ rồi thì tra rất gọn. Sổ đơn trưa, quyển số một, dòng mười lăm. Kafka mở thẳng tới đó, đưa ra đúng một dòng, không phải đọc lại từ đầu.
Kafka gọi mỗi dòng như thế là một record. Soi kỹ thì thấy có mấy phần.
Phần gọi là key đang ghi mã đơn, đơn năm mươi. Phần gọi là value là nội dung: cơm tấm, bàn hai mươi mốt. Kèm theo là giờ gửi, mặc định do bên gửi đặt. Và một mẩu ghi chú nhỏ dán bên ngoài, gọi là header, ở đây ghi đơn này đến từ ứng dụng.
Cơm tấm hay bàn hai mươi mốt thì chỉ người trong quán hiểu. Với Kafka, value là một chuỗi byte. Bạn ghi nhầm cơm tấm thành cơm tắm, nó vẫn cất cẩn thận cho bạn.
Còn mã đơn thật thì nằm ngay trong dòng, từ đầu tới giờ. Offset chỉ cho biết cái dòng nằm ở đâu, còn nó là đơn của ai thì phải hỏi mã đơn. Màn hình mà hỏi đúng mã đơn thì hôm nay đã chẳng có vụ nào để điều tra.

## 14 · ai-chia · Ai chia đơn?
Hình: Điện thoại tính từ mã đơn rồi thả vào ba khe. Chồng đơn cao thấp khác nhau: 86, 59, 95.
Vụ án coi như xong, nhưng còn một chi tiết hơi ngứa mắt. Ba bếp, hai trăm bốn mươi đơn, chia đều ra phải là tám mươi mỗi người. Sao một người làm chín mươi lăm, người kia chỉ có năm mươi chín?
Người chia là ứng dụng đặt món, tức là bên gửi. Trước khi gửi, nó lấy mã đơn làm một phép tính, ra số quyển, rồi gửi vào quyển đó. Đơn số một, số ba, số bốn rơi vào quyển số một. Đơn số hai, số sáu, số bảy rơi vào quyển số hai. Quyển số không thì mãi tới đơn số năm mới có dòng đầu tiên.
Phép tính đó không hề nhìn xem bếp nào đang rảnh. Nó cũng không hứa chia đều, nên có quyển dày quyển mỏng. Lần mình chạy lại, đúng những đơn đó lại vào đúng những quyển đó, vẫn tám mươi sáu, năm mươi chín, chín mươi lăm.

## 15 · bep-thu-tu · Thuê thêm bếp nữa?
Hình: Ba quyển đã có ba bếp giữ. Bếp thứ tư bước vào, đứng ngoài, đèn sáng mà không có sổ.
Sếp thấy ba bếp chạy ngon thì hào hứng: mai thuê bếp thứ tư nhé.
Lần này thì bạn cản lại. Ba quyển đã có ba người cầm, người thứ tư tới cũng đứng nhìn, giống hệt hai bếp hôm qua. Trong một nhóm, số quyển là số bếp nhiều nhất có việc để làm.
Nên lúc mở sổ mới, bạn phải nghĩ trước là sau này cần mấy người cùng làm. Ngoài đời người ta còn rải các quyển ra nhiều máy chủ, để một máy khỏi phải gánh cả cuốn sổ. Trong buổi trưa của mình thì cả ba quyển vẫn nằm chung một máy.
Vậy cứ chia thật nhiều quyển cho chắc, được không? Trước khi gật đầu, bạn nên nghe bếp kể thêm một chuyện trưa nay.

## 16 · don-sau-truoc · Đơn 6 xong trước
Hình: Phát lại vài đơn đầu buổi ba. Đơn 4 đứng sau 1 và 3 trong quyển 1, đơn 6 đứng sau đơn 2 trong quyển 2 và xong trước.
Đơn số bốn gọi trước, đơn số sáu gọi sau. Vậy mà đơn số sáu nấu xong trước.
Không ai chen ngang ai hết. Đơn số bốn nằm ở quyển số một, trước nó có đơn số một và đơn số ba. Đơn số sáu nằm ở quyển số hai, trước nó chỉ có đơn số hai. Hàng bên kia ngắn hơn thì tới lượt sớm hơn, giống lúc đi siêu thị bạn đứng nhầm quầy tính tiền.
Trong từng quyển, thứ tự vẫn đúng tăm tắp, dòng trên làm trước, dòng dưới làm sau. Nhưng giữa quyển này với quyển kia thì Kafka không hứa gì về chuyện ai trước ai sau.
Hôm qua chậm, nhưng cả buổi có đúng một thứ tự. Hôm nay nhanh gấp đôi, và cái thứ tự chung ấy không còn. Đó là giá phải trả khi chia sổ.
Hai bàn khác nhau thì chẳng ai để ý, sớm muộn một chút cũng xong. Nhưng có những chuyện mà đảo thứ tự là hỏng.

## 17 · khep-vu · Kể lại vụ này
Hình: Màn hình trên tường hiện 240. Ba quyển sổ bên dưới, mỗi quyển một bếp.
Chiều đó sếp quay lại, thấy màn hình ghi hai trăm bốn mươi, hỏi: rốt cuộc là bị gì vậy em?
Bạn kể gọn thế này. Quán đông, thuê thêm bếp mà không nhanh hơn, vì sổ chỉ có một quyển, mà mỗi quyển chỉ một bếp được cầm. Chia sổ làm ba thì ba bếp mới cùng có việc. Nhưng chia rồi thì mỗi quyển đếm lại từ số không, và cái màn hình cứ tưởng cả quán chỉ có một dòng mười lăm.
Sếp gật gù. Còn bạn thì tự ghi cho mình một câu: số dòng là chỗ nằm, đừng lấy nó làm tên.
Bạn muốn tự tay làm mất một trăm bốn mươi lăm đơn rồi tìm lại thì chạy lại được cả ba buổi trưa này, hướng dẫn mình để ở phần mô tả.

## 18 · doi-y · Đặt rồi lại hủy
Hình: Thẻ "đặt" rơi vào quyển 1, thẻ "hủy" của cùng đơn lơ lửng giữa ba quyển.
Còn chuyện thứ tự thì chưa xong đâu.
Mai có khách đặt một tô phở, nửa phút sau đổi ý, bấm hủy. Vậy là cùng một đơn mà có hai dòng, một dòng đặt, một dòng hủy. Lỡ hai dòng đó rơi vào hai quyển khác nhau, bếp bên này đọc thấy chữ hủy trước, tìm mãi không ra đơn nào để hủy nên bỏ qua. Rồi bếp bên kia mới đọc tới chữ đặt, và vui vẻ nấu một tô phở không ai ăn.
Phải làm sao để mọi chuyện của cùng một đơn luôn nằm chung một quyển? Câu trả lời nằm ở cái phần gọi là key mà hồi nãy mình mới lướt qua. Bài sau mình kể tiếp.
