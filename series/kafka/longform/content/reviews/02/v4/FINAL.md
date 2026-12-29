# Thuê thêm hai bếp, sao giờ trưa vẫn chậm? Bên trong một topic Kafka

Góc mở: từ bản A. Chủ quán trả thêm hai suất lương mà giờ trưa vẫn xong chậm y như cũ, vì hai bếp mới ngồi không cả buổi.

## 1 · hai-suat-luong · Thêm hai bếp, vẫn chậm · hire
Hình: Hàng khách dài, một bếp. Hai bếp mới bước vào, đèn sáng, tay không. Sếp nhắn tin cho bạn.
Sếp bạn vừa thuê thêm hai bếp. Lý do thì ai cũng hiểu, trưa nào quán cũng đông, một bếp nấu không xuể, khách ngồi đợi dài cổ.
Sếp nhẩm tính, giờ trưa chắc nhanh gấp ba, chậm lắm cũng phải gấp đôi.
Hết buổi đầu tiên có ba bếp, sếp mở đồng hồ ra xem. Món cuối cùng vẫn xong đúng cái giờ của hôm trước, chẳng sớm hơn được chút nào.
Sếp đi vòng ra sau bếp hỏi chuyện, mới biết hai người mới ngồi không cả buổi, chưa nấu lấy một tô. Mà cũng chẳng ai lười. Họ đứng sẵn ở đó từ trước giờ trưa, dao thớt bày ra đủ cả.
Tối đó sếp nhắn cho bạn một câu: em xem lại giúp anh, phần mềm của em có bị gì không?

## 2 · mot-bep · Một bếp, 240 đơn · noon mot-bep
Hình: Phát lại buổi một. Đơn đổ vào sổ nhanh gấp đôi bếp nấu, hàng chờ dài tới 132.
Quán này nhận đơn bằng Kafka. Khách bấm đặt món, ứng dụng ghi đơn vào một cuốn sổ chung, cứ thêm vào cuối. Bếp tự mở sổ ra đọc, làm tới đâu thì dời dải đánh dấu tới đó.
Mình dựng lại buổi trưa của quán, thu nhỏ rồi cho chạy thật. Hai trăm bốn mươi đơn dồn trong sáu giây, tức là mỗi giây có bốn mươi người gọi món. Còn một bếp thì nhanh nhất cũng chỉ được hai mươi đơn một giây.
Khách gọi nhanh gấp đôi bếp nấu, nên hàng chờ dài ra từng giây. Lúc đông nhất có một trăm ba mươi hai đơn nằm đợi.
Khách thôi gọi từ giây thứ sáu, còn bếp thì cặm cụi mãi tới gần giây mười ba mới xong. Người gọi cuối cùng phải chờ hơn bảy giây. Mà cả giờ trưa ở đây chỉ có sáu giây, tức là người đó chờ lâu hơn cả một buổi trưa.
Mấy con số này mình chỉ dùng để so buổi này với buổi kia, đừng lấy nó mà chấm Kafka nhanh hay chậm.

## 3 · ba-bep · Ba bếp, 240 đơn · noon ba-bep-mot-quyen
Hình: Phát lại buổi hai. Một quyển, ba bếp sáng đèn. Một bếp đếm lên 240, hai bếp kia đứng yên ở số 0.
Giờ tới buổi có ba bếp. Ba bếp là ba bản của cùng một phần mềm, bật sẵn trước khi đơn đầu tiên tới. Khách vẫn thế, vẫn hai trăm bốn mươi đơn trong sáu giây.
Nhẩm thử nhé. Mỗi bếp hai mươi đơn một giây, ba bếp là sáu mươi, mà khách chỉ gọi có bốn mươi. Dư sức.
Chạy xong, mình nhìn đồng hồ. Mười hai phẩy chín giây, y như buổi trước. Hàng chờ vẫn dài tới một trăm ba mươi đơn, người cuối cùng vẫn chờ gần bảy giây.
Nhìn vào từng bếp thì rõ ngay. Một bếp làm cả hai trăm bốn mươi đơn. Hai bếp kia không có lấy một đơn.
Mà cả ba đều đang chạy, chẳng có vẻ gì là hỏng. Nếu quán này là hệ thống của bạn, thì bạn đang trả tiền cho hai cái máy chỉ để chúng đứng nhìn.

