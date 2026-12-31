# "Đơn của chị tới quán chưa em?" Khi Kafka không trả lời, phần mềm biết nói gì với khách

Góc mở: chị Thu, mẹ của cô bé đeo cặp, hỏi qua điện thoại một câu rất dễ: đơn của chị tới quán chưa em? Bạn là người viết ra cái phần mềm đó, và bạn nhận ra mình không trả lời được. Cả bài là đường đi tới một câu "em chưa biết" cho đàng hoàng.

## 1 · em-chua-biet · Tới quán chưa em? · she_asks_again
Hình: Chị Thu dưới hầm xe, điện thoại mở loa ngoài, vòng xoay quay trên nút đặt món. Ở quán, Khoa đưa điện thoại cho bạn. Quyển đơn trống ở dòng cuối.
Trong điện thoại, chị Thu hỏi lại lần nữa: đơn của chị tới quán chưa em?
Chị là mẹ của cô bé đeo cặp. Khuya thứ Hai, chị còn đứng dưới hầm xe bệnh viện, mở loa ngoài nói chuyện với quán, mắt thì nhìn cái vòng xoay trên màn hình đặt món. Con bé ở nhà, chưa ăn gì.
Khoa đưa điện thoại qua cho bạn, nói nhỏ: anh viết phần mềm, anh trả lời giùm em.
Bạn mở máy ra coi. Trong quyển chưa có đơn nào tên Thu. Còn ứng dụng thì đã gửi đơn đi, và đang đợi Kafka trả lời.
Cái đợi đó là do chính bạn thêm vào. Hồi chú Thịnh dắt cả họ tới mà quán không có đơn, bạn đã sửa: Kafka trả lời rồi thì mới được nói với khách là đã nhận. Sửa xong bạn ngủ rất ngon. Bữa nay mới lòi ra cái phần bạn chưa nghĩ tới. Nó không trả lời thì mình nói gì?
Bạn nói: dạ, em chưa biết.
Chị Thu im một chút, rồi hỏi, giọng không hề giận: em viết ra nó mà em còn chưa biết, thì chị hỏi ai bây giờ?

## 2 · oan-cho-cai-ham · Đường có hai khúc · two_stretches
Hình: Chị Thu đi lên cổng, vạch sóng đầy, vòng xoay vẫn quay. Đường đi hiện hai khúc: điện thoại tới ứng dụng sáng, ứng dụng tới Kafka tối. Đồng hồ chạy tới 2 phút.
Bạn xin chị đi lên khỏi hầm, coi có phải tại sóng yếu không. Chị vừa leo dốc vừa thở. Lên tới cổng bệnh viện, sóng đầy vạch, mà cái vòng vẫn xoay.
Vậy là cái hầm bị oan.
Đường đi của một đơn có hai khúc. Khúc đầu từ điện thoại của chị tới ứng dụng của quán. Khúc sau từ ứng dụng tới Kafka. Mình không đo khúc điện thoại, chỉ suy ra rằng mất lời đáp ở khúc nào thì người đợi cũng khó y như nhau. Còn khúc sau là phần của bạn, nên mình dựng lại khúc đó.
Bạn đang dò dở thì chị Thu la lên: nó hết xoay rồi em! Nó ghi là lỗi, mời đặt lại.
Từ lúc chị bấm tới lúc đó là hai phút. Đứng ở cổng bệnh viện nhìn cái vòng quay, hai phút lâu lắm.
Chị hỏi: vậy chị bấm lại nghe? Máy nó biểu vậy.
Bạn đáp: dạ, chị bấm đi.
Lúc này đường tới Kafka đã thông. Chị bấm, dấu xanh hiện ra liền. Nửa tiếng sau con bé gọi khoe mẹ, một tô hủ tiếu, còn nóng. Khoa tắt đèn quầy, cả quán đi ngủ.

