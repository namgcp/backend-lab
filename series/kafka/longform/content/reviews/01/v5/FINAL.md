# Kafka là gì? Ứng dụng viết buổi chiều vẫn biết chuyện buổi trưa

Góc mở: từ bản B. Hai giờ chiều sếp hỏi món bán chạy, một ứng dụng vừa viết xong đọc lại được từng đơn của buổi trưa.

## 1 · hai-gio-chieu · Món nào bán chạy? · boss
Hình: Hai giờ chiều. Sếp hỏi, 60 ô đơn úp mặt, chưa có số nào.
Tưởng tượng bạn viết phần mềm cho một quán ăn. Hai giờ chiều, khách về hết, bạn vừa pha xong ly cà phê thì sếp đi ngang, hỏi bâng quơ: trưa nay món nào bán chạy nhất em nhỉ?
Bạn khựng lại. Quán có ứng dụng cho khách đặt món, có ứng dụng cho bếp nhận đơn. Còn thống kê thì chưa ai làm. Suốt giờ trưa, chẳng có dòng nào đếm phở hay đếm bún.
Bình thường bạn sẽ trả lời: dạ để em làm, từ mai mình có số. Nghĩa là trưa nay coi như bỏ.
Nhưng bạn lại nói: sếp đợi em một lát.

## 2 · sinh-sau · Sinh sau, biết đủ · stats
Hình: Ứng dụng mới sáng đèn, đọc một mạch từ đơn đầu, bốn cột món mọc lên.
Bạn ngồi viết một ứng dụng nhỏ, chỉ biết đếm món. Viết xong, bật lên lần đầu tiên trong đời nó. Nó đọc hết đơn của buổi trưa trong chưa tới một phần mười giây.
Phở bò hai mươi bốn. Bún chả mười tám. Cơm tấm mười hai. Bánh mì sáu. Cộng lại vừa đúng sáu mươi đơn, tính từ đơn đầu tiên.
Sếp có câu trả lời, gật gù đi mất. Còn người ngồi cạnh bạn thì nhíu mày. Lúc khách gọi tô phở đầu tiên, ứng dụng này còn chưa được viết. Không ai gửi gì cho nó cả. Bếp thậm chí không biết là có nó.
Vậy nó lấy đâu ra chuyện của buổi trưa?
Muốn trả lời, mình phải quay về lúc mười hai giờ. Nhưng khoan kể buổi trưa của sếp. Kể trước một buổi trưa y hệt, chỉ khác là quán làm theo cách quen thuộc. Buổi đó, quán mất gần một phần ba số đơn.

## 3 · goi-thang · Gọi thẳng cho bếp · call
Hình: Điện thoại nối thẳng sang bếp. Đơn chạy sang, dấu tích chạy về.
Cách quen thuộc là thế này. Có hai ứng dụng: một cái khách dùng để đặt món, một cái nằm trong bếp.
Khách bấm đặt, ứng dụng đặt món gọi thẳng sang bếp bằng một cái API. Bếp làm xong thì trả lời, khách thấy chữ thành công. Kiểu này chắc bạn viết cả trăm lần rồi. Dễ viết, dễ hiểu, và ngày thường chạy rất ngon.
Mình dựng thử một buổi trưa thu nhỏ như vậy và cho chạy thật. Sáu mươi đơn, mỗi giây năm đơn, nên cả giờ trưa gói gọn trong mười hai giây. Bếp thì nhanh, khách gọi tới đâu làm xong tới đó, còn dư thời gian ngồi chơi.
Mười lăm đơn đầu trôi qua êm ru. Rồi bếp tắt.

## 4 · bep-tat · Bếp nghỉ bốn giây · crash
Hình: Bếp tối. Từng đơn bay tới, đập vào cửa, rơi xuống.
Chẳng có gì ghê gớm. Ai đó cập nhật phiên bản mới, hoặc máy cần khởi động lại. Chuyện tuần nào cũng có, chỉ xui là rơi đúng giờ trưa.
Đơn mười sáu bay sang, không ai trả lời. Khách nhận một dòng báo lỗi. Đơn mười bảy cũng vậy, rồi mười tám, rồi mười chín. Mỗi người bấm đúng một lần, và ai cũng nhận về đúng dòng chữ đó.
Một lát sau mới có người chạy vào bật bếp lên. Nhưng bật lên cũng chưa dùng được ngay, ứng dụng cần chừng một giây để khởi động. Thêm mấy đơn nữa rơi nốt trong một giây ấy.
Tính ra bếp chỉ nghỉ khoảng bốn giây. Từ đơn ba mươi lăm, mọi thứ lại êm như chưa có gì xảy ra.