## 4 · moi-bep-mot-ten · Cho mỗi bếp một tên? · names3
Hình: Ba bếp ba tên khác nhau, cùng đọc một dòng. Một thẻ đơn, ba tô phở bưng ra.
Bạn ngồi nghĩ cách bắt hai bếp kia làm việc. Cách đầu tiên dễ nảy ra lắm. Bên nào tới đọc sổ cũng phải xưng một cái tên, gọi là consumer group, và mỗi tên có một dải đánh dấu riêng. Ba bếp của mình đang xưng chung một tên.
Vậy thì đặt cho họ ba cái tên khác nhau. Ai cũng có dải riêng, ai cũng đọc được sổ.
Đúng là không còn ai ngồi không nữa. Nhưng giả sử dòng đầu tiên là một tô phở bò cho bàn bảy. Bếp thứ nhất đọc, đem đi nấu. Bếp thứ hai cũng đọc dòng đó, cũng đem đi nấu. Bếp thứ ba y như vậy. Khách bàn bảy gọi một tô, quán bưng ra ba tô.
Khác tên nghĩa là khác việc. Bếp với bên thống kê thì nên khác tên, vì mỗi bên cần đọc trọn cuốn sổ. Còn ba bếp là một đội, chia nhau một việc, thì phải chung một tên.
Mà chung tên thì hai người lại ngồi không. Bạn quay về đúng chỗ cũ.

## 5 · mot-dai-danh-dau · Kẹp dấu vào đâu? · bookmark
Hình: Một quyển, một dải đánh dấu. Dòng 11 xanh, dòng 10 còn đang nấu, dải đánh dấu lúng túng ở giữa.
Hay là vẫn chung một tên, rồi phát cho mỗi bếp một dòng, lần lượt xoay vòng? Kafka bản mới có một kiểu nhóm làm gần như thế, để dịp khác mình kể. Còn với consumer group, kiểu hầu hết mọi người đang dùng, thì vướng ngay một chỗ. Ba người chung một cuốn sổ, và chung đúng một dải đánh dấu.
Bếp thứ nhất lấy dòng mười, trúng nồi bún phải hầm lâu. Bếp thứ hai lấy dòng mười một, trúng ổ bánh mì, làm loáng cái là xong. Giờ dải đánh dấu kẹp vào đâu?
Kẹp sau dòng mười một thì coi như dòng mười đã xong, trong khi nồi bún còn đang sôi. Để yên trước dòng mười thì lát nữa có ai nhìn vào, lại tưởng ổ bánh mì chưa ai làm.
Một dải đánh dấu chỉ nói được một câu: mọi dòng phía trên chỗ này đều xong rồi. Mà muốn câu đó luôn đúng, cách gọn nhất là để một người đọc lần lượt, từ trên xuống.
Nên consumer group chia việc rất dứt khoát. Trong cùng một nhóm, mỗi quyển sổ chỉ giao cho một người.
Quán có một quyển, thuê ba bếp, vậy là một người có việc và hai người đợi. Quán thừa bếp mà thiếu sổ.

## 6 · chia-ba-quyen · Một topic, ba quyển · split
Hình: Bìa "đơn trưa" mở ra thành ba quyển mỏng, mỗi quyển về tay một bếp. Chữ topic, partition hiện khi được gọi tên.
Thiếu sổ thì thêm sổ. Bạn mua ba quyển mỏng, ngoài bìa đều ghi đơn trưa. Đơn tới thì ghi vào một trong ba quyển, mỗi bếp ôm một quyển mà làm.
Kafka làm đúng như vậy. Cái tên đơn trưa gọi là topic. Bài trước mình kể topic như thể nó là một cuốn sổ, thật ra nó là tên của cả bộ. Bên trong có một hay nhiều quyển, và mỗi quyển gọi là một partition.
Hai buổi trưa vừa rồi, mỗi bộ chỉ có đúng một quyển, nên gọi là sổ hay là quyển cũng chẳng khác gì nhau.
Vậy ba bếp làm sao để không cùng nấu một tô phở? Mỗi dòng chỉ được ghi vào một quyển, và một quyển chỉ có một bếp trong nhóm cầm. Mỗi quyển lại có dải đánh dấu riêng, nên chuyện kẹp dấu vào đâu hồi nãy cũng hết.
Tất nhiên đó là khi các bếp đều chạy bình thường. Đang nấu dở mà có bếp lăn ra tắt thì lại là chuyện khác, mình để dành cho một bài riêng.

