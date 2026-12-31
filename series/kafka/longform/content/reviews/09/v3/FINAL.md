# Cùng một câu báo lỗi, một tô rồi hai tô: Kafka đã nhận đơn chưa?

Góc mở: hai tấm ảnh chụp màn hình của hai tối, cùng một dòng chữ đỏ, giống nhau từng chữ. Tối thứ Ba bấm lại thì có một tô, tối thứ Năm bấm lại thì có hai tô. Lần theo dấu của từng tối để tìm chỗ khác nhau.

## 1 · hai-tam-anh · Hai tấm ảnh · two_screenshots
Hình: Hai điện thoại đặt cạnh nhau, "thứ Ba" và "thứ Năm", cùng một dòng chữ đỏ. Kính lúp rà qua từng chữ. Dưới tấm trái một tô, dưới tấm phải hai tô.
Trưa thứ Sáu, chị Thu đặt điện thoại lên quầy, mở hai tấm ảnh chụp màn hình cho bạn coi.
Tấm thứ nhất chụp tối thứ Ba. Tấm thứ hai chụp tối thứ Năm. Cùng một dòng chữ đỏ: lỗi rồi, mời đặt lại. Bạn phóng to lên so, giống nhau tới dấu phẩy.
Cả hai tối, chị đều đặt một tô hủ tiếu giao về nhà cho con gái, là cô bé đeo cặp bữa trước. Cả hai tối, chị đều làm đúng theo dòng chữ đỏ, là bấm lại thêm một lần.
Tối thứ Ba, con bé nhận một tô. Tối thứ Năm, nó nhận hai tô, gọi cho mẹ hỏi: mẹ đặt cho ai nữa vậy?
Chị Thu làm ở bệnh viện, ngày nào cũng ngó phim chụp. Chị nói: hai tấm phim y chang nhau mà ra hai bệnh thì chị chịu. Em nhìn vô đâu mà biết tối nào bấm lại được, tối nào đừng?
Phần mềm của quán là do bạn viết. Dòng chữ đỏ đó cũng chính tay bạn gõ. Vậy mà chị hỏi, bạn lại bí.

## 2 · duoi-ham-xe · Kẹt ở khúc nào? · two_legs
Hình: Tối thứ Ba, chị Thu dưới hầm xe, Khoa cầm ống nghe. Đường của đơn có hai khúc: điện thoại tới ứng dụng sáng xanh, ứng dụng tới Kafka còn mờ.
Khoa đứng kế bên, mặt hơi chột dạ. Tối thứ Ba, người nghe điện thoại của chị là cậu.
Lúc đó chị đứng dưới hầm xe bệnh viện, máy xoay vòng vòng, chị hỏi có nên bấm lại không. Khoa còn đang ú ớ thì máy chị hiện lỗi, mời đặt lại. Cậu mừng quá, đáp liền: vậy chị bấm lại đi chị.
Tối đó êm xuôi. Nên qua thứ Năm, cũng dòng chữ đỏ đó, chị khỏi gọi hỏi ai.
Khoa nói: vậy chắc tại sóng dưới hầm rồi anh.
Cái hầm bị oan. Dòng chữ đỏ là do máy chủ của quán gửi ra, mà nó tới được tay chị, nghĩa là ứng dụng đã nghe chị đặt món. Đơn kẹt ở khúc sau, từ ứng dụng qua tới Kafka, nơi giữ mấy quyển đơn. Khúc này là phần của quán, nên mình dựng lại được.