## 5 · muoi-chin-don · 19 đơn đi đâu? · grid
Hình: Phát lại đúng lượt chạy thật trên 60 ô: xanh, 19 ô đỏ liền một dải, rồi xanh.
Hết giờ, mình đếm lại. Mười chín đơn hỏng, liền một mạch từ đơn mười sáu tới đơn ba mươi tư. Bốn giây thôi, mà gần một phần ba số khách không đặt được món.
Khó chịu nhất là đoạn sau khi bếp mở lại. Bếp đang rảnh, sẵn sàng làm. Mà mười chín đơn kia không quay về. Bếp không hề biết đã có ai gọi. Khách thì thấy lỗi, bỏ sang quán bên cạnh rồi.
Mở nhật ký của bếp ra tìm cũng chẳng thấy gì, vì trong bốn giây đó bếp có chạy đâu mà ghi.
Mình chạy lại lần nữa cho chắc, lần này hỏng mười tám đơn. Hơn kém một đơn, chuyện vẫn vậy.

## 6 · goi-lai · Thì gọi lại? · retry
Hình: Điện thoại ôm chồng đơn cao dần, gọi mãi không được. Rồi chính nó tắt, chồng đơn đổ.
Ngẫm lại thì vô lý. Ứng dụng đặt món có hỏng gì đâu. Nó vẫn chạy, vẫn mở được thực đơn, vẫn nhận được cú bấm của khách. Vậy mà bếp nghỉ là nó cũng coi như nghỉ. Giống gọi điện thoại, đầu kia không bắt máy thì câu chuyện dừng ở đó.
Chắc bạn đang nghĩ: thì gọi lại. Lỗi thì đợi một giây, thử lần nữa. Được chứ, nhiều nơi làm đúng như vậy, và với mấy cú chập chờn ngắn thì thế là đủ.
Nhưng trong lúc chờ gọi lại, cái đơn nằm ở đâu? Trong bộ nhớ của ứng dụng đặt món. Bếp nghỉ bốn giây thì nó ôm hai chục đơn. Bếp nghỉ mười phút thì là ba nghìn đơn. Đúng lúc đó mà nó cũng phải khởi động lại, thì cả ba nghìn đơn bay theo, và chẳng còn ai nhớ là từng có chúng.
Mà giả sử nó không tắt, thì lúc bếp vừa sáng đèn, cả đống đơn ấy cùng gọi lại một lượt. Bếp vừa đứng dậy rất dễ bị xô ngã tiếp.
Cái mình thiếu là một chỗ để đặt đơn xuống.
Mà quán ăn ngoài đời thì có chỗ đó từ lâu rồi. Đầu bếp ra ngoài năm phút, khách vẫn gọi món được. Họ làm thế nào?

## 7 · ghi-ra-so · Ghi ra sổ · book
Hình: Cuốn sổ ở giữa. Đơn ghi xuống từng dòng, bếp tắt rồi sáng, sổ vẫn dài ra.
Họ ghi ra sổ. Người phục vụ nghe khách gọi, viết một dòng, rồi quay sang bàn khác. Bếp rảnh lúc nào thì ngó ra đọc sổ mà làm.
Người ghi chỉ cần cuốn sổ. Người nấu cũng chỉ cần cuốn sổ. Không ai phải chờ ai.
Lập trình viên thì sẽ nghĩ ngay tới một cái bảng trong cơ sở dữ liệu, thêm một cột đánh dấu là đã làm. Với quán nhỏ thì vậy là đủ thật.
Nhưng mai mốt bên giao hàng cũng muốn đọc đơn. Cái cột đánh dấu kia là của bếp, họ đâu dùng ké được. Lại thêm một cột. Bên tích điểm tới, thêm cột nữa. Mỗi người đọc mới là một lần sửa cái bảng.
Thử bỏ hết mấy cột đó đi. Đơn tới thì viết thêm một dòng vào cuối sổ, viết xong để yên, không ai sửa, cũng không ai xé. Còn ai đọc tới đâu thì tự kẹp một dải đánh dấu của mình.
Bạn vừa tự nghĩ ra Kafka đấy.