## 7 · buoi-ba · Buổi trưa có ba quyển · noon ba-bep-ba-quyen
Hình: Phát lại buổi ba. Đơn rẽ vào ba quyển, ba bếp cùng nấu, hàng chờ thấp lè tè, đồng hồ dừng ở 6,1.
Mình thử giúp bạn buổi thứ ba, với một bộ sổ mới chia sẵn ba quyển. Khách vẫn gọi y như cũ, bếp vẫn ba người đó. Chỉ khác là giờ có ba quyển.
Vừa mở hàng được mấy đơn là quyển nào cũng có chữ, và cả ba bếp cùng đỏ lửa.
Hàng chờ gần như không có. Lúc đông nhất cũng chỉ có bảy đơn nằm đợi, trong khi buổi trước là một trăm ba mươi.
Sáu phẩy một giây là nấu xong hết. Khách vừa ngừng gọi thì bếp cũng vừa rảnh tay. Người chờ lâu nhất buổi này cũng chờ chưa tới ba phần mười giây.
Đếm lại cho chắc: đủ hai trăm bốn mươi đơn, không đơn nào bị nấu hai lần. Mình chạy cả ba buổi thêm một lượt nữa, kết quả gần như y hệt. Bạn muốn tận mắt thấy hai bếp ngồi không thì cũng chạy lại được, hướng dẫn mình để ở phần mô tả.
Lần sau bạn bật thêm máy mà hàng chờ không ngắn lại, thì đếm số quyển trước đã.

## 8 · chia-khong-deu · Ai chọn quyển? · share
Hình: Điện thoại nhìn mã đơn rồi thả thẻ vào từng quyển. Ba cột 86, 59, 95 mọc lên.
Sếp nhìn bảng chia việc thì lại nhíu mày. Bếp cầm quyển đầu làm tám mươi sáu đơn. Bếp cầm quyển giữa chỉ có năm mươi chín. Bếp cầm quyển cuối những chín mươi lăm. Sao người này làm hơn gấp rưỡi người kia?
Chuyện này không phải do ai nhanh tay hay chậm tay. Đơn vào quyển nào đã được quyết từ lúc ghi. Người quyết là ứng dụng đặt món, tức là bên gửi. Nó lấy mã đơn, tính ra một con số, rồi theo con số đó mà chọn quyển. Cùng một mã, cùng ba quyển, thì tính bao nhiêu lần cũng ra đúng quyển đó.
Cách tính này không hề nhìn xem quyển nào đang dày, quyển nào đang mỏng.
Bạn có thể nghĩ bếp nhàn nên sang làm đỡ cho bếp bận. Nhưng quyển kia đang có người cầm, bếp nhàn không với tay sang được.
Hôm nay thì chưa sao, bếp bận nhất vẫn làm kịp. Hôm nào có một quyển nhận quá sức một bếp, thì khách trong quyển đó phải chờ, dù hai bếp bên cạnh đang rảnh.

