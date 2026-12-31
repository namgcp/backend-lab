# Sửa lỗi xong, sao lại tệ hơn? Đọc lại dữ liệu Kafka cho đúng cách

Góc mở: tối thứ Năm, điện thoại một khách rung mười bốn lần, báo cộng điểm cho những món ăn từ trưa. Lỗi điểm vừa được "sửa" xong thì sai nhiều hơn. Kể từ thứ Hai để thấy vì sao.

## 1 · muoi-bon-tin · Mười bốn tin nhắn · fourteen_pings
Hình: Mâm cơm tối, điện thoại cạnh chén rung liên tục. Thẻ món trượt vào, bộ đếm tin lên 14. Điểm: 29, bên cạnh số đúng 18.
Tối thứ Năm, chú Thịnh đang ngồi ăn cơm với vợ thì điện thoại rung. Quán cơm quen nhắn: đĩa cơm tấm của chú được cộng một điểm.
Chú gật gù, quán này tử tế ghê. Chưa kịp bỏ máy xuống thì nó rung tiếp. Tô bún chả, cộng một điểm. Tô phở bò, cộng một điểm. Rồi lại phở bò.
Toàn là món ăn từ hồi trưa. Chú làm tổ trưởng một tổ thợ, trưa nào cũng đặt cơm giùm anh em, nên chú nhớ rõ lắm. Mấy tô phở này, lúc trưa quán đã báo điểm rồi mà.
Điện thoại rung đúng mười bốn lần. Vợ chú ngó qua hỏi, ai nhắn gì mà dữ vậy ông?
Chú mở ứng dụng ra xem. Hôm nay chú đặt mười tám đơn, mỗi đơn một điểm. Vậy mà trên màn hình, điểm của hôm nay là hai mươi chín.
Chú gọi ra quán, giọng hiền khô: con ơi, tự nhiên chú giàu quá. Mà con cho cái điện thoại nó nghỉ chút với.

## 2 · vua-sua-xong · Vừa sửa xong mà · just_fixed
Hình: Màn hình của bạn. Cột điểm chú Thịnh: 15, vạch đúng 18, rồi vọt lên 29. Lịch tuần lật ngược từ thứ Năm về thứ Hai.
Người làm cái điện thoại đó rung là bạn. Khổ nỗi, bạn đâu có phá. Bạn vừa sửa lỗi xong.
Trước khi sửa, chú thiếu ba điểm. Sửa xong, chú dư mười một. Mà đâu phải mình chú Thịnh, mấy chục khách khác cũng vừa bị rung điện thoại y như vậy.
Bạn ức lắm. Ngay từ bài đầu mình đã nói với bạn: Kafka đọc xong thì chữ vẫn còn đó, đếm sai thì đọc lại. Bạn làm đúng như vậy chứ đâu.
Câu ấy không sai, có điều nó còn thiếu một khúc. Cả tuần nay bạn đụng cái khúc đó mấy lần mà không để ý.
Muốn thấy nó thì phải kể từ hôm thứ Hai, cái hôm bạn còn cẩn thận lắm.

## 3 · keo-dai-cua-bep · Kéo dải của bếp · kitchen_reset
Hình: Phát lại lượt chạy thật. Bếp đang sáng đèn, dải đánh dấu bị kéo mà không nhúc nhích. Bếp tắt đèn, dải trượt về đầu quyển. Đèn sáng lại, bộ đếm món chạy từ 0 lên 240.
Thứ Hai, chị quản lý nhờ bạn lật lại sổ những hôm trước, tìm xem còn bàn nào khách hủy rồi mà bếp vẫn nấu oan không. Bạn vừa đặt tay lên bàn phím thì khựng lại. Bếp cũng đang đọc chính bộ sổ này. Lỡ mình kéo nhầm dải đánh dấu của bếp, thì cả quán nấu lại từ đầu tuần à?
Mình đem đúng chuyện đó ra thử, trên một cái quán thu nhỏ. Bếp vừa nấu xong hai trăm bốn mươi đơn, người vẫn đứng đó chờ đơn mới. Mình ra lệnh kéo dải của bếp về đầu sổ.
Kafka từ chối. Trong nhóm còn người đang làm, nó không cho dời.
Nghe cũng yên tâm được chút. Thế lúc không có ai thì sao?
Mình cho bếp nghỉ, tắt hết máy, rồi ra lại đúng cái lệnh ấy. Lần này Kafka nhận, chẳng hỏi thêm câu nào.
Mở cửa lại, bếp đỏ lửa liền. Chưa có khách nào gọi thêm món, mà bếp cặm cụi nấu lại đủ hai trăm bốn mươi đơn.
Vậy câu trả lời là có, nếu bạn kéo dải lúc bếp đóng cửa. Mà mấy việc kiểu này, người ta lại hay để dành tới khuya, khi quán đã nghỉ, cho đỡ phiền ai.
Nhớ kỹ cái lệnh này nhé. Tới thứ Năm bạn sẽ gõ lại nó.

