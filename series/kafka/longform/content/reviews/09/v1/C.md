# Bấm một lần, chín đơn. Bấm ba lần, một tô: mạng rớt thì đơn đã tới Kafka chưa?

Góc mở: trưa chủ nhật, chị Hạnh chỉ mở thực đơn ra coi mà phải đợi mười mấy giây, trong khi đơn đang kẹt là của người khác. Lần ngược về cuộc gọi từ hầm xe của chị Thu tối thứ hai, rồi đi qua từng ngày của một tuần mạng rớt để hiểu vì sao người không đặt món cũng phải đợi.

## 1 · chi-coi-thoi · Chị chỉ coi thôi · just_looking
Hình: Chị Hạnh ngồi trong quán, điện thoại xoay vòng trên trang thực đơn, chưa có món nào trong giỏ. Bàn bên, bốn điện thoại khác cũng xoay, mỗi cái kèm một thẻ đơn. Tờ giấy "mạng rớt: xong" dán ở quầy.
Trưa chủ nhật, chị Hạnh ngồi vào bàn, mở điện thoại ra coi thực đơn.
Chị chưa chọn món gì hết. Chị chỉ muốn coi hôm nay có bún riêu hay không. Vậy mà cái vòng tròn trên màn hình cứ xoay. Chị so đũa, lau muỗng, ngó con mèo đi ngang, nó vẫn xoay. Chừng mười ba giây sau, thực đơn mới hiện ra.
Chị ngoắc Khoa lại, hỏi: quán mình giờ coi thực đơn cũng phải xếp hàng hả em?
Khoa ngó quanh. Đúng là có mấy đơn đang kẹt, nhưng đơn đó của người ta, ngồi ở mấy bàn khác. Chị Hạnh có đặt gì đâu mà kẹt?
Cậu quay qua nhìn bạn, người viết phần mềm cho quán. Bạn thì đang nhìn tờ giấy dán ở quầy. Giấy mới dán hồi sáng, nét chữ còn tự tin lắm: chuyện mạng rớt, xong rồi.
Cả tuần làm việc của bạn nằm trong tờ giấy đó. Mọi chuyện bắt đầu từ tối thứ hai, bằng một cuộc gọi dưới hầm xe.

## 2 · ham-xe · Em chưa biết · call_from_the_basement
Hình: Tối thứ hai. Chị Thu dưới hầm xe bệnh viện, ngón tay lơ lửng trên nút. Đường đi của đơn hiện ra hai khúc: điện thoại tới ứng dụng, ứng dụng tới Kafka. Khúc sau sáng lên.
Tối thứ hai, chị Thu gọi tới. Chị là mẹ của cô bé đeo cặp. Chị đứng dưới hầm xe bệnh viện, đặt cho con một tô hủ tiếu, mà máy cứ xoay vòng vòng. Chị hỏi: rồi giờ chị có bấm lại không em?
Khoa nuốt nước miếng, đáp: dạ, em chưa biết.
Rồi cậu làm cái việc duy nhất mà cậu chắc. Cậu nấu một tô, đạp xe đem tới tận nhà, đứng coi con bé ăn. Lúc về, cậu nói với bạn: em đâu có đạp xe cho cả phường được anh.
Bạn cứ tưởng khúc này quán đã làm kỹ. Lâu nay quán đợi Kafka trả lời rồi mới dám nói với khách là đã nhận. Nhưng lỡ câu trả lời không bao giờ tới thì sao?
Đơn của chị Thu phải đi hai khúc đường. Khúc đầu từ điện thoại tới ứng dụng của quán, khúc sau từ ứng dụng tới Kafka. Suy ra thì mất tin ở khúc nào, người đợi cũng khổ y như nhau. Cái sóng dưới hầm xe thì mình không dựng lại được. Mình dựng khúc sau, vì khúc đó phần mềm của quán phải lo.
Mà khéo làm sao, tuần đó người ta đào đường ngay đầu hẻm.

