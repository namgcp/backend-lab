# Kafka là gì? Ứng dụng sinh sau vẫn biết chuyện từ đầu trưa

Góc mở: bắt đầu từ cuối câu chuyện. Hai giờ chiều sếp hỏi món bán chạy nhất, một ứng dụng vừa viết xong đọc lại được từng đơn từ đầu trưa.

## 1 · hai-gio-chieu · Món nào bán chạy?

Hình: Quán vắng sau giờ trưa, đồng hồ chỉ 14:00, bong bóng hỏi "Món nào bán chạy nhất?", bên dưới là 60 ô đơn úp mặt.

Tưởng tượng bạn viết phần mềm cho một quán ăn. Hai giờ chiều, khách về hết, bạn vừa pha xong ly cà phê thì sếp đi ngang, hỏi một câu bâng quơ: "Trưa nay món nào bán chạy nhất em nhỉ?"

Bạn khựng lại. Quán có ứng dụng cho khách đặt món, có ứng dụng cho bếp nhận đơn. Còn thống kê thì chưa ai làm. Suốt giờ trưa, chẳng có dòng nào đếm phở hay đếm bún.

Bình thường bạn sẽ trả lời: "Dạ để em làm, từ mai mình có số." Nghĩa là trưa nay coi như bỏ.

Nhưng bạn lại nói: "Sếp đợi em một lát."

## 2 · sinh-sau · Sinh sau, biết đủ

Hình: Một ứng dụng mới sáng đèn, 60 ô lật mặt lần lượt từ ô đầu tiên, gom thành bốn cột: phở bò 24, bún chả 18, cơm tấm 12, bánh mì 6.

Bạn ngồi viết một ứng dụng nhỏ, chỉ biết đếm món. Viết xong, bật lên lần đầu tiên trong đời nó. Chưa tới một phần mười giây sau, kết quả hiện ra.

Phở bò 24 tô. Bún chả 18. Cơm tấm 12. Bánh mì 6. Cộng lại vừa đúng 60 đơn của cả buổi trưa, tính từ đơn đầu tiên.

Sếp có câu trả lời, gật gù đi mất. Còn người ngồi cạnh bạn thì nhíu mày. Lúc khách gọi tô phở đầu tiên, ứng dụng này còn chưa được viết. Không ai gửi gì cho nó cả. Bếp cũng không gửi lại đơn nào, thậm chí không biết là nó tồn tại.

Vậy nó lấy đâu ra chuyện của buổi trưa?

Muốn trả lời, mình phải quay ngược về lúc mười hai giờ. Và phải kể cả một buổi trưa khác, buổi trưa mà quán làm theo cách quen thuộc hơn, rồi mất gần một phần ba số đơn.

## 3 · nguoc-ve-trua · Gọi thẳng cho bếp

Hình: Đồng hồ quay ngược về 12:00. Hai khối "Đặt món" và "Bếp" nối bằng một đường thẳng, một đơn chạy sang, dấu tích chạy về.

Mười hai giờ trưa. Quán có hai ứng dụng. Một cái khách dùng để đặt món, một cái nằm trong bếp.

Khách bấm đặt, ứng dụng đặt món gọi thẳng sang bếp qua REST. Bếp nhận đơn, làm xong thì trả lời, khách thấy chữ thành công. Kiểu này chắc bạn viết cả trăm lần rồi. Dễ viết, dễ hiểu, và ngày thường chạy rất ngon.

Mình đã chạy thử thật một buổi trưa thu nhỏ như vậy. Tất cả 60 đơn, mỗi giây năm đơn, nên cả giờ trưa gói trong khoảng mười hai giây. Bếp thì nhanh, mỗi đơn chỉ mất một phần hai mươi giây. Khách gọi tới đâu bếp làm xong tới đó, còn dư thời gian ngồi chơi.

Mười lăm đơn đầu trôi qua êm ru. Rồi bếp tắt.

## 4 · bep-tat · Bếp nghỉ bốn giây

Hình: Khối bếp tối đi sau ô 15. Các ô 16 đến 34 lần lượt chuyển đỏ, sau đó bếp sáng và ô 35 chuyển xanh.

Chẳng có gì ghê gớm. Ai đó cập nhật phiên bản mới, hoặc máy cần khởi động lại. Chuyện tuần nào cũng có, chỉ xui là rơi đúng giờ trưa.

Đơn 16 bay sang, không ai nghe máy. Khách nhận một dòng báo lỗi. Đơn 17 cũng vậy, rồi 18, rồi 19. Người mới vẫn tới, mỗi người bấm đúng một lần, và ai cũng nhận về đúng dòng chữ đó.