## 9 · bep-thu-tu · Thuê bếp thứ tư? · fourth
Hình: Ba quyển đã có chủ, bếp thứ tư đứng ngoài, đèn sáng mà không có sổ. Sau đó ứng dụng thống kê đọc cả ba quyển.
Thấy kết quả đẹp, sếp hào hứng lắm: vậy tuần sau anh thuê thêm bếp thứ tư nhé?
Giờ thì bạn trả lời được ngay. Có ba quyển, ba người đã cầm cả ba. Người thứ tư tới sẽ ngồi đúng cái ghế mà hai người kia từng ngồi. Với kiểu nhóm này, có bao nhiêu quyển thì nhiều nhất bấy nhiêu người có việc.
Chiều ngược lại thì thoải mái. Hôm nào vắng, bạn cho nghỉ bớt, một bếp cầm cả ba quyển vẫn được, chỉ là bận hơn.
Còn bên thống kê thì sao? Họ xưng tên khác, là một nhóm khác, nên vẫn đọc đủ cả ba quyển như thường, không tranh sổ của bếp.
Thành ra lúc mở một bộ sổ mới, bạn nên nghĩ luôn xem sau này đông nhất thì mấy người cùng làm việc này. Sau này thêm quyển vẫn được, nhưng số quyển đổi thì phép tính ra khác, cùng một mã đơn có thể rơi sang quyển khác.
Trong buổi trưa của mình, ba quyển nằm chung một máy. Ngoài đời, người ta còn rải chúng ra nhiều máy, để khỏi dồn hết vào một chỗ.
Sếp gật gù đi về. Bạn vừa định đóng máy thì điện thoại rung, lần này có người mất đơn.

## 10 · mat-don · Màn hình thiếu đơn · board
Hình: Màn hình theo dõi, lưới 240 ô. Sổ buổi ba: chỉ 95 ô sáng. Sổ buổi hai: sáng đủ.
Người gọi là chị quản lý. Quán có một màn hình treo ở quầy, nó cũng đọc sổ, rồi hiện lên từng đơn của buổi trưa. Chị bảo màn hình thiếu đơn, mà thiếu nhiều lắm.
Bạn mở lên xem. Buổi trưa có hai trăm bốn mươi đơn, màn hình hiện chín mươi lăm.
Bạn toát mồ hôi. Một trăm bốn mươi lăm đơn biến đi đâu? Bếp nấu đủ, khách ăn đủ, trong sổ cũng còn đủ cả. Còn màn hình thì không báo lỗi gì, cứ bình thản hiện chín mươi lăm đơn.
Bạn thử cho nó đọc lại sổ của buổi thứ hai, cái buổi ba bếp mà chỉ có một quyển. Hai trăm bốn mươi đơn, không thiếu một dòng.
Vẫn phần mềm ấy, chưa ai sửa chữ nào. Mà chín mươi lăm, con số này nghe quen quen.

## 11 · dong-muoi-lam · Ba dòng số 15 · row15
Hình: Bộ đếm đã đọc 240. Ba quyển mở cạnh nhau, dòng 15 cùng sáng: đơn 47, 50, 46. Cả ba rơi vào một ô, phở bò nằm trên cùng.
Chín mươi lăm là số đơn của bếp cuối, bếp giữ quyển dày nhất. Hay là màn hình chỉ đọc một quyển, bỏ sót hai quyển kia? Nghe hợp lý quá. Nhưng bạn đếm số dòng nó đã đọc, đủ hai trăm bốn mươi. Nó đọc đủ hết, rồi chỉ nhớ có chín mươi lăm.
Bạn lục lại phần mềm thì thấy hồi trước có người viết thế này. Mỗi dòng trong sổ có một con số, gọi là offset, bắt đầu từ số không rồi tăng dần. Chẳng số nào trùng số nào, tiện quá, vậy lấy luôn nó làm mã đơn.
Hồi sổ có một quyển thì chẳng ai thấy sai. Nhưng có ba quyển thì mỗi quyển tự đánh số của mình, quyển nào cũng bắt đầu lại từ số không. Giống ba tòa nhà trong một khu, tòa nào cũng có phòng mười lăm.
Lật dòng mười lăm ra coi. Ở quyển đầu, đó là ổ bánh mì của bàn ba mươi. Ở quyển giữa, đó là đĩa cơm tấm của bàn hai mươi mốt. Sang quyển cuối thì là tô phở bò của bàn hai mươi ba.
Màn hình chỉ có một ô cho số mười lăm, nên đơn đọc sau đè lên đơn đọc trước. Với nó, đó là đơn mười lăm vừa được cập nhật, chuyện bình thường, việc gì phải báo lỗi. Cuối cùng trong ô chỉ còn tô phở.
Phần lớn các số khác cũng bị đè như vậy. Quyển dày nhất có chín mươi lăm dòng, nên cả buổi chỉ có chín mươi lăm con số khác nhau, và màn hình còn đúng chín mươi lăm ô.