## 3 · giay-hen · Tờ giấy hẹn · a_slip_not_a_dish
Hình: Thứ ba. Cuốc trúng dây, sợi dây từ ứng dụng tới Kafka đứt. Các khách cầm giấy hẹn trắng. Dây nối lại, từng tờ hiện số dòng, quyển đủ mười sáu dòng.
Sáng thứ ba, một nhát cuốc trúng sợi dây nối ứng dụng với Kafka. Đứt, rồi thợ nối lại.
Khoa hỏi: mấy đơn đang gửi dở lúc đó rớt hết hả anh?
Muốn trả lời, phải coi trong tay bạn đang có gì. Hồi gọi REST, gọi xong là có kết quả. Còn gọi lệnh gửi của Kafka xong, bạn mới chỉ có một tờ giấy hẹn, kiểu như giấy hẹn lấy hình ở tiệm chụp. Trong phần mềm, nó là một kết quả chưa tới. Lát nữa, trên giấy hoặc hiện ra đơn đã nằm ở dòng nào, hoặc hiện ra lỗi. Giấy còn trắng thì chưa ai được mừng.
Mình dựng lại trên quán thu nhỏ, cho đứt tám giây, mười sáu người khách tới rải rác. Ứng dụng cứ cầm giấy mà đợi.
Dây nối lại, cả mười sáu tờ đều hiện chữ. Đơn nào cũng vào quyển đúng một dòng. Người bấm ngay lúc dây đứt thì nhìn vòng xoay chừng chín giây, rồi thôi.
Bạn chẳng phải viết gì cho chuyện đó. Thư viện Kafka nằm trong ứng dụng tự nối lại, tự gửi lại.
Khoa nghe xong thì nhẹ cả người: vậy cứ ngồi yên là được.

## 4 · ba-to · Ai mà ngồi yên? · three_presses
Hình: Chị Thu bấm ba lần trên cùng một vòng xoay. Ba thẻ, ba mã khác nhau, vào quyển ba dòng, vào kệ ba ô. Cô bé ôm ba tô. Đồng hồ hai phút co lại còn sáu giây.
Chiều đó dây lại đứt tám giây. Chị Thu đang giờ nghỉ, bấm đặt hủ tiếu cho con. Xoay. Chị bấm thêm cái nữa. Vẫn xoay. Chị bấm cái thứ ba.
Tối, cô bé nhắn cho mẹ một tấm hình: mẹ ơi, nhà mình có khách hả?
Trên bàn là ba tô.
Mình dựng lại cũng vậy, ba dòng trong quyển, ba tô ra khỏi bếp. Chẳng có gì hỏng. Chị nói ba lần thì quán nghe đủ ba lần. Mỗi cú bấm ra một mã đơn mới, nên cái kệ của Khoa, mỗi mã một ô, mở đủ ba ô.
Chị quản lý coi tấm hình rồi nói: người ta có biết gì đâu mà ngồi yên. Màn hình phải nói với người ta một tiếng chứ.
Bạn thử coi nếu dây đứt luôn thì bao lâu máy mới chịu nói. Đúng hai phút. Hạn đó tên là delivery timeout: quá giờ này mà chưa có kết quả thì trên giấy hẹn hiện ra lỗi. Hai phút là mặc định.
Đứng dưới hầm xe mà nhìn vòng xoay hai phút thì ai chịu nổi. Tối thứ ba, bạn rút hạn xuống còn sáu giây, rồi viết thêm một câu cho màn hình: có lỗi, mời chị đặt lại.

