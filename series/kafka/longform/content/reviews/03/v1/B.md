# Hai khách bấm cùng lúc, sao một người phải đợi? Chọn key trong Kafka

Góc mở: hai khách lẻ đặt món cách nhau một cái chớp mắt, một người có đồ ăn ngay, người kia đợi gần nửa buổi trưa. Cả hai đều không dính gì tới công ty đang đặt trăm suất.

## 1 · hai-khach · Cùng lúc, khác số phận
Hình: Hai điện thoại cạnh nhau, đơn 171 và 172 bấm gần như cùng lúc. Đơn 172 xanh ngay, đồng hồ của đơn 171 vẫn chạy tới 2,9 giây.
Giờ trưa, chị Lan với anh Phú đứng cạnh nhau ngoài cửa quán, mỗi người cầm một cái điện thoại. Hai người không quen nhau, chỉ tình cờ bấm đặt món gần như cùng lúc. Chị Lan bấm trước, sớm hơn đúng hai phần trăm giây.
Món của anh Phú xong gần như tức thì, chờ chưa tới một phần mười giây.
Còn chị Lan thì đứng đợi. Đợi gần ba giây.
Nghe ba giây thì tưởng chẳng đáng gì. Nhưng đây là buổi trưa mình thu nhỏ lại để chạy thử, cả giờ trưa chỉ dài có sáu giây. Tức là chị Lan đứng đợi gần nửa buổi trưa, nhìn người bấm sau mình cầm đồ ăn đi về.
Chị vào quầy hỏi một câu rất nhẹ nhàng: em ơi, chị làm gì sai à?

## 2 · khong-ai-hong · Không có gì hỏng
Hình: Ba bếp sáng đèn, ba quyển ba màu. Đơn đổ vào 40 một giây, sức bếp 60 một giây.
Chị không làm gì sai cả. Chị đặt một suất, như bao nhiêu khách lẻ khác. Chị cũng chẳng quen ai trong cái công ty gần quán, chỗ mà trưa nào cũng đặt cả trăm suất.
Bạn là người viết phần mềm cho quán, nên câu hỏi đó về tay bạn.
Nhắc lại chút xíu cách quán chạy. Đơn đi qua Kafka, được ghi vào một bộ sổ chia ba quyển, và ba bếp mỗi người ôm một quyển mà làm. Mỗi đơn chỉ nằm trong một quyển, quyển ai người đó đọc, từ trên xuống dưới.
Trưa nay có hai trăm bốn mươi suất, tính ra mỗi giây bốn mươi người gọi. Ba bếp gộp lại làm được sáu mươi suất một giây. Dư sức.
Bạn xem từng bếp, không bếp nào tắt. Cũng không có dòng báo lỗi nào. Vậy gần ba giây của chị Lan đi đâu?

## 3 · quyen-dau · Quyển đầu phình ra
Hình: Phát lại buổi trưa với key là mã công ty. Quyển đầu dày lên, 55 dòng đợi, hai quyển kia mỏng dính. Thẻ 171 kẹt giữa quyển đầu.
Bạn mở sổ ra tìm hai cái đơn. Đơn của anh Phú nằm ở quyển cuối, gần như không có ai xếp trước. Đơn của chị Lan nằm ở quyển đầu, và quyển đầu thì dày cộp.
Cả buổi, quyển đầu nhận một trăm năm mươi hai suất. Hai quyển kia cộng lại chưa tới chín mươi. Lúc đông nhất, quyển đầu có năm mươi lăm suất nằm đợi, trong khi hai quyển kia chưa bao giờ quá sáu.
Bếp ôm quyển đầu làm gần như không kịp thở. Hai bếp bên cạnh thì rảnh hơn hai phần ba buổi, mà không đỡ được, vì quyển đó đang có người cầm.
Lật kỹ quyển đầu thì thấy chị Lan đang đứng giữa một đám người đi cùng nhau. Đủ một trăm suất của cái công ty kia, không sót suất nào, nằm hết ở đây.
Chị chỉ xui là bị xếp chung quyển với họ.