## 3 · nguoi-dua-thu · Tờ giấy hẹn · the_courier
Hình: Ứng dụng trao thẻ đơn cho người đưa thư, nhận lại tờ giấy hẹn còn trống. Cầu gãy 8 giây, người đưa thư đứng canh, cầu nối lại, 16 thẻ qua hết. Đồng hồ thứ hai chạy tới 2 phút, giấy hẹn hiện chữ lỗi.
Trong ứng dụng của bạn có thư viện Kafka, chuyên lo việc mang đơn đi gửi. Cứ hình dung nó là một người đưa thư.
Bạn gọi lệnh send, tức là trao đơn cho người đó. Người đó đưa lại bạn một tờ giấy hẹn: chừng nào có kết quả, tôi ghi vào đây. Cầm được giấy hẹn chưa có nghĩa là đơn đã tới nơi. Nên ứng dụng của quán chờ trên giấy có kết quả rồi mới nói với khách.
Mà người đưa thư này lì lắm. Trên quán thu nhỏ, mình cho mạng đứt tám giây, giữa lúc mười sáu khách lần lượt đặt món. Cầu gãy thì người đó đứng canh, cầu nối lại thì đi tiếp. Khách nào cũng được nhận, mỗi đơn đúng một dòng trong quyển. Người xui nhất nhìn vòng xoay chừng chín giây.
Khoa hỏi: còn cầu gãy hoài thì sao anh?
Thì cũng tới lúc phải bỏ cuộc. Cái hạn đó tên là delivery timeout, để nguyên mặc định thì nó là hai phút. Hết hai phút, tờ giấy hẹn ghi chữ lỗi, và ứng dụng đưa dòng chữ đỏ ra.
Chị Thu nói: hèn gì chị đứng muốn tê chân.
Vậy là cả hai tối, người đưa thư đều đã bỏ cuộc. Hai tấm ảnh vẫn chưa tách ra được.

## 4 · loi-khai · Chữ "hoặc" · the_word_or
Hình: Hai dòng log chồng khít lên nhau. Trên hình chỉ hiện "has not been sent" — "or" — "no response". Chữ "or" sáng lên.
Chữ trên màn hình thì bạn viết cho khách đọc, tối nào cũng một câu, giống nhau là phải. Nhưng người đưa thư có để lại lời khai của mình, nằm trong log của ứng dụng.
Bạn mở log tối thứ Ba. Rồi mở log tối thứ Năm, đặt sát bên. Cũng giống nhau từng chữ.
Khoa chồm qua đọc, dịch ra: đơn đã quá hạn, chưa được gửi đi. Đó, nó nói chưa gửi đi mà.
Chị Thu nheo mắt nhìn dòng tiếng Anh, rồi đặt ngón tay vào khúc giữa: em đọc sót một chữ.
Nguyên câu là vầy. Đơn chưa được gửi đi, hoặc là, đã gửi mà chưa nghe ai trả lời.
Bạn đã thấy câu này biết bao nhiêu lần. Lần nào bạn cũng đọc như Khoa, nửa câu rồi thôi.
Khoa hỏi: vậy rốt cuộc là chưa gửi, hay gửi rồi?
Người đưa thư chỉ kể đúng những gì mình thấy, mà đứng ở chỗ đó thì chỉ thấy được chừng đó.
Muốn biết thêm thì phải hỏi nhân chứng khác. Bạn với tay lấy quyển đơn.

## 5 · chieu-di-chieu-ve · Chiều đi, chiều về · two_directions
Hình: Đường tới Kafka có hai chiều. Bên trái cả hai chiều đứt, quyển trống. Bên phải thẻ đơn chạy qua, quyển sáng một dòng, chỉ chiều về bị cắt. Rồi bấm lại: trái 1 dòng, phải 2 dòng.
Bạn từng dặn Kafka tự đóng giờ lên từng dòng lúc ghi. May mà có dặn. Để mặc định thì đó là giờ bên gửi, dò theo là lạc đường.
Tối thứ Ba, chị Thu có một dòng, ghi sau lúc hiện chữ đỏ. Đó là lần bấm lại.
Tối thứ Năm, chị có hai dòng. Dòng dưới là lần bấm lại. Còn dòng trên thì có trước chữ đỏ tới gần hai phút, gần như ngay lúc chị vừa bấm.
Khoa nhìn sững: chưa báo lỗi mà nó đã vô quyển rồi?
Mình dựng lại từng tối, rút cái hạn hai phút xuống còn sáu giây cho khỏi ngồi chờ. Đường tới Kafka có hai chiều. Chiều đi chở đơn, chiều về chở câu trả lời.
Dựng lại tối thứ Ba, mình cắt cả hai chiều. Sáu giây sau báo lỗi, quyển trống trơn. Nối mạng, bấm lại, có một dòng, một tô.
Tới lượt tối thứ Năm, mình để yên chiều đi, chỉ cắt chiều về. Đơn chạy qua, Kafka ghi liền vào quyển, rồi nói vọng về: ghi rồi nghe. Câu đó rớt giữa đường. Sáu giây sau cũng báo lỗi, cũng câu lỗi y vậy. Nối mạng, bấm lại, hai dòng, hai tô.
Té ra tối đó, gần hết thời gian xoay vòng vòng, ứng dụng ngồi đợi một câu mà Kafka đã nói xong từ lâu.