## 5 · hai-tam-hinh · Hai tấm hình · two_photos
Hình: Hai tấm hình cô bé chụp, đặt cạnh nhau. Thứ tư: một tô. Thứ năm: hai tô. Dưới mỗi tấm là điện thoại chị Thu với cùng một câu lỗi.
Thứ tư, chị Thu bấm. Dây đứt đúng lúc đó. Sáu giây sau, máy báo có lỗi, mời chị đặt lại. Chị đợi một chút, bấm lại, lần này máy báo đã nhận.
Tối, cô bé gửi hình. Một tô, có thêm miếng chả mà Khoa lén bỏ vô.
Bạn coi tấm hình đó mà thấy khoái. Người ta khỏi phải đoán. Máy báo lỗi thì bấm lại, có gì đâu.
Thứ năm, chị Thu bấm. Sáu giây sau, máy báo có lỗi, mời chị đặt lại. Chị làm y như hôm qua, đợi một chút, bấm lại, máy báo đã nhận.
Tối, cô bé gửi hình. Hai tô.
Khoa cầm hai tấm hình lên so. Hôm nào chị Thu cũng bấm đúng hai lần, hôm nào cũng một lần lỗi, một lần được. Cậu hỏi: bộ hôm nay chị bấm mạnh tay hơn hả anh?

## 6 · ben-kia-day · Bên kia sợi dây · other_side_of_the_wire
Hình: Sợi dây có làn đi và làn về. Thứ tư: cả hai làn đứt, quyển trống. Thứ năm: thẻ đơn chạy qua làn đi, vào quyển; lời đáp chạy về thì rơi giữa đường. Phía ứng dụng, hai hôm giống hệt.
Phía bên này thì hết chỗ để so rồi. Bạn mở log của ứng dụng, lấy câu lỗi của hai hôm, đặt cạnh nhau. Giống từng chữ.
Vậy phải qua bên kia sợi dây mà nhìn. Mình dựng lại cả hai bữa trên quán thu nhỏ, đặt người canh ngay giữa dây, đơn nào đi qua cũng đếm.
Bữa thứ tư, từ lúc bấm tới lúc báo lỗi, không có đơn nào qua được. Quyển trống trơn. Chị bấm lại thì mới có dòng đầu tiên.
Bữa thứ năm, đơn qua gần như ngay lúc chị vừa bấm. Kafka ghi vào quyển, rồi trả lời đàng hoàng: nhận rồi nghe. Chỉ có câu trả lời đó là rớt dọc đường. Dây bữa đó đi thì được mà về thì đứt.
Tức là suốt sáu giây, ứng dụng ngồi đợi một câu mà bên kia đã nói xong từ lâu. Lúc máy báo lỗi, tô hủ tiếu của chị Thu đã có tên trong quyển.
Khoa chống cằm: vậy mà quán lại mời chị đặt thêm tô nữa.

## 7 · loi-thu-that · Câu lỗi thú thật · it_never_said_no
Hình: Câu lỗi hiện vài chữ gốc: "not been sent, or no server response". Chữ "or" sáng lên. Khoa gạch dòng "có lỗi, mời đặt lại" trên màn hình.
Bạn quay lại câu lỗi, lần này đọc cho hết. Dịch ra thì nó nói vầy: đơn chưa được gửi đi, hoặc là gửi rồi mà chưa nghe trả lời.
Có chữ hoặc nằm chình ình ở đó.
Nó đâu có nói là đơn chưa vào. Nó thú thật là nó không biết. Chính bạn đã đọc nó thành ra là chưa vào.
Khoa hỏi: vậy có cách nào ngồi ở phía ứng dụng, nhìn cái lỗi đó, mà biết được hôm nay là thứ tư hay thứ năm không anh?
Chỉ nhìn cái lỗi đó thì không có cách nào hết. Đơn chưa tới, hay đơn tới rồi mà mất lời đáp, phía này nghe đều là im lặng. Mà phía Kafka cũng có hơn gì, nó trả lời xong thì đâu biết câu của mình có tới nơi hay chưa.
Khoa ngồi im một lúc rồi cười: hóa ra tối thứ hai em trả lời chị Thu đúng rồi. Em chưa biết.
Đúng là từ phía ứng dụng, có lúc không thể biết. Cái sai là câu bạn viết trên màn hình, nó nói như thể đã biết rồi.
Khoa coi lại sổ canh dây của bữa thứ năm, rồi nhíu mày. Đơn của lần bấm đầu tiên không đi qua một lần. Nó đi qua chín lần.