## 4 · ai-xep · Ai xếp chị vào đó?
Hình: Điện thoại nhìn key rồi thả thẻ vào quyển. Trăm thẻ cùng nhãn "công ty" đi chung một đường.
Người xếp là ứng dụng đặt món. Mỗi đơn gửi đi có kèm một mẩu thông tin gọi là key. Ứng dụng lấy key, tính ra một con số, rồi theo số đó mà chọn quyển. Key giống nhau thì luôn ra cùng một quyển.
Khách lẻ như chị Lan thì key là mã đơn, mỗi người mỗi mã, nên rải ra cả ba quyển. Còn công ty kia, bạn đã lấy mã công ty làm key. Trăm suất mang chung một key, thế là trăm suất vào chung một quyển.
Bạn đâu có làm ẩu. Công ty dặn từ đầu: suất nào đặt trước thì phải ra trước. Mà Kafka chỉ giữ thứ tự bên trong một quyển. Muốn cả trăm suất đúng thứ tự thì phải cho chúng đứng chung một hàng.
Họ được đúng thứ tự thật. Chỉ là suất chờ lâu nhất của họ cũng gần ba giây, và họ kéo theo cả người ngoài. Ba mươi tám khách lẻ phải đợi hơn một giây, chẳng ai biết vì sao.
Dân trong nghề gọi quyển đầu lúc này là một partition nóng. Cả hệ thống nhìn vào thì thong thả, chỉ một quyển là đang cháy.
Mà nếu tại cái key, thì bỏ quách key đi có được không?

## 5 · bo-key · Bỏ key cho đều?
Hình: Ô key trên thẻ bị xóa trắng. Một đơn tách thành ba thẻ: đặt, thêm, hủy. Bảng chung bên cạnh bếp.
Ý này nghe hợp lý lắm. Không có key thì ứng dụng khỏi phải tính, chắc nó sẽ chia lần lượt, quyển này một dòng, quyển kia một dòng, đều tăm tắp.
Trước khi đụng vào đơn của công ty, bạn thử trên một loại đơn khác của quán, là đơn đặt trước. Loại này khó tính hơn, vì mỗi đơn có tới ba dòng. Khách đặt cơm tấm. Chưa đầy nửa giây sau nhắn thêm quả trứng. Rồi khoảng một giây sau lúc đặt thì hủy, vì có việc phải đi.
Bếp đọc tới dòng nào thì cập nhật lên một tấm bảng chung, tới giờ mới nhìn bảng mà nấu. Đọc trúng dòng hủy của một đơn chưa có trên bảng thì bếp chịu, bỏ qua.
Để dễ chấm điểm, bạn cho cả hai trăm bốn mươi khách đều hủy. Nếu mọi thứ đúng, tới giờ nấu trên bảng không còn món nào, và không ai phải bắc chảo lên.

## 6 · mon-van-ra · Khách hủy, món vẫn ra
Hình: Bảng chung đáng lẽ trống, 39 ô vẫn sáng. Bếp bắc chảo.
Chạy xong, trên bảng còn ba mươi chín món.
Ba mươi chín người đã hủy, đã đi về, mà bếp vẫn nấu cho họ. Bạn chạy lại lượt nữa thì còn hai mươi sáu. Con số mỗi lần mỗi khác, nhưng lần nào cũng có.
Phản xạ đầu tiên là nghĩ Kafka làm rơi mất dòng hủy. Bạn đếm lại sổ. Đủ bảy trăm hai mươi dòng, dòng nào cũng được đọc đúng một lần, không thiếu, không trùng. Nhật ký của cả ba bếp sạch bong, chẳng ai kêu ca gì.
Dòng hủy có tới bếp, chỉ là tới sớm quá, khi chưa có gì để hủy.
Khoan đã, khách hủy sau khi đặt cả giây đồng hồ. Làm sao dòng bấm sau lại được đọc trước?