## 6 · chua-biet · Em chưa biết · honest_answer
Hình: Vách ngăn giữa: phía ứng dụng, hai cảnh giống hệt nhau. Phía sau vách, một quyển trống, một quyển có đơn. Chữ đỏ "mời đặt lại" mờ đi.
Chị Thu hỏi: vậy lúc đó, đứng ở chỗ ứng dụng, có cách nào biết không em?
Chỉ cầm câu lỗi đó thì chịu. Như mình gọi điện dặn ai chuyện gì, vừa dặn xong thì mất tiếng. Người ta nghe kịp hay chưa, đầu dây bên này đâu có biết. Đơn chưa hề tới, hay đơn tới rồi mà mất câu trả lời, từ phía ứng dụng nghe đều là im lặng.
Khoa cãi: thì mở quyển ra dò, như mình vừa dò nè.
Mình vừa dò là chuyện đã qua rồi. Còn ngay lúc đó mà chưa thấy trong quyển, thì có khi đơn vẫn đang trên đường.
Nên hết giờ có nghĩa là: tôi không biết. Bấy lâu nay bạn cứ đọc nó thành: đơn chưa vào. Rồi bạn viết ra dòng chữ đỏ, mời người ta đặt lại. Tô thứ hai là từ lời mời đó mà ra.
Bạn nói với chị Thu: câu chị hỏi bữa dưới hầm xe, đúng ra tụi em phải trả lời là em chưa biết.
Chị gật đầu, coi bộ nhẹ người: ở chỗ chị cũng vậy thôi. Chưa có kết quả thì nói chưa có kết quả, chứ ai dám nói với người ta là khỏe rồi.

## 7 · chin-chuyen · Chín chuyến, một dòng · nine_trips
Hình: Người đưa thư chạy qua chín lần, bộ đếm lên 9, thẻ luôn mang cùng một con số. Kafka nhìn số, lắc đầu, quyển chỉ sáng một dòng.
Khoa vẫn còn ngồi dò bản ghi của buổi dựng lại tối thứ Năm. Tự nhiên cậu ngẩng lên: anh ơi, mới lần bấm đầu tiên thôi, mà đơn này tới Kafka chín lần lận.
Đúng vậy. Gửi đi mà chẳng nghe trả lời, người đưa thư lại gửi lại. Sáu giây chạy được chín chuyến, chuyến nào cũng tới nơi.
Chị Thu bấm đốt ngón tay: khoan nghe. Máy gửi chín lần thì ra một dòng. Chị bấm có hai lần mà ra hai dòng?
Mình gỡ từng nửa nghe. Nửa đầu trước: sao chín lần mà chỉ có một dòng?
Trước khi mang đơn đi, người đưa thư đóng lên đó một con số thứ tự, rồi chín chuyến vẫn mang đúng con số đó. Kafka nhìn số, thấy ghi rồi thì khỏi ghi nữa, chỉ đáp lại: cái này có rồi.
Làm đi làm lại mà kết quả vẫn y như một lần. Bữa trước mình gọi cái kệ của Khoa là idempotent, thì người đưa thư này cũng vậy. Lớp chống trùng đó được bật sẵn, bạn chưa từng phải đụng tay.
Anh Sơn từ trong bếp nói vọng ra: đâu có, sao bên máy thử của anh nó ra cả đống dòng?