## 8 · chin-lan · Chín lần, một dòng · nine_knocks
Hình: Một thẻ đơn mang con số nhỏ ở góc, chạy qua dây chín lần. Quyển sáng một dòng, tám lần sau dội nhẹ. Rồi thẻ của lần bấm lại chạy tới với con số khác, quyển thêm dòng.
Chín lần, trong sáu giây. Đó là thư viện Kafka làm việc của nó: chưa nghe trả lời thì gửi lại.
Nhưng cú bấm đó chỉ để lại đúng một dòng trong quyển. Khoa hỏi: tám lần kia đi đâu?
Tới nơi hết, mà Kafka không ghi. Trước khi gửi, thư viện đã đóng lên mỗi đơn một con số thứ tự. Gửi lại bao nhiêu lần thì vẫn con số đó. Kafka thấy số này có rồi, nó khỏi ghi, chỉ trả lời thêm lần nữa: cái này ghi rồi nghe. Mặc định là như vậy, bạn chưa từng phải bật nó lên.
Khoa hỏi tới: nó khôn vậy, sao tô thứ hai của chị Thu nó cho qua?
Tại tô thứ hai là một cú bấm khác. Chị bấm lại thì ứng dụng gọi lệnh gửi thêm một lần, và thư viện đóng cho nó một con số mới tinh. Với Kafka, đó là đơn mới, dù chữ bên trong có giống y từng món.
Nên phải tách hai chuyện này ra. Máy gửi lại thì Kafka nhận ra. Người bấm lại thì Kafka chịu.
Khoa gật gù. Phần của máy coi như có người lo, giờ chỉ còn phần của người.
Tối thứ sáu, chị Thu lại gọi. Giọng chị vui lắm.

## 9 · chin-diem · Chín điểm cho một tô · nine_points
Hình: Điện thoại chị Thu rung chín lần, mỗi lần cộng một điểm. Quyển có chín dòng cùng một mã. Kệ bếp chỉ sáng một ô. Trong ứng dụng, con số ở góc thẻ đã biến mất.
Chị nói: quán có chương trình gì mà chị mua có một tô, được cộng tới chín điểm vậy em?
Khoa hỏi chị bấm mấy lần. Chị thề là một lần. Máy báo lỗi, chị chưa kịp bấm lại thì tô hủ tiếu đã giao tới nhà.
Khoa mở quyển ra. Đơn của chị nằm chín dòng, dòng nào cũng cùng một mã. Bếp có cái kệ nên chỉ nấu một tô. Còn ứng dụng tích điểm cũng đọc quyển đó mà nó đâu có kệ, thấy chín dòng thì cộng chín lần.
Bạn lục lại coi hôm nay có đụng vào cái gì. Chỉ có một dòng cấu hình, chép từ dự án cũ qua hồi trưa, lâu ngày thành thói quen: acks bằng một.
Acks là mức trả lời mà ứng dụng chịu đợi từ Kafka. Mặc định là all, mức kỹ nhất. Bạn hạ nó xuống một, và chỉ có vậy. Nhưng việc đánh số thứ tự cần acks là all. Thấy bạn đổi, thư viện lẳng lặng tắt luôn việc đánh số, để lại đúng một dòng nhắc trong log, mức thông tin, không phải cảnh báo.
Mình dựng lại, làm mất hết lời đáp. Bấm một lần, máy báo lỗi, trong quyển có chín dòng. Trả acks về mặc định thì cũng sự cố đó, một dòng.
Rồi mình thử nhẹ tay hơn, chỉ làm mất một lời đáp duy nhất. Lần này khách nào cũng được báo đã nhận, không ai thấy lỗi gì, mà trong quyển vẫn dư ra một dòng.
Bạn ngồi nhìn cái dòng mình chép. Chẳng ai tắt lớp chống trùng cả. Vậy mà nó tắt.

