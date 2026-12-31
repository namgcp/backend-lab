# Sửa lỗi xong, sao lại tệ hơn? Đọc lại dữ liệu Kafka cho đúng cách

Góc mở: tối thứ Năm, điện thoại một khách rung mười bốn lần, báo cộng điểm cho những món ăn từ trưa. Lỗi điểm vừa được "sửa" bằng cách tua lại, và giờ còn sai nhiều hơn. Kể lại từ thứ Hai để thấy vì sao.

## 1 · muoi-bon-tin · Mười bốn tin nhắn
Hình: Mâm cơm tối, điện thoại cạnh chén rung liên tục. Thẻ món cơm tấm, bún chả, phở trượt vào, bộ đếm tin lên 14. Điểm: 29, bên cạnh số đúng 18.
Tối thứ Năm, chú Thịnh đang ngồi ăn cơm với vợ thì điện thoại rung. Quán cơm quen nhắn: đĩa cơm tấm của chú được cộng một điểm.
Chú gật gù, quán này tử tế ghê. Chưa kịp bỏ máy xuống thì nó rung tiếp. Tô bún chả, cộng một điểm. Tô phở bò, cộng một điểm. Rồi lại phở bò.
Toàn là món ăn từ hồi trưa. Chú làm tổ trưởng một tổ thợ, trưa nào cũng đặt cơm giùm anh em, nên chú nhớ rõ lắm. Mấy tô phở này, lúc trưa quán đã báo điểm rồi mà.
Điện thoại rung đúng mười bốn lần. Vợ chú ngó qua hỏi, ai nhắn gì mà dữ vậy ông?
Chú mở ứng dụng ra xem. Hôm nay chú đặt mười tám món, mỗi món một điểm. Vậy mà trên màn hình, điểm của hôm nay là hai mươi chín.
Chú gọi ra quán, giọng hiền khô: con ơi, tự nhiên chú giàu quá. Mà con cho cái điện thoại của chú nghỉ giùm chú với.

## 2 · vua-sua-xong · Vừa sửa xong mà
Hình: Màn hình của bạn. Cột điểm chú Thịnh: 15, vạch đúng 18, rồi vọt lên 29. Lịch tuần lật ngược từ thứ Năm về thứ Hai.
Người làm cái điện thoại đó rung là bạn. Khổ nỗi, bạn đâu có phá. Bạn vừa sửa lỗi xong.
Chiều nay bạn phát hiện chú Thịnh bị thiếu ba điểm. Đơn của chú vẫn còn nguyên trong Kafka, cuốn sổ chung mà quán ghi mọi đơn hàng. Vậy thì cho ứng dụng tích điểm tua lại, đọc lại đoạn sổ hồi trưa, cộng bù chỗ thiếu.
Trước khi sửa, chú thiếu ba điểm. Sửa xong, chú dư mười một.
Bạn vội tắt ứng dụng, nhưng muộn rồi, nó đã đọc lại xong từ đời nào. Mà đâu phải mình chú Thịnh. Mấy chục khách khác cũng vừa bị rung điện thoại y như vậy.
Điều làm bạn ức là ngay từ bài đầu, mình đã nói với bạn: Kafka đọc xong thì chữ vẫn còn đó, đếm sai thì đọc lại. Câu ấy đúng, có điều nó còn thiếu một khúc.
Cái khúc thiếu đó, cả tuần này bạn cứ đi ngang qua nó mà không để ý. Mình kể lại từ hôm thứ Hai, cái hôm bạn còn cẩn thận lắm.