## 8 · kafka · Đó là Kafka · names
Hình: Cuốn sổ nằm vào trong máy chủ Kafka. Chữ broker, producer, consumer hiện đúng lúc được gọi tên.
Kafka là một phần mềm chạy riêng, đứng giữa các ứng dụng, và giữ những cuốn sổ như thế. Máy chủ đang giữ sổ, người ta gọi là broker.
Giờ khách bấm đặt, ứng dụng đặt món gửi đơn cho Kafka. Kafka ghi xong, báo lại: có rồi nhé. Thế là khách đặt xong. Bên gửi dữ liệu vào như vậy gọi là producer.
Còn bếp thì mở sổ ra đọc. Bên đọc gọi là consumer. Kafka không chạy theo đưa đơn cho ai cả. Ai cần thì tự tới lấy, nhanh chậm tùy sức mình.
Mỗi dòng trong sổ cũng đơn giản thôi. Có mã đơn, có tên món, có giờ ghi. Phở hay bún, Kafka không quan tâm. Nó chỉ lo ghi lại cho đúng thứ tự.
Nhớ giúp mình một chuyện. Lúc gọi thẳng, chữ thành công nghĩa là bếp đã làm xong. Còn bây giờ, thành công nghĩa là đơn đã nằm trong sổ. Tô phở thì chưa chắc đã ai nấu.
Nghe thì hay. Nhưng bếp tắt thật thì sao?

## 9 · van-vao · Bếp tắt, đơn vẫn vào · live 2.0 6.81
Hình: Phát lại lượt chạy thật. Bếp tối sau đơn 15, đơn vẫn vào Kafka, hàng chờ dài ra tới 20.
Giờ mới tới buổi trưa của sếp. Mình cho chạy lại y như cũ. Vẫn sáu mươi đơn, vẫn mỗi giây năm đơn, bếp vẫn tắt sau đơn mười lăm. Chỉ khác là ở giữa có Kafka.
Đơn mười sáu tới. Bếp tối om. Kafka ghi lại, báo: có rồi nhé. Khách thấy đặt thành công, cất điện thoại, ngồi chờ.
Đơn mười bảy, có rồi nhé. Đơn mười tám, có rồi nhé. Ứng dụng đặt món còn không biết là bếp đang tắt. Biết để làm gì, nó có nói chuyện với bếp nữa đâu.
Hàng chờ thì dài dần ra. Năm đơn, mười đơn, mười lăm đơn. Rồi có người chạy vào bật bếp. Thêm một giây khởi động, bếp sáng đèn, và trước mặt nó là hai mươi đơn đang chờ.
Nhưng bếp vừa khởi động lại, trong đầu trống trơn. Nó sẽ làm từ đâu?

## 10 · dong-ke-tiep · Bếp nhớ chỗ nào? · offset
Hình: Sổ có số dòng. Dải đánh dấu của bếp kẹp sau đơn 15, bếp tắt dải vẫn nằm đó, bếp sáng thì trượt tiếp.
Làm lại từ đơn đầu tiên thì mười lăm người được ăn hai lần. Làm từ đơn mới nhất thì gần hai chục người ngồi đợi tới tối.
Bếp làm đúng đơn mười sáu.
Nó biết được là nhờ mỗi dòng trong sổ có một con số, gọi là offset. Dòng đầu là số không, rồi cứ thế tăng dần, không ai chen ngang được. Nên đơn mười sáu nằm ở dòng số mười lăm. Làm xong đơn nào, bếp nhờ Kafka dời dải đánh dấu tới đó, giống bạn kẹp thẻ vào quyển truyện trước khi đi ngủ.
Dải đánh dấu nằm bên Kafka, nên bếp tắt cũng không mất. Bật lên, nó hỏi: lần trước tôi tới đâu rồi? Rồi đọc tiếp dòng kế.
Trong lượt chạy này bếp được tắt đàng hoàng, làm xong món trên tay rồi mới nghỉ. Nếu nó sập ngang lúc đang nấu, có thể sẽ có đơn bị làm hai lần, hoặc bị bỏ sót, tùy cách bạn cấu hình. Chuyện đó đáng một bài riêng.

## 11 · duoi-kip · Trả nợ hai mươi đơn · live 6.7 9.2
Hình: Phát lại lượt chạy thật. Hàng 20 đơn ngắn dần, thanh "Bếp làm" đuổi kịp "Khách gửi" ở đơn 43.
Bếp đang nợ hai mươi đơn, mà khách có ngừng gọi đâu. Nợ cũ chưa trả xong, đơn mới đã tới.
May là bếp làm nhanh hơn khách gọi. Hàng chờ ngắn lại từng chút, và tới đơn bốn mươi ba thì hết nợ. Từ lúc bếp làm lại tới lúc đuổi kịp chỉ khoảng một giây rưỡi.
Tính nhẩm cũng ra. Mỗi giây có thêm năm đơn mới, mà bếp làm được chừng hai mươi. Tức là mỗi giây nó trả bớt được mười lăm đơn nợ. Nợ hai mươi thì hơn một giây là xong.
Cuối buổi đếm sổ. Khách gửi sáu mươi, bếp làm đủ sáu mươi, đúng thứ tự khách gửi, không đơn nào làm hai lần.