## 8 · may-thu · Bấm một lần, chín dòng · nine_rows
Hình: Máy thử của anh Sơn: một dấu tay, chữ đỏ, quyển dài ra nhiều dòng cùng mã. Buổi dựng lại: chín dòng, đặt cạnh quyển của quán một dòng. Mạng, Kafka lần lượt gạch khỏi danh sách nghi ngờ.
Quán có một cái máy riêng để chạy thử, muốn sửa gì thì sửa ở đó trước. Hồi sáng anh Sơn đặt thử một ly cà phê trên máy đó, đúng lúc đường truyền trục trặc. Máy báo lỗi. Anh mở quyển thử ra thì thấy ly cà phê của mình nằm một hàng dài, dòng nào cũng cùng một mã đơn.
Khoa hỏi: anh bấm lố tay hả?
Anh Sơn giơ một ngón tay lên: anh thề, đúng một cái.
Mình dựng lại chuyện của anh, cũng cái hạn sáu giây hồi nãy. Bấm một lần, chặn hết câu trả lời. Máy báo lỗi, mở quyển ra đếm được chín dòng. Cũng sự cố đó, ứng dụng của quán chỉ để lại một dòng.
Mạng hỏng giống nhau, Kafka cũng giống nhau. Vậy cái khác phải nằm ở người đưa thư.
Bạn hỏi thẳng cái máy thử: cấu hình đang chạy là gì? Tới chỗ chống trùng, nó ghi: tắt.
Khoa nhìn anh Sơn, anh Sơn nhìn Khoa. Ai tắt?
Bạn lục lịch sử sửa đổi, đâu có ai tắt. Trong đó chỉ có một chỗ khác với quán, là một dòng ngắn ngủn nói về chuyện khác. Bên cạnh dòng đó là tên người sửa. Tên của bạn.

## 9 · mot-chu-acks · Ai tắt nó? · quiet_switch
Hình: Bạn xoay một núm nhỏ tên acks, từ all về 1. Phía sau lưng, đèn "chống trùng" tự tắt. Một mẩu giấy nhỏ rơi xuống giữa đống giấy. Tám khách dấu xanh, quyển chín dòng, dòng 5 hiện hai lần.
Tuần trước, bạn nghe người ta bàn về acks, nên ghi vào máy thử một dòng coi sao.
Acks là lời dặn dành cho Kafka: ghi tới mức nào thì trả lời tôi. Mặc định là all, mức kỹ nhất. Bạn hạ nó xuống số một.
Bạn chỉ sửa có vậy. Nhưng muốn chống trùng thì acks phải là all. Bạn hạ xuống, thư viện liền tắt luôn chống trùng. Người đưa thư thôi đóng số, nên Kafka thấy chín chuyến là chín đơn lạ.
Mà nó có nói đó chứ. Trong log có đúng một dòng, bằng giọng thông báo bình thường, và bạn đã lướt ngang qua.
Khoa nói: ở bếp mình còn có cái kệ đỡ. Chứ chỗ nào đọc quyển mà thiếu kệ, như phần tích điểm, thì khách mua một ly được cộng chín lần điểm.
Anh Sơn cười: ít ra máy còn báo lỗi, nên anh mới đi dò.
Vậy vẫn để acks số một, mà thử nhẹ tay hơn. Tám khách, mỗi người bấm một lần, mình chỉ làm mất đúng một câu trả lời. Người đưa thư gửi lại liền. Cả tám người đều thấy quán đã nhận. Còn trong quyển thì có chín dòng, đơn thứ năm nằm đó hai lần.
Lần này màn hình đâu có báo gì lạ. Phải ngồi đếm quyển thì mới hay.