## 7 · don-38 · Đơn 38 vắt ngang
Hình: Phát lại đơn 38. Dòng đặt ở quyển đầu dòng 93, dòng hủy ở quyển giữa dòng 2. Dải dòng đổ liền vào quyển đầu rồi mới rẽ sang quyển giữa.
Lấy đơn ba mươi tám ra soi. Dòng đặt nằm ở quyển đầu, dòng số chín mươi ba. Dòng hủy nằm ở quyển giữa, dòng số hai.
Số hai, tức là quyển giữa lúc đó gần như mới tinh, trong khi quyển đầu đã dài cả trăm dòng. Vậy là ứng dụng có chia lần lượt đâu.
Đúng là nó không chia từng dòng. Gửi lẻ tẻ thì tốn công đi lại, nên khi không có key, bên gửi cứ dồn hết vào một quyển cho đầy một chuyến, rồi mới đổi sang quyển khác. Đầy hay chưa thì tính theo dung lượng. Dòng của quán ngắn ngủn, nên hơn trăm dòng mới đầy chuyến đầu.
Trong lúc dồn như vậy, chỉ một bếp có việc, hàng của nó dài ra. Đơn ba mươi tám đặt món đúng lúc hàng đang dài. Tới khi khách hủy thì ứng dụng vừa đổi sang quyển giữa, nơi có một bếp đang rảnh tay.
Bếp rảnh đọc dòng hủy, tìm không thấy đơn, bỏ qua. Hơn một giây sau, bếp kia mới đọc tới dòng đặt, và nghiêm chỉnh ghi lên bảng một đĩa cơm tấm.
Bạn bỏ key để khỏi ùn, rốt cuộc vẫn ùn, có người chờ hơn bảy giây, mà lại còn sai.

## 8 · loi-tron · Cái lỗi biết trốn
Hình: Ba máy gửi cùng lúc. Lưới 240 ô: 180 ô viền vàng vì lạc quyển, chỉ 82 ô chuyển đỏ.
Đấy là khi ứng dụng đặt món chạy trên một máy. Quán đông thì phải chạy nhiều máy, và mỗi máy tự dồn chuyến của riêng mình, chẳng hỏi ai.
Bạn thử với ba máy. Lượt đầu có một trăm tám mươi đơn bị lạc, dòng nằm quyển này, dòng nằm quyển kia, tức là ba phần tư số khách. Vậy mà chỉ có tám mươi hai đơn bị làm sai thứ tự.
Còn lại gần trăm đơn, dòng cũng nằm tứ tung, mà kết quả vẫn đúng. Chúng gặp may. Lạc quyển thôi thì chưa sai, phải thêm chuyện quyển này đang ứ còn quyển kia thì vắng, dòng sau mới vượt được dòng trước.
Mình thấy chỗ này mới đáng sợ. Trong bài thử, khách nhắn dồn dập nên lỗi lộ ra ngay. Ngoài đời, khách đặt xong vài phút sau mới hủy, bếp thì không ứ, có khi cả tháng chẳng ai thấy gì. Rồi đúng một trưa đông khách, đĩa cơm của người đã hủy được bưng ra, và bạn thử lại trên máy mình thì không cách nào gặp lại lỗi.
Muốn hết hẳn thì không thể trông vào may mắn. Ba dòng đó phải được buộc vào nhau.

## 9 · buoc-lai · Ba dòng, một mã
Hình: Ba thẻ đặt, thêm, hủy cùng mang mã đơn, rơi nối nhau vào một quyển. Bảng chung trống trơn.
Và cái dây để buộc chính là key. Gắn mã đơn vào cả ba dòng. Cùng mã thì cùng quyển, cùng quyển thì cùng một bếp đọc, dòng trên trước, dòng dưới sau.
Vẫn ba máy gửi, vẫn từng ấy khách. Chạy hai lượt, cả hai lượt bảng đều trống. Không đơn nào lạc, không món nào ra nhầm.
Có thể bạn sẽ nghĩ, sao không dạy cho cái bảng khôn hơn, gặp dòng hủy tới sớm thì giữ lại chờ dòng đặt. Cũng là một cách, mình chưa thử. Nhưng làm vậy thì bên nào đọc sổ cũng phải tự lo chuyện đó. Còn gắn key thì chỉ cần làm một lần, ở bên gửi.
Ba quyển vẫn không đều nhau, có bếp làm nhiều hơn hẳn. Nhưng khách chờ lâu nhất cũng chỉ hơn một giây, trong khi buổi bỏ key với một máy gửi là hơn bảy.
Tới đây mình mới hiểu key để làm gì. Trước đó mình cứ nghĩ nó là một cái mã cho có, hoặc là thứ để chia việc cho đều. Thật ra nó là một lời dặn: mấy dòng này là người một nhà, đừng tách chúng ra.
Vậy với công ty kia, bạn đã dặn rằng cả trăm suất là người một nhà. Có đúng vậy không?