## 3 · keo-dai-cua-bep · Kéo dải của bếp
Hình: Phát lại lượt chạy thật. Bếp đang sáng đèn, dải đánh dấu bị kéo mà không nhúc nhích. Bếp tắt đèn, dải trượt về đầu quyển. Đèn sáng lại, bộ đếm món chạy từ 0 lên 240.
Thứ Hai, chị quản lý nhờ bạn lật lại sổ những hôm trước, tìm xem còn bàn nào khách hủy rồi mà bếp vẫn nấu oan không. Bạn định viết một ứng dụng nhỏ để dò, rồi khựng lại. Bếp cũng đang đọc chính bộ sổ này. Lỡ mình kéo nhầm dải đánh dấu của bếp, thì cả quán nấu lại từ đầu tuần à?
Mình đem đúng chuyện đó ra thử, trên một cái quán thu nhỏ. Bếp vừa nấu xong hai trăm bốn mươi đơn, người vẫn đứng đó chờ đơn mới. Mình ra lệnh kéo dải của bếp về đầu sổ.
Kafka từ chối. Trong nhóm còn người đang làm, nó không cho dời.
Nghe cũng yên tâm được chút. Mình cho bếp nghỉ, tắt hết máy, rồi ra lại đúng cái lệnh ấy. Lần này Kafka nhận, chẳng hỏi thêm câu nào.
Mở cửa lại, bếp đỏ lửa liền. Chưa có khách nào gọi thêm món, mà bếp cặm cụi nấu lại đủ hai trăm bốn mươi đơn.
Vậy câu trả lời là có. Cả quán nấu lại thật, nếu bạn kéo dải lúc bếp đóng cửa. Mà mấy việc kiểu này, người ta lại hay để dành tới khuya, khi quán đã nghỉ, cho đỡ phiền ai.

## 4 · xung-ten-moi · Xưng một tên mới
Hình: Ba bếp đang nấu, dải đánh dấu của họ trôi đều. Một người khác bước vào, đeo bảng tên lạ, dải riêng màu khác chạy từ dòng đầu, qua 3.000 đơn cũ rồi đuổi kịp đơn mới.
Vậy muốn lật sổ cũ mà không đụng tới bếp thì làm sao?
Ai tới đọc sổ cũng phải xưng một cái tên nhóm, tên trong nghề là consumer group. Mỗi tên có dải đánh dấu của riêng nó. Nên bạn chẳng cần kéo dải của ai hết. Bạn xưng một cái tên chưa ai dùng, dặn thêm là đọc từ dòng đầu tiên.
Mình thử ngay lúc quán đang bận. Trong sổ có sẵn ba nghìn đơn cũ, bếp làm xong từ trước. Rồi khách gọi thêm bốn trăm tám mươi đơn nữa, ba bếp đang nấu thì ứng dụng mới bật lên, lật từ trang đầu.
Nó đọc hết đơn cũ, rồi đọc luôn đơn mới, không thiếu dòng nào. Còn bếp vẫn nấu đủ, mỗi đơn đúng một lần. Khách chờ lâu nhất chưa tới ba phần mười giây, ngang với một buổi y hệt mà không có ai lật sổ.
Bếp không hề hay biết. Tất nhiên đây mới là vài nghìn dòng. Lật lại một lượng thật lớn thì máy chủ Kafka cũng phải nặng gánh hơn, cái đó mình chưa thử.
Chiều thứ Hai, bạn đưa chị quản lý danh sách khách bị nấu oan. Chị gọi xin lỗi từng người, sếp tặng mỗi người ít điểm để đền. Khách vui ra mặt. Sếp thấy khách vui thì nảy ra ý mới.