## 10 · chu-xanh · Mười hai dấu xanh · twelve_green
Hình: Mười hai điện thoại sáng xanh gần như cùng lúc với cú bấm. Người đưa thư bỏ thẻ vào khe rồi quay lưng đi. Quyển mở ra chỉ có sáu dòng.
Chị Thu lướt ngược điện thoại, đưa ra một tấm ảnh cũ hơn, chữ xanh: quán đã nhận đơn của chị. Chị hỏi: vậy đỏ thì chưa biết, còn xanh thì chắc ăn hả em?
Còn tùy mình chịu đợi cái gì rồi mới cho nó xanh.
Acks còn hạ được nữa, xuống tới số không. Mức này là dặn Kafka: khỏi trả lời. Người đưa thư bỏ đơn vào khe, quay lưng đi, ghi lên giấy hẹn: thành công.
Mình cho mười hai khách đặt món kiểu đó, giữa chừng để mạng câm gần ba giây. Câm nghĩa là đường dây còn nguyên, mà nói gì vào cũng mất.
Cả mười hai người thấy chữ xanh, nhanh như chớp. Mở quyển ra đếm, có sáu đơn.
Sáu người kia đang ngồi lau đũa, chờ một món mà bếp chưa hề nghe tới. Ứng dụng cũng chẳng nhận được lỗi nào.
Thì quán vẫn chờ có kết quả rồi mới báo khách mà. Nhưng đã dặn người ta khỏi trả lời, thì còn chờ được cái gì? Chữ xanh chỉ đáng tin tới mức cái mình chịu đợi.
Đếm lượt coi trang thì chọn mức đó được, rơi vài cái cũng chẳng sao. Còn đây là tô hủ tiếu của con người ta. Cũng sự cố đó, để mặc định thì đủ mười hai đơn, người lâu nhất đợi chừng ba giây.
Bạn xóa dòng mình đã ghi trên máy thử. Đèn chống trùng tự sáng lại.

## 11 · noi-ba-lan · Gửi lại, bấm lại · three_taps
Hình: Một ngón tay bấm ba lần, ba thẻ rời điện thoại, người đưa thư đóng ba con số khác nhau. Mạng nối lại, ba dòng vào quyển, ba tô trên bàn.
Chị Thu vẫn chưa quên: còn nửa câu của chị đâu? Chị bấm hai lần, sao Kafka không nhận ra?
Mình cho một người khách sốt ruột hơn chị vào đặt thử. Mạng đứt tám giây, người đó bấm liền ba lần, cách nhau vài giây. Mọi thứ để mặc định, chống trùng đang bật. Mạng nối lại thì cả ba lần đều được nhận. Ba dòng, ba tô.
Khoa gãi đầu: vậy nó hư chỗ nào anh?
Chẳng hư chỗ nào. Người đưa thư tự chạy thêm chuyến nữa, thì vẫn là đơn cũ, số cũ. Còn khách bấm thêm một cái, ứng dụng gọi send thêm một lần, là trao tay một đơn mới, và đơn đó được đóng số mới. Chữ bên trong có giống nhau từng nét thì Kafka cũng coi là hai đơn.
Gửi lại là chuyện của máy, Kafka nhận ra. Bấm lại là chuyện của người, Kafka không nhận ra được.
Chị Thu nói: tức là chị nói ba lần, thì quán nghe thành ba người.

## 12 · lay-so-mot-lan · Lấy số một lần · one_ticket
Hình: Chị Thu mở giỏ hàng, một mã đơn hiện ra và đứng yên. Bấm hai lần, hai thẻ cùng mã vào quyển thành hai dòng. Tới kệ, ô đã sập chốt, bếp bỏ qua dòng thứ hai. Một tô trên bàn. Khoa dán tờ giấy "mạng rớt: xong".
Rồi chị kể: ở bệnh viện, bệnh nhân vô cửa là lấy số, đúng một lần. Lát sau người ta có hỏi mấy bận thì số vẫn vậy, nên đâu có ai bị khám hai lần.
Khoa quay phắt qua nhìn cái kệ. Kệ của cậu mỗi mã đơn một ô, món vào rồi thì chốt sập. Nó dư sức chặn tô thứ hai. Chỉ tại mỗi lần khách bấm, ứng dụng lại đẻ ra một mã mới, nên kệ thấy hai ô khác nhau.
Vậy thì cho lấy số ở cửa. Khách vừa mở giỏ hàng là có mã, bấm mấy lần cũng xài mã đó. Muốn mua thêm một tô thật thì mở giỏ mới, có mã mới.
Mình dựng lại tối thứ Năm. Trong quyển vẫn có hai dòng, vì với Kafka đó vẫn là hai lần gửi. Nhưng tới dòng thứ hai, bếp thấy ô của mã đó sập chốt rồi thì bỏ qua. Khách nhận một tô. Người bấm ba lần cũng vậy, ba dòng, một tô.
Bạn sửa luôn dòng chữ đỏ. Bây giờ nó viết: quán chưa chắc đã nhận được đơn, bạn cứ bấm lại, bếp chỉ làm một lần.
Chị Thu đọc xong, nói: hai tấm ảnh chị để đó nghe, chừng nào con bé ăn đúng một tô thì chị mới xóa.
Còn Khoa khoái quá, cắt một tờ giấy, viết: chuyện mạng rớt, xong. Rồi dán lên quầy.
Tờ giấy dán được đúng một ngày.