## 3 · giay-hen · Tờ giấy hẹn · the_claim_slip
Hình: Ứng dụng đưa thẻ đơn vào khe, nhận ra tờ giấy hẹn còn trắng. Dây đứt 8 giây, 16 thẻ xếp hàng; dây nối lại, 16 dòng sáng. Vòng hạn từ 2 phút rút còn 6 giây.
Sáng thứ Ba, Khoa vẫn còn thắc mắc. Cậu hỏi: trong hai phút đó, ứng dụng của mình cầm cái gì trong tay vậy anh?
Cầm một tờ giấy hẹn. Bạn đem áo ra tiệm giặt, người ta đưa cho bạn tờ giấy, chứ áo thì chưa có. Trong phần mềm, lệnh gửi cũng vậy. Gọi xong, Spring đưa lại cho bạn một kết quả sẽ có sau. Lúc đầu tờ giấy còn trắng, về sau nó mới hiện ra thành công hoặc lỗi.
Trong lúc giấy còn trắng, thư viện Kafka nằm bên trong ứng dụng vẫn làm việc. Mất đường thì nó tự nối lại, rồi tự gửi lại. Mình dựng một quán thu nhỏ, cho đường tới Kafka đứt tám giây, trong khi mười sáu người khách cứ bấm đều đều.
Mạng về, đơn nào cũng vào quyển, mỗi đơn đúng một dòng. Người bấm ngay lúc dây đứt phải đợi chừng chín giây, rồi cũng thấy dấu xanh. Chẳng ai phải động tay vào.
Đứt lâu quá thì nó mới chịu thua. Cái hạn đó tên là delivery timeout, mặc định là hai phút. Chính là hai phút của chị Thu.
Khoa nói: để người ta đứng ngoài cổng hai phút, tội quá anh.
Bạn rút hạn đó xuống còn sáu giây.

## 4 · an-toi-hai-to · Tối thứ Tư · wednesday_two_bowls
Hình: Màn hình y như thứ Hai: lỗi, mời đặt lại. Chị Thu bấm, dấu xanh. Trên bàn cô bé, hai tô hủ tiếu. Kệ của quán có hai ô khác mã đều sập chốt.
Tối thứ Tư, chị Thu lại trực. Chị lại đặt cho con một tô hủ tiếu, và cái vòng lại xoay.
Lần này chỉ sáu giây. Rồi hiện lên đúng câu bữa trước: lỗi, mời đặt lại. Chị khỏi cần gọi quán, chị rành rồi. Chị bấm lại, dấu xanh hiện ra, chị cất điện thoại đi thay ca.
Một lát sau con bé gọi: mẹ ơi, sao bữa nay mình ăn tới hai tô?
Khoa chạy vào coi cái kệ, chỗ mỗi mã đơn có một ô, nấu xong đặt vô là chốt sập. Kệ không làm gì sai. Hai tô nằm ở hai ô, vì hai lần bấm là hai mã đơn khác nhau. Trong quyển cũng có hai dòng, cùng tên chị Thu.
Bạn gọi lại xin lỗi. Chị cười xòa: tô kia để sáng mai con bé ăn. Rồi chị nói thêm: mà chị làm y như cái máy chỉ thôi nha em.
Bạn nghe mà nóng cả tai. Mấy chữ mời đặt lại đó là do bạn viết.
Khoa ngồi xuống, đặt hai tối cạnh nhau. Vẫn người đó, món đó, vẫn câu lỗi đó, vẫn bấm lại một lần. Thứ Hai một tô. Thứ Tư hai tô.