Tới sau đơn 30 mới có người chạy vào bật bếp lên. Nhưng bật lên cũng chưa dùng được ngay, ứng dụng cần chừng một giây để khởi động. Thêm mấy đơn nữa rơi nốt trong một giây ấy.

Bếp nghỉ tổng cộng khoảng bốn giây. Đơn 35 vào được, và từ đó tới hết trưa mọi thứ lại êm như chưa có gì xảy ra.

## 5 · muoi-chin-don · 19 đơn đi đâu?

Hình: 60 ô đơn, 41 xanh, 19 đỏ liền một dải. Bếp sáng nhưng dải đỏ đứng yên.

Hết giờ đếm lại: khách gửi được 41 đơn trên 60. Mười chín đơn hỏng, liền một mạch từ đơn 16 tới đơn 34.

Khó chịu nhất là đoạn sau khi bếp mở lại. Bếp khỏe rồi, đang rảnh, sẵn sàng làm. Mà 19 đơn kia vẫn không quay về. Bếp không hề biết đã có ai gọi. Khách thì thấy lỗi, bỏ sang quán bên cạnh rồi.

Mở nhật ký của bếp ra tìm cũng chẳng thấy gì, vì trong bốn giây đó bếp có chạy đâu mà ghi.

Mình chạy lại lần nữa cho chắc, lần này hỏng 18 đơn. Con số xê dịch một chút, còn cái lỗ thủng thì vẫn nằm y chỗ cũ.

## 6 · chung-so-phan · Sống chết cùng nhau

Hình: Hai khối bị buộc chung một sợi dây. Bếp tối thì "Đặt món" cũng tối theo.

Ngẫm lại thì vô lý. Ứng dụng đặt món có hỏng gì đâu. Nó vẫn chạy, vẫn mở được thực đơn, vẫn nhận được cú bấm của khách. Vậy mà bếp nghỉ là nó cũng coi như nghỉ.

Lý do nằm ở chính cú gọi thẳng. Gọi thẳng đòi hai bên phải cùng khỏe, vào cùng một thời điểm. Giống gọi điện thoại, đầu kia không bắt máy thì câu chuyện dừng ở đó.

Chắc bạn đang nghĩ: thì gọi lại. Lỗi thì đợi một giây, thử lần nữa. Được chứ, và nhiều nơi làm đúng như vậy. Nhưng trong lúc chờ gọi lại, cái đơn nằm ở đâu? Trong bộ nhớ của ứng dụng đặt món. Ứng dụng đó mà khởi động lại thì đơn bay theo. Bếp nghỉ càng lâu, đống đơn ôm trong người càng to.

Rồi mai mốt thêm giao hàng, thêm tích điểm. Mỗi bên lại một cú gọi, lại một chỗ có thể không bắt máy. Người nhận đơn của khách phải lo cho sức khỏe của cả làng.

Trong khi ở quán ăn ngoài đời, đầu bếp ra ngoài năm phút, khách vẫn gọi món được. Họ làm thế nào?

## 7 · ghi-lai-da · Ghi lại đã

Hình: Người phục vụ ghi đơn vào sổ đặt ở quầy. Phía sau, bếp đang tối. Đơn vẫn nằm trong sổ.

Họ ghi ra giấy. Người phục vụ nghe khách gọi, viết vào sổ, rồi quay sang bàn khác. Bếp đang rảnh hay đang bận, cứ lúc nào ngó ra thì đọc sổ mà làm.

Tờ giấy ấy gỡ được sợi dây buộc hai người vào nhau. Người ghi chỉ cần cuốn sổ. Người nấu cũng chỉ cần cuốn sổ.

Kafka làm đúng việc đó. Nó là một phần mềm chạy riêng, đứng giữa, nhận dữ liệu rồi ghi lại, để ai cần thì tới đọc. Máy chủ chạy Kafka, tức là chỗ giữ cuốn sổ, người ta gọi là broker.

Giờ khách bấm đặt, ứng dụng đặt món gửi đơn cho Kafka. Kafka ghi xong, báo lại: có rồi nhé. Tới đây là khách đặt được món. Lời báo đó có nghĩa là đơn đã được giữ lại, còn tô phở thì chưa ai nấu.

Nghe hay đấy. Nhưng bếp tắt thật thì sao?

## 8 · chay-lai · Bếp tắt, đơn vẫn vào