## 10 · ma-don · Thử tách trăm suất
Hình: Trăm suất đổi nhãn sang mã đơn, tản ra ba quyển. Đồng hồ của đơn 171 dừng sớm. Rồi vài thẻ công ty vượt lên trước thẻ khác.
Mỗi suất của công ty chỉ có đúng một dòng, đâu có thêm hay hủy gì. Nên bạn thử đổi key của họ sang mã đơn, coi mỗi suất như một khách lẻ.
Hết ùn ngay. Trăm suất tản ra ba quyển, và cả buổi không một khách lẻ nào phải chờ quá ba phần mười giây. Chị Lan được ăn đúng bữa. Bếp cũng xong sớm hơn, hơn sáu giây là dọn dẹp, trong khi hôm trước phải hơn tám giây rưỡi.
Bạn định bụng báo tin vui thì điện thoại reo. Bên công ty gọi.
Họ bảo có người đặt sau mà cơm ra trước. Bạn dò lại, đúng là vậy, trong một trăm suất có hai mươi chín suất bị người đặt sau vượt mặt. Chạy lại lượt nữa thì là hai mươi hai. Chẳng bếp nào làm sai, chỉ là quyển này vắng hơn quyển kia nên xong sớm hơn.
Để chung một quyển thì chị Lan khổ. Tách ra thì công ty phàn nàn. Bên nào cũng có lý.

## 11 · hoi-lai · Hỏi lại cho kỹ
Hình: Tòa nhà năm tầng. Trăm suất xếp thành năm xe đẩy, mỗi xe lên một tầng.
Lúc này rất dễ sa vào chuyện chỉnh máy, thuê thêm bếp, thêm đủ thứ. Bạn thì làm một việc đơn giản hơn, hỏi lại họ: sao suất đặt trước lại phải ra trước?
Người bên kia ngẫm nghĩ rồi kể. Công ty có năm tầng. Cơm xong thì được mang lên theo từng tầng. Người cùng tầng ngồi ăn với nhau, ai đặt trước mà thấy người bàn bên có cơm trước là cằn nhằn ngay.
Thế tầng hai với tầng năm thì sao, có ai so không?
Không, tầng nào biết tầng đó thôi.
Bạn lật lại hai mươi chín suất bị vượt hồi nãy, dò xem ai vượt ai. Phần lớn là người tầng này vượt người tầng kia, chẳng ai hay biết. Chỉ có chín suất bị chính người cùng tầng vượt lên, và mấy cú điện thoại phàn nàn là từ chín suất đó mà ra.
Vậy là cái yêu cầu ban đầu nói rộng hơn cái họ thật sự cần. Họ nói cả công ty phải theo thứ tự. Chuyện khiến người ta cằn nhằn thì chỉ xảy ra trong một tầng. Trăm suất ấy không phải một nhà, mà là năm nhà ở chung một địa chỉ.

## 12 · theo-tang · Mỗi tầng một key
Hình: Phát lại buổi trưa với key công ty và tầng. Tầng 1, 2, 5 vào quyển giữa; tầng 3, 4 vào quyển cuối. Hàng chờ thấp.
Nên key mới là mã công ty ghép với số tầng. Người tầng ba thì chung key với người tầng ba, chẳng dính gì tới tầng tư.
Chạy lại buổi trưa. Trong từng tầng, không suất nào bị vượt, cả hai lượt đều vậy. Khách lẻ chờ lâu nhất là nửa giây. Không còn ai như chị Lan nữa.
Nếu đem cả công ty ra so thì vẫn có bốn mươi bốn suất bị người tầng khác vượt lên. Nhưng họ đã nói rồi, chuyện đó không ai để ý. Lỡ họ có để ý thì cách này không dùng được, và bạn phải quay lại chỗ đánh đổi hồi nãy.
Mở sổ ra thì thấy năm tầng chia cũng chẳng đẹp. Ba tầng rơi vào quyển giữa, hai tầng vào quyển cuối, quyển đầu không có tầng nào. Key không biết nhìn xem quyển nào đang vắng. May là chừng đó đã đủ để không quyển nào ngập.
Cũng xin nói thêm, buổi này chỉ có một máy gửi. Nhiều máy cùng gửi cho một tầng thì Kafka giữ thứ tự ghi vào sổ, chưa chắc đã đúng thứ tự người ta bấm.