## 5 · chu-hoac · Đọc tới chữ "hoặc" · the_word_or
Hình: Hai điện thoại cạnh nhau, hai dòng log giống hệt, vài chữ gốc: "has not been sent, or no server response". Chữ "or" sáng dần lên.
Sáng thứ Năm, mình dựng lại cả hai tối đó trên quán thu nhỏ, cùng cái hạn sáu giây, rồi đưa cho bạn hai dòng log.
Bạn rà từng chữ, như người ta so chữ ký. Hai dòng giống nhau hoàn toàn, chỉ khác tên quyển, vì mỗi buổi mình dùng một quyển riêng.
Khoa nói: em đọc tiếng Anh không rành, anh dịch cho em nghe đi.
Bạn dịch, chậm thôi. Đã hết giờ. Đơn này chưa được gửi đi. Hoặc là, đã gửi rồi, mà chưa nghe trả lời.
Khoa chặn lại: khoan, hoặc hả anh? Máy móc mà cũng nói hoặc?
Bạn đọc lại dòng đó. Câu này trong nghề bạn gặp hoài, mà lần nào mắt cũng dừng ở chỗ hết giờ, rồi tự hiểu là đơn hỏng. Chưa lần nào bạn đọc tới chữ hoặc.
Hóa ra nó chưa từng nói đơn của chị Thu bị hỏng. Nó khai rất thật là nó không biết. Người dịch chữ không biết thành chữ lỗi, rồi mời khách đặt lại, là bạn.

## 6 · di-theo-cai-don · Đi theo cái đơn · follow_the_order
Hình: Sợi dây hai làn. Thứ Hai: cả hai làn đứt, quyển trống. Thứ Tư: thẻ đơn chạy qua làn đi, vào quyển; lời đáp chạy về rồi rớt giữa đường. Bộ đếm lượt tới nhảy lên 9.
Câu lỗi hết chuyện để kể thì mình đi theo cái đơn. Mình đặt một chương trình đứng giữa ứng dụng với Kafka, đơn đi qua hay lời đáp đi về nó đều thấy.
Ở buổi dựng lại tối thứ Hai, dây đứt cả hai chiều. Đơn chưa lần nào tới được Kafka. Lúc máy báo lỗi, quyển trống trơn. Bấm lại thì được một dòng, một tô, vừa đủ.
Ở buổi của tối thứ Tư, mình để chiều đi thông, chỉ chặn chiều về. Khách vừa bấm, chừng một phần trăm giây sau đơn đã nằm trong quyển. Kafka ghi xong, trả lời đàng hoàng: tôi nhận rồi. Rồi câu đó rớt dọc đường.
Gần trọn sáu giây còn lại, ứng dụng ngồi đợi một câu đã được nói ra.
Bạn từng gọi điện dặn ai chuyện gì, vừa dặn xong thì mất tiếng chưa? Người ta nghe kịp hay chưa, đứng ở đầu dây bên này thì chịu. Ứng dụng cũng đứng ở đầu dây bên này. Trong tay chỉ có câu hết giờ đó, nó không cách nào phân biệt được hai tối.
Vậy câu em chưa biết, bữa bạn nói với chị Thu, là câu đúng nhất trong cả tối thứ Hai.
Khoa vẫn dán mắt vào mấy dòng ghi chép. Cậu chỉ tay: anh ơi, trong sáu giây đó, đơn của chị tới Kafka đâu phải một lần. Nó tới chín lần.

## 7 · chin-lan-mot-dong · Chín lần, một dòng · nine_knocks_one_line
Hình: Thẻ đơn chạy qua chín lần, lần nào cũng đóng cùng con số 1. Quyển chỉ sáng một dòng; từ lần hai Kafka lắc đầu, trả lời "có rồi".
Chín lần, là do phần mềm gửi lại. Chưa nghe trả lời thì nó gửi nữa. Lần nào đơn cũng tới nơi, lần nào lời đáp cũng rớt.
Khoa hỏi: vậy sao lần bấm đó chỉ có một dòng trong quyển?
Vì Kafka nhận ra người quen. Trước khi đơn đi, thư viện đóng lên đó một con số thứ tự. Lúc gửi lại, nó giữ nguyên con số cũ. Kafka thấy con số này ghi rồi thì khỏi ghi nữa, chỉ trả lời: đơn này tôi có rồi.
Trong nghề gọi chuyện đó là idempotence, bà con với chữ idempotent của cái kệ hôm trước. Lớp này được bật sẵn. Nó đứng gác cho quán từ ngày đầu, mà cả bạn cũng không hay.
Mình thử thêm một buổi nhẹ nhàng hơn. Tám khách, mỗi người bấm một lần, và chỉ có lời đáp của người thứ năm là bị rớt.
Phần mềm gửi lại đơn đó, nhanh tới mức khách không thấy gì. Tám dấu xanh, tám dòng.
Khoa gật gù: vậy là có người chống dư giùm mình từ ngoài cửa, trước cả cái kệ.