## 12 · tre-chu-khong-mat · Trễ, nhưng không mất · wait
Hình: Đơn 16 và đồng hồ chạy tới 3,9 giây, bếp sáng, đơn chuyển xanh.
Có ai thiệt không? Có. Người gọi đơn mười sáu phải chờ gần bốn giây mới tới lượt, lâu nhất trong cả buổi. Ở buổi trưa kia, cũng vị khách ấy nhận một dòng báo lỗi rồi đi về.
Có Kafka thì bếp vẫn nghỉ từng ấy giây. Chỉ là đơn của khách tới trễ một chút, chứ không mất.
Đổi lại, có một việc khó hơn trước. Lỡ bếp đọc tới đơn mười sáu mà hết phở thì sao? Khách đã cất điện thoại từ lâu rồi. Lúc này đâu còn báo ngay trên màn hình được nữa, bạn phải nghĩ cách nhắn lại cho họ sau. Đã dùng Kafka thì phải tính trước chuyện đó.
Và cách này chỉ ổn khi bếp nấu nhanh hơn khách gọi. Nếu ngày nào khách cũng gọi nhanh hơn bếp nấu, hàng chờ sẽ dài mãi. Kafka không làm bếp nấu nhanh lên được.
Xong chuyện cái bếp. Nhưng câu hỏi lúc hai giờ chiều thì vẫn còn đó.

## 13 · doc-xong-van-con · Đọc xong vẫn còn · pipe
Hình: Trái là ống, đơn rơi ra là hết. Phải là sổ, dải đánh dấu trượt qua mà dòng vẫn còn; vài dòng cũ mờ dần vì quá hạn.
Nếu Kafka là một cái ống, đơn chui vào đầu này, rơi ra đầu kia, thì hai giờ chiều cái ống đã rỗng. Bếp lấy ra đủ sáu mươi đơn rồi, ứng dụng thống kê có tới cũng chẳng còn gì mà đọc.
Vậy mà nó đọc được cả sáu mươi.
Vì đây là cuốn sổ. Bạn đọc xong một trang, chữ trên trang có biến mất đâu. Thứ duy nhất nhúc nhích là dải đánh dấu của bạn.
Cuốn sổ này quán đặt tên là đơn trưa. Mỗi cuốn có tên riêng như vậy, Kafka gọi là một topic. Đơn hàng một cuốn, thanh toán một cuốn, khỏi lẫn.
Tất nhiên sổ không dày lên mãi. Kafka chỉ giữ trong thời hạn bạn đặt, mặc định là bảy ngày, quá hạn thì dọn, dù đã có người đọc hay chưa. Sếp mà hỏi về buổi trưa tháng trước thì đành chịu.
Còn trưa nay thì mới cách có hai tiếng.

## 14 · hai-dai-danh-dau · Mỗi bên một dấu · readers
Hình: Một cuốn sổ, dải của bếp nằm cuối, dải thống kê chạy từ đầu xuống. Sau đó thêm giao hàng, tích điểm.
Thế là hết bí ẩn. Ứng dụng thống kê mở cuốn sổ đơn trưa ra, đọc từ dòng đầu tới dòng cuối, vừa đọc vừa đếm.
Khoan, nó lật lại từ đầu thì bếp có bị lật theo không? Có phải nấu lại sáu mươi món không?
Không. Mỗi bên khi tới đọc phải xưng một cái tên, gọi là consumer group. Kafka giữ dải đánh dấu theo tên. Dấu của thống kê chạy từ đầu xuống cuối, dấu của bếp vẫn nằm yên.
Có một chi tiết hay làm người mới mất cả buổi chiều. Ứng dụng nào tới với một cái tên mới toanh, mà bạn không dặn gì, thì chỉ đọc được những dòng ghi sau lúc nó tới. Muốn đọc chuyện cũ thì phải dặn nó đọc từ đầu. Quên chỗ này, bạn sẽ ngồi nhìn một màn hình trống và tưởng Kafka làm mất dữ liệu.