Hình: Cùng 60 ô. Bếp tối sau ô 15, các ô tiếp theo chuyển vàng "đang chờ" và xếp hàng dài ra thay vì chuyển đỏ.

Mình cho chạy lại đúng buổi trưa đó. Vẫn 60 đơn, vẫn mỗi giây năm đơn, bếp vẫn tắt sau đơn 15. Chỉ khác là ở giữa có Kafka.

Đơn 16 tới. Bếp tối om. Kafka ghi lại, báo có rồi nhé. Khách thấy đặt thành công, cất điện thoại, ngồi chờ.

Đơn 17, có rồi nhé. Đơn 18, có rồi nhé. Ứng dụng đặt món thậm chí không biết là bếp đang tắt. Nó chẳng có lý do gì để biết, vì nó có nói chuyện với bếp nữa đâu.

Bên gửi dữ liệu vào Kafka như vậy gọi là producer. Việc của producer kết thúc ngay khi Kafka báo đã ghi.

Hàng chờ thì dài dần ra. Năm đơn, mười đơn, mười lăm đơn. Rồi có người chạy vào bật bếp. Thêm một giây khởi động, bếp sáng đèn, và trước mặt nó là 20 đơn đang chờ.

Chỗ này mình hồi hộp thật. Bếp vừa ngủ dậy, trong đầu trống trơn. Nó sẽ làm từ đâu?

## 9 · dong-ke-tiep · Bếp nhớ chỗ dở

Hình: Cuốn sổ có số dòng. Dải đánh dấu "Bếp" kẹp ngay sau đơn 15. Bếp sáng lại, dải đánh dấu bắt đầu trượt từ đơn 16.

Làm lại từ đơn đầu tiên thì mười lăm người được ăn hai lần. Làm từ đơn mới nhất thì hai chục người ngồi đợi tới tối.

Bếp bắt đầu đúng ở đơn 16.

Nó biết được là nhờ mỗi dòng trong sổ có một số thứ tự. Dòng đầu là số không, dòng sau là số một, cứ thế tăng lên, không ai chen ngang được. Số đó tên là offset. Đọc tới đâu, bếp nhờ Kafka ghi giúp tới đó, giống kẹp một dải đánh dấu vào sách trước khi đi ngủ.

Dải đánh dấu nằm bên Kafka, nên bếp tắt cũng không mất. Bật lên, nó hỏi Kafka: "Lần trước tôi tới đâu rồi?" Rồi đọc tiếp dòng kế.

Lần này bếp được tắt đàng hoàng, kịp kẹp dấu rồi mới nghỉ. Nếu nó chết đột ngột giữa lúc đang nấu, có đơn sẽ bị làm lặp hoặc bị bỏ sót, tùy cách bạn cấu hình. Chuyện đó đáng một bài riêng.

## 10 · duoi-kip · Hàng chờ tan dần

Hình: Hàng 20 ô vàng ngắn dần trong khi ô mới vẫn thêm vào, chạm 0 ở đơn 43. Đồng hồ phụ ghi 1,5 giây.

Bếp đang nợ 20 đơn, mà khách có ngừng gọi đâu. Vừa trả nợ cũ, đơn mới vừa tới.

May là bếp làm nhanh hơn khách gọi. Hàng chờ ngắn lại từng chút, và tới đơn 43 thì hết nợ. Từ lúc mở cửa lại tới lúc đuổi kịp mất khoảng một giây rưỡi.

Cuối buổi đếm sổ: khách gửi được 60 trên 60. Bếp làm đủ 60, đúng thứ tự khách gửi, không đơn nào làm hai lần. Mình chạy lần thứ hai, bên gửi vẫn không hỏng đơn nào.

Có mất gì không? Có. Người gọi đơn 16 phải chờ gần bốn giây mới tới lượt, lâu nhất trong cả buổi. Lúc nãy, cũng vị khách ấy nhận một dòng báo lỗi rồi đi về đói. Kafka không làm bếp bớt nghỉ. Nó đổi một đơn mất thành một đơn trễ.

## 11 · cai-ong · Tưởng là cái ống

Hình: Một cái ống nối hai khối. Đơn chui vào đầu này, rơi ra đầu kia, ống trống không.

Nếu dừng ở đây, bạn sẽ hình dung Kafka là một cái ống. Đơn chui vào đầu này, chạy ra đầu kia, đầu kia bận thì nó nằm tạm trong ống. Mới học ai cũng dễ nghĩ vậy, và với riêng chuyện cái bếp thì nghĩ vậy cũng đủ dùng.