## 5 · chep-file · Chép cho nhanh
Hình: Chồng sổ cũ, phần xa mờ dần rồi biến mất, chỉ còn bảy ngày gần nhất. Tờ cấu hình của bếp được photo thành hai, bảng tên "bếp" in luôn sang bản mới. Đèn xanh hết.
Thứ Ba, sếp bảo làm tích điểm luôn cho mọi khách. Mỗi đơn một điểm, có điểm thì nhắn tin báo. Đơn cũ trong sổ cũng tính, cho người ta bất ngờ.
Đơn cũ thì tính được tới đâu? Tới chỗ sổ còn giữ, mà quán để mặc định là bảy ngày. Chỗ này Kafka im lặng lắm. Mình thử dặn nó đọc từ tận tháng trước, nó đưa đúng phần còn giữ rồi thôi, không hề báo là thiếu. Bạn nói trước với sếp như vậy, sếp bảo một tuần cũng được.
Bạn ngồi viết cả buổi chiều. Tới phần kết nối với Kafka, anh đồng nghiệp ngồi cạnh bảo: chép file cấu hình của bếp qua cho nhanh, bếp chạy ngon cả năm nay rồi.
Hợp lý quá. Cũng máy chủ đó, cũng bộ sổ đó. Bạn chép nguyên file, thêm một dòng dặn đọc từ đầu.
Chập tối, bạn bật ứng dụng lên. Không một chữ đỏ. Điểm của khách bắt đầu nhảy, đơn nào ra đơn nấy.
Bạn gập máy đi về, trong bụng thấy hôm nay mình làm việc cũng được.

## 6 · mon-khong-ra · Món không bao giờ ra
Hình: Quán buổi tối, chú Thịnh ngồi trước bàn trống, bàn bên đang ăn. Thẻ đơn 247, 248, 249: chỉ 248 tới được bếp. Bếp đứng khoanh tay.
Bạn về tới nhà thì ngoài quán bắt đầu có tiếng càm ràm.
Tối đó chú Thịnh ghé ăn một mình, gọi tô bún chả. Chú đợi hoài không thấy. Bàn bên cạnh cũng vậy, gọi có ổ bánh mì, cái thứ bếp làm loáng cái là xong, mà cứ ngồi nhìn nhau. Trong khi có người vào sau thì đã ăn gần hết tô.
Chị quản lý vào bếp giục. Tối đó quán vắng, bếp chỉ có hai người. Cả hai ngơ ngác: bún chả nào chị? Tụi em nấu hết đơn rồi, đang rảnh tay đây nè.
Bếp nói thật. Đơn nào tới tay họ, họ nấu hết.
Chị dò từng đơn một. Đơn hai trăm bốn mươi bảy, ổ bánh mì, bếp không hề thấy. Đơn hai trăm bốn mươi tám thì bếp nấu bình thường. Tới hai trăm bốn mươi chín, tô bún chả của chú Thịnh, lại không thấy.
Khách đặt được hết. Trong sổ có đủ từng dòng. Máy nào cũng đang chạy, chẳng máy nào kêu ca gì. Vậy mà cứ như có ai đứng ngay cửa bếp, lâu lâu lại rút đi một tờ.

## 7 · nguoi-cung-doi · Người lạ mang tên bếp
Hình: Phát lại lượt chạy thật. Ba quyển trong tay hai bếp, người thứ ba đeo bảng tên "bếp" nhưng cầm máy tính bước vào, một quyển sang tay nó. Lưới 240 đơn tối, 62 ô không ai nấu.
Đúng là có người rút thật.
Chị gọi, bạn mở máy lên tìm. Đơn hai trăm bốn mươi chín nằm ngay trong ứng dụng tích điểm: bún chả, khách Thịnh, đã cộng một điểm. Chú được điểm cho tô bún mà chú chưa được ăn.
Lúc này bạn mới nhìn lại cái file chép từ bếp. Trong đó có cả tên nhóm. Tức là ứng dụng của bạn tới gặp Kafka rồi tự giới thiệu: tôi là bếp.
Kafka đâu thấy được nó cầm chảo hay cầm máy tính. Trùng tên, đọc cùng bộ sổ, vậy là người cùng đội. Mà cùng đội thì chia việc.
Trước đó hai bếp giữ ba quyển sổ, một người hai quyển, người kia một quyển. Giờ thêm người thứ ba, Kafka chia lại, mỗi người một quyển. Đơn nào rơi vào quyển của ứng dụng tích điểm thì nó cộng điểm, còn bếp không bao giờ nhìn thấy.
Cả tối có hai trăm bốn mươi đơn, sáu mươi hai đơn không ai nấu. Mình chạy lại lượt nữa thì còn mất nhiều hơn, tùy nó vớ trúng quyển nào.
Còn vì sao không ai báo lỗi? Với Kafka thì có gì sai đâu mà báo. Có người xin vào đội, nó chia việc cho, vậy thôi.