## 8 · dong-du-ra · Dư đúng một dòng · one_extra_setting
Hình: Hai tờ cấu hình chồng lên nhau, lệch một dòng: acks = 1. Rồi thẻ chạy qua chín lần không còn con số đóng dấu; quyển dài ra chín dòng, điện thoại vẫn hiện lỗi.
Chiều thứ Năm, bạn nhận được thư của Phúc. Sếp sắp mở quán thứ hai bên kia cầu, Phúc lo phần mềm bên đó, nhờ bạn coi giùm bản cấu hình.
Bạn đặt nó cạnh bản của quán mình. Giống hết, chỉ dư ra một dòng: acks bằng một.
Acks là lời mình dặn Kafka: ghi tới mức nào thì hẵng trả lời tôi. Không dặn gì thì mặc định là all, mức kỹ nhất. Phúc để mức một, chép từ một dự án cũ.
Mình bỏ đúng dòng đó vào quán thu nhỏ, chạy lại buổi tám khách. Vẫn rớt lời đáp của người thứ năm, vẫn tám dấu xanh. Lần này quyển có chín dòng. Đơn thứ năm nằm trong đó hai lần.
Rồi mình chạy lại kiểu hỏng của tối thứ Tư, lời đáp nào cũng rớt. Người khách chỉ bấm một lần. Sáu giây sau máy báo lỗi, người đó cất điện thoại, không bấm thêm.
Bạn mở quyển ra đếm. Bấm một lần, bị báo lỗi, mà có chín dòng.
Khoa lẩm nhẩm: chín dòng này cùng một mã, bên mình còn có cái kệ đỡ. Rồi cậu ngước lên: mà bên Phúc làm gì có kệ?

## 9 · noi-nho-qua · Ai tắt nó vậy? · the_quiet_notice
Hình: Phúc và bạn hai đầu điện thoại, tờ cấu hình không có chữ nào về chống trùng. Bảng hỏi ứng dụng đang chạy: chống trùng, tắt. Một dòng log mờ giữa nhiều dòng sáng dần lên.
Bạn gọi liền qua cầu, hỏi Phúc: em tắt lớp chống trùng hả?
Phúc thề là không. Cậu đọc lại nguyên bản cấu hình qua điện thoại, từ trên xuống dưới. Đúng là không có chữ nào nói về chống trùng.
Quán mình có thói quen rồi: đừng tin tờ cấu hình, hỏi thẳng cái ứng dụng đang chạy. Hỏi thì nó đáp: chống trùng, đang tắt.
Chẳng ai tắt cả. Lớp đó cần acks ở mức all thì mới làm việc được. Thấy acks bị đổi thành một, thư viện tự cất nó đi. Mà nó cũng có báo chứ. Đúng một dòng lúc khởi động, ghi ở mức thông tin, đại ý là: vì acks bằng một, tôi tắt chống trùng nghe. Rồi ứng dụng mở lên như thường.
Phúc tìm ra dòng đó, nói: nó có nói thiệt anh ơi, mà nói nhỏ quá.
Acks bằng một không phải là cấm kỵ. Có nơi người ta cân nhắc rồi chọn nó. Còn Phúc thì tưởng mình sửa một thứ, ai dè mất luôn thứ thứ hai.
Đầu dây bên kia, Phúc ngập ngừng: vậy anh coi giùm em luôn quầy nước. Ở đó em để acks bằng số không.

