# Kafka là gì? Gọi API là xong, cần gì Kafka?

Góc mở: người hoài nghi. Người kể nghi Kafka là đồ thừa, thử lần lượt ba cách rẻ hơn, trả giá ở từng cách rồi mới chịu nhận Kafka, và cuối bài vẫn chỉ ra lúc nên từ chối nó.

## 1 · cau-hoi · Cần gì Kafka?

Hình: Hai ô "Bán hàng" và "Bếp" nối bằng một mũi tên. Một ô "Kafka" rơi xuống chen giữa, bị đẩy bật ra ngoài.

Hai ứng dụng nói chuyện với nhau thì gọi API là xong, cần gì Kafka?

Ai hỏi câu này giữa phòng họp dễ bị nhìn như thể chưa đọc sách. Mình thì thấy hỏi thế là đúng. Thêm một hệ thống vào giữa là thêm một thứ để cài, để trông, để nửa đêm nó gọi mình dậy. Ai muốn thêm thì người đó phải chứng minh.

Nên hôm nay mình đứng về phía người hoài nghi. Có một bài toán nhỏ, mình sẽ giải bằng cách rẻ nhất trước. Hỏng chỗ nào vá chỗ đó. Bao giờ vá hết nổi thì mới gọi tới Kafka.

## 2 · quan-com · Quán trưa, hai ứng dụng

Hình: Sáu mươi ô đơn trống xếp lưới. Bên trái điện thoại khách, bên phải bếp sáng đèn.

Bài toán là một quán ăn trưa. Có phở bò, bún chả, cơm tấm, bánh mì.

Quán có hai ứng dụng. Một cái bán hàng: khách bấm đặt món thì nó nhận. Một cái nằm trong bếp: có đơn thì nó làm. Việc duy nhất cần giải quyết là đưa đơn từ chỗ bán hàng sang bếp.

Cách rẻ nhất ai cũng nghĩ ra: ứng dụng bán hàng gọi thẳng một API của bếp. Bếp làm xong, trả lời OK, khách thấy chữ "đặt thành công". Viết trong một buổi sáng, đọc phát hiểu ngay, có lỗi thì biết lỗi ở đâu.

Mình đã chạy thử thật, một giờ trưa thu nhỏ. 60 đơn, cứ 0,2 giây một đơn. Bếp làm mỗi đơn hết 0,05 giây, tức là nhanh gấp bốn lần khách đặt. Bếp thừa sức. Nhìn mấy con số này, ai đòi gắn thêm Kafka thì mình cũng cười.

## 3 · bep-tat · Bếp nghỉ bốn giây

Hình: Các ô đơn chuyển xanh tới ô 15. Bếp tắt đèn. Từ ô 16 các ô chuyển đỏ từng ô một.

15 đơn đầu trôi êm. Rồi bếp tắt.

Chẳng có thảm họa gì. Mình tắt nó tử tế, giống lúc bạn đưa bản mới lên và phải khởi động lại. Tới sau đơn 30 mới có người bật lên, ứng dụng cần thêm chừng một giây để khởi động. Tổng cộng bếp nghỉ khoảng bốn giây.

Bốn giây, nghe chẳng bõ kể.

Nhưng khách đâu biết bếp đang nghỉ. Đơn 16 bấm đặt, lỗi. Đơn 17, lỗi. Cứ thế tới tận đơn 34. Tới đơn 35 mọi thứ lại xanh như chưa có chuyện gì.

Đếm lại: 60 khách bấm đặt, 41 người có món. 19 đơn hỏng. Bếp mở lại rồi, 19 đơn đó cũng không quay về, vì chẳng nơi nào ghi lại là chúng từng tồn tại. Mình chạy lại lần nữa thì hỏng 18.

## 4 · song-chet-cung · Bếp ngã, quầy ngã

Hình: Hai ô "Bán hàng" và "Bếp" buộc chung một sợi dây. Bếp đổ, kéo quầy đổ theo.

