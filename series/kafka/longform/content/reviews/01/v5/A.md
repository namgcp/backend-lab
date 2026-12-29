# Kafka là gì? Chuyện 19 đơn hàng biến mất giữa giờ trưa

Góc mở: Mười chín đơn mất trong bốn giây. Tự tay chế một cuốn sổ để cứu, rồi nhận ra cuốn sổ đó chính là Kafka.

## 1 · mat-don · 19 đơn biến mất

Hình: 60 ô đơn hiện dần theo thời gian thật. Ô xanh nối nhau, rồi 19 ô đỏ liền một mạch, rồi xanh lại.

Giờ trưa, một quán phở nhận đơn qua điện thoại. Sáu mươi đơn đổ về, cứ một phần năm giây lại có một đơn.

Mười lăm đơn đầu chạy ngon lành. Tới đơn thứ mười sáu, phần mềm dưới bếp tắt.

Có người bật nó lên lại gần như ngay lập tức. Tính ra bếp chỉ nghỉ khoảng bốn giây.

Bốn giây thôi, mà mười chín đơn không bao giờ tới được bếp.

Điều làm mình khó chịu là chẳng ai làm gì sai cả. Ứng dụng đặt món vẫn chạy. Mạng vẫn tốt. Bếp cũng đã mở lại.

Vậy mười chín đơn đó đi đâu? Và phải làm thế nào để lần sau bếp có tắt thì cũng không mất đơn nào?

## 2 · goi-thang · Gọi thẳng

Hình: Điện thoại nối thẳng vào bếp bằng một sợi dây. Đơn đi, bếp gật, điện thoại báo xanh.

Bắt đầu từ cách mà gần như ai trong chúng ta cũng sẽ làm đầu tiên.

Khách bấm đặt. Ứng dụng đặt món gọi một API của bếp, kiểu như: có một phở bò, làm nhé. Bếp ghi nhận rồi trả lời: được rồi. Khách thấy dấu tích xanh.

Cách này dễ hiểu, dễ viết, và phần lớn thời gian nó chạy rất tốt.

Nhưng nhìn kỹ thì trong đó có một điều kiện mà ít ai nói ra. Đúng vào khoảnh khắc khách bấm nút, bếp phải đang sống, và phải rảnh tay để trả lời.

Giống như gọi điện thoại. Bạn có chuyện quan trọng tới đâu mà đầu bên kia không bắt máy, thì câu chuyện đó vẫn nằm trong đầu bạn.

## 3 · song-chet · Bếp tắt

Hình: Bếp tối đi. Đơn 16 bay tới, đập vào cửa đóng, rơi xuống. Các đơn sau rơi theo.

Đơn mười sáu gọi xuống bếp đúng lúc không ai bắt máy.

Ứng dụng đặt món nhận về một cái lỗi. Nó đang cầm đơn phở trong tay, và không biết đưa cho ai.

Lập trình viên viết thêm một dòng thông báo: có lỗi xảy ra, vui lòng thử lại sau. Bạn chắc cũng gặp câu này rồi.

Lúc đói bụng mà thấy câu đó, một số người sẽ bấm lại. Số còn lại mở ứng dụng của quán khác.

Và thế là một sự cố ở dưới bếp đã trở thành sự cố ở tay khách hàng. Hai phần mềm khác nhau, có khi do hai nhóm khác nhau viết, mà một bên ngã là bên kia ngã theo.

Bếp cập nhật phiên bản mới, khách thấy lỗi. Bếp quá tải, khách phải ngồi chờ. Mọi chuyện ở dưới bếp, khách đều phải chịu cùng.

## 4 · goi-lai · Gọi lại?

Hình: Điện thoại gọi lại liên tục, chồng đơn trên tay cao dần. Rồi chính điện thoại chớp tắt, chồng đơn đổ hết.

Phản xạ đầu tiên của mình là: thì gọi lại. Lỗi thì đợi một giây, gọi lần nữa, tới khi được thì thôi.

Cách này cứu được mấy cú chập chờn ngắn. Nhưng thử đặt mình vào vị trí ứng dụng đặt món.