## 12 · dia-chi · Địa chỉ của một dòng · address
Hình: Địa chỉ ghép dần: tên sổ, quyển, dòng. Hai bộ "đơn trưa" và "thanh toán", cùng quyển 0 dòng 15, ra đơn 47 và đơn 62.
Bạn sửa màn hình, cho nó nhớ cả số quyển lẫn số dòng. Đọc lại lần nữa, đủ hai trăm bốn mươi đơn. Chị quản lý thở phào.
Nhưng như vậy đã đủ hẳn chưa? Trong bộ sổ đơn trưa thì đủ. Có điều quán đâu chỉ có một bộ sổ.
Khách đặt qua app thì trả tiền trước, và tiền nong được ghi vào một topic khác, cũng chia ba quyển. Bạn mở quyển đầu của cả hai bộ, cùng lật tới dòng mười lăm. Bên sổ đơn trưa, dòng đó là của đơn bốn mươi bảy, ổ bánh mì hồi nãy. Bên sổ thanh toán lại là tiền của đơn sáu mươi hai.
Nên muốn tìm đúng một dòng trong Kafka, bạn phải nói đủ: sổ nào, quyển mấy, dòng mấy. Dân trong nghề gọi là topic, partition, offset. Lần sau có ai nhắn xem giúp cái offset mười lăm, việc đầu tiên là hỏi lại: của topic nào, partition mấy?
Mà cái địa chỉ ấy chỉ cho biết dòng chữ nằm ở đâu thôi. Đơn thì đã có mã đơn riêng, do ứng dụng đặt món đặt ra. Mai mốt có chép đơn sang một cuốn sổ khác, chỗ nằm có thể đổi, chứ mã thì vẫn vậy.

## 13 · mot-dong · Một dòng có gì? · record
Hình: Mở thẳng tới quyển 1, dòng 15. Dòng đó phóng to thành thẻ, bốn phần sáng lên lần lượt: value, key, giờ, header.
Có đủ địa chỉ rồi thì tra sổ sướng lắm. Sổ đơn trưa, quyển giữa, dòng mười lăm. Kafka gọi quyển giữa là quyển số một, vì quyển cũng được đếm từ số không. Kafka mở thẳng tới dòng đó, khỏi phải lật từ đầu.
Mình soi kỹ dòng này một chút, vì trong đó có cái thứ quyết định đơn vào quyển nào. Kafka gọi nó là một record.
Phần dễ thấy nhất là nội dung: cơm tấm, bàn hai mươi mốt. Cái này gọi là value. Mình đọc thì mình hiểu, chứ Kafka thì không. Với nó, value chỉ là một chuỗi byte, như lá thư dán kín, nhận sao thì trao lại vậy. Ứng dụng đặt món có ghi nhầm thành bàn chín trăm thì Kafka vẫn nhận như thường.
Đứng cạnh nó là key. Ở đây key là mã đơn, đơn số năm mươi. Hồi nãy mình nói ứng dụng đặt món nhìn mã đơn để chọn quyển, chính là nhìn vào chỗ này.
Rồi tới giờ gửi, mặc định do máy bên gửi đóng vào lúc gửi đơn đi.
Cuối cùng là một mẩu giấy nhỏ dán bên ngoài, gọi là header. Mẩu này ghi rằng đơn đến từ app, khỏi phải viết chen vào nội dung đơn.