## 10 · dau-xanh · Mười hai dấu xanh · twelve_green_checks
Hình: Mười hai điện thoại đồng loạt hiện dấu xanh. Kéo màn qua bên kia dây: quyển có sáu dòng. Sáu điện thoại còn lại vẫn xanh.
Khoa tò mò, hỏi: bằng một mà đã vậy, lỡ hồi trưa anh chép nhầm thành số không thì sao?
Mình thử luôn. Mười hai khách, giữa chừng cho đường dây câm gần ba giây. Câm nghĩa là dây còn đó, mà nói gì vào cũng mất.
Kết quả đẹp chưa từng thấy. Mười hai người, ai cũng được báo đã nhận, mà báo gần như liền tay. Không ai phải nhìn vòng xoay.
Khoa mở quyển ra đếm. Có sáu đơn.
Cậu đếm lại lần nữa. Vẫn sáu. Sáu người kia đang ngồi ở nhà, trong tay là dấu xanh, ngồi đợi một món không ai nấu.
Acks bằng số không nghĩa là bạn dặn Kafka: khỏi trả lời. Quán vẫn giữ đúng lệ, đợi có kết quả rồi mới nói với khách. Nhưng đã dặn khỏi trả lời thì tờ giấy hẹn cứ gửi đi là tự hiện chữ thành công, chẳng cần biết bên kia có ai nghe.
Cũng sự cố đó, để mặc định, mười hai đơn vào đủ. Người xui nhất đợi chừng ba giây.
Có những thứ rớt vài cái cũng không sao, như đếm lượt coi trang, thì chọn mức đó vẫn được. Còn tô hủ tiếu của con người ta thì khác.

## 11 · ve-xe · Tấm vé giữ xe · same_ticket
Hình: Chị Thu chìa một tấm vé xe ba lần cho bác bảo vệ, ra đúng một chiếc xe. Tấm vé hóa thành mã đơn trong giỏ hàng. Ba thẻ cùng mã vào quyển ba dòng, tới kệ thì chỉ một ô sập chốt.
Sáng thứ bảy, bạn xóa dòng acks đó đi. Tiện tay, bạn trả luôn cái hạn sáu giây về mặc định, vì bữa rớt tám giây hôm thứ ba, cứ để máy đợi thì ai cũng được nhận.
Còn lại chuyện người bấm lại. Khoa ngồi nghĩ tới chị Thu dưới hầm xe, rồi tự nhiên hỏi: anh, dưới đó người ta giữ xe bằng gì?
Bằng vé. Chị đưa vé, bác bảo vệ đang nghe điện thoại, chị đưa lại lần nữa, lần nữa. Ba lần đưa vẫn một tấm vé, nên ra đúng một chiếc xe.
Còn quán thì mỗi lần chị bấm, lại phát cho chị một tấm vé mới.
Tấm vé đó chính là mã đơn. Bạn dời chỗ phát vé: mã sinh ra một lần, lúc khách mở giỏ hàng. Sau đó bấm mấy cái cũng vẫn mã đó. Muốn mua thêm một tô thật thì mở giỏ mới, có mã mới.
Mình chạy lại hai bữa xui của chị Thu. Bữa mất lời đáp, trong quyển vẫn hai dòng. Bữa bấm ba lần, vẫn ba dòng. Kafka không gộp giùm đâu. Nhưng tới bếp, dòng đầu vào ô, chốt sập, mấy dòng sau cùng mã thì cho qua.
Bữa nào cũng ra đúng một tô.
Khoa nói: còn bên tích điểm, em cũng phải bắt nó nhớ mã mới được.