Bếp nghỉ bốn giây, trong tay nó đang có mười chín đơn chờ gọi lại, trong khi đơn mới vẫn đổ về. Bếp nghỉ mười phút thì là ba nghìn đơn.

Từng ấy đơn đang nằm ở đâu? Trong bộ nhớ của ứng dụng đặt món. Nó mà khởi động lại đúng lúc này thì ba nghìn đơn kia bay sạch, và lần này không còn ai nhớ là từng có chúng.

Chưa kể lúc bếp vừa mở cửa, tất cả những cuộc gọi lại sẽ ập vào cùng một lúc. Bếp vừa đứng dậy đã bị xô ngã tiếp.

Gọi lại nhiều hơn không giải quyết được gốc của chuyện. Cái mình thiếu là một chỗ để đặt đơn xuống.

## 5 · cuon-so · Một cuốn sổ

Hình: Giữa quầy và bếp xuất hiện một cuốn sổ. Đơn được ghi thành từng dòng, dòng mới luôn nằm cuối.

Thử nhìn sang một quán phở ngoài đời. Người nhận khách đâu có chạy vào bếp, đứng chờ đầu bếp gật đầu rồi mới ra nhận khách tiếp.

Họ ghi đơn vào một cuốn sổ đặt ở giữa. Ghi xong là quay ra với khách.

Đầu bếp rảnh tay thì nhìn vào sổ, làm dòng kế tiếp. Đầu bếp đi rửa mặt hai phút, sổ vẫn nằm đó. Quay lại, đọc tiếp từ chỗ đang dở.

Người ghi không cần biết đầu bếp đang ở đâu. Đầu bếp cũng không cần biết ai đã ghi.

Để cuốn sổ này dùng được, mình chỉ cần giữ hai luật. Luật thứ nhất, đơn mới luôn ghi xuống cuối, không chen ngang, không sửa dòng cũ. Luật thứ hai, đọc xong không xé trang.

Luật thứ hai nghe hơi lạ. Làm xong rồi thì giữ lại làm gì? Cứ để câu hỏi đó ở đây, lát nữa nó sẽ cho mình một món quà.

## 6 · kafka · Đó là Kafka

Hình: Cuốn sổ biến thành máy chủ có chữ Kafka, các dòng vẫn còn nguyên bên trong. Tên producer và consumer hiện dưới hai bên.

Bây giờ hãy tưởng tượng cuốn sổ ấy là một phần mềm. Nó chạy trên máy chủ riêng, ghi dữ liệu xuống ổ đĩa, và cho rất nhiều ứng dụng cùng ghi, cùng đọc.

Đó là Kafka.

Bên ghi đơn vào sổ, ở đây là ứng dụng đặt món, người ta gọi là producer. Bên mở sổ ra đọc, ở đây là bếp, gọi là consumer.

Còn cái máy chủ đang giữ cuốn sổ có tên là broker. Khi ai đó nói con broker bị đầy ổ đĩa, họ đang nói về cái máy này.

Một broker giữ được nhiều cuốn sổ: sổ đơn hàng, sổ thanh toán, sổ giao hàng. Mỗi cuốn như vậy là một topic. Cuốn của mình tên là đơn trưa.

Bốn cái tên, và bạn thấy đấy, không có cái nào khó. Cái đáng thử là: có cuốn sổ rồi, bốn giây kia còn đáng sợ không?

## 7 · chay-lai · Làm lại từ đầu

Hình: Lưới 60 ô trống. Đường đi giờ có Kafka ở giữa. Hai dải: "Khách gửi" và "Bếp làm" cùng xanh song song tới đơn 15.

Mình chạy lại đúng giờ trưa ấy. Vẫn sáu mươi đơn, vẫn nhịp đó. Bếp vẫn tắt sau đơn mười lăm, và vẫn được bật lại vào cùng thời điểm.

Mình chỉ đổi một thứ. Ứng dụng đặt món không gọi xuống bếp nữa, mà ghi đơn vào Kafka.

Đơn một, ghi. Bếp đọc, bếp làm. Đơn hai, ghi. Bếp đọc, bếp làm. Lúc cả hai cùng sống thì chẳng thấy khác gì cách cũ.