## 8 · khong-quay-lai · Bếp có nấu bù không?
Hình: Ứng dụng tích điểm tắt, quyển sổ về tay bếp. Dải đánh dấu nằm dưới cụm dòng bị lấy, bếp đọc tiếp xuống dưới. Rồi bảng tên "bếp" được thay bằng "tích điểm", dải mới chạy từ dòng đầu.
Bạn tắt ngay ứng dụng tích điểm. Quyển sổ kia về lại tay bếp, đơn mới vào là bếp nấu liền. Vậy còn sáu mươi hai đơn hồi nãy, chắc bếp sẽ lần lên nấu bù?
Mình ngồi canh thêm mười lăm giây, mà ở cái quán thu nhỏ này thì chừng đó là lâu lắm rồi. Bếp không quay lại.
Cả đội dùng chung một dải đánh dấu cho mỗi quyển. Ứng dụng tích điểm đọc tới đâu thì dời dải tới đó. Bếp cầm lại quyển, thấy mấy dòng kia nằm phía trên dải, tức là người trong đội làm rồi, mình làm tiếp ở dưới thôi. Tối đó chị quản lý phải ra từng bàn, xin lỗi rồi ghi lại món bằng tay.
Mà ứng dụng tích điểm cũng có được việc đâu. Bạn đã dặn nó đọc từ đầu, vậy mà đơn hồi trưa nó không thấy đơn nào.
Câu dặn đó chỉ dành cho cái tên chưa có dải đánh dấu. Tên của bếp thì có dải từ lâu rồi, nên nó cứ thế đọc tiếp từ chỗ bếp đang dừng.
Bạn sửa đúng một chỗ, đổi tên nhóm thành tích điểm. Bật lên lại, nó đọc đủ từ đơn đầu tiên. Chép file của nhau thì cứ chép, nhưng khác việc thì phải khác tên.

## 9 · ai-mat-so · Ai phải nhường sổ?
Hình: Phát lại lần 1. Tâm cầm quyển giữa, Hải quyển cuối, Dũng quyển đầu. Quý bước vào, ba quyển bay về giữa bàn rồi phát lại: Quý cầm quyển cuối, Hải tay không.
Sáng thứ Tư, sếp nghe kể lại, không la mà hỏi một câu làm bạn phải nghĩ. Bếp của anh đang cầm sổ, sao lại phải nhường cho đứa mới vào? Cuối tuần này anh gọi thêm bếp thứ tư, rồi ai mất sổ?
Có ba quyển mà bốn người thì chắc chắn một người tay không, chuyện đó mình biết rồi. Còn người nào thì ai cũng đoán là người tới sau cùng. Mình cũng đoán vậy.
Mình cho từng bếp vào một. Tâm, Hải, Dũng vào trước, mỗi người ôm một quyển, đang nấu ngon lành. Rồi Quý tới.
Kafka thu hết sổ lại, xếp lại cả đội rồi mới phát. Tâm với Dũng nhận về đúng quyển cũ của mình. Quý được phát quyển của Hải. Còn Hải đang nấu dở buổi thì đứng nhìn.
Mình thử mười lần, chín lần người mất sổ là một người cũ.
Nghe như Kafka thiên vị lính mới, nhưng không phải. Cách chia mặc định này xếp mọi người theo một cái mã, mà mã đó sinh ngẫu nhiên mỗi lần máy bật lên. Ai đứng cuối hàng thì hết phần. Nó không hề biết ai tới trước, ai tới sau.