## 10 · muoi-hai-dau-xanh · Mười hai dấu xanh · twelve_green_ticks
Hình: Mười hai điện thoại đều dấu xanh. Quyển hiện từng dòng rồi dừng ở sáu. Sáu người khách mờ đi, dấu xanh vẫn sáng trên tay, ghi "dòng -1".
Acks bằng số không là dặn Kafka: khỏi trả lời tôi.
Mình dựng cái quầy nước đó. Mười hai người khách lần lượt bấm. Ở khúc giữa, mình cho đường dây câm gần ba giây, nghĩa là dây còn đó, mà nói gì vào cũng mất.
Cả mười hai người có dấu xanh trong nháy mắt. Trong quyển có sáu đơn.
Sáu người còn lại đang ngồi đợi một ly nước mà không ai biết là phải pha. Không có lỗi nào được báo về.
Thường thì tờ giấy hẹn báo thành công sẽ ghi luôn đơn nằm ở dòng nào trong quyển. Bạn lật mấy tờ của quầy nước ra coi. Tờ nào cũng ghi dòng âm một. Chính nó cũng không biết đơn nằm đâu.
Khoa nói: mà mình sửa rồi mà anh, phải đợi Kafka trả lời rồi mới nói với khách.
Quầy này cũng đợi đó chứ. Nhưng đã dặn người ta khỏi trả lời, thì đợi cái gì? Chữ thành công chỉ đáng tin tới mức cái mình chịu đợi.
Mình để lại mặc định, cho dây câm y như vậy. Đủ mười hai đơn, người lâu nhất đợi gần ba giây.
Phúc xóa cả hai dòng acks trong lúc bạn còn chưa cúp máy.

## 11 · hai-kieu-lam-lai · Gửi lại, bấm lại · resend_or_press_again
Hình: Chị Thu đứng ở quầy với cái cà mèn. Hai luồng thẻ: phần mềm gửi lại, cùng con số, một dòng; khách bấm lại, con số mới, thêm dòng. Rồi ba lần bấm, ba dòng, ba tô.
Trưa thứ Sáu, chị Thu ghé quán trả cái cà mèn. Chị hỏi thẳng: tối nay chị lại trực. Máy mà báo lỗi nữa thì chị có bấm không em?
Khoa nhanh miệng: chị bấm đi, Kafka có con số thứ tự, nó nhận ra liền.
Bạn kéo tay cậu. Tối thứ Tư, con số đó vẫn làm việc đàng hoàng. Nó gạt được tám lượt gửi dư, vậy mà tô thứ hai vẫn ra tới bàn.
Phần mềm gửi lại thì cầm theo con số cũ, nên Kafka nhận ra. Còn chị Thu bấm lại là ứng dụng gọi lệnh gửi thêm lần nữa, và đơn được đóng một con số mới. Với Kafka, đó là một đơn khác, dù bên trong giống nhau từng chữ.
Nó làm vậy cũng phải. Lỡ con bé rủ bạn về nhà, chị muốn đặt hai tô thật thì sao?
Mình thử một người sốt ruột hơn chị. Dây đứt tám giây, người đó bấm ba lần. Mạng về, cả ba lần đều được nhận. Ba dòng, ba tô.
Buổi đó chẳng có gì hỏng hết. Khách nói ba lần, quán nghe ba lần.

## 12 · mot-ma-thoi · Vẫn là đơn cũ · same_order_same_slot
Hình: Mã đơn được dán vào giỏ hàng ngay lúc mở. Hai thẻ cùng mã vào quyển thành hai dòng, đi tới kệ; tô thứ hai chạm ô đã sập chốt, dội ra.
Chị Thu nghe xong thì nói: nhưng chị bấm lại là chị lo cho cái tô hồi nãy, chứ chị đâu có gọi tô khác.
Bạn nhìn chị, rồi nhìn cái kệ. Chị vừa nói ra đúng cái điều mà Kafka không thể biết, còn ứng dụng của bạn thì biết. Nó biết chị vẫn đang đứng ở cái giỏ hàng đó. Vậy mà mỗi lần chị bấm, nó lại sinh ra một mã đơn mới, vì hồi đó bạn viết như vậy cho tiện.
Bạn dời một việc. Mã đơn được sinh ra một lần thôi, lúc khách mở giỏ hàng. Bấm mấy lần thì vẫn mã đó.
Mình chạy lại tối thứ Tư. Quyển vẫn có hai dòng, Kafka không gộp giùm ai. Nhưng hai dòng mang cùng một mã. Tô đầu vào ô, chốt sập. Dòng thứ hai tới, bếp thấy ô của mã đó đã sập chốt thì bỏ qua. Một tô.
Người bấm ba lần cũng vậy, ba dòng, một tô. Có điều trong buổi này mình không cúp điện bếp, chỉ thử đúng chuyện bấm lại.
Bạn quay qua chị Thu: chị cứ bấm lại đi chị. Bên em nhớ, đó vẫn là đơn cũ.
Chị xách túi đứng lên: có vậy mà hôm bữa em làm chị run.