Đơn mười lăm. Bếp tắt.

## 8 · van-gui · Bếp tắt, đơn vẫn vào

Hình: Bếp tối. Đơn vẫn bay vào Kafka, hàng chờ dài dần: 5, 10, 20. Dải "Khách gửi" vẫn xanh, dải "Bếp làm" đứng yên.

Đơn mười sáu tới. Ứng dụng đặt món ghi vào Kafka, Kafka đáp: đã nhận.

Khách thấy dấu tích xanh.

Đơn mười bảy cũng xanh. Mười tám, mười chín, hai mươi. Suốt bốn giây đó, không một khách hàng nào biết là dưới bếp đang tối đèn.

Ứng dụng đặt món cũng không biết. Nó không cần biết. Việc của nó là ghi đơn vào sổ, và cuốn sổ thì vẫn mở.

Còn trong sổ, các đơn chưa ai làm cứ dài thêm. Tới lúc bếp sáng đèn trở lại, có đúng hai mươi đơn đang xếp hàng.

## 9 · duoi-kip · Đuổi kịp

Hình: Bếp sáng. Hàng chờ 20 đơn rút ngắn rất nhanh trong khi đơn mới vẫn vào. Dải "Bếp làm" đuổi tới dải "Khách gửi" ở đơn 43.

Bếp mở mắt ra, và nó làm đơn mười sáu.

Nó không làm lại đơn số một, cũng không nhảy tới đơn mới nhất. Nó làm đúng cái đơn đang dở lúc nó tắt đèn.

Mười sáu, mười bảy, mười tám, cứ thế làm bù. Trong lúc ấy khách vẫn đặt thêm, nhưng bếp này làm nhanh gấp bốn lần tốc độ khách đặt, nên hàng chờ ngắn lại rất nhanh.

Khoảng một giây rưỡi sau, tới đơn bốn mươi ba, bếp đuổi kịp. Từ đó trở đi lại có đơn nào làm đơn nấy, như chưa từng có chuyện gì.

Hết giờ trưa mình đếm lại. Khách gửi sáu mươi. Bếp làm sáu mươi. Đúng thứ tự, không sót đơn nào, không làm lặp đơn nào.

Mười chín đơn mất lúc nãy, giờ là không.

## 10 · cai-gia-cho · Đổi lấy cái gì?

Hình: Đơn 16 với chiếc đồng hồ chạy tới gần 4 giây. Dấu tích xanh ở Kafka, dấu hỏi ở bếp.

Nhưng có một người vẫn chịu thiệt, là khách của đơn mười sáu. Đơn của họ nằm trong sổ gần bốn giây mới tới lượt.

Nghĩa là bốn giây mất điện không biến đi đâu cả. Trước kia nó là đơn bị mất. Bây giờ nó thành đơn phải chờ.

Với món phở, mình đổi ngay không cần nghĩ. Chờ thêm bốn giây thì chẳng ai bỏ đi.

Và cũng từ đây, dấu tích xanh mang một nghĩa khác. Lúc gọi thẳng, xanh nghĩa là bếp đã nhận. Lúc đi qua Kafka, xanh nghĩa là đơn đã nằm trong sổ. Phở thì có thể còn chưa ai động tới.

Rất nhiều lỗi khi mới dùng Kafka bắt đầu từ chỗ nhầm hai cái xanh này. Màn hình báo khách là món đang được nấu, trong khi bếp còn chưa mở cửa. Nên câu báo cho khách phải đổi theo: quán đã nhận đơn của bạn.

## 11 · offset · Nhớ bằng cách nào?

Hình: Cuốn sổ có số dòng bên lề. Một dải đánh dấu màu của bếp kẹp ở dòng 15. Bếp tắt, dải đánh dấu vẫn nằm đó.

Có một chi tiết mình muốn quay lại. Bếp vừa khởi động lại, trong đầu nó trống trơn. Sao nó biết phải bắt đầu từ đơn mười sáu?

Vì trong sổ, dòng nào cũng có số. Dòng đầu là số không, dòng sau là một, rồi hai, cứ thế tăng lên. Con số đó gọi là offset.