## 13 · nhom-nho-nhat · Nhóm nhỏ nhất còn đủ
Hình: Ba vòng tròn lồng nhau: công ty, tầng, đơn. Vòng sáng dừng ở tầng.
Nhìn lại thì bạn đã thử ba cỡ. Cả công ty một key thì đúng thứ tự mà ùn. Mỗi suất một key thì hết ùn mà lộn xộn. Theo tầng thì vừa khít.
Nên khi phải chọn key, mình không hỏi nên lấy cột nào trong bảng dữ liệu nữa. Mình hỏi: những việc nào mà làm ngược là có người chịu thiệt? Gom đúng những việc đó lại, lấy nhóm nhỏ nhất còn đủ, rồi dừng.
Với đơn đặt trước, làm ngược dòng đặt và dòng hủy là mất toi đĩa cơm, nên nhóm là một đơn. Với công ty, nhóm là một tầng. Hai khách lẻ xa lạ thì chẳng có gì phải chờ nhau, để họ tách ra.
Chọn xong thì nghĩ thêm một bước, cái key đó có đổi giữa chừng không. Giả sử có người đặt cơm ở tầng hai, lát sau chuyển lên tầng bốn rồi mới nhắn hủy. Key đổi theo, dòng hủy có thể sang quyển khác, và bạn gặp lại đúng đĩa cơm hồi nãy.
Gom to hơn mức cần thiết thì đúng vẫn đúng. Có điều sẽ có người như chị Lan trả giá thay, và người đó không biết đường nào mà kêu.
Sếp nghe xong thì gật gù, nhưng vẫn muốn cho chắc. Quán ngày càng đông, hay là mình thêm luôn một quyển nữa, ngay bây giờ?

## 14 · them-quyen · Thêm quyển giữa trưa
Hình: Đơn đổ vào gấp đôi, ba quyển dày lên. Quyển thứ tư mở ra giữa chừng, bếp thứ tư đứng chờ.
Thêm quyển trong Kafka nhanh lắm, đang chạy vẫn thêm được, chẳng phải tắt gì. Bạn thử đúng cảnh sếp lo. Vẫn đơn đặt trước ba dòng, key là mã đơn đàng hoàng, nhưng khách bấm nhanh gấp đôi, ba bếp làm không xuể. Bếp thứ tư đứng sẵn, chưa có sổ. Tới giữa buổi, bạn thêm quyển thứ tư.
Bếp mới không được việc ngay. Phải năm sáu giây sau nó mới được cầm sổ, và trong lúc chia lại, có bếp làm xong phần mình rồi vẫn phải đứng đợi.
Chuyện đó còn chịu được. Bạn nhìn lên tấm bảng, và thấy tám món.
Lại tám người đã hủy mà cơm vẫn ra. Chạy lại lượt nữa, vẫn tám. Lần này key có đủ, không ai quên gì cả. Lượt để yên ba quyển thì bảng trống trơn, nên chỉ có thể là tại cái quyển vừa thêm.