## 10 · nguoi-du-phong · Hải để làm gì?
Hình: Phát lại lần 1, đoạn sau. Tâm cởi tạp dề ra về. Ba quyển gom lại rồi phát: Hải cầm quyển cuối, Quý chuyển sang quyển giữa, Dũng giữ quyển đầu.
Vậy trả lương cho Hải đứng nhìn thì có phí không?
Mình cho Tâm nghỉ ngang buổi. Chưa tới một giây sau, Hải đã có sổ trong tay. Hải là người dự phòng, có ai nghỉ là vào thay được liền.
Có điều Hải không cầm quyển của Tâm. Hải lấy lại quyển cũ, đang ở chỗ Quý, còn Quý thì chuyển sang quyển của Tâm. Một người ra về mà hai người đổi việc.
Suốt mấy lần đổi tay đó, không đơn nào rơi, cũng không đơn nào nấu hai lần, vì ai cũng làm xong món đang dở rồi mới buông sổ. Còn đang nấu mà lăn ra xỉu thì là chuyện khác, mình để dành bài sau nữa.
Nên khi viết phần mềm, bạn đừng đinh ninh quyển này là của máy này mãi mãi. Có người vào hay ra, cả đội có thể đổi chỗ. Kafka có một kiểu nhóm mới hơn, phải tự bật lên. Mình thử thì ai đang cầm sổ được để yên, chỉ quyển nào đổi chủ mới bị lấy.
Sếp gật đầu. Ứng dụng tích điểm giờ có tên riêng, chạy êm ru cả ngày thứ Tư. Bạn yên tâm quá, tới nỗi trưa thứ Năm, đang giờ khách, bạn cho lên luôn bản mới.

## 11 · quen-bun-cha · Quên mất bún chả
Hình: Bản cũ tắt, bản mới bật giữa buổi trưa. Thẻ đơn chạy qua, phở và cơm tấm được dấu cộng, bún chả đi qua trơn. Lưới khách: 52 ô chuyển vàng.
Bản mới sửa câu chữ trong tin nhắn cho dễ thương hơn, với dọn lại danh sách món được tích điểm. Bạn tắt bản cũ, bật bản mới, mất có mấy giây. Điểm vẫn cộng, tin vẫn gửi, không lỗi nào hiện ra.
Đầu giờ chiều có khách hỏi: chị ăn bún chả mà sao không thấy điểm em?
Bạn dò lại danh sách món. Phở có, cơm tấm có, bánh mì có. Bún chả thì lúc dọn dẹp, ai đó lỡ tay bỏ mất.
Mình dựng lại buổi trưa đó với khách giả, sáu trăm đơn, thay bản mới giữa chừng. Có một trăm lẻ tám đơn bún chả không được điểm nào. Năm mươi hai khách bị thiếu, gần hết khách của hôm ấy.
Trong đó có chú Thịnh, với ba phần bún chả. Nghĩ cũng tội. Thứ Ba chú có điểm mà không có bún. Thứ Năm có bún thì lại không có điểm.
Sửa phần mềm thì dễ, thêm bún chả vào danh sách là xong. Nhưng điểm đã mất thì phải trả cho người ta. Mà đơn thì vẫn nằm nguyên trong sổ đó thôi.

## 12 · tua-tai-cho · Tua lại tại chỗ
Hình: Dải của "tích điểm" bị kéo ngược lên giữa quyển. Bộ đếm khách sai: 52 đổi thành 58. Góc hình, một điện thoại bắt đầu rung.
Bạn vẫn nhớ chuyện hôm thứ Hai, không được kéo dải của bếp. Nhưng lần này đâu phải của bếp. Tên tích điểm là tên của bạn, dải đánh dấu của bạn, kéo thì phiền gì tới ai.
Bạn ra lệnh tua. Kafka từ chối y như hồi với bếp, vì ứng dụng còn đang chạy. Bạn rành rồi, tắt nó đi, dời dải về trước chỗ hỏng một chút, rồi bật bản đã sửa lên.
Nó đọc lại ba trăm tám mươi lăm đơn, lần này bún chả được cộng đàng hoàng. Bạn đi rót ly nước, bụng nghĩ lát nữa chắc hết khách sai điểm.
Lúc về chỗ ngồi, đúng là không còn ai thiếu điểm. Nhưng số khách sai điểm là năm mươi tám.
Hồi chưa sửa mới có năm mươi hai.
Bạn còn đang dụi mắt nhìn con số đó, thì ở một căn nhà cách quán mấy con đường, chú Thịnh vừa gắp miếng đầu tiên, và điện thoại bắt đầu rung.