Nhưng thử mang cái ống về lúc hai giờ chiều mà xem. Bếp đã lấy ra đủ 60 đơn. Ống lúc này phải rỗng. Ứng dụng thống kê có ghé tai vào cũng chỉ nghe tiếng gió.

Vậy mà nó đọc được cả 60.

Thế thì mấy đơn đó đâu có đi khỏi Kafka. Bếp đọc xong, chúng vẫn nằm nguyên chỗ cũ.

## 12 · cuon-so · Đọc xong vẫn còn

Hình: Ống biến thành cuốn sổ mở. Dải đánh dấu "Bếp" trượt qua 60 dòng, từng dòng vẫn còn nguyên sau khi trượt qua.

Hãy nghĩ tới cuốn sổ. Bạn đọc một trang, chữ trên trang có biến mất đâu. Thứ duy nhất thay đổi là dải đánh dấu của bạn, nó nhích thêm một trang.

Trong Kafka cũng thế. Ghi là viết thêm một dòng vào cuối sổ. Đọc là nhìn vào một dòng rồi dời dải đánh dấu. Bếp nấu xong tô phở của đơn đầu tiên, dòng của đơn đầu tiên vẫn ở đó.

Mỗi cuốn sổ như vậy có một cái tên, và Kafka gọi nó là topic. Quán có thể mở một topic cho đơn hàng, một topic khác cho chuyện thanh toán, mỗi loại chuyện một cuốn riêng.

Tất nhiên sổ không dày lên mãi. Kafka chỉ giữ dữ liệu trong thời hạn bạn đặt, mặc định là bảy ngày, quá hạn thì dọn, dù đã có người đọc hay chưa. Sếp mà hỏi về buổi trưa tháng trước thì phải xem hồi đó bạn đặt giữ bao lâu.

Còn trưa nay thì mới cách có hai tiếng.

## 13 · nguoi-doc-moi · Hai người, hai dấu

Hình: Một cuốn sổ, hai dải đánh dấu khác màu. Dải "Bếp" ở cuối sổ, dải "Thống kê" vừa kẹp vào dòng đầu rồi chạy một mạch xuống cuối.

Giờ thì chuyện lúc hai giờ chiều hết bí ẩn. Ứng dụng thống kê mở cuốn sổ đơn hàng ra, bắt đầu từ dòng đầu tiên, đọc một mạch tới cuối, vừa đọc vừa đếm.

Những ứng dụng đọc sổ kiểu này gọi là consumer. Bếp là một consumer, thống kê là một consumer nữa. Kafka không chạy theo đưa đơn cho từng người. Ai cần thì tự tới lấy, nhanh chậm tùy sức mình.

Nhưng hai người đọc chung một cuốn, sao không giẫm lên dấu của nhau? Vì mỗi bên xưng một cái tên riêng khi tới đọc. Tên đó là consumer group. Kafka giữ dấu theo tên: nhóm bếp tới dòng cuối rồi, nhóm thống kê thì chưa đọc dòng nào. Thống kê lật lại từ đầu, dấu của bếp vẫn đứng yên.

Có một chi tiết hay làm người mới mất cả buổi chiều. Một nhóm mới toanh, mặc định Kafka chỉ cho đọc những gì tới sau lúc nó bật lên. Muốn nghe chuyện cũ, bạn phải chọn đọc từ đầu. Ứng dụng thống kê lúc nãy đã chọn vậy. Quên chỗ này, bạn sẽ ngồi nhìn một màn hình trống và tưởng Kafka làm mất dữ liệu.

## 14 · khong-phai-bao-ai · Bếp không hề hay biết

Hình: Khối "Đặt món" và "Bếp" giữ nguyên. Quanh cuốn sổ lần lượt mọc thêm "Thống kê", "Giao hàng", "Tích điểm".

Thử làm lại chuyện này bằng cách gọi thẳng. Muốn có thống kê, bạn phải vào ứng dụng đặt món, thêm một cú gọi nữa, rồi phát hành lại. Từ hôm sau mới bắt đầu có số. Còn trưa nay thì bạn đành xin lỗi sếp.

Với cuốn sổ, bên gửi không phải sửa gì. Bếp cũng không phải sửa gì. Tuần sau quán muốn tích điểm cho khách quen, lại thêm một người đọc nữa, với dải đánh dấu của riêng họ.