Cái làm mình khó chịu nằm ở đây. Suốt bốn giây đó, ứng dụng bán hàng vẫn khỏe. Nó đang chạy, mạng tốt, khách vào được. Nó đủ sức ghi một dòng "bàn số năm, một phở bò". Vậy mà nó vẫn phải từ chối khách, chỉ vì người đứng sau lưng nó đang vắng mặt.

Gọi thẳng nghĩa là cả hai phải cùng sống ở cùng một thời điểm. Bếp ngã thì quầy ngã theo. Bếp chậm thì quầy đứng chờ, và khách nhìn cái vòng xoay.

Giờ nối thêm vài ứng dụng nữa vào sau lượt đặt món: trừ kho, tích điểm, báo cho shipper. Quầy gọi lần lượt, chỉ cần một cái vắng mặt là lượt đặt món dở dang.

Người hoài nghi trong mình chưa chịu. Hỏng thì gọi lại, có gì khó?

## 5 · goi-lai · Hỏng thì gọi lại

Hình: Đơn 16 đập vào cửa bếp đóng, lùi lại, đập tiếp. Phía sau nó đơn 17, 18, 19 cùng đập.

Được, thử gọi lại. Bếp không trả lời thì chờ nửa giây, gọi lần nữa, rồi lần nữa.

Công bằng mà nói, cách này cứu được khá nhiều. Bếp nghỉ có bốn giây. Khách chịu khó chờ, quầy chịu khó gọi, mấy đơn kia nhiều khả năng sẽ lọt. Nếu hệ thống của bạn chỉ thỉnh thoảng rớt mạng một cái, gọi lại vài lần là đủ, đóng máy đi ăn trưa.

Nhưng bếp nghỉ bốn phút thì sao? Quầy ôm hết đơn trong bộ nhớ, tay gọi lại không ngừng. Đơn cũ chưa xong, đơn mới đã tới, cũng gọi lại nốt. Đúng lúc ấy ai đó khởi động lại quầy, thế là mọi thứ nó đang ôm bay sạch.

Rồi lúc bếp vừa mở mắt dậy, cả đám dồn ứ đồng loạt đập cửa. Có những hệ thống gượng dậy được một chút rồi nằm xuống lại vì đúng cú dồn này.

## 6 · hai-bat-pho · Một đơn, hai bát

Hình: Bếp làm xong bát phở, mũi tên trả lời đứt giữa đường. Quầy gửi lại. Hai bát phở trên bàn.

Còn một cái bẫy khó thấy hơn. Quầy gọi sang bếp, đợi mãi không có trả lời. Bạn đoán xem chuyện gì đã xảy ra?

Có thể bếp chưa nhận được đơn. Cũng có thể bếp đã nấu xong bát phở, nhưng câu trả lời rớt giữa đường. Đứng ở quầy, hai trường hợp đó trông y hệt nhau.

Quầy gọi lại. Khách gọi một bát, bưng ra hai. Đổi bát phở thành lệnh trừ tiền trong tài khoản, bạn sẽ thấy hết vui.

Muốn tránh thì gắn cho mỗi đơn một mã, bếp thấy mã cũ thì bỏ qua. Chuyện này nên làm, và nói trước luôn, sau này dùng Kafka bạn vẫn phải lo nó.

Còn cái gốc của việc gọi lại thì chưa ai chữa. Đơn đang chờ nằm trong bộ nhớ của quầy, chỗ dễ mất nhất. Nó cần một chỗ nằm tử tế hơn. Mà chỗ nằm tử tế thì công ty nào chẳng có sẵn: database.

## 7 · bang-don · Ghi vào bảng

Hình: Quầy thả từng dòng đơn vào một cái bảng. Bếp tắt đèn, bảng vẫn dài ra. Bếp sáng, nhặt từng dòng.