## 15 · don-151 · Đơn 151 đổi nhà
Hình: Phát lại đơn 151. Dòng đặt chờ ở quyển thứ ba dòng 161. Phép tính đổi từ chia 3 sang chia 4, dòng hủy rẽ sang quyển thứ hai và được đọc trước.
Đơn một trăm năm mươi mốt dính lỗi ở cả hai lượt chạy. Dòng đặt với dòng thêm trứng nằm ở quyển thứ ba, đang xếp hàng dài. Dòng hủy thì nằm ở quyển thứ hai. Cả hai đều là quyển cũ, chẳng liên quan gì tới quyển mới mở.
Lý do nằm ở phép tính chọn quyển. Nó lấy key rồi chia theo số quyển. Ba quyển thì ra một kiểu, bốn quyển thì ra kiểu khác. Hai trăm bốn mươi mã đơn thì một trăm tám mươi mã đổi chỗ, mà phần lớn là nhảy qua nhảy lại giữa mấy quyển cũ với nhau.
Còn những dòng đã ghi thì Kafka không dời đi. Dòng đặt của đơn một trăm năm mươi mốt vẫn nằm nguyên trong cái hàng dài. Vậy là một đơn bị cắt làm đôi ngay giữa chừng, dòng hủy sang hàng ngắn hơn, và được làm trước dòng đặt khoảng hai giây.
Cùng key thì cùng quyển, câu đó vẫn đúng. Nhưng nó có một vế nhỏ hay bị quên: miễn là số quyển đừng đổi.

## 16 · don-so-cu · Dọn sổ cũ trước đã
Hình: Cửa quán treo biển tạm nghỉ, ba quyển cạn dần về 0, quyển thứ tư mở ra, cửa mở lại. Đồng hồ nghỉ: 5,6 giây.
Bạn thử thêm một cách cẩn thận hơn. Tạm ngừng nhận đơn, để các bếp làm hết sạch sổ cũ, rồi mới thêm quyển. Đợi mọi bên đều thấy đủ bốn quyển thì mở cửa lại.
Lần này bảng trống. Vẫn có những đơn nằm vắt ở hai quyển, nhưng dòng cũ đã làm xong hết trước khi dòng mới được ghi, nên chẳng còn gì để vượt.
Cái giá là khách không đặt được món trong hơn năm giây rưỡi. Mà đó là mình đã chỉnh cho các bên cứ hai giây hỏi lại số quyển một lần. Để mặc định thì Kafka tới năm phút mới hỏi lại, mình chưa thử, nhưng chắc phải tính cho kỹ.
Buổi này khách chỉ gọi món trong chừng chín giây. Đóng cửa mất hơn năm giây thì sếp nào chịu nổi.
Thành ra dễ nhất là đừng để rơi vào cảnh đó. Lúc mở bộ sổ mới, nghĩ xem vài năm nữa đông nhất thì cần mấy bếp, rồi mở dư ra một chút ngay từ đầu. Khi sổ còn trắng thì mở bao nhiêu quyển cũng chưa làm đứt đơn của ai.

## 17 · tra-loi-chi-lan · Trả lời chị Lan
Hình: Quay lại hai điện thoại, đơn 171 và 172 cùng xanh. Cuối cùng ứng dụng thống kê mới toanh mở lại trang đầu của ba quyển.
Xế chiều, chị Lan ghé lại quầy, vẫn câu hỏi hồi trưa. Lần này bạn trả lời được.
Chị không làm gì sai đâu. Tại em gom một trăm suất của người ta thành một cục, mà chị lại đứng ngay sau cái cục đó. Em tách ra theo từng tầng rồi, mai chị đặt lại thử nhé.
Chị cười, bảo vậy mà chị cứ tưởng tại cái điện thoại. Nếu bạn muốn tận mắt thấy chị bị kẹt, thì cả mấy buổi trưa này đều chạy lại được, hướng dẫn mình để ở phần mô tả.
Bạn vừa ngồi xuống thì sếp nhắn. Hôm nay có bao nhiêu khách phải đợi như chị ấy, em đếm giúp anh từ đầu buổi được không?
Đơn vẫn còn nguyên trong sổ, nên chỉ cần viết một ứng dụng mới, cho nó đọc lại từ trang đầu. Nhưng ba quyển đó các bếp đang cầm, đang nấu dở. Lật lại chuyện cũ ngay lúc này thì có ai bị nấu lại lần nữa không, và nếu một mình nó đọc không kịp, gọi thêm người vào giúp thì chia nhau thế nào? Bài sau mình kể tiếp.
