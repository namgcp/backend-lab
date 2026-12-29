# Thuê thêm hai bếp, sao giờ trưa vẫn chậm? Bên trong một topic Kafka

Góc mở: chủ quán trả thêm hai suất lương mà giờ trưa vẫn xong chậm y như cũ, vì hai bếp mới ngồi không cả buổi. Đi từ lý do họ ngồi không tới việc chia sổ thành ba quyển, rồi tới những rắc rối do ba quyển sinh ra.

## 1 · hai-suat-luong · Thêm hai bếp, vẫn chậm · boss
Hình: Ba bếp, một sáng, hai tối. Trên đầu mỗi bếp một phong bì lương, đồng hồ hai buổi cùng dừng ở 12,9.
Sếp bạn vừa thuê thêm hai bếp. Lý do thì ai cũng hiểu, trưa nào quán cũng đông, một bếp nấu không xuể, khách ngồi đợi dài cổ.
Sếp nhẩm tính, giờ trưa chắc nhanh gấp ba, chậm lắm cũng phải gấp đôi.
Hết buổi đầu tiên, sếp mở sổ ra xem giờ. Món cuối cùng ra lò đúng vào lúc của hôm trước, không sớm hơn được chút nào.
Sếp đi vòng ra sau bếp hỏi chuyện, mới biết hai người mới ngồi không cả buổi. Chẳng ai nấu lấy một tô. Mà cũng chẳng ai lười, họ đứng sẵn ở đó từ trước giờ trưa, dao thớt bày ra đủ cả.
Tối đó sếp nhắn cho bạn một câu: em xem lại giúp anh, phần mềm của em có bị gì không?

## 2 · mot-bep · Một bếp, 240 đơn · live
Hình: Phát lại buổi một. Đơn đổ vào sổ nhanh gấp đôi bếp nấu, hàng chờ dài tới 132.
Quán này nhận đơn bằng Kafka. Khách bấm đặt món, ứng dụng ghi đơn vào một cuốn sổ chung, cứ thêm vào cuối. Bếp tự mở sổ ra đọc, làm tới đâu thì dời dải đánh dấu tới đó. Bạn chỉ cần nhớ chừng ấy là theo được chuyện hôm nay.
Mình dựng lại buổi trưa của quán, thu nhỏ rồi cho chạy thật. Hai trăm bốn mươi đơn dồn trong sáu giây, tức là mỗi giây có bốn mươi người gọi món. Một bếp làm nhanh nhất thì được hai mươi đơn một giây.
Khách gọi nhanh gấp đôi bếp nấu, nên chuyện gì tới thì phải tới. Hàng chờ dài ra từng giây, lúc đông nhất có một trăm ba mươi hai đơn nằm đợi.
Khách thôi gọi từ giây thứ sáu, còn bếp thì cặm cụi mãi tới giây mười hai phẩy chín mới xong. Người gọi cuối cùng phải chờ hơn bảy giây, lâu nhất cả buổi.
Mấy con số giây này mình chỉ dùng để so buổi này với buổi kia, đừng lấy nó mà chấm Kafka nhanh hay chậm.

## 3 · ba-bep · Hai bếp không có việc · live
Hình: Phát lại buổi hai. Một quyển, ba bếp. Bếp đầu đếm lên 240, hai bếp kia đứng yên ở số 0.
Giờ tới buổi có ba bếp. Khách vẫn thế, vẫn hai trăm bốn mươi đơn trong sáu giây. Ba bếp cùng tên nhóm, bật sẵn cả ba trước khi đơn đầu tiên tới.
Nấu xong hết sau mười hai phẩy chín giây, y như buổi trước.
Người cuối cùng vẫn chờ gần bảy giây. Hàng chờ vẫn dài tới một trăm ba mươi đơn.
Nhưng nhìn vào từng bếp thì rõ ngay. Bếp thứ nhất làm hai trăm bốn mươi đơn. Bếp thứ hai không đơn nào. Bếp thứ ba cũng không đơn nào.
Mà cả ba đều đang chạy, chẳng có vẻ gì là hỏng. Nếu quán này là hệ thống của bạn, thì bạn đang trả tiền cho hai cái máy chỉ để chúng đứng nhìn.