Đây là cách mình thích nhất trong ba cách rẻ, và mình nghĩ nó bị coi thường oan.

Quầy nhận đơn thì ghi một dòng vào bảng, trạng thái là "chưa làm", rồi trả lời khách ngay. Bếp cứ một lát lại vào bảng hỏi: có dòng nào chưa làm không? Có thì làm, xong đánh dấu "đã làm".

Thử tắt bếp trong đầu xem. Khách vẫn đặt được, vì quầy chỉ cần cái bảng. Đơn nằm yên đó. Bếp mở lại, quét bảng, làm bù. Bài toán bốn giây coi như xong, không cài thêm thứ gì.

Nó còn có một điểm rất đáng tiền. Đơn hàng với lời nhắn cho bếp nằm chung một database, nên ghi được trong cùng một giao dịch: đã có đơn thì chắc chắn có lời nhắn.

Nếu bạn chỉ có một bên gửi, một bên nhận, đơn không dày, thì dừng ở đây. Một cái bảng là đủ, và bạn vừa tiết kiệm cho công ty một hệ thống phải nuôi.

Vậy nó gãy ở đâu?

## 8 · bang-lon-len · Cái bảng lớn dần

Hình: Một cái bảng. Hai đầu bếp cùng nắm một dòng. Cột đánh dấu mọc thêm: bếp, kho, điểm.

Nó gãy từ từ, đúng kiểu mà bạn không nhận ra.

Đầu tiên là nhịp quét. Quét thưa thì đơn nằm chờ. Quét dày thì database bị hỏi liên tục, mà phần lớn câu trả lời là "chưa có gì".

Quán đông, bạn mở thêm một bếp thứ hai. Hai bếp cùng quét, cùng vớ phải một dòng, lại hai bát phở. Bạn thêm khóa. Khóa được, database nào nghiêm chỉnh cũng hỗ trợ, có điều bạn phải viết cho đúng.

Rồi kho muốn biết có đơn để trừ thịt bò. Cột "đã làm" là của bếp, kho không dùng ké được. Thêm một cột cho kho. Tuần sau tích điểm cũng muốn, thêm cột nữa. Mỗi bên mới tới là một lần sửa bảng, sửa ứng dụng, họp với người giữ database.

Bảng phình ra thì phải dọn. Dọn dòng nào, khi có bên đọc rồi, có bên chưa?

Từng việc một đều làm được. Chỉ là một ngày nhìn lại, bạn đang nuôi một hệ thống chuyển tin nhắn tự chế, và người viết ra nó vừa nghỉ việc.

## 9 · can-gi · Bỏ cột đánh dấu

Hình: Cái bảng rụng hết các cột đánh dấu, còn lại những dòng nối đuôi nhau. Bên ngoài, hai chiếc kẹp giấy đứng ở hai dòng khác nhau.

Khoan vội bỏ cái bảng. Ý tưởng của nó đúng: ghi xuống trước, làm sau. Nó chỉ rối vì mấy cái dấu "đã làm" bị viết đè lên chính dữ liệu.

Thử lật lại. Bỏ hết cột đánh dấu. Đơn tới thì viết thêm một dòng vào cuối, viết xong thì để yên, đừng ai sửa. Còn ai đọc tới đâu, người đó tự kẹp một cái kẹp giấy của mình.

Bếp kẹp ở dòng 40. Kho kẹp ở dòng 25. Chẳng ai giẫm chân ai. Bên thứ ba tới thì mang theo một cái kẹp thứ ba, cuốn sổ không phải thêm gì.

Bạn vừa tự nghĩ ra Kafka đấy.

## 10 · kafka-la-gi · Một cuốn sổ chung

Hình: Cuốn sổ mở nằm giữa quầy và bếp. Ba nhãn hiện lần lượt: producer, broker, consumer. Trên gáy sổ ghi "don-hang".

Kafka là một cuốn sổ chung đặt trên máy chủ: ai có tin thì viết thêm vào cuối, ai cần thì tự đọc theo nhịp của mình.