## 4 · xung-ten-moi · Xưng một tên mới · new_name
Hình: Ba bếp đang nấu, dải đánh dấu của họ trôi đều. Một người khác bước vào, đeo bảng tên lạ, dải riêng màu khác chạy từ dòng đầu, qua 3.000 đơn cũ rồi đuổi kịp đơn mới.
Vậy muốn lật sổ cũ mà không đụng tới bếp thì làm sao?
Ai tới đọc sổ cũng phải xưng một cái tên nhóm, trong nghề gọi là consumer group. Mỗi tên có dải đánh dấu của riêng nó. Nên bạn chẳng cần kéo dải của ai hết. Bạn xưng một cái tên chưa ai dùng, dặn thêm là đọc từ dòng đầu tiên.
Mình thử ngay lúc quán đang bận. Trong sổ có sẵn ba nghìn đơn cũ. Khách vẫn đang gọi thêm, ba bếp vẫn đang nấu, thì ứng dụng mới bật lên, lật từ trang đầu.
Nó đọc hết đơn cũ, rồi đọc luôn đơn mới, không thiếu dòng nào. Còn bếp vẫn nấu đủ, mỗi đơn đúng một lần, khách không phải chờ lâu hơn buổi không có ai lật sổ.
Mấy nghìn dòng thì êm vậy. Lật lại một lượng thật lớn thì máy chủ Kafka cũng phải thở, cái đó mình chưa thử.
Chiều thứ Hai, chị quản lý có danh sách khách bị nấu oan. Chị gọi xin lỗi từng người, sếp tặng mỗi người ít điểm để đền. Khách vui ra mặt. Sếp thấy khách vui thì nảy ra ý mới.

## 5 · chep-file · Chép cho nhanh · copied_file
Hình: Chồng sổ cũ, phần xa mờ dần, chỉ còn bảy ngày gần nhất. Tờ cấu hình của bếp được photo thành hai, bảng tên "bếp" in luôn sang bản mới. Đèn xanh hết.
Thứ Ba, sếp bảo làm tích điểm luôn cho mọi khách. Mỗi đơn một điểm, có điểm thì nhắn tin báo. Đơn cũ trong sổ cũng tính, cho người ta bất ngờ.
Đơn cũ thì tính được tới chỗ sổ còn giữ, quán để mặc định là bảy ngày. Mà chỗ này Kafka im lặng lắm. Mình thử dặn nó đọc từ tận tháng trước, nó đưa phần còn giữ rồi thôi, không hề báo là thiếu.
Bạn ngồi viết cả buổi chiều. Tới phần kết nối với Kafka, anh đồng nghiệp ngồi cạnh bảo: chép file cấu hình của bếp qua cho nhanh, bếp chạy ngon cả năm nay rồi.
Hợp lý quá. Cũng máy chủ đó, cũng bộ sổ đó. Bạn chép nguyên file, thêm một dòng dặn đọc từ đầu.
Chập tối, bạn bật ứng dụng lên. Không một chữ đỏ. Điểm của khách bắt đầu nhảy, đơn nào ra đơn nấy.
Bạn gập máy đi về, trong bụng thấy hôm nay mình làm việc cũng được.

## 6 · mon-khong-ra · Món không bao giờ ra · missing_food
Hình: Quán buổi tối, chú Thịnh ngồi trước bàn trống, bàn bên đang ăn. Thẻ đơn 247, 248, 249: chỉ 248 tới được bếp. Bếp đứng khoanh tay.
Bạn về tới nhà thì ngoài quán bắt đầu có tiếng càm ràm.
Tối đó chú Thịnh ghé ăn một mình, gọi tô bún chả. Chú đợi hoài không thấy. Bàn bên cạnh cũng vậy, gọi có ổ bánh mì, cái thứ bếp làm loáng cái là xong, mà cứ ngồi nhìn nhau. Trong khi có người vào sau thì đã ăn gần hết tô.
Chị quản lý vào bếp giục. Tối đó quán chỉ có hai bếp, và cả hai đang rảnh tay. Bún chả nào chị? Tụi em thấy đơn nào là nấu đơn đó, còn sót cái nào đâu.
Chị dò từng đơn một. Đơn hai trăm bốn mươi bảy, ổ bánh mì, bếp không hề thấy. Đơn hai trăm bốn mươi tám thì bếp nấu bình thường. Tới hai trăm bốn mươi chín, tô bún chả của chú Thịnh, lại không thấy.
Khách đặt được hết. Trong sổ có đủ từng dòng. Máy nào cũng đang chạy, chẳng máy nào kêu ca gì. Vậy mà cứ như có ai đứng ngay cửa bếp, lâu lâu lại rút đi một tờ.