## 4 · moi-nguoi-mot-ten · Cho mỗi bếp một tên? · three_bowls
Hình: Ba bếp ba tên khác nhau, cùng đọc một dòng. Một thẻ đơn, ba tô phở bưng ra.
Bạn ngồi nghĩ cách bắt hai bếp kia làm việc. Cách đầu tiên dễ nảy ra lắm. Lần trước mình có kể, bên nào tới đọc sổ cũng phải xưng một cái tên, gọi là consumer group, và mỗi tên có một dải đánh dấu riêng.
Vậy thì đặt cho ba bếp ba cái tên khác nhau, ai cũng có dải riêng, ai cũng đọc được sổ.
Đúng là hết ngồi không thật. Nhưng giả sử dòng đầu là phở bò bàn bảy. Bếp thứ nhất đọc, đem đi nấu. Bếp thứ hai cũng đọc dòng đó, cũng đem đi nấu. Bếp thứ ba y như vậy. Khách bàn bảy gọi một tô, quán bưng ra ba tô.
Khác tên nghĩa là khác việc. Bếp với bên thống kê thì nên khác tên, vì mỗi bên cần đọc trọn cuốn sổ. Còn ba bếp là một đội, chia nhau một việc, thì phải chung một tên.
Mà chung tên thì hai người lại ngồi không. Bạn quay về đúng chỗ cũ.

## 5 · mot-dai-danh-dau · Kẹp dấu vào đâu? · bookmark
Hình: Một quyển, một dải đánh dấu, hai bàn tay cùng kéo. Dòng 11 xanh, dòng 10 còn đang nấu.
Sao Kafka không phát cho mỗi bếp một dòng, lần lượt xoay vòng? Thử hình dung ba người chung một cuốn sổ và chung đúng một dải đánh dấu xem.
Bếp thứ nhất lấy dòng mười, một nồi bún hầm lâu. Bếp thứ hai lấy dòng mười một, ổ bánh mì, làm loáng cái là xong. Giờ dải đánh dấu kẹp vào đâu?
Kẹp sau dòng mười một thì coi như dòng mười đã xong, trong khi nồi bún còn đang trên bếp. Để yên trước dòng mười thì lát nữa có ai nhìn vào, tưởng ổ bánh mì chưa ai làm.
Một dải đánh dấu chỉ nói được một câu: từ đây trở lên là xong rồi. Câu đó chỉ đúng khi có một người đọc lần lượt từ trên xuống.
Nên cách chia việc của consumer group rất dứt khoát. Trong cùng một nhóm, mỗi quyển sổ chỉ giao cho một người. Ai được giao thì đọc, còn lại đợi.
Quán có một quyển, thuê ba bếp, vậy là một người có việc và hai người đợi. Quán thừa bếp mà thiếu sổ.

## 6 · chia-ba-quyen · Một topic, ba quyển · split
Hình: Bìa sổ "đơn trưa" mở ra thành ba quyển mỏng, mỗi quyển về tay một bếp. Chữ partition hiện khi được gọi tên.
Thiếu sổ thì thêm sổ. Bạn mua ba quyển mỏng, ngoài bìa đều ghi đơn trưa, rồi đánh số quyển không, quyển một, quyển hai. Đơn tới thì ghi vào một trong ba quyển, mỗi bếp ôm một quyển mà làm.
Kafka làm đúng như vậy. Cái tên đơn trưa, hôm trước mình gọi là topic và kể như thể nó là một cuốn sổ. Thật ra topic là tên của cả bộ. Bên trong có một hay nhiều quyển, và mỗi quyển gọi là một partition.
Hai buổi trưa vừa rồi, bộ sổ chỉ có đúng một quyển, nên gọi là sổ hay là quyển cũng chẳng khác gì nhau.
Vậy ba bếp làm sao để không cùng nấu một tô phở? Một đơn chỉ được ghi vào một quyển, và một quyển chỉ có một bếp trong nhóm cầm. Mỗi quyển có dải đánh dấu riêng, nên chuyện kẹp dấu vào đâu hồi nãy cũng hết.
Tất nhiên đó là khi các bếp đều chạy bình thường. Đang nấu dở mà có bếp lăn ra tắt thì lại là chuyện khác, mình để dành cho một bài riêng.