## 13 · chi-muon-coi-thuc-don · Chị có đặt gì đâu · just_the_menu
Hình: Chị Hạnh giơ tay xin thực đơn. Bốn người phục vụ đứng chôn chân ở quầy, mỗi người cầm một thẻ đơn, không ai quay ra. Đồng hồ trên bàn chị chạy tới 13 giây.
Tối thứ Bảy, đường tới Kafka lại đứt một lúc. Bạn ngồi nhìn, bụng khá yên. Ai đặt món thì phải đợi, còn bấm lại thì đã có mã đơn lo.
Người giơ tay lên lại là chị Hạnh. Chị nói: em ơi, cái máy của chị xoay hoài.
Khoa hỏi: chị đặt món gì vậy chị?
Chị Hạnh đáp: chị có đặt gì đâu. Chị đang mở thực đơn ra coi thôi mà.
Bạn ngồi thẳng dậy. Coi thực đơn thì có dính gì tới Kafka?
Mình dựng một trang web thật, có bốn luồng xử lý, giống như quán có bốn người phục vụ, mỗi người một lúc lo cho một khách. Dây đứt mười lăm giây. Có năm người đặt món, rồi một người chỉ xin coi thực đơn.
Ngày thường, thực đơn mở ra là có liền. Lần này người đó đợi chừng mười ba giây.
Khó hiểu là trang này đâu có viết ẩu. Người phục vụ đưa đơn vào lệnh gửi, cầm tờ giấy hẹn, rồi quay ra tiếp khách khác. Đâu ai phải đứng canh. Vậy mà cả bốn người đều đang đứng.

## 14 · quen-duong · Kẹt ngay ở lệnh gửi · stuck_at_the_hatch
Hình: Nhìn gần khe gửi: tay người phục vụ còn giữ thẻ, giấy hẹn chưa ra. Trong khe, tấm bản đồ đường tới quyển bị xếp bỏ, chỗ trống. Người thứ nhất đã đi, bốn người sau đứng im.
Họ đứng ngay tại lệnh gửi. Đơn đã đưa vào, mà tờ giấy hẹn chưa chịu ra.
Đơn đầu tiên thì không sao, đưa vào là có giấy liền. Bốn đơn sau mới bị giữ lại, có đơn hơn mười ba giây, và mỗi đơn giữ theo một người phục vụ.
Thư viện Kafka có một tấm bản đồ trong đầu, tức là thông tin quyển nào đang nằm ở máy nào. Khi mất hết mọi đường tới Kafka, bản thư viện mình dùng bỏ luôn tấm bản đồ cũ, đi hỏi lại từ đầu. Mà dây đang đứt thì hỏi ai? Chưa biết đưa đơn đi đâu, nó giữ luôn người đang đưa đơn.
Mặc định nó giữ tới sáu mươi giây. Mình thử cả lúc ứng dụng vừa mở, chưa gặp được Kafka lần nào. Bốn đơn bị giữ đủ sáu mươi giây rồi nhận lỗi. Người coi thực đơn thì đợi gần một phút.
Mình rút chỗ đó xuống còn một giây, rồi cho dây đứt lại như cũ. Thực đơn mở ra sau nửa giây. Đổi lại, bốn đơn sau bị từ chối, trong khi buổi trước chịu đợi thì đơn nào cũng vào được.
Khoa chép miệng: vậy là mình phải chọn ai đợi, ai bị đuổi hả anh?
Ừ, chỗ này thì phải chọn thật. Còn một giây ở đây, hay sáu giây hôm thứ Ba, đều là số để thử, bạn đừng chép về quán mình.