Làm xong một đơn, bếp báo cho Kafka: tôi đọc tới đây rồi nhé. Kafka kẹp lại một dải đánh dấu, đúng như bạn kẹp thẻ vào quyển truyện trước khi đi ngủ.

Dải đánh dấu nằm bên phía cuốn sổ, không nằm trong đầu bếp. Bếp tắt đi, bật lại, thậm chí chuyển sang máy khác, chỉ cần hỏi: lần trước tôi đọc tới đâu? Rồi đọc tiếp.

Trong lượt chạy này bếp được tắt đàng hoàng, làm xong món trên tay rồi mới nghỉ. Nếu nó ngã ngang khi đang nấu dở, dải đánh dấu có thể lệch một chút, và sẽ có đơn bị làm lại. Chuyện đó đủ hay để dành hẳn một bài.

## 12 · mon-qua · Ứng dụng đến muộn

Hình: Giờ trưa đã xong, bếp nghỉ. Một ứng dụng thống kê mới tinh xuất hiện bên dưới, lật sổ về dòng đầu, bốn cột món mọc lên.

Giờ là lúc mở món quà của luật thứ hai: đọc xong không xé trang.

Giờ trưa kết thúc. Chủ quán hỏi một câu rất bình thường: trưa nay món nào bán chạy nhất?

Lúc trưa chưa ai nghĩ tới câu này. Không có ứng dụng thống kê nào, và cũng không ai dặn bếp phải đếm.

Nếu các đơn được gọi thẳng xuống bếp, thì giờ này chỉ còn cách đi xin dữ liệu của bếp, nếu bếp có lưu.

Nhưng cuốn sổ vẫn còn đủ sáu mươi dòng. Mình viết một ứng dụng thống kê mới toanh, cho nó mở sổ từ dòng đầu tiên.

Chưa tới một phần mười giây sau nó có câu trả lời. Hai mươi bốn phở bò, mười tám bún chả, mười hai cơm tấm, sáu bánh mì.

Một ứng dụng sinh ra vào buổi chiều mà biết rõ từng đơn của buổi trưa. Bếp không phải sửa một chữ. Ứng dụng đặt món còn không biết là có thêm người đọc.

## 13 · hai-nguoi-doc · Mỗi người một dải đánh dấu

Hình: Cùng một cuốn sổ, hai dải đánh dấu hai màu: bếp ở cuối, thống kê chạy từ đầu tới cuối. Thêm bóng mờ của giao hàng, tích điểm.

Vậy ứng dụng thống kê đọc lại từ đầu, bếp có bị kéo về đầu theo không? Có phải nấu lại sáu mươi tô phở không?

Không. Vì mỗi bên có dải đánh dấu của riêng mình. Bếp kẹp dải của bếp, thống kê kẹp dải của thống kê. Lật tới đâu là việc của từng người.

Trong Kafka, mỗi bên đọc có tên riêng như vậy gọi là một consumer group. Khác tên thì khác dải đánh dấu, không ai đụng vào ai.

Đến đây mới thấy cái hay thật sự của việc đặt cuốn sổ ở giữa. Mai mốt quán làm thêm phần giao hàng, thêm tích điểm cho khách quen, thì cứ thêm người đọc. Chỗ nhận đơn không phải sửa để gọi thêm ai.

Với cách gọi thẳng, mỗi người nghe mới là thêm một cuộc gọi, và thêm một chỗ có thể không bắt máy.

## 14 · hang-doi · Không phải ống nước

Hình: Trái: đường ống, tin rơi ra là hết. Phải: cuốn sổ, tin vẫn còn sau khi đọc. Trang cũ nhất mờ dần theo đồng hồ.

Nhiều người lần đầu nghe về Kafka sẽ hình dung một đường ống. Tin nhắn đi vào đầu này, rơi ra đầu kia, thế là hết.

Hình dung như thế thì sẽ không hiểu nổi vì sao ứng dụng buổi chiều lại đọc được đơn buổi trưa.

Cứ nghĩ tới cuốn sổ. Người ghi thì ghi xuống cuối, người đọc thì tự lật, và trang giấy không mất đi vì đã có người đọc.