## 7 · buoi-ba · Buổi trưa có ba quyển · live
Hình: Phát lại buổi ba. Đơn rẽ vào ba quyển, ba bếp cùng sáng, hàng chờ thấp lè tè, đồng hồ dừng ở 6,1.
Buổi thứ ba, mình mở một bộ sổ mới, chia sẵn ba quyển. Số khách giữ nguyên, tốc độ gọi món giữ nguyên, ba bếp giữ nguyên. Khác mỗi số quyển.
Đơn đầu tiên rơi vào quyển một. Đơn thứ hai vào quyển hai. Rồi đơn thứ năm vào quyển không, và từ đó cả ba bếp đều đỏ lửa.
Hàng chờ gần như không kịp hình thành. Lúc đông nhất cũng chỉ có bảy đơn nằm đợi, trong khi hôm trước là một trăm ba mươi.
Sáu phẩy một giây là nấu xong hết. Khách vừa ngừng gọi thì bếp cũng vừa dọn xong bàn. Người chờ lâu nhất hôm nay là người gọi đơn hai trăm lẻ sáu, và chờ gần ba phần mười giây.
Đếm lại cho chắc: đủ hai trăm bốn mươi đơn, không đơn nào bị nấu hai lần. Mình chạy cả ba buổi thêm một lượt nữa, số giây gần như y hệt.

## 8 · chia-khong-deu · Ai chọn quyển? · share
Hình: Ba cột 86, 59, 95 mọc lên. Phía trên, điện thoại nhìn mã đơn rồi thả thẻ vào từng quyển.
Sếp nhìn bảng chia việc thì lại nhíu mày. Bếp giữ quyển không làm tám mươi sáu đơn. Quyển một có năm mươi chín. Còn quyển hai tới chín mươi lăm. Sao người này làm hơn gấp rưỡi người kia?
Chuyện này không phải do bếp nhanh tay hay chậm tay. Đơn vào quyển nào đã được quyết từ lúc ghi. Người quyết là ứng dụng đặt món, tức là bên gửi. Nó lấy mã đơn, tính ra một con số, rồi theo con số đó mà chọn quyển.
Cách tính này không hề nhìn xem quyển nào đang dày, quyển nào đang mỏng. Giống như xếp khách theo số cuối điện thoại, chia ra được, còn đều tăm tắp thì không.
Bạn có thể nghĩ bếp nhàn nên sang làm đỡ cho bếp bận. Nhưng quyển kia đang có người cầm, nó không với tay sang được.
Hôm nay thì chưa sao. Quyển dày nhất nhận chừng mười sáu đơn một giây, bếp vẫn làm kịp hai mươi. Còn nếu có một quyển nhận quá sức một bếp, thì khách trong quyển đó phải chờ, dù hai bếp bên cạnh đang rảnh.

## 9 · bep-thu-tu · Thuê bếp thứ tư? · limit
Hình: Ba quyển, bếp thứ tư đứng ngoài tối đèn. Bên kia, một người thống kê ôm cả ba quyển.
Thấy kết quả đẹp, sếp hào hứng lắm: vậy tuần sau anh thuê thêm bếp thứ tư nhé?
Giờ thì bạn trả lời được ngay. Có ba quyển, ba người đã cầm cả ba. Người thứ tư tới sẽ ngồi đúng cái ghế mà hai người kia từng ngồi. Trong một nhóm, có bao nhiêu quyển thì nhiều nhất bấy nhiêu người có việc.
Chiều ngược lại thì thoải mái. Hôm nào vắng, bạn cho nghỉ bớt, một bếp cầm cả ba quyển vẫn được, chỉ là làm chậm hơn.
Còn bên thống kê thì sao? Họ xưng tên khác, là một nhóm khác, nên vẫn đọc đủ cả ba quyển như thường, không tranh sổ của bếp.
Thành ra lúc mở một bộ sổ mới, bạn nên nghĩ luôn xem sau này đông nhất thì mấy người cùng làm việc này. Ba quyển của mình đang nằm chung một máy. Ngoài đời, người ta còn rải chúng ra nhiều máy, để khỏi dồn hết việc ghi và đọc vào một chỗ.
Sếp vui vẻ đi về. Bạn cũng định đóng máy thì điện thoại lại rung.