## 13 · doc-lai-la-lam-lai · Đọc lại là làm lại
Hình: Mười bốn thẻ món của chú Thịnh xếp hàng. Ba thẻ bún chả sáng xanh. Mười một thẻ còn lại đã có một dấu cộng, giờ đóng thêm dấu thứ hai. Dải đánh dấu lùi, cột điểm không lùi.
Giờ mình ngồi đếm lại mười bốn tin nhắn của chú. Ba tin là bún chả, phần này chú đáng được nhận. Mười một tin kia là phở, cơm tấm, bánh mì, hồi trưa đã cộng rồi, giờ cộng thêm lần nữa.
Bạn nghĩ là mình đang nói với ứng dụng: cộng bù chỗ thiếu đi. Còn ứng dụng thì chỉ thấy đơn chạy qua trước mặt, giống hệt lúc trưa. Thấy đơn thì cộng điểm. Cộng điểm xong thì nhắn tin. Việc của nó xưa giờ vẫn vậy.
Kafka cũng không cản. Dải đánh dấu chỉ ghi một điều là đọc tới dòng nào. Đơn nào đã có điểm, khách nào đã được nhắn, nó không biết.
Nên lúc bạn kéo dải lùi lại, chỉ có cái dải là lùi. Sổ điểm vẫn đứng ở buổi chiều. Còn tin nhắn đã nằm trong máy người ta thì hết đường lấy về.
Cái khúc còn thiếu hồi đầu là chỗ này. Đếm sai thì đọc lại, nhưng đọc lại cũng là làm lại mọi việc mà ứng dụng đó vẫn hay làm. Cái bếp mình thử hồi nãy nấu lại cả buổi cũng vì vậy.
Có cách viết để ứng dụng nhớ mã những đơn đã cộng, gặp lại thì bỏ qua. Chuyện đó để một bài khác. Còn giờ thì chú Thịnh đang chờ.

## 14 · tinh-ra-giay-nhap · Tính ra giấy nháp
Hình: Sổ điểm chính khóa lại. Bên cạnh là tờ nháp, một ứng dụng mang tên mới đọc từ dòng đầu, chuông tin nhắn gạch chéo. Hai bảng đặt cạnh nhau, chỗ lệch sáng lên, rồi tờ nháp thay vào.
Vậy muốn trả điểm mà không làm phiền ai thì làm sao?
Bạn cứ làm như người soát sổ sách. Đừng tẩy xóa trên sổ chính, lấy tờ giấy nháp ra mà tính.
Mình quay lại đúng lúc khách mới bị thiếu điểm, rồi sửa theo kiểu đó. Cho chạy riêng một bản tính lại, xưng tên mới, nên dải của ứng dụng tích điểm nằm yên. Điểm tính ra thì ghi vào một bảng khác, khách không nhìn thấy. Phần nhắn tin thì tắt hẳn.
Nó đọc từ đầu sổ, đủ sáu trăm đơn. Xong xuôi, bạn đặt tờ nháp cạnh sổ chính mà so. Chỗ nào lệch thì xem thử, thấy toàn là bún chả, đúng cái mình đang tìm. Lúc đó mới thay vào.
Không còn khách nào sai điểm. Cũng không tin nhắn nào gửi ra. Nếu hồi chiều bạn làm vậy, chú Thịnh đã có đúng mười tám điểm và một bữa cơm yên ổn.
Mớ điểm đang dư tối nay cũng gỡ được theo lối này, vì tờ nháp tính từ đầu sổ, chẳng dính gì tới sổ chính đang rối.
Cái bước đặt cạnh nhau mà so đáng giá lắm. Tính trên nháp mà sai thì mình vò tờ nháp đi, chẳng ai hay. Còn tua thẳng tại chỗ thì mình sai tới đâu, khách lãnh tới đó.