Người trong nghề có tên gọi cho từng vai. Quầy là bên viết, gọi là producer. Bếp là bên đọc, gọi là consumer. Cái máy chủ giữ sổ là broker.

Một broker giữ được nhiều cuốn. Đơn hàng một cuốn, đánh giá của khách một cuốn, để khỏi lẫn. Mỗi cuốn có tên riêng, và cuốn sổ có tên đó gọi là topic.

Quầy giờ không cần biết bếp ở đâu, còn thức hay đang ngủ. Nó viết vào topic đơn hàng, broker báo đã nhận, nó trả lời khách.

Người hoài nghi sẽ bắt bẻ ngay: bếp cũng phải hỏi Kafka xem có đơn mới không, khác gì quét bảng? Đúng là bếp phải hỏi. Nhưng nếu chưa có gì, broker giữ câu hỏi lại một lúc, có đơn thì trả về luôn. Đỡ hẳn cảnh hỏi dồn dập để nghe "chưa có".

Nghe thì hợp lý. Nhưng cứ cho nó chịu đúng cú tắt bếp lúc nãy đã.

## 11 · chay-lai · Tắt bếp lần nữa

Hình: Lưới 60 ô, ô nào cũng xanh phía quầy. Bếp tắt đèn, hàng đơn chờ giữa hai bên dài ra tới 20.

Vẫn 60 đơn, vẫn nhịp 0,2 giây, vẫn cái bếp ấy. Sau đơn 15, mình tắt bếp.

Đơn 16 tới. Quầy viết vào sổ, broker nhận. Khách thấy đặt thành công. Đơn 17 cũng vậy. Khách thứ 18 còn chẳng biết trong bếp đang tối om.

Trong sổ, hàng chờ dài ra từng dòng. Sau đơn 30, có người bật bếp. Thêm một giây khởi động nữa, và lúc bếp thật sự cầm được dao thì trước mặt là 20 đơn đang nằm đợi.

Cả giờ trưa, 60 khách bấm đặt, 60 đơn gửi được, không hỏng đơn nào. Mình chạy lại lần hai, vẫn thế.

Nhưng giữ được đơn mới là một nửa. 20 đơn dồn đó, bếp bắt đầu từ đâu?

## 12 · danh-dau · Kẹp giấy ở đâu

Hình: Cuốn sổ có số dòng. Kẹp giấy của bếp đứng ngay trước đơn 16. Bếp sáng, kẹp chạy dần xuống.

Từ đơn 16. Đúng chỗ nó bỏ dở.

Mỗi dòng trong sổ có một số thứ tự, dân Kafka gọi là offset. Bếp đọc tới đâu thì báo lại số đó, và Kafka cất giúp. Lúc bếp tắt, nó quên sạch mọi thứ trong đầu. Nhưng cái kẹp giấy nằm bên Kafka, nên mở mắt dậy, nó hỏi "mình đang ở dòng nào" rồi đọc tiếp.

Bếp nhanh gấp bốn lần khách, nên hàng chờ ngắn lại thấy rõ. Khoảng 1,5 giây sau khi mở, ở đơn 43, bếp đuổi kịp. Từ đó đơn nào tới làm luôn đơn ấy.

Kết sổ: 60 đơn vào, 60 đơn được làm, đúng thứ tự khách đặt, không đơn nào làm hai lần.

Chỗ này phải nói rõ một điều: mình tắt bếp tử tế, nó kịp báo số dòng rồi mới đi. Nếu nó bị rút điện giữa lúc đang xào, có thể một đơn bị làm lại hoặc bị sót, tùy cách bạn cấu hình. Cái mã đơn ban nãy là để dành cho lúc đó.

## 13 · cho-lau · Cái giá: phải chờ

Hình: Đồng hồ cạnh đơn 16 chạy tới gần bốn giây. Hai con dấu tách rời: "Đã nhận" và "Đã nấu".