## 10 · mat-don · Màn hình còn 95 đơn · dashboard
Hình: Màn hình theo dõi, lưới 240 ô. Sổ buổi hai: sáng đủ. Sổ buổi ba: chỉ 95 ô sáng, 145 ô tắt.
Lần này là chị quản lý. Quán có một màn hình theo dõi, cho đọc lại sổ thì nó hiện ra từng đơn trong buổi. Chị bảo màn hình thiếu đơn, mà thiếu nhiều lắm.
Bạn mở lên xem. Hôm nay có hai trăm bốn mươi đơn, màn hình hiện chín mươi lăm.
Bạn toát mồ hôi. Một trăm bốn mươi lăm đơn biến đi đâu? Bếp nấu đủ, khách ăn đủ, trong sổ cũng còn đủ cả. Màn hình thì không báo lỗi gì, cứ bình thản hiện chín mươi lăm đơn.
Bạn thử cho nó đọc lại sổ của buổi trước, cái buổi chỉ có một quyển. Hai trăm bốn mươi đơn, không thiếu một dòng.
Vẫn phần mềm ấy, chưa ai sửa chữ nào. Đọc bộ sổ một quyển thì đúng, đọc bộ sổ ba quyển thì mất hơn một nửa. Mà chín mươi lăm, con số này nghe quen quen.

## 11 · dong-muoi-lam · Ba dòng số 15 · offset
Hình: Ba quyển mở cạnh nhau, dòng 15 cùng sáng: đơn 47, 50, 46. Cả ba rơi vào một ô, đơn 46 nằm trên cùng.
Đó là số đơn trong quyển dày nhất, quyển hai.
Bạn lục lại phần mềm màn hình thì thấy hồi trước có người viết thế này. Mỗi dòng trong sổ có một con số, gọi là offset, bắt đầu từ không rồi tăng dần. Số nào cũng chỉ xuất hiện một lần, tiện quá, vậy lấy luôn nó làm mã đơn.
Hồi sổ có một quyển thì chẳng ai thấy sai. Nhưng khi có ba quyển, quyển nào cũng tự đánh số từ không. Vậy là có tới ba dòng số không, ba dòng số một, và cứ thế.
Lấy dòng mười lăm ra coi. Ở quyển không, đó là đơn bốn mươi bảy, bánh mì cho bàn ba mươi. Ở quyển một, đó là đơn năm mươi, cơm tấm bàn hai mươi mốt. Sang quyển hai thì là đơn bốn mươi sáu, phở bò bàn hai mươi ba.
Ba người khách, ba món, chung một con số mười lăm. Màn hình chỉ có một ô cho số mười lăm, nên đơn đọc sau đè lên đơn đọc trước. Cuối cùng còn lại tô phở của bàn hai mươi ba.
Các dòng khác cũng bị đè như vậy. Quyển dày nhất có chín mươi lăm dòng, nên màn hình còn đúng chín mươi lăm ô.