## 12 · chi-cu-bam · Chị cứ bấm · press_it_again
Hình: Chiều thứ bảy, hầm xe. Màn hình chị Thu: "Quán chưa chắc đã nhận được. Chị bấm lại không sao." Chị bấm hai lần, cô bé gửi hình một tô. Khoa viết tờ giấy "mạng rớt: xong".
Chiều thứ bảy, điện thoại quán reo. Vẫn hầm xe, vẫn vòng xoay. Chị Thu hỏi: chị có bấm lại không em?
Lần này Khoa trả lời liền, không cần mở quyển ra dò: chị cứ bấm đi chị. Bấm mấy lần cũng một tô.
Chị hỏi: vậy đơn hồi nãy vô chưa?
Dạ, cái đó thì em vẫn chưa biết. Mà giờ chưa biết cũng không sao nữa.
Bạn sửa luôn câu trên màn hình. Bỏ chữ có lỗi, bỏ luôn chữ mời đặt lại. Câu mới viết: quán chưa chắc đã nhận được đơn, chị bấm lại không sao, vẫn tính một phần thôi. Người ngoài đời đọc có thấy yên tâm hơn không thì mình chưa thử. Nhưng ít ra nó không nói quá điều nó biết.
Tối, cô bé gửi hình. Một tô. Bên dưới con bé viết: hôm nay quán hết khuyến mãi rồi hả mẹ?
Khoa khoái tới mức cắt một tờ giấy, viết to: chuyện mạng rớt, xong rồi. Sáng chủ nhật cậu dán nó lên quầy.
Trưa chủ nhật, chị Hạnh ngồi vào bàn, mở thực đơn ra coi.

## 13 · chon-chan · Bốn người chôn chân · nobody_left_to_serve
Hình: Bốn người chạy bàn đứng cứng ở quầy, mỗi người một tờ đơn, tay chìa ra mà chưa ai đưa giấy hẹn. Chị Hạnh giơ tay giữa quán. Đồng hồ bò tới mười ba.
Mấy đơn kẹt trưa đó, sau này coi lại, đều vào quyển đàng hoàng. Không ai dư, không ai thiếu. Chỉ có chị Hạnh là khó hiểu. Thực đơn đâu có nằm bên Kafka.
Mình dựng một trang web thật, cho nó đúng bốn người chạy bàn. Người chạy bàn ở đây là luồng xử lý, mỗi yêu cầu của khách cần một luồng cầm lấy. Bình thường có thể có tới hai trăm, mình bớt lại cho mau thấy.
Trang này viết đúng bài. Người chạy bàn đưa đơn qua quầy, nhận giấy hẹn, rồi quay ra lo khách khác, khỏi đứng đợi kết quả.
Mình cho dây đứt mười lăm giây. Đơn đầu tiên đưa qua, có giấy hẹn liền. Rồi bốn đơn nữa tới, bốn người chạy bàn đưa qua quầy. Và cả bốn đứng luôn ở đó.
Tay chìa ra, mà giấy hẹn không ai đưa. Lệnh gửi, cái lệnh ai cũng nói gọi xong là về liền, chưa chịu về.
Chị Hạnh giơ tay xin cái thực đơn. Cả quán còn ai rảnh đâu mà nghe. Chị đợi chừng mười ba giây, tới khi dây nối lại.

## 14 · quen-duong · Quên đường · forgot_the_way
Hình: Thư viện Kafka cầm bản đồ các quyển. Dây đứt, bản đồ trắng dần. Nó chạy tới đầu dây hỏi đường, đầu dây cụt. Bốn người đứng sau lưng. Đồng hồ của lần mở ứng dụng bò gần hết một phút.
Khoa hỏi: sao đơn đầu có giấy hẹn, mà bốn đơn sau lại không?
Muốn đưa đơn đi thì thư viện phải biết quyển nằm ở máy nào. Bình thường nó biết sẵn, nên nhận đơn rồi viết giấy hẹn liền. Đơn đầu tiên tới lúc nó còn nhớ.
Nhưng khi mất hết mọi đường tới Kafka, bản mình đang dùng sẽ bỏ những gì đã biết, rồi đi hỏi đường lại từ đầu. Mà người chỉ đường thì ngồi bên kia sợi dây đang đứt.
Chưa hỏi được đường thì nó chưa viết giấy hẹn. Ai gọi lệnh gửi lúc đó thì cứ đứng đó.
Đứng tới bao lâu? Có một cái hạn riêng, tên là max block, mặc định một phút. Cái hạn hai phút hôm thứ ba chỉ bắt đầu đếm khi đã có giấy hẹn trong tay, nên nó đâu có ngó tới mấy người đang đứng ở quầy.
Mình thử luôn bữa tệ nhất, là vừa mở ứng dụng lên mà chưa gặp được Kafka lần nào. Bốn đơn đứng đủ một phút rồi báo lỗi. Người chỉ muốn coi thực đơn thì đợi gần một phút.
Còn quán có nhiều máy Kafka, mất đường này còn đường khác, thì mình chưa thử.
Khoa đi ra quầy, gỡ tờ giấy hồi sáng xuống.