## 14 · sau-truoc-bon · Đơn 6 trước đơn 4 · order
Hình: Phát lại đầu buổi ba. Đơn 4 ở quyển 1, đơn 6 ở quyển 2. Đơn 6 chuyển xanh trước.
Màn hình đủ đơn rồi, chị quản lý ngồi dò từng dòng, và thấy thêm một chuyện lạ: có người gọi sau mà được ăn trước.
Chị nói đúng. Trong buổi có ba quyển, đơn số sáu nấu xong trước đơn số bốn, sát nút thôi. Ở hai buổi một quyển kia thì không có chuyện đó, ai gọi trước là được nấu trước, từ đầu tới cuối.
Bạn mở sổ ra dò. Đơn số bốn nằm ở quyển giữa, trước nó còn đơn số một với đơn số ba. Đơn số sáu nằm ở quyển cuối, trước nó chỉ có mỗi đơn số hai. Giống lúc đi siêu thị, hàng bên kia ngắn hơn thì người ta tính tiền xong trước bạn thôi.
Trong từng quyển thì vẫn nghiêm chỉnh, dòng trên làm trước, dòng dưới làm sau. Còn giữa hai quyển thì Kafka không hứa gì hết. Đem số dòng của quyển này so với quyển kia cũng chẳng biết được ai tới trước.
Nấu nhanh hơn thì phải trả giá ở chỗ này. Muốn ba người làm cùng lúc, thì phải bỏ cái hàng dài duy nhất mà mọi người cùng đứng.

## 15 · huy-truoc-dat · Hủy trước khi đặt · cancel
Hình: Một đơn, ba thẻ "đặt", "thêm trứng", "hủy" rơi vào ba quyển. Bếp cầm thẻ "hủy" đọc trước.
Ăn trước ăn sau một chút thì chắc chẳng ai giận.
Nhưng trong sổ đơn trưa của mình, đơn nào cũng chỉ có đúng một dòng. Ngoài đời đâu gọn vậy. Khách đặt cơm tấm. Một lát sau nhắn, cho em thêm quả trứng. Rồi lại nhắn, thôi em hủy nhé, em có việc phải đi.
Bây giờ một đơn có ba dòng. Nếu dòng nào cũng kèm mã đơn, thì cả ba vào chung một quyển, đọc đúng trước sau, chẳng có gì để kể.
Nhưng thử nghĩ hôm đó có người viết vội, quên không kèm mã, chỗ key để trống. Có khi ba dòng ấy vẫn nằm chung một quyển. Cũng có khi mỗi dòng lạc một nơi, về tay ba bếp. Bếp đang rảnh cầm đúng dòng hủy, lật tìm mãi không thấy đơn nào để hủy, bỏ qua. Bếp bận hơn thì lát sau mới đọc tới dòng đặt món, và vui vẻ bắc chảo lên.
Khách đi rồi, đĩa cơm vẫn ra.
Nghĩ kỹ thì mình đâu cần cả buổi trưa xếp thành một hàng. Mình chỉ cần những dòng của cùng một đơn đi cùng nhau, theo đúng thứ tự.

## 16 · tra-loi-sep · Trả lời sếp · answer
Hình: Hai đồng hồ 12,9 và 6,1 cạnh nhau. Một quyển ba bếp, rồi ba quyển ba bếp. Cuối cùng một chồng đơn đổ hết vào một quyển.
Giờ thì bạn nhắn lại cho sếp được rồi.
Phần mềm không bị gì đâu anh. Hôm đó mình thuê ba bếp mà chỉ có một quyển sổ, nên hai người không có gì để đọc. Em mở bộ sổ mới có ba quyển, mỗi bếp giữ một quyển, thế là ai cũng có việc và không ai nấu trùng của ai. Đổi lại, thỉnh thoảng có người gọi sau mà được ăn trước. Sau này anh muốn thuê thêm thì hỏi em số quyển trước đã.
Còn với người viết cái màn hình, bạn dặn thêm một câu: số dòng phải đi kèm tên sổ và số quyển, và đừng bao giờ lấy nó làm mã đơn.
Chỉ còn một chuyện làm mình lấn cấn. Chọn quyển theo mã đơn thì những dòng của một đơn đi cùng nhau. Nhưng có một công ty gần quán, trưa nào cũng đặt cả trăm suất, và họ đòi suất nào đặt trước phải ra trước. Bạn chọn quyển theo mã công ty thì được thứ tự, nhưng cả trăm suất ấy lại dồn hết vào tay một bếp.
Vậy nên lấy cái gì làm key? Bài sau mình kể tiếp.