Bạn có thể cãi: lưu đơn vào một bảng trong cơ sở dữ liệu rồi ai cần cứ vào đọc, cũng được mà. Đúng, và với quán nhỏ thì nên làm vậy. Kafka lấy chính ý tưởng đó, rồi dồn hết sức cho hai việc: ghi thêm vào cuối thật nhanh, và nhớ giúp từng nhóm đang đọc tới đâu. Khi dữ liệu đổ về dồn dập và người đọc cứ đông thêm, tự làm lấy hai việc đó mệt hơn bạn tưởng nhiều.

## 15 · tat-kafka · Nếu Kafka tắt thì sao?

Hình: Cuốn sổ và máy chủ tối đi. Một đơn bay tới, bật ngược lại, chuyển đỏ. Bếp vẫn sáng.

Bếp tắt thì có Kafka đỡ. Kafka tắt thì ai đỡ?

Mình thử luôn. Tắt Kafka, gửi một đơn. Bên gửi báo lỗi ngay, và đơn đó không vào đâu cả. Y hệt lúc gọi thẳng cho bếp, chỉ khác người không bắt máy.

Nên đừng nghĩ có Kafka là hết phụ thuộc. Trước đây ứng dụng đặt món phụ thuộc vào bếp, giờ nó phụ thuộc vào Kafka. Đổi như vậy vẫn có lời, vì bếp thì hay phải sửa, hay phải phát hành lại, còn Kafka chỉ làm mỗi việc giữ sổ và ít khi phải đụng tới. Ngoài thực tế người ta còn chạy nhiều máy chủ, mỗi máy giữ một bản chép, để một máy ngã thì máy khác đứng ra thay. Mình thử với đúng một máy, nên nó ngã là cả quán ngã. Bản chép hoạt động ra sao, mình để dành cho bài sau.

## 16 · khi-nao-khong · Khi nào đừng dùng?

Hình: Khách hỏi "Còn phở không?", mũi tên đi thẳng sang bếp và về ngay. Cuốn sổ đứng ngoài, mờ đi.

Vậy có nên về đổi hết REST sang Kafka không? Đừng.

Khách hỏi "còn phở không em", họ cần câu trả lời ngay lúc đó. Ghi câu hỏi vào sổ rồi chờ ai rảnh thì đọc, khách bỏ đi mất. Kiểm tra mật khẩu cũng vậy, xem giá cũng vậy. Cần biết kết quả mới đi tiếp được thì cứ gọi thẳng.

Rồi còn cái giá phải trả. Bạn nuôi thêm một hệ thống nữa, phải có người trông nó, lo ổ đĩa cho nó, và thức dậy lúc nửa đêm vì nó. Lúc khách thấy đặt thành công, bếp có khi chưa đụng tới đơn. Lỡ hết phở thì phải nghĩ cách báo lại cho khách, chứ không còn trả lời ngay trong cú bấm được nữa.

Và Kafka không làm bếp nấu nhanh hơn. Nếu ngày nào khách cũng gọi nhanh hơn bếp nấu, hàng chờ sẽ dài mãi, tới lúc có đơn quá hạn bị dọn trước khi có người đọc.

Hai ứng dụng nhỏ, nghỉ vài phút chẳng ai phiền, thì gọi thẳng là đủ. Kafka đáng tiền khi chuyện đã xảy ra không được phép rơi mất, và có hơn một người muốn nghe.

## 17 · mot-cau · Nói bằng một câu

Hình: Hai giờ chiều, cuốn sổ mở trên quầy, hai dải đánh dấu, 60 ô xanh. Ghế bên cạnh kéo ra.

Quay lại bàn cà phê lúc hai giờ chiều. Người ngồi cạnh vẫn đang chờ bạn giải thích.

Bạn chỉ cần nói: Kafka là cuốn sổ chung, ứng dụng này ghi chuyện vừa xảy ra vào, các ứng dụng khác tự tới đọc, mỗi bên nhớ chỗ của mình.

Người ta sẽ hỏi tiếp: rồi sao cái ứng dụng mới tinh kia biết được chuyện buổi trưa? Thì chuyện vẫn nằm trong sổ, nó lật lại từ trang đầu thôi.

Nếu muốn tự tay tắt bếp giữa giờ trưa, bạn chạy lại được toàn bộ thí nghiệm này, phần hướng dẫn mình để ở mô tả.

Còn một chuyện mình chưa kể. Hôm nay quán có 60 đơn và một cái bếp. Nếu là sáu chục nghìn đơn, một bếp đọc không xuể, bạn thuê thêm hai bếp nữa cùng đọc một cuốn sổ. Làm sao để ba bếp không cùng nấu một tô phở? Bài sau mình kể tiếp.