## 13 · chi-hanh · Có đặt gì đâu · just_the_menu
Hình: Thứ Bảy, mưa. Chị Hạnh ngồi góc quán, điện thoại mở thực đơn, vòng xoay. Đồng hồ chạy tới 13. Tờ giấy "mạng rớt: xong" còn trên quầy.
Trưa thứ Bảy, trời mưa như trút, đường từ ứng dụng tới Kafka lại đứt mười mấy giây. Bạn ngồi sau quầy, trong bụng khá yên. Đơn thì có người đưa thư lo, khách có lỡ bấm lại thì cũng vẫn mã cũ.
Chị Hạnh ngồi trong góc, giơ điện thoại lên gọi Khoa: em ơi, sao nó xoay hoài vậy?
Khoa thuộc bài rồi, nói ngay: dạ chị cứ bấm lại, không bị thành hai tô đâu chị.
Chị Hạnh nói: bấm lại cái gì? Chị có đặt gì đâu. Chị đang mở thực đơn coi bữa nay có món gì.
Khoa cầm máy của chị lên. Đúng là trang thực đơn, có tên món với mấy tấm hình, đâu có dính gì tới Kafka.
Mình dựng lại, cho mạng đứt mười lăm giây. Có năm đơn đặt món lúc đó, và tới khi mạng về, cả năm đều được nhận, đẹp đẽ. Còn một người chỉ xin coi thực đơn, bình thường chớp mắt là có, bữa đó phải ngồi đợi chừng mười ba giây.
Chị Hạnh coi được thực đơn thì cũng hết muốn chọn. Chị nói: thôi, cho chị ly trà đá.

## 14 · quen-duong · Bị giữ tay · held_at_the_counter
Hình: Bốn người phục vụ ở quầy, mỗi người chìa một thẻ đơn, người đưa thư nắm tay từng người, tay kia lật tấm bản đồ trắng. Chị Hạnh giơ tay, không ai quay lại.
Trang web của quán có sẵn một nhóm người phục vụ, trong phần mềm gọi là luồng. Khách đặt món hay coi thực đơn gì cũng phải có một người đứng ra tiếp. Mặc định đông lắm, mình rút xuống còn bốn cho dễ thấy.
Bạn đã dặn họ kỹ rồi: trao đơn, cầm giấy hẹn, rồi quay ra tiếp người khác. Chừng nào trên giấy có chữ thì mới báo khách, khỏi ai phải đứng canh.
Đơn đầu tiên đi đúng y vậy. Tới bốn đơn sau, bốn người phục vụ chìa đơn ra, mà chưa ai được cầm giấy hẹn. Người đưa thư nắm tay từng người giữ lại: khoan, tôi chưa biết đường.
Kafka có thể chạy trên nhiều máy, nên trước khi đi, người đưa thư phải biết quyển cần ghi nằm ở máy nào. Đơn đầu tiên tới lúc người đó còn nhớ. Nhưng mất mọi lối tới Kafka một hồi thì người đó quên sạch, ít ra là ở bản thư viện mình đang dùng. Phải hỏi lại từ đầu, mà đường đang đứt, biết hỏi ai.
Ai cũng nói send là gọi xong về liền. Vậy mà lần này nó đứng đó, giữ người ta hơn mười ba giây. Bốn người kẹt cả bốn, chẳng còn ai tiếp khách coi thực đơn. Quán thật đông người phục vụ hơn, nhưng đơn kẹt đủ nhiều thì chị Hạnh cũng phải ngồi chờ.
Khoa ngó ra góc quán, nói nhỏ: tội chị Hạnh, phải chờ giùm người ta.
Rồi cậu đi ra quầy, gỡ tờ giấy xuống.