Tất nhiên sổ không dày vô hạn. Kafka dọn những trang cũ theo thời hạn mình đặt, mặc định là bảy ngày. Ai nghỉ lâu hơn hạn đó thì lúc quay lại sẽ thiếu trang.

## 15 · kafka-chet · Kafka tắt thì sao?

Hình: Kafka tối đi. Đơn bay tới rơi xuống. Rồi một máy Kafka thành ba máy, một máy tắt, hai máy còn sáng.

Nghe tới đây, nếu bạn hơi đa nghi thì chắc đang có một câu muốn hỏi. Bếp tắt thì có Kafka đỡ. Vậy Kafka tắt thì ai đỡ?

Mình cũng thử luôn. Tắt Kafka rồi đặt một đơn. Lỗi ngay, đơn không vào đâu cả.

Cho nên Kafka không làm rủi ro biến mất. Nó gom rủi ro về một chỗ. Trước đây mình phải lo cho mọi ứng dụng đều sống, giờ mình phải lo cho cuốn sổ luôn sống.

Lo cho một chỗ thì dễ làm kỹ hơn. Ngoài thực tế người ta không chạy một máy Kafka, mà chạy một nhóm vài máy, chép sổ cho nhau. Một máy hỏng, máy khác còn bản chép thì đứng ra thay. Mình sẽ dựng đúng cảnh đó ở phần sau của loạt bài.

## 16 · khi-nao · Khi nào đừng dùng?

Hình: Bên trái: khách chờ câu trả lời "còn bàn không?" với đường gọi thẳng. Bên phải: một đơn tỏa ra bếp, giao hàng, tích điểm qua Kafka.

Vậy có nên đem Kafka vào mọi chỗ không? Mình thì không.

Khách hỏi: quán còn bàn không? Họ đang đứng chờ câu trả lời. Ghi câu hỏi đó vào sổ rồi đợi ai rảnh thì đọc là sai việc. Chỗ này cứ gọi thẳng.

Hệ thống của bạn chỉ có hai phần, lượng việc ít, lỗi thì chạy lại được? Một bảng trong cơ sở dữ liệu có khi là đủ. Thêm Kafka là thêm một hệ thống phải theo dõi, phải nâng cấp, và phải có người dậy lúc hai giờ sáng khi nó hỏng.

Kafka đáng giá khi việc có thể làm sau một chút mà không được phép mất. Và khi cùng một chuyện xảy ra, có nhiều bên muốn biết.

Một đơn hàng vừa đặt là ví dụ rất đẹp. Bếp cần biết, giao hàng cần biết, tích điểm cần biết, và không ai trong số họ bắt khách phải đứng đợi.

## 17 · ket · Bốn giây ấy

Hình: Trở lại lưới 60 ô của cảnh 1, 19 ô đỏ lần lượt chuyển vàng (chờ) rồi xanh.

Quay lại với bốn giây ban đầu.

Bếp vẫn tắt, vẫn đúng bốn giây đó. Kafka không làm cho bếp khỏe hơn chút nào.

Nó chỉ cho mười chín đơn kia một chỗ để nằm chờ, thay vì rơi xuống sàn.

Nếu ngày mai có ai hỏi bạn Kafka là gì, bạn cứ kể về một cuốn sổ đặt giữa các ứng dụng. Bên nào có chuyện thì ghi xuống cuối, bên nào quan tâm thì tự mở ra đọc, và mỗi người tự nhớ mình đọc tới đâu.

Toàn bộ giờ trưa này bạn có thể tự chạy lại trên máy, đường dẫn mình để ở phần mô tả. Thử tắt bếp lâu hơn mình xem hàng chờ dài tới đâu.

Còn một chỗ mình cố tình lướt qua. Cuốn sổ chỉ có một người ghi xuống cuối thì dễ rồi. Nhưng khi có hàng triệu dòng và cả trăm người cùng ghi, một cuốn sổ sẽ không đủ. Lúc đó Kafka xé nó ra thành nhiều cuốn nhỏ, và chuyện thứ tự bắt đầu thú vị. Hẹn bạn ở bài sau.