## 15 · chon-moc-gio · Tua về lúc nào?
Hình: Trục giờ buổi trưa. Bản cũ tắt, khoảng trống gần 3 giây có 70 thẻ đơn nằm đợi, rồi bản lỗi bật. Mốc đặt ở lúc bật bỏ sót cụm thẻ, kéo về trước lúc tắt thì ôm trọn.
Sáu trăm đơn thì đọc lại hết cũng được. Gặp cuốn sổ dày gấp nghìn lần, bạn chỉ muốn đọc lại từ chỗ hỏng.
Kafka cho bạn hỏi theo giờ: kể từ giờ này, mỗi quyển bắt đầu ở dòng nào? Còn giờ nào thì bạn phải tự chọn. Nghe thì dễ, cứ lấy lúc bản lỗi bắt đầu chạy. Trước đó làm gì đã có lỗi.
Mình thử đúng mốc đó, cũng tính ra nháp cẩn thận. Tính xong vẫn còn mười tám khách bị thiếu điểm.
Nhớ lại lúc thay bản mới, từ khi tắt bản cũ tới khi bản lỗi cầm được sổ, mất gần ba giây. Khách đâu có biết, họ vẫn bấm đặt. Bảy mươi đơn vào sổ trong lúc không ai đọc, nằm đợi, rồi về hết tay bản lỗi.
Mà giờ Kafka dùng để tìm là giờ ghi đơn, do máy bên gửi đóng vào. Bảy mươi đơn đó được ghi trước khi bản lỗi chạy, nên cái mốc của bạn nhảy qua đầu chúng.
Bạn đổi mốc về lúc tắt bản cũ, lùi thêm một giây nữa cho chắc. Lần này không sót khách nào. Lùi dư một chút không sao cả, vì đơn nào tính lại thì mình thay đúng điểm của đơn đó, đâu có cộng chồng lên.

## 16 · goi-lai-cho-chu · Gọi lại cho chú Thịnh
Hình: Sáng thứ Sáu, bạn gọi điện, màn hình chú Thịnh hiện 18. Rồi một tờ cấu hình ghi tên mới, còn ứng dụng bước ra vẫn đeo bảng tên "bếp" với dấu hỏi.
Sáng thứ Sáu, bạn gọi cho chú Thịnh. Con xin lỗi chú chuyện tối qua. Con cho máy đọc lại sổ, mà quên là nó đọc tới đâu thì nhắn tới đó. Điểm hôm qua của chú giờ đúng mười tám rồi ạ.
Chú cười: mười tám thì mười tám, miễn trưa nay chú có bún chả.
Bạn quay sang anh đồng nghiệp, người bày cho bạn chép file hôm thứ Ba. Lần sau chép của ai thì chép, anh nhớ đổi cái tên nhóm trước. Còn muốn đọc lại thì xưng tên mới, tính ra nháp, tắt chuông, so xong rồi hẵng thay.
Bạn nào muốn tự tay làm chú Thịnh dư điểm một lần cho nhớ thì chạy lại được, hướng dẫn mình để ở phần mô tả.
Anh đồng nghiệp nghe xong, giật mình nhớ ra mình cũng có một ứng dụng chép từ bếp. Anh mở file cấu hình, sửa tên nhóm, lưu lại, bật lên.
Giờ bạn thử tưởng tượng, file đã ghi tên mới rõ ràng, mà ứng dụng vẫn cứ đi xưng tên của bếp. File ghi một đằng, chương trình chạy một nẻo. Vậy cái tên nào mới là tên thật, và mình nhìn vào đâu để biết? Bài sau mình kể tiếp.