## 15 · dem-sai · Đếm sai? Đọc lại · replay
Hình: Bốn cột đếm sai (bún chả gộp vào phở). Xóa số, dải đánh dấu quay về dòng đầu, chạy lại, bốn cột đúng.
Sổ còn đó thì còn gỡ được một chuyện nữa.
Giả sử chiều hôm sau bạn mới phát hiện ứng dụng thống kê có lỗi, đếm nhầm bún chả thành phở. Nếu hồi trưa đơn được gọi thẳng cho bếp mà không ai lưu lại, thì sai rồi là chịu, chẳng còn gì để đếm lại.
Ở đây bạn sửa lỗi, xóa số cũ, kéo dải đánh dấu của nó về dòng đầu, rồi cho đọc lại một lượt. Sáu mươi đơn vẫn nằm đó chờ. Bếp không hay biết, khách cũng không hay biết.
Tuần sau quán thêm giao hàng, thêm tích điểm, cứ việc thêm người đọc. Ứng dụng đặt món không phải sửa một chữ.

## 16 · tat-kafka · Kafka tắt thì sao? · kafka_down
Hình: Kafka tối, đơn rơi xuống đỏ. Sau đó ba máy giữ bản chép, một máy tắt, hai máy vẫn sáng.
Nghe tới đây, ai hơi đa nghi chắc đang muốn hỏi. Bếp tắt thì có Kafka đỡ. Vậy Kafka tắt thì ai đỡ?
Mình cũng thử luôn. Tắt Kafka, gửi một đơn. Bên gửi báo lỗi, và đơn đó không vào đâu cả. Chẳng khác gì lúc gọi thẳng cho bếp.
Nên có Kafka thì vẫn còn chỗ để hỏng, chỉ là giờ nó dồn về một chỗ. Trước đây mình phải lo cho mọi ứng dụng đều chạy cùng lúc, giờ mình lo cho cuốn sổ luôn mở.
Lo cho một chỗ thì dễ làm kỹ hơn. Ngoài thực tế người ta chạy nhiều máy, máy này chép sổ của máy kia, để một máy hỏng thì máy khác đứng ra thay. Mình thử với đúng một máy, nên nó tắt là cả quán tắt theo.

## 17 · khi-nao-dung · Khi nào đừng dùng? · choose
Hình: Trái: khách hỏi "Còn phở không?", gọi thẳng, có câu trả lời ngay. Phải: một đơn qua Kafka tỏa ra ba bên.
Vậy có nên về đổi hết API sang Kafka không? Đừng.
Khách hỏi còn phở không em, họ cần câu trả lời ngay lúc đó. Ghi câu hỏi vào sổ rồi chờ ai rảnh thì đọc, khách bỏ đi mất. Kiểm tra mật khẩu cũng vậy, xem giá cũng vậy. Cần biết kết quả mới đi tiếp được thì cứ gọi thẳng.
Còn nếu chỉ có một bên gửi, một bên nhận, đơn không dày, thì cái bảng với một cột đánh dấu như hồi nãy là đủ. Đừng ngại vì nó đơn giản.
Kafka cũng không miễn phí. Bạn nuôi thêm một hệ thống nữa, phải có người trông, phải lo ổ đĩa, và có khi phải thức dậy lúc nửa đêm vì nó.
Nó đáng tiền khi đơn đã nhận là không được để mất, việc làm trễ một chút cũng không sao, và có nhiều bên cùng cần đọc.
Lần tới có người đòi thêm Kafka, bạn thử hỏi một câu: ngoài bên này ra, còn ai cần đọc những dòng đó nữa không? Nếu cả phòng im lặng, chắc là chưa cần đâu.

## 18 · mot-cau · Kể lại bằng một câu · finale
Hình: 60 ô của buổi trưa đầu: 19 ô đỏ chuyển vàng rồi xanh.
Quay lại bàn cà phê lúc hai giờ chiều. Người ngồi cạnh vẫn đang chờ bạn giải thích.
Bạn chỉ cần nói: Kafka là một cuốn sổ chung. Ai có chuyện thì ghi thêm vào cuối, ai cần thì tự tới đọc, và mỗi bên có dải đánh dấu riêng.
Rồi sao ứng dụng mới tinh kia biết được chuyện buổi trưa? Thì chuyện vẫn nằm trong sổ, nó lật lại từ trang đầu thôi.
Còn mười chín đơn rơi mất ở buổi trưa kia? Có Kafka thì bếp vẫn nghỉ chừng ấy giây. Chỉ là lần này chúng có một chỗ để nằm chờ, thay vì rơi xuống sàn.
Nếu muốn tự tay tắt bếp giữa giờ trưa, bạn chạy lại được cả buổi trưa này, hướng dẫn mình để ở phần mô tả.
Và còn một chuyện mình chưa kể. Hôm nay quán có sáu mươi đơn và một cái bếp. Mai mốt là sáu chục nghìn đơn, bạn thuê thêm hai bếp nữa, cùng đọc một cuốn sổ. Làm sao để ba bếp không cùng nấu một tô phở? Bài sau mình kể tiếp.