## 15 · mot-giay · Đứng một giây thôi · one_second_at_the_counter
Hình: Bốn người chạy bàn quay ra sau một giây, chị Hạnh có thực đơn. Bốn thẻ đơn bị trả lại tay khách. Hai lối lỗi tách ra: thẻ còn trong tay, và thẻ khuất sau màn sương giữa dây.
Bạn hạ max block xuống còn một giây, cho dây đứt y như cũ. Bốn người chạy bàn đứng một giây rồi quay ra. Chị Hạnh tới sau một chút, đợi chừng nửa giây là có thực đơn.
Đổi lại, bốn người đặt món kia đều bị báo lỗi. Trong khi hồi nãy, cứ đứng đợi tới lúc có dây thì đơn nào cũng vào. Một giây là số mình đặt để thử thôi. Quán bạn chịu để ai đợi, cái đó bạn phải chọn.
Khoa hỏi: vậy bốn người đó, mình cũng nói là chưa chắc hả anh?
Khỏi. Lần này thì biết chắc. Lệnh gửi báo lỗi ngay ở quầy, giấy hẹn còn chưa có, tức là đơn chưa rời khỏi quán. Mấy bữa mình thử, lỗi kiểu này thì trong quyển đều không có đơn. Cứ nói thẳng: quán chưa nhận được, chị bấm lại giùm.
Còn đã cầm giấy hẹn, rồi trên giấy hiện ra hết giờ, đó mới là chưa biết.
Hai lỗi này tới từ hai chỗ khác nhau. Phần mềm của bạn phải hứng cả hai, đừng chỉ ngồi canh tờ giấy hẹn.
Khoa bưng ra cho chị Hạnh một tô bún riêu, xin lỗi vì bắt chị đợi. Chị nói: ủa, chị đã đặt đâu?

## 16 · chung-chuyen · Đi chung một chuyến · one_ride_together
Hình: Quán vắng. Khoa viết tờ giấy mới. Trên bàn, bữa đứt tám giây phát lại: dây vừa nối, mười hai thẻ đơn leo lên chung một chuyến xe. Sếp chỉ tay, bạn cầm bút khựng lại.
Tối chủ nhật, quán vắng, ngoài đầu hẻm người ta đã lấp đường xong. Khoa lật tờ giấy cũ ra mặt sau, viết lại: chưa biết thì nói chưa biết, rồi cho người ta bấm lại.
Chị Thu vừa tan ca, ghé đón con. Cô bé khoe với mẹ là tuần này con quen mặt hết cả quán rồi. Chị Thu nhìn Khoa, cười: chị bấm có mấy cái mà nuôi con chị cả tuần.
Bạn thì ngồi coi lại bữa đứt dây tám giây, muốn tự cắt dây thử thì hướng dẫn ở phần mô tả. Sếp đứng sau lưng, chỉ vào khúc dây vừa nối lại: ủa, chỗ này sao nhiều đơn đi một lượt vậy em?
Mười hai đơn đang kẹt, dây vừa có là leo lên chung một chuyến.
Sếp ngẫm nghĩ: đi chung được hả? Vậy sao ngày thường mình cho mỗi đơn đi một chuyến?
Khoa chen vô: tại đâu có ai đứng sẵn mà chờ đi chung anh. Muốn đông thì phải bắt người tới trước ráng đợi người tới sau.
Sếp quay qua bạn: vậy bắt người ta đợi bao lâu thì vừa?
Bạn mở miệng, định đáp đại một con số. Rồi bạn nhìn tờ giấy Khoa vừa dán, và nói: em chưa biết. Để em đo.