## 15 · chua-roi-tay · Đơn chưa rời tay · two_kinds_of_error
Hình: Người đưa thư chỉ được giữ 1 giây rồi buông, thẻ trả lại tay người phục vụ, chị Hạnh có thực đơn. Hai màn hình: "chưa gửi được" với thẻ còn trên tay, "chưa chắc" với thẻ khuất sau vách.
Cái hạn hai phút hồi nãy chỉ bắt đầu đếm khi đã có giấy hẹn. Còn chuyện bị giữ tay ở quầy có hạn riêng, mặc định là một phút. Mình thử hạ xuống một giây, rồi cho mạng đứt lại y như cũ.
Bốn người đứng một giây rồi được buông tay, nên khách coi thực đơn chỉ đợi chừng nửa giây. Đổi lại, bốn đơn bị báo lỗi, mà nếu ráng đợi mạng về thì cả bốn đã được nhận. Bênh người này thì người kia chịu, nên đừng chép con số của mình về, quán bạn phải tự cân.
Khoa nhìn bốn cái lỗi: bốn đơn này cũng là chưa biết hả anh?
Cậu hỏi trúng chỗ. Bốn đơn này thì biết. Người đưa thư còn chưa cầm, đơn vẫn nằm trên tay người phục vụ, làm sao vào quyển được. Mình thử mấy kiểu lỗi văng ra ngay tại quầy như vậy, dò quyển đều chẳng thấy đơn đó.
Còn đơn đã trao tay rồi, tờ giấy hẹn về sau mới ghi hết giờ, thì đó mới là chưa biết.
Hai cái lỗi tới từ hai chỗ, ứng dụng phải ngó cả hai. Khoa ngồi gõ thêm câu thứ hai: lần bấm này chưa gửi đi được, bạn bấm lại giùm quán.
Bạn dặn thêm: mà nếu trước đó đã có một lần hết giờ, thì vẫn phải nói là chưa chắc nghe. Lần trước đó, biết đâu nó vào rồi.

## 16 · chung-mot-chuyen · Chung một chuyến · one_trip
Hình: Tối Chủ nhật, quầy vắng, điện thoại bàn reo. Khoa phát lại cảnh cầu nối lại sau 8 giây: người đưa thư ôm 12 thẻ đi một chuyến. Bên cạnh, ngày thường: mỗi chuyến một thẻ.
Tối Chủ nhật, điện thoại quán reo. Chị Thu, lại từ dưới hầm xe, hỏi: đơn của chị tới quán chưa em?
Khoa đáp liền, giọng tỉnh queo: dạ, em chưa biết.
Chị cười: ừ, máy nó cũng nói vậy. Chị bấm lại rồi. Chị gọi là để dặn, tô của con bé không hành nghe em.
Bữa đó con bé ăn một tô. Chị Thu xóa hai tấm ảnh.
Bạn muốn tự tay cắt chiều về rồi ngồi đếm dòng, hướng dẫn nằm ở phần mô tả.
Khuya, Khoa coi lại buổi chạy thử đứt mạng tám giây, tới khúc cầu vừa nối. Cậu gọi: anh coi nè. Trong mười sáu đơn bữa đó, có mười hai đơn kẹt lại, rồi người đưa thư ôm hết đi một chuyến. Còn bình thường thì sao em thấy mỗi đơn đi riêng một chuyến?
Bạn nói: lúc khách thưa thì đơn nào tới cũng gần như đi liền, để khỏi ai phải đợi.
Khoa nghĩ ngợi: vậy lúc đông khách, mình có nên gom không? Mà muốn gom thì phải bắt người tới trước đợi người tới sau. Đợi bao lâu là vừa hả anh?
Bạn mở miệng, định đáp đại một con số. Nhưng tuần này bạn mới tập được một câu, nên bạn dùng luôn: anh chưa biết. Rồi bạn đẩy cái đồng hồ bấm giờ qua cho Khoa: để mình đo.