## 7 · nguoi-thu-ba · Người thứ ba là ai? · third_member
Hình: Phát lại lượt chạy thật. Kafka báo nhóm có ba người, trong bếp chỉ có hai. Người thứ ba đeo bảng tên "bếp" nhưng cầm máy tính, một quyển sang tay nó. Lưới 240 đơn tối, 62 ô không ai nấu.
Chị gọi, bạn mở máy lên tìm. Bạn hỏi Kafka: nhóm bếp tối nay gồm những ai? Kafka trả lời: ba người, mỗi người đang cầm một quyển.
Ba người? Trong bếp có hai người thôi mà.
Trên dải đánh dấu chỉ ghi tên nhóm, không ghi ai trong nhóm đã đọc, nên nãy giờ không ai nghi. Bạn xem kỹ người thứ ba, và thấy lạnh gáy. Đó là ứng dụng tích điểm của bạn. Trong cái file chép từ bếp có cả tên nhóm. Tức là nó tới gặp Kafka rồi tự giới thiệu: tôi là bếp.
Kafka đâu có thấy người này không mang chảo. Trùng tên, đọc cùng bộ sổ, vậy là người cùng đội. Mà cùng đội thì chia việc. Trước đó hai bếp giữ ba quyển sổ. Giờ thêm người thứ ba, nó thu lại chia đều, mỗi người một quyển.
Đơn nào rơi vào quyển của ứng dụng tích điểm thì nó cộng điểm, còn hai người bếp kia không bao giờ nhìn thấy. Chú Thịnh được một điểm cho tô bún mà chú chưa được ăn.
Mình dựng lại buổi tối đó cho chạy thật. Hai trăm bốn mươi đơn, có sáu mươi hai đơn không ai nấu. Chạy lại lượt nữa thì còn mất nhiều hơn, tùy nó vớ trúng quyển nào.
Còn vì sao không ai báo lỗi? Với Kafka thì có gì sai đâu mà báo. Đơn nào cũng có người trong đội đọc. Có điều người đọc ấy chẳng biết nấu ăn.

## 8 · khong-quay-lai · Bếp có nấu bù không? · no_catch_up
Hình: Ứng dụng tích điểm tắt, quyển sổ về tay bếp, 30 đơn khuya được nấu. Dải đánh dấu nằm dưới cụm dòng bị lấy, 62 ô vẫn tối. Rồi bảng tên "bếp" được thay bằng "tích điểm", dải mới chạy từ dòng đầu.
Bạn tắt ngay ứng dụng tích điểm. Quyển sổ kia về lại tay bếp. Khách khuya gọi thêm ba mươi đơn, bếp nấu đủ cả ba mươi. Vậy còn sáu mươi hai đơn hồi nãy, chắc bếp sẽ lần lên nấu bù?
Mình ngồi canh thêm mười lăm giây, mà ở cái quán thu nhỏ này thì chừng đó là lâu lắm rồi. Bếp không quay lại.
Cả đội dùng chung một dải đánh dấu cho mỗi quyển. Ứng dụng tích điểm đọc tới đâu thì dời dải tới đó. Bếp cầm lại quyển, thấy mấy dòng kia nằm phía trên dải, tức là người trong đội làm rồi, mình làm tiếp ở dưới thôi.
May là ứng dụng tích điểm có ghi lại những đơn nó đã nhận. Bạn đọc danh sách qua điện thoại, chị quản lý ra từng bàn xin lỗi rồi báo bếp nấu tay từng món.
Mà ứng dụng tích điểm cũng có được việc đâu. Bạn đã dặn nó đọc từ đầu, vậy mà đơn hồi trưa nó không thấy đơn nào. Câu dặn đó chỉ dành cho cái tên chưa có dải đánh dấu. Tên của bếp thì có dải từ lâu rồi, nên nó cứ thế đọc tiếp từ chỗ bếp đang dừng.
Bạn sửa đúng một chỗ, đổi tên nhóm thành tích điểm. Bật lên lại, nó đọc đủ từ đơn đầu tiên.
Cái tên đó không phải nhãn dán cho đẹp. Bạn đang khai với Kafka mình thuộc đội nào. Khai trùng thì nó cho vào chung đội, rồi chia bớt việc của người ta cho bạn. Nên khác việc thì phải khác tên.
Bên tích điểm vậy là yên. Còn anh bếp bị lấy mất quyển tối đó thì vẫn chưa hết ấm ức.