## 15 · hai-cau-moi · Viết lại màn hình · two_honest_lines
Hình: Hai ngăn. Bên trái, thẻ đơn còn nằm trong tay ứng dụng: "Đơn chưa đi". Bên phải, thẻ đã rời tay, phía sau mờ sương: "Chưa chắc quán đã nhận". Chị Thu bấm, một tô.
Chiều Chủ nhật, bạn mở lại dòng chữ mời đặt lại, định sửa cho xong món nợ với chị Thu.
Khoa ngồi bên, hỏi: bốn đơn bị từ chối trong buổi thử hôm qua, có đơn nào lọt vào quyển không anh?
Chẳng có đơn nào. Lỗi bật ra ngay tại lệnh gửi thì đơn chưa rời khỏi ứng dụng. Lần nào thử, mở quyển ra cũng chẳng thấy nó. Còn lỗi vì hết giờ thì về sau mới hiện, trên tờ giấy hẹn. Loại này mới là loại không biết. Hai loại tới từ hai chỗ khác nhau, ứng dụng phải đón ở cả hai chỗ.
Vậy nên màn hình có hai câu. Đơn còn trong tay thì ghi: đơn chưa đi được, mời chị đặt lại. Còn hết giờ thì ghi: chưa chắc quán đã nhận được, chị cứ bấm lại, vẫn tính là một đơn.
Khoa đọc tới chữ chưa chắc thì lo: ghi vậy khách có sợ không anh?
Bạn chưa biết, phải để người thật dùng mới hay. Nhưng câu cũ thì đã làm con bé ăn hai tô rồi.
Tối đó điện thoại quán reo. Chị Thu hỏi: đơn của chị tới quán chưa em?
Bạn đáp: dạ, em chưa biết.
Chị nói tỉnh bơ: ừ, máy nó cũng nói vậy. Chị bấm lại rồi.
Bữa đó con bé ăn một tô.
Bạn muốn tự tay làm rớt một lời đáp coi sao, hướng dẫn nằm ở phần mô tả.

## 16 · chung-mot-chuyen · Mười hai đơn, một chuyến · one_trip
Hình: Quán vắng. Khoa cầm tờ ghi chép buổi đứt 8 giây: dây nối lại, 12 thẻ đi chung một khay. Cậu nhấc cái khay bưng món lên, nhìn, rồi nhìn bạn.
Khuya, quán vãn khách. Khoa ngồi lật lại mấy tờ ghi chép của cả tuần, tới buổi đầu tiên, buổi dây đứt tám giây.
Cậu đọc một hồi rồi hỏi: anh ơi, lúc mạng về, mười hai đơn đang kẹt lên chung một chuyến nè. Bình thường mình đi sao?
Bạn đáp: quán vắng thì mỗi đơn một chuyến.
Khoa với tay lấy cái khay bưng món, xoay xoay. Cậu nói: em bưng một khay sáu tô thì đỡ phải đi sáu lần. Vậy sao mình không gom đơn lại luôn cho đỡ?
Rồi cậu tự khựng lại, vì cậu cũng từng thấy tô đầu tiên nguội ngắt trong lúc đợi cho đầy khay. Cậu hỏi tiếp: mà gom thì người bấm trước phải đợi người bấm sau. Đợi bao lâu là vừa hả anh?
Bạn đã há miệng định nói đại một con số. Nhưng tuần này bạn mới tập được một câu, nên bạn dùng luôn: anh chưa biết.
Khoa kéo ghế lại gần, đặt cái khay lên bàn: vậy mình đo đi anh. Đo cái gì trước?