Kafka có làm bếp hết nghỉ không? Không. Bếp vẫn nghỉ từng ấy giây.

Đơn 16 xui nhất, nằm chờ gần bốn giây mới được đụng tới. Với đơn cơm trưa thì chấp nhận được: thà chờ một chút còn hơn bị đuổi về.

Nhưng để ý quầy vừa nói gì với khách. Nó nói "đã nhận đơn". Lúc đó Kafka đã cất đơn vào sổ, còn món thì chưa ai nấu. Gọi thẳng, khi có trả lời là bếp làm xong. Qua Kafka, hai chuyện này tách ra.

Nên màn hình của khách cũng phải đổi theo. Hiện "đã nhận đơn" trước, lúc nào bếp xong thì báo sau. Quên bước này thì khách sẽ gọi lên hỏi sao đặt thành công rồi mà chưa thấy phở đâu.

## 14 · nguoi-doc-moi · Người đến sau giờ trưa

Hình: Cuốn sổ đủ 60 dòng, kẹp của bếp ở cuối. Kẹp mới màu khác xuất hiện ở dòng đầu, lướt xuống. Bốn cột: phở 24, bún 18, cơm 12, bánh mì 6.

Tới đây người hoài nghi vẫn còn một lá bài: giữ đơn hộ bếp thì cái bảng cũng làm được. Đúng thế thật.

Vậy mình thử một người đến muộn. Giờ trưa xong hết rồi, mình viết một ứng dụng thống kê hoàn toàn mới. Lúc khách đặt món, nó chưa từng chạy một giây nào. Mình bật nó lên, bảo nó đọc sổ từ dòng đầu.

Nó đọc đủ 60 đơn, mất chưa tới một phần mười giây. Phở bò 24, bún chả 18, cơm tấm 12, bánh mì 6.

Riêng chuyện đếm món thì một câu truy vấn cũng ra, mình biết. Cái đáng nói là ứng dụng này không phải xin vào database của quầy, cũng không phụ thuộc vào mấy cái cột trong đó. Bếp không phải sửa gì, quầy không phải gửi lại gì. Nó chỉ mang tới thêm một cái kẹp giấy.

Có được vậy là vì trong Kafka, đọc xong thì dòng vẫn nằm đó. Bếp làm xong đơn 16, đơn 16 vẫn còn trong sổ cho người khác đọc.

Hai điều dễ vấp. Kafka chỉ giữ dữ liệu trong thời hạn bạn đặt, mặc định bảy ngày, quá hạn thì dọn. Và người mới tới, nếu bạn không dặn gì, sẽ chỉ nghe chuyện từ lúc nó bước vào. Muốn nghe từ đầu thì phải chọn.

## 15 · hai-nhom · Mỗi nhóm một kẹp

Hình: Nhãn "bep" và "thong-ke" gắn vào hai kẹp giấy trên cùng cuốn sổ. Bếp thứ hai đứng vào chung nhãn "bep".

Làm sao Kafka biết kẹp nào của ai? Mỗi ứng dụng đọc khai một cái tên nhóm. Bếp khai một tên, thống kê khai tên khác. Cái tên đó gọi là consumer group, và Kafka nhớ vị trí theo tên nhóm.

Khác nhóm thì mỗi bên đọc trọn cuốn sổ. Cùng nhóm thì chia nhau mà làm. Quán đông, bạn mở thêm một bếp nữa, khai cùng tên với bếp cũ, và Kafka lo việc chia đơn cho hai bên. Cái khóa mà bạn từng phải tự viết trên bảng, giờ có người giữ hộ.

Muốn bếp thứ hai thật sự có việc thì cuốn sổ phải được chia phần trước, chuyện đó mình để dành cho bài sau.

Hồi nãy, mỗi bên mới tới là một cột mới và một buổi họp. Giờ thì là một cái tên.