## 9 · ai-mat-so · Ai phải nhường sổ? · handover
Hình: Phát lại lần 1. Sơn và hai bếp kia mỗi người một quyển màu. Khoa bước vào, ba quyển bay về giữa bàn rồi phát lại: Khoa cầm quyển của Sơn, Sơn tay không. Rồi một người về, Sơn cầm lại quyển cũ.
Anh tên Sơn. Sáng thứ Tư, sếp gọi thêm người, một cậu tên Khoa. Lát sau anh Sơn tới tìm bạn, hỏi nhỏ: em ơi, anh bị cho nghỉ hả?
Chuyện là quán có ba quyển sổ, ba bếp mỗi người một quyển, vừa khít. Khoa vào là người thứ tư. Bữa trước mình có nói, người thứ tư tới sẽ ngồi không. Đúng là có một người ngồi không, nhưng chưa chắc là người đó.
Nhưng cứ có ai vào hay ra là Kafka thu hết sổ về, xếp lại cả đội rồi mới phát. Phát xong, Khoa cầm quyển của anh Sơn. Còn anh Sơn đang nấu ngon trớn thì thành người đứng nhìn.
Mình thử mười lần, chín lần người mất sổ là một người cũ. Nghe như Kafka thiên vị lính mới, nhưng không phải. Cách chia mặc định này xếp mọi người theo một cái mã, mà mã đó sinh ngẫu nhiên mỗi lần máy bật lên. Ai đứng cuối hàng thì hết phần. Còn ai tới trước, ai tới sau, nó không nhìn tới.
Vậy trả lương cho anh Sơn đứng nhìn có phí không? Mình cho một bếp khác nghỉ ngang buổi. Chưa tới một giây sau, anh Sơn đã có sổ trong tay, không đơn nào rơi, cũng không đơn nào nấu hai lần. Người đứng không ấy là người dự phòng.
Nên khi viết phần mềm, bạn đừng đinh ninh quyển này là của máy này mãi mãi. Kafka có một kiểu nhóm mới hơn, phải tự bật lên. Mấy lần mình thử, ai đang cầm sổ được để yên, chỉ quyển nào đổi chủ mới bị lấy.
Ứng dụng tích điểm thì chạy êm ru cả ngày thứ Tư. Bạn yên tâm quá, tới nỗi trưa thứ Năm, đang giờ khách, bạn cho lên luôn bản mới.

## 10 · quen-bun-cha · Quên mất bún chả · forgotten_dish
Hình: Bản cũ tắt, bản mới bật giữa buổi trưa. Thẻ đơn chạy qua, phở và cơm tấm được dấu cộng, bún chả đi qua trơn. Lưới khách: 52 ô chuyển vàng.
Bản mới sửa câu chữ trong tin nhắn cho dễ thương hơn, với dọn lại danh sách món được tích điểm. Bạn tắt bản cũ, bật bản mới, mất có mấy giây. Điểm vẫn cộng, tin vẫn gửi, không lỗi nào hiện ra.
Đầu giờ chiều có khách hỏi: chị ăn bún chả mà sao không thấy điểm em?
Bạn dò lại danh sách món. Phở có, cơm tấm có, bánh mì có. Bún chả thì lúc dọn dẹp, bạn lỡ tay bỏ mất.
Mình dựng lại buổi trưa đó với sáu mươi khách giả, thay bản mới giữa chừng. Năm mươi hai khách bị thiếu điểm. Hóa ra dân ở đây ghiền bún chả.
Trong đó có chú Thịnh, với ba phần bún chả. Nghĩ cũng tội. Thứ Ba chú có điểm mà không có bún. Thứ Năm có bún thì lại không có điểm.
Sửa phần mềm thì dễ, thêm bún chả vào danh sách là xong. Nhưng điểm đã mất thì phải trả cho người ta. Mà đơn thì vẫn nằm nguyên trong sổ đó thôi, đếm sai thì đọc lại.