## 12 · dia-chi-day-du · Địa chỉ của một dòng · address
Hình: Địa chỉ ghép dần: tên sổ, quyển, dòng. Hai bộ sổ "đơn" và "thanh toán", cùng quyển 0 dòng 15, ra đơn 47 và đơn 62.
Bạn sửa màn hình, cho nó ghi nhớ bằng cả số quyển lẫn số dòng. Đọc lại lần nữa, đủ hai trăm bốn mươi đơn. Chị quản lý thở phào.
Nhưng như vậy đã đủ hẳn chưa? Trong bộ sổ đơn trưa thì đủ. Có điều quán đâu chỉ có một bộ sổ.
Khách đặt qua app thì trả tiền trước, và tiền nong được ghi vào một topic khác, cũng chia ba quyển. Mở quyển không, dòng mười lăm của bộ sổ thanh toán, bạn gặp đơn sáu mươi hai. Còn quyển không, dòng mười lăm của bộ sổ đơn là đơn bốn mươi bảy, bánh mì hồi nãy.
Nên muốn chỉ đúng một dòng trong Kafka, bạn phải nói đủ ba phần: tên topic, số partition, rồi tới offset. Giống như địa chỉ nhà. Nói với anh giao hàng là nhà số mười lăm thì anh ấy chịu, phải có tên đường, tên phường nữa mới tìm ra.
Mà địa chỉ chỉ cho biết dòng chữ nằm ở đâu thôi. Đơn thì đã có mã đơn riêng, do ứng dụng đặt món đặt ra. Cứ dùng mã đó, đơn có được ghi vào sổ nào thì mã vẫn vậy.

## 13 · lat-dung-dong · Một dòng có gì? · record
Hình: Tay lật thẳng tới quyển 1, dòng 15. Dòng đó phóng to thành thẻ có bốn góc: key, value, giờ, header.
Có đủ địa chỉ rồi thì tra sổ sướng lắm. Khách bàn hai mươi mốt hỏi đơn của mình, bạn mở thẳng sổ đơn, quyển một, dòng mười lăm. Kafka trả về đúng một dòng, khỏi phải đọc từ đầu.
Tiện tay, mình nhìn kỹ một dòng xem nó gồm những gì. Kafka gọi nó là một record.
Phần dễ thấy nhất là nội dung: cơm tấm, bàn hai mươi mốt. Cái này gọi là value.
Đứng cạnh nó là key. Ở đây key là mã đơn, số năm mươi. Hồi nãy mình nói ứng dụng đặt món nhìn mã đơn để chọn quyển, chính là nó nhìn vào chỗ này.
Rồi tới giờ gửi. Giờ này do ứng dụng đặt món ghi lên lúc gửi đơn đi, chẳng liên quan gì tới lúc bếp nấu xong.
Cuối cùng là mấy mẩu giấy nhỏ dán bên ngoài, gọi là header. Dòng này có một mẩu, ghi rằng đơn đến từ app. Ai chỉ cần biết đơn từ đâu tới thì liếc mẩu giấy là đủ, khỏi mở nội dung ra đọc.

## 14 · khong-hieu-pho · Kafka không biết phở · bytes
Hình: Phong bì dán kín đi qua Kafka. Bên trong Kafka thấy một dãy ô xám, bếp mở ra thì thấy đĩa cơm tấm.
Mình cứ nói cơm tấm với bàn hai mươi mốt, nhưng đó là mình đọc và mình hiểu. Kafka thì không. Với nó, value chỉ là một chuỗi byte, như lá thư dán kín, nó cất đúng chỗ và trao lại đúng như lúc nhận.
Nên nếu ứng dụng đặt món ghi nhầm bàn hai mươi mốt thành bàn hai trăm mốt, Kafka vẫn nhận, vẫn báo là có rồi nhé. Quán có bàn đó hay không, nó không biết.
Bếp với ứng dụng đặt món phải tự thống nhất với nhau, trong thư viết gì, viết theo kiểu nào. Một bên đổi cách viết mà quên báo, thì bên kia mở thư ra sẽ ngồi gãi đầu.
Dòng nằm ở quyển nào, số mấy, là chuyện của Kafka. Dòng đó nghĩa là gì, là chuyện của bạn.