## 16 · tat-kafka · Tắt luôn cuốn sổ

Hình: Cuốn sổ gập lại, tắt đèn. Một đơn từ quầy bay tới, bật ra, chuyển đỏ.

Người hoài nghi giỏi sẽ hỏi câu cuối: thế Kafka chết thì sao?

Mình tắt thử. Tắt hẳn Kafka rồi gửi một đơn. Quầy báo lỗi ngay, đơn không vào đâu cả.

Vậy sự phụ thuộc vẫn còn, nó chỉ đổi chỗ. Trước kia quầy cần bếp sống, giờ quầy cần Kafka sống. Đổi như thế có lời, vì bếp thì bạn sửa và khởi động lại suốt, còn cuốn sổ thì hiếm khi phải đụng tới. Có thêm một người nhận nữa, quầy cũng vẫn chỉ cần đúng một chỗ sống.

Nhưng bạn phải lo cho chỗ đó sống thật. Mình thử với một máy chủ duy nhất, chạy thật thì người ta đặt vài máy giữ bản sao cho nhau. Phải có người trông dung lượng, trông xem hàng chờ có đang dài ra không. Bạn cũng mất cái lợi của bảng lúc nãy: lưu đơn và nhắn bếp giờ là hai nơi ghi, phải tự lo cho chúng khớp nhau. Lúc có lỗi, bạn lần theo một đơn đi qua ba chỗ, trong khi trước đây chỉ hai.

Đó là hóa đơn. Giờ mới tới chuyện có nên ký hay không.

## 17 · khi-nao · Khi nào nên từ chối

Hình: Ba lối rẽ: "Gọi API", "Một bảng", "Kafka". Một đơn dừng ở ngã rẽ rồi chọn đường.

Khi bạn cần câu trả lời ngay thì gọi API. Kiểm tra mật khẩu, xem giá, hỏi còn bàn trống không: khách đang đứng đợi đúng cái câu trả lời ấy. Nhét Kafka vào giữa là tự làm khổ mình.

Khi việc làm sau cũng được, nhưng chỉ có một bên nhận và lượng việc vừa phải, thì dùng một bảng trong database. Đừng để ai làm bạn ngại vì nó đơn giản.

Còn khi bên nhận cứ đông dần, bên nào cũng muốn chạy theo nhịp riêng, rồi có bên tới sau vẫn đòi đọc chuyện cũ, thì cái bảng sẽ bắt bạn viết lại từng thứ mà Kafka đã làm sẵn. Lúc đó, nuôi Kafka thường rẻ hơn nuôi đồ tự chế.

Lần tới có người đòi thêm Kafka, bạn cứ hỏi họ một câu: ngoài bên này ra, còn ai cần đọc những dòng đó nữa? Nếu họ ngồi im, chắc là chưa cần đâu.

## 18 · tra-loi · Vậy cần gì Kafka?

Hình: Trở lại quầy và bếp, cuốn sổ nằm giữa. Bếp tắt đèn, một đơn mới vẫn rơi vào sổ, chuyển xanh.

Quay lại câu ban đầu. Hai ứng dụng nói chuyện với nhau, gọi API là xong, cần gì Kafka?

Nếu cả hai luôn cùng thức, đúng là chẳng cần gì. Mình cần nó từ lúc bếp ngủ mất bốn giây mà 19 người khách phải nhịn.

Nếu mai có đồng nghiệp hỏi Kafka là gì, bạn thử kể bằng lời của mình, có quầy, có bếp, có cuốn sổ. Kể trôi là bạn hiểu rồi. Muốn tự tay tắt bếp thì mình có để sẵn bản chạy lại được.

Còn một chuyện mình đang nợ. Mở hai bếp chung một cuốn sổ, làm sao cho cả hai cùng có việc mà đơn vẫn đúng thứ tự? Phải xé cuốn sổ ra. Bài sau mình xé.