## 11 · tua-tai-cho · Tua lại tại chỗ · rewind_in_place
Hình: Dải của "tích điểm" bị kéo ngược lên giữa quyển. Bộ đếm khách sai: 52 đổi thành 58. Góc hình, một điện thoại bắt đầu rung.
Bạn vẫn nhớ chuyện hôm thứ Hai, không được kéo dải của bếp. Nhưng lần này đâu phải của bếp. Tên tích điểm là tên của bạn, dải đánh dấu của bạn, kéo thì phiền gì tới ai.
Bạn ra lệnh tua. Kafka từ chối y như hồi với bếp, vì ứng dụng còn đang chạy. Bạn rành rồi, tắt nó đi, dời dải về trước chỗ hỏng một chút, rồi bật bản đã sửa lên.
Nó đọc lại, lần này bún chả được cộng đàng hoàng. Bạn đi rót ly nước, bụng nghĩ lát nữa chắc hết khách sai điểm.
Lúc về chỗ ngồi, đúng là không còn ai thiếu điểm. Nhưng số khách sai điểm là năm mươi tám.
Hồi chưa sửa mới có năm mươi hai.
Bạn còn đang dụi mắt nhìn con số đó, thì ở một căn nhà cách quán mấy con đường, chú Thịnh vừa gắp miếng đầu tiên, và điện thoại bắt đầu rung.

## 12 · doc-lai-la-lam-lai · Đọc lại là làm lại · replay_repeats
Hình: Mười bốn thẻ món của chú Thịnh xếp hàng. Ba thẻ bún chả sáng xanh. Mười một thẻ còn lại đã có một dấu cộng, giờ đóng thêm dấu thứ hai. Dải đánh dấu lùi, cột điểm không lùi.
Mười bốn tin nhắn thì ba tin là bún chả, phần này chú đáng được nhận. Mười một tin kia là phở, cơm tấm, bánh mì, hồi trưa đã cộng rồi, giờ cộng thêm lần nữa.
Bạn nghĩ là mình đang nói với ứng dụng: cộng bù chỗ thiếu đi. Còn ứng dụng thì chỉ thấy đơn chạy qua trước mặt, giống hệt lúc trưa. Thấy đơn thì cộng điểm. Cộng điểm xong thì nhắn tin.
Mình hay nói tua lại, nghe như tua một đoạn phim, xem lần hai thì chuyện trong phim vẫn vậy. Còn ở đây, mỗi dòng đọc lên là một việc được làm thật. Bếp đọc lại thì nấu lại, như cái bếp hôm thứ Hai. Tích điểm đọc lại thì cộng lại, nhắn lại.
Kafka cũng không cản. Dải đánh dấu chỉ ghi một điều là đọc tới dòng nào. Đơn nào đã có điểm, khách nào đã được nhắn, nó không biết. Nên lúc bạn kéo dải lùi lại, chỉ có cái dải là lùi. Điểm đã cộng vẫn nằm đó. Tin nhắn đã vào máy người ta thì hết đường lấy về.
Câu hồi đầu mình nói còn thiếu, là thiếu chỗ này. Đếm sai thì đọc lại, nhưng đọc lại cũng là làm lại.
Có cách viết để ứng dụng nhớ mã những đơn đã cộng, gặp lại thì bỏ qua. Chuyện đó để một bài khác. Còn giờ thì chú Thịnh đang chờ.

## 13 · tinh-ra-giay-nhap · Tính ra giấy nháp · draft_ledger
Hình: Bảng điểm thật khóa lại. Bên cạnh là tờ nháp, một ứng dụng mang tên mới đọc từ dòng đầu, chuông tin nhắn gạch chéo. Hai bảng đặt cạnh nhau, chỗ lệch sáng lên, rồi tờ nháp thay vào: 29 về 18.
Vậy muốn trả điểm cho đúng mà không làm phiền ai nữa thì làm sao?
Bạn cứ làm như người soát sổ sách. Đừng tẩy xóa trên bảng điểm thật, lấy tờ giấy nháp ra mà tính.
Cho chạy riêng một bản tính lại, xưng tên mới, nên dải của ứng dụng tích điểm nằm yên. Điểm tính ra thì ghi vào một bảng khác, khách không nhìn thấy. Phần nhắn tin thì tắt hẳn. Chỗ này dễ quên lắm, mà quên là khách biết trước bạn.
Nó đọc từ đầu sổ, đủ sáu trăm đơn của buổi trưa. Xong xuôi, bạn đặt tờ nháp cạnh bảng điểm thật mà so. Bên này chú Thịnh hai mươi chín, bên kia mười tám. Chỗ nào lệch thì xem vì sao lệch, hiểu rồi mới thay vào.
Thay xong, không còn khách nào sai điểm. Cũng không có thêm tin nhắn nào.
Mà nếu hồi chiều bạn làm vậy ngay, lúc chú mới thiếu có ba điểm, thì chú Thịnh đã có một bữa cơm yên ổn.
Cái bước đặt cạnh nhau mà so đáng giá lắm. Tính trên nháp mà sai thì mình vò tờ nháp đi, chẳng ai hay. Còn tua thẳng tại chỗ thì mình sai tới đâu, khách lãnh tới đó.