## 15 · sau-truoc-bon · Đơn 6 trước đơn 4 · order
Hình: Phát lại đầu buổi ba. Đơn 4 ở quyển 1, đơn 6 ở quyển 2. Đơn 6 chuyển xanh trước.
Màn hình đã đủ đơn. Nhưng nhờ nó đủ, chị quản lý lại phát hiện thêm một chuyện: có người gọi sau mà được ăn trước.
Chị nói đúng. Trong buổi có ba quyển, đơn sáu nấu xong trước đơn bốn. Ở hai buổi một quyển kia thì không có chuyện đó, ai gọi trước là được nấu trước, từ đầu tới cuối.
Bạn mở sổ ra dò. Đơn bốn nằm ở quyển một, sau đơn một và đơn ba. Đơn sáu nằm ở quyển hai, ngay sau đơn hai. Hai quyển, hai bếp, mỗi người cắm cúi làm phần của mình, chẳng ai ngó sang xem bên kia tới đâu.
Trong từng quyển thì vẫn nghiêm chỉnh, dòng trên làm trước, dòng dưới làm sau. Còn giữa hai quyển thì Kafka không hứa gì hết. Không còn một thứ tự chung cho cả buổi nữa.
Đây là cái giá của buổi trưa sáu giây. Muốn ba người làm cùng lúc, thì phải bỏ cái hàng dài duy nhất mà mọi người cùng đứng.

## 16 · huy-truoc-dat · Hủy trước khi đặt · cancel
Hình: Một đơn, ba thẻ "đặt", "thêm trứng", "hủy" rơi vào ba quyển. Bếp cầm thẻ "hủy" sáng lên trước.
Tô phở ra trước ổ bánh mì một chút thì chắc chẳng ai giận. Hai người khách không quen nhau, ai ăn trước cũng được.
Nhưng trong mấy buổi trưa này, mỗi đơn mới chỉ có đúng một dòng. Ngoài đời đâu gọn vậy. Khách đặt cơm tấm. Một lát sau nhắn, cho em thêm quả trứng. Rồi lại nhắn, thôi em hủy nhé, em có việc phải đi.
Bây giờ một đơn có ba dòng. Giả sử ba dòng ấy lạc vào ba quyển, về tay ba bếp. Bếp nhanh nhất cầm đúng dòng hủy, lật tìm mãi không thấy đơn nào để hủy, bỏ qua. Bếp chậm hơn thì vừa đọc tới dòng đặt món, và vui vẻ bắc chảo lên.
Khách đi rồi, đĩa cơm vẫn ra.
Nghĩ kỹ thì mình đâu cần cả buổi trưa xếp thành một hàng. Mình chỉ cần những dòng của cùng một đơn đi cùng nhau, theo đúng thứ tự.

## 17 · tra-loi-sep · Trả lời sếp · finale
Hình: Hai đồng hồ 12,9 và 6,1 cạnh nhau. Một quyển ba bếp, rồi ba quyển ba bếp. Cuối cùng ba thẻ của một đơn lơ lửng trên ba quyển.
Giờ thì bạn nhắn lại cho sếp được rồi.
Phần mềm không bị gì, anh ạ. Hôm đó mình thuê ba bếp mà chỉ có một quyển sổ, nên hai người không có gì để đọc. Em mở bộ sổ mới có ba quyển, mỗi bếp giữ một quyển, thế là ai cũng có việc và không ai nấu trùng của ai. Sau này anh muốn thuê thêm thì hỏi em số quyển trước đã.
Còn với người viết cái màn hình, bạn dặn thêm một câu: số dòng chỉ có nghĩa khi đi kèm tên sổ và số quyển, đừng lấy nó làm mã đơn.
Bạn muốn tận mắt thấy hai bếp ngồi không thì tự chạy lại được cả ba buổi trưa, hướng dẫn mình để ở phần mô tả.
Chỉ còn chuyện quả trứng với cái đơn bị hủy là chưa xong. Làm sao để mọi dòng của một đơn luôn rủ nhau vào chung một quyển? Manh mối thì bạn cầm trong tay rồi, chính là cái mã đơn mà bên gửi vẫn nhìn vào để chọn quyển. Chọn đúng thì êm, chọn sai thì có quyển dày cộp, có quyển trắng tinh. Bài sau mình kể tiếp.