## 14 · chon-moc-gio · Tua về lúc nào? · which_moment
Hình: Trục giờ buổi trưa. Bản cũ tắt, khoảng trống gần 3 giây có 70 thẻ đơn nằm đợi, rồi bản lỗi bật. Mốc đặt ở lúc bật bỏ sót cụm thẻ, kéo về trước lúc tắt thì ôm trọn.
Sáu trăm đơn thì đọc lại hết cũng được. Gặp cuốn sổ dày gấp nghìn lần, bạn chỉ muốn đọc lại từ chỗ hỏng.
Kafka cho bạn hỏi theo giờ: kể từ giờ này, mỗi quyển bắt đầu ở dòng nào? Còn giờ nào thì bạn phải tự chọn. Nghe thì dễ, cứ lấy lúc bản lỗi bắt đầu chạy. Trước đó làm gì đã có lỗi.
Mình thử đúng mốc đó, cũng tính ra nháp cẩn thận. Tính xong vẫn còn mười tám khách bị thiếu điểm.
Nhớ lại lúc thay bản mới. Từ khi tắt bản cũ tới khi bản lỗi cầm được sổ, mất gần ba giây. Khách đâu có biết, họ vẫn bấm đặt. Bảy mươi đơn vào sổ trong lúc không ai đọc, nằm đợi, rồi về hết tay bản lỗi.
Mà giờ Kafka dùng để tìm là giờ ghi đơn, chứ không phải giờ đơn được đọc. Đơn ghi lúc mười hai giờ đúng, ba giây sau bản lỗi mới đọc tới. Bạn tua từ giây thứ ba thì sót mất đơn đó.
Bạn đổi mốc về lúc tắt bản cũ, lùi thêm một giây nữa cho chắc. Lần này không sót khách nào. Lùi dư một chút không sao cả, vì đơn nào tính lại thì mình thay đúng điểm của đơn đó, đâu có cộng chồng lên.

## 15 · goi-lai-cho-chu · Gọi lại cho chú Thịnh · call_back
Hình: Sáng thứ Sáu, bạn gọi điện, màn hình chú Thịnh hiện 18. Bạn đưa tờ giấy cho anh đồng nghiệp. Rồi một tờ cấu hình ghi tên mới, còn ứng dụng bước ra vẫn đeo bảng tên "bếp" với dấu hỏi.
Sáng thứ Sáu, bạn gọi cho chú Thịnh. Con xin lỗi chú chuyện tối qua. Con cho máy đọc lại sổ, mà quên là nó đọc tới đâu thì nhắn tới đó. Điểm hôm qua của chú giờ đúng mười tám rồi ạ.
Chú cười: mười tám thì mười tám, miễn trưa nay chú có bún chả.
Bạn quay sang anh đồng nghiệp, người bày cho bạn chép file hôm thứ Ba. Lần sau chép của ai thì chép, anh nhớ đổi cái tên nhóm trước. Còn muốn đọc lại thì xưng tên mới, tính ra nháp, tắt chuông, so xong rồi hẵng thay.
Anh nghe xong, giật mình nhớ ra mình cũng có một ứng dụng chép từ bếp. Anh mở file cấu hình, sửa tên nhóm, lưu lại, bật lên.
Giờ bạn thử tưởng tượng, file đã ghi tên mới rõ ràng, mà ứng dụng vẫn cứ đi xưng tên của bếp. File ghi một đằng, chương trình chạy một nẻo.
Bạn nào muốn tự tay làm chú Thịnh dư điểm một lần cho nhớ thì chạy lại được, hướng dẫn mình để ở phần mô tả.
Còn cái tên nào mới là tên thật, và mình nhìn vào đâu để biết? Bài sau mình kể tiếp.
