# Mất điện giữa mẻ, Kafka đọc tiếp từ đâu? Commit offset và dòng cấu hình nằm im cả năm

Góc mở: quán cúp điện, Khoa rọi đèn điện thoại lên cuốn sổ và thấy cái dải đánh dấu nằm sai chỗ. Cái dải chỉ nhớ một con số, ai nói gì cũng tin. Lần lượt có người tới nói trễ, nói sớm, nói dối với nó. Rồi quán nghỉ Tết, không ai tới nữa, và nó bị vứt đi.

## 1 · cup-dien · Cúp điện, đơn 16 · lights_out
Hình: Bếp tối om. Vệt đèn điện thoại quét từ chảo của Khoa (thẻ 16 dở dang) sang cuốn sổ. Dải đánh dấu nằm ngay dưới dòng 10.
Bảy giờ tối, quán cúp điện cái phụt. Trong bếp đen thui, chỉ còn nghe tiếng mỡ xèo xèo nhỏ dần trên chảo.
Khoa một tay còn cầm cái sạn, tay kia mò điện thoại, bật đèn lên. Cậu rọi vào chảo trước. Đĩa cơm chiên của đơn mười sáu, mới chín có một nửa.
Tối đó một mình Khoa đứng bếp, giữ một quyển sổ. Khách gọi hai mươi đơn. Mẻ đầu mười đơn, cậu nấu xong rồi. Cậu ôm tiếp mẻ thứ hai, từ đơn mười một tới đơn hai mươi, và nấu được năm đơn. Đơn mười sáu là đơn thứ sáu của mẻ.
Rồi cậu rọi sang cuốn sổ. Cái dải đánh dấu vẫn nằm đó, ngay dưới đơn mười.
Khoa gọi với ra ngoài: anh ơi, đúng cái bữa em hỏi anh nè.
Bữa trước cậu hỏi, đang nấu dở một mẻ mà mất điện thì lúc có điện lại, nấu tiếp từ đơn nào. Bạn, người viết phần mềm cho cái bếp này, hôm đó há miệng ra rồi thôi. Giờ thì khỏi cần đoán, vì đèn vừa sáng lại.

## 2 · nau-lai · Bếp bắt đầu từ đơn 11 · from_eleven
Hình: Đèn sáng. Phát lại lượt chạy thật: bếp mở dòng 11, thẻ 11 tới 15 lần lượt nhận dấu nấu thứ hai, rồi 16 chạy tiếp tới 25.
Bếp mở sổ ra, và nấu đơn mười một.
Khoa đứng ngó, muốn cản mà không được. Đơn mười một cậu nấu rồi, khách đang ăn ngoài kia. Vậy mà bếp cứ làm lại, mười một, mười hai, cho tới đơn mười lăm. Xong năm đơn đó mới tới đĩa cơm chiên dở dang của đơn mười sáu.
Mình dựng lại đúng tối ấy trên một cái quán thu nhỏ, đang nấu dở thì cho chương trình tắt ngang. Mình chạy hai lượt, cả hai lượt mở lại nó đều bắt đầu từ đơn mười một.
Không khách nào bị bỏ quên. Trong lúc cúp điện có thêm năm người đặt món, lát sau họ cũng được nấu đủ. Chỉ có năm khách kia, đang ăn thì thấy bưng ra thêm một phần y hệt.
Có ông khách cười: quán khuyến mãi hả em?
Vậy câu trả lời cho Khoa là đơn mười một. Nhưng rõ ràng cậu đã nấu tới đơn mười sáu. Năm đơn ở giữa, ai quên?

## 3 · hai-vi-tri · Hai con số khác nhau · two_positions
Hình: Trên cùng quyển sổ có hai mốc: ngón tay Khoa ở dưới dòng 20, dải ở dưới dòng 10. Đèn tắt, ngón tay biến mất, dải còn nguyên.
Lúc nấu, cái bếp có tới hai chỗ để nhớ mình đọc tới đâu.
Chỗ thứ nhất nằm trong đầu nó. Vừa ôm mẻ thứ hai về là nó nhớ liền: đã lấy tới đơn hai mươi rồi. Con số này chạy nhanh, nhưng chỉ nằm trong đầu. Khoa ngoài đời thì còn nhớ, chứ cái chương trình nấu ăn mà mất điện, lúc tỉnh dậy nó quên sạch.
Chỗ thứ hai là cái dải đánh dấu, nằm bên Kafka. Cúp điện ở quán thì nó chẳng hề hấn gì. Mở bếp lên, chỉ còn cái dải để mà hỏi.
Mà cái dải này thật thà lắm. Cả đời nó chỉ nhớ một con số, là dòng kế tiếp cần đọc. Dòng thứ mấy trong sổ, dân trong nghề gọi là offset. Nó không nếm món, không đếm đĩa, không biết đơn nào chín đơn nào sống. Có người tới bảo dời xuống đây, nó dời xuống đó. Cái việc tới bảo ấy gọi là commit.
Theo nết mặc định của Spring, bếp nấu xong trọn một mẻ mới tới nói với nó. Mẻ đầu xong, bếp tới nói một câu. Mẻ thứ hai chưa xong thì đứt bóng, nên suốt từ đơn mười một tới lúc tối thui, cái dải không nghe ai nói gì.
Người đầu tiên nói với nó là một người nói trễ. Trễ có năm đơn, mà năm đĩa đồ ăn thì đang nguội ngoài bàn.

## 4 · noi-som · Báo trước cho chắc · too_early
Hình: Năm đĩa thừa trên quầy. Bếp đổi thứ tự: dải nhích trước, chảo nóng sau. Đèn tắt khi dải vừa qua dòng 16. Đèn sáng, bếp mở dòng 17, ô 16 trống.
Chị quản lý nhìn năm đĩa trả về mà xót. Tiền thịt tiền gạo chứ có phải lá mít đâu. Chị bảo: vậy đừng có đợi nấu xong. Cầm đơn nào lên thì báo liền đơn đó, rồi hẵng nấu. Cúp điện nữa cũng khỏi sợ nấu trùng.
Bạn nghe thấy cũng xuôi tai. Bạn sửa: cầm đơn lên, nói với cái dải là xong rồi nhé, sau đó mới bật bếp.
Mấy hôm sau lại cúp điện, mà cũng trúng ngay đơn thứ sáu của mẻ. Cái dải lần này đã nằm dưới đơn mười sáu. Có điện lại, bếp nấu tiếp từ đơn mười bảy. Không đĩa nào bị nấu lại. Chị quản lý gật đầu, ưng bụng lắm.
Đơn mười sáu bữa đó là của một cô giáo. Cô có bốn mươi phút trước giờ dạy lớp tối, gọi một đĩa cơm tấm rồi ngồi chấm bài.
Chấm hết xấp bài, cô ngẩng lên. Bàn nào cũng có đồ ăn. Cô hỏi, Khoa dò trong bếp, không thấy đơn nào đang chờ hết. Cô cười nói thôi không sao, rồi ôm cặp đi dạy với cái bụng đói.
Sổ còn nguyên dòng của cô. Nhưng cái dải đã nằm phía dưới, và bếp thì không nhìn lên lại.

## 5 · thua-hay-thieu · Thà dư hay thà thiếu? · spare_or_missing
Hình: Hai bàn đặt cạnh nhau. Bàn trái có hai đĩa giống hệt. Bàn phải trống, cô giáo xếp bài vào cặp. Dải nằm ở giữa, đứng yên.
Bạn thử đứng vào chỗ cái dải mà nghĩ. Bếp bảo xong đơn mười sáu, nó tin. Đơn ấy mới cầm lên, còn chưa bật lửa, làm sao nó biết được.
Hai lần cúp điện, cùng một chỗ, ra hai chuyện khác nhau. Nói trễ thì có người được hai phần. Nói sớm thì có người chẳng có phần nào.
Khác nhau nữa là ai la lên. Hai đĩa giống nhau thì khách cười, bưng trả, quán biết liền. Còn cô giáo mà không hỏi, chắc tới giờ cũng chưa ai hay là có một đơn bị rớt.
Nên bạn đừng hỏi cách nào đúng. Hỏi thử việc của mình chịu được chuyện nào. Tin nhắn chúc khách buổi sáng, sót một người cũng chẳng chết ai. Còn đơn khách đã đặt thì thà dư.
Chị quản lý nghĩ tới cô giáo, im một hồi, rồi nói: thôi, dư đi em.
Chọn dư rồi thì vẫn còn muốn dư ít lại. Có cách nào không?

## 6 · tung-don · Xong đơn nào báo đơn đó · one_by_one
Hình: Dải đi sát sau từng thẻ vừa nấu xong. Đèn tắt ở đơn 16, dải ở dưới dòng 15. Mở lại, bếp cầm đúng thẻ 16.
Có chứ. Bạn cho bếp nấu xong đơn nào thì tới nói liền đơn đó, khỏi chờ hết mẻ.
Mình cho cúp điện lần nữa, vẫn ngay đơn mười sáu. Cái dải đang nằm dưới đơn mười lăm, có điện lại thì bếp nấu từ đơn mười sáu. Đĩa cơm dở dang được làm lại từ đầu, không ai phải ăn hai phần, cũng không ai bị quên.
Nghe như xong chuyện. Chỉ có điều, giữa lúc món vừa chín với lúc bếp chạy tới nói, vẫn có một cái khe nhỏ. Cúp điện lọt đúng khe đó thì vẫn nấu lại một đơn. Buổi thử của mình không rơi trúng, chứ khe thì có thật.
Với lại cứ mỗi đơn là một lần chạy đi nói. Khoa nhìn mà mệt giùm: nấu có chút xíu mà chạy tới chạy lui hoài vậy anh?
Còn nếu tối đó đừng cúp điện, chỉ là tới giờ tắt bếp bình thường, thì cách cũ cũng êm. Mình ra lệnh nghỉ lúc bếp đang dở đơn mười sáu. Nó không buông chảo. Nó nấu nốt tới đơn hai mươi, tới nói với cái dải một câu, rồi mới tắt đèn.
Anh đồng nghiệp ngồi kế bên nghe nãy giờ, chép miệng: mắc gì phải tự chạy đi nói? Có người nói giùm mà.

## 7 · tu-luu · Cứ 5 giây một lần · every_five_seconds
Hình: Một cái đồng hồ nhỏ đứng cạnh dải, năm giây mới lên tiếng một lần. Bếp nấu nốt tới 80, chào ra về, dải vẫn ở 50. Ba mươi thẻ sáng lại.
Người anh nói tới là cái dòng lạ bữa trước, enable auto commit. Thư viện Kafka để sẵn là bật, qua tay Spring thì thành tắt. Bật nó lên, cứ khoảng năm giây, lúc bếp quay lại lật sổ lấy mẻ mới, sẽ có người báo giùm bếp đã làm tới đâu.
Mình thử với một trăm đơn. Lần này mình không cúp điện, mình cho nghỉ đàng hoàng. Bếp nấu xong tới đơn tám mươi mới tắt. Vậy mà cái dải vẫn nằm dưới đơn năm mươi. Sáng ra, bếp nấu lại ba mươi đơn.
Cái đồng hồ nói thưa, còn lúc bếp chào ra về, nó không nói nốt câu cuối. Với bản Spring mình đang chạy, quyển sổ được trả lại trước rồi bếp mới đóng, nên lúc đóng cửa, trong tay chẳng còn quyển nào mà báo.
Được cái buổi đó không mất đơn nào. Người nói giùm này chỉ nói trễ, trễ hơn hẳn. Bạn tắt nó đi, để bếp tự nói như cũ.
Anh đồng nghiệp chưa chịu thua. Vậy chứ em kiếm thêm cho Khoa một người phụ đi, là nhanh liền.

## 8 · nguoi-phu · Nhận rồi, xong rồi · helper_tray
Hình: Khay 100 thẻ được trao sang tay cậu phụ trong một nhịp. Dải vọt xuống dưới dòng 100 khi cậu phụ mới cầm thẻ thứ hai. Đèn tắt ở thẻ 76, 25 ô cuối trống.
Cái này thì nghe hay thiệt. Khoa đứng trước, cầm đơn, đưa ra sau cho cậu phụ nấu. Đưa xong thì Khoa rảnh tay, quay lại lấy đơn khác liền. Bạn sửa đúng như vậy.
Mình thử cũng một trăm đơn. Chưa kịp chớp mắt, Khoa đã đưa hết cả trăm đơn ra sau, và bếp tới nói với cái dải: xong hết rồi. Cái dải tin, chạy một mạch xuống dưới đơn một trăm.
Lúc đó cậu phụ mới cầm tới tờ đơn thứ hai.
Nhìn từ ngoài vào, ai cũng khen. Hỏi Kafka thì không còn đơn nào chờ. Cậu phụ cứ lui cui nấu phía sau, tới đơn bảy mươi sáu thì cúp điện.
Có điện lại, bếp hỏi cái dải: tới đâu rồi? Dưới đơn một trăm. Vậy là bếp ngồi chờ khách mới.
Từ đơn bảy mươi sáu tới đơn một trăm, hai mươi lăm khách, không ai nấu cho họ nữa. Xấp đơn trên tay cậu phụ thì tắt theo đèn rồi. Mình lục hết log, không có dòng lỗi nào.
Cái lần nói sớm hồi nãy, quán mất một đơn. Lần này mất hai mươi lăm. Mà bạn đâu có dặn nó nói sớm. Vậy câu xong rồi đó, ai nói?

## 9 · ham-tra-ve · Quay về nghĩa là xong · return_means_done
Hình: Ô cửa giao đơn: thẻ đi vào, bếp quay ra tay không, dải nhích. Sau vách, chảo còn nguội. Rồi sửa lại: bếp chỉ quay ra khi đĩa đã chín.
Bạn nói đó, chỉ là bạn nói mà không hay.
Trong Spring, bạn viết một hàm để nhận đơn. Spring đưa đơn vào, rồi đứng ngoài cửa đợi. Hàm chạy xong, quay ra mà không kêu lỗi gì, thì Spring hiểu là đơn đã làm xong. Nó tới nói với cái dải đúng như vậy.
Còn hàm của bạn thì vừa cầm đơn vào, giao cho cậu phụ, rồi quay ra liền. Mặt tỉnh bơ. Spring thấy bạn ra tay không thì tưởng đã nấu, đâu có ai nói cho nó biết phía sau vách còn một chồng.
Nên người nói dối cái dải lần này chẳng có ý xấu. Người ta chỉ muốn nhanh.
Bạn sửa lại, món chín rồi mới quay ra. Cần người phụ thì vẫn được, nhưng phải đợi người ta nấu xong mới nói là xong.
Cũng từ đó, bạn không nhìn cái dải mà đoán nữa. Mình có thử một đơn mà lần nào nấu cũng hỏng. Bếp ráng mười lần, ghi một dòng lỗi rồi bước qua, và cái dải vẫn đi xuống như thường. Nó nằm dưới đơn hai mươi thì cũng chỉ có nghĩa là có người bảo nó xuống đó.
Trễ, sớm, dối, nó nghe đủ cả rồi. Mà vố đau nhất lại tới từ một câu bạn viết ra, rồi suốt cả năm chẳng có ai đọc tới.

## 10 · doi-loi-dan · Đổi một dòng cho yên tâm · harmless_line
Hình: Tờ dặn trên tường bếp: "từ đầu" gạch đi, thay bằng "đơn mới thôi". Đèn tắt rồi sáng vài lượt, dải vẫn ở dưới dòng 10, bếp vẫn mở dòng 11.
Hồi mới nấu trùng, chị quản lý có dặn bạn tìm cho ra chỗ nào làm bếp nấu lại. Bạn mở file cấu hình, thấy một dòng ghi: đọc từ đầu.
Bạn vỗ đùi. Thủ phạm đây chứ đâu, mở lên mà đọc từ đầu thì nấu lại là phải rồi. Bạn đổi nó thành: đơn mới thôi. Tên thật của dòng này là auto offset reset. Đọc từ đầu là earliest, còn đơn mới thôi là latest.
Đổi xong, bạn thử cẩn thận. Tối tắt bếp, sáng mở lên. Trong lúc đóng cửa có mười khách đặt trước, từ đơn mười một tới đơn hai mươi. Bếp nấu đủ, không thiếu, không trùng.
Mình cũng thử y vậy, cả hai câu dặn. Kết quả giống nhau từng đơn một.
Giống nhau thì đáng lẽ phải thấy lạ. Đổi hẳn từ câu này sang câu kia mà bếp chẳng khác gì, tức là chưa ai đọc tới câu đó. Cái dải còn, thì bếp hỏi cái dải. Bài trước mình có nói rồi, câu dặn ấy chỉ dành cho cái tên chưa có dải.
Mà bếp của quán thì có dải từ đời nào. Nên bạn nghĩ, để vậy cũng được, có hại gì đâu.
Dòng đó nằm im trong file gần trọn một năm, tối nào tắt, sáng nào mở, chưa sai lần nào.

## 11 · khong-ai-toi · Không còn ai tới · nobody_came
Hình: Quán treo bảng nghỉ Tết, dải dưới dòng 10. Tờ lịch rơi từng tờ. Tới tờ thứ bảy, dải phai rồi mất. Mười thẻ 11 tới 20 rơi vào sổ sau đó.
Hai mươi tám Tết, quán nghỉ. Khoa nấu xong đơn cuối cùng, tắt bếp đàng hoàng, về quê. Mình đánh số lại cho dễ theo: lúc đóng cửa, cái dải nằm dưới đơn mười.
Mùng một, không ai tới nói gì với nó. Mùng hai cũng vậy. Cái dải nằm trong quán trống, ôm một con số, đợi.
Bên Kafka có một lệ, trước giờ quán chưa bao giờ đụng tới. Nhóm nào không còn ai chạy thì cái dải của nhóm đó chỉ được giữ thêm một thời gian. Mặc định là bảy ngày. Quá bảy ngày mà vẫn không ai về, Kafka dọn nó đi.
Mà cả năm nay, quán có bao giờ nghỉ quá bảy ngày đâu.
Mùng sáu, cái dải bị dọn. Nó không cãi, xưa nay nó có cãi ai bao giờ. Kafka cũng đâu gọi điện cho bạn mà báo.
Mùng tám, sếp nhắn khách: mùng mười quán mở cửa lại, bà con đặt trước nha. Trong hai ngày, sổ có thêm mười đơn, từ đơn mười một tới đơn hai mươi. Đơn mười bốn là của chú Thịnh.

## 12 · khai-truong · Chú Thịnh tới lấy cơm · opening_day
Hình: Sáng khai trương, bếp sáng đèn, Khoa đứng chờ, không thẻ nào. Chú Thịnh ở quầy chìa điện thoại dấu xanh. Thẻ 21 tới, bếp nấu ngay.
Sáng mùng mười, quán treo dây pháo giấy, bếp sáng đèn từ sớm. Khoa đeo tạp dề mới, đứng đợi. Màn hình không có đơn nào. Cậu nghĩ đầu năm người ta còn ăn bánh chưng, chắc trưa mới đông.
Mười giờ, chú Thịnh ghé. Bữa nay tổ thợ của chú ra quân đầu năm, chú đặt mười hai phần cơm từ hôm kia, giờ tới lấy.
Khoa ngó bếp, ngó màn hình, rồi ngó chú. Dạ, đơn nào chú?
Chú Thịnh rút điện thoại, chìa ra. Quán đã nhận đơn. Lần này chú còn kỹ, chú gọi hỏi quán rồi, chị quản lý mở sổ ra thấy đơn của chú, nói có rồi nha chú. Mà có thật. Đơn mười bốn nằm trong sổ, rõ ràng từng chữ.
Vừa lúc đó có khách ngang đường tạt vào, gọi một tô phở. Đơn hai mươi mốt. Khoa thấy liền, nấu liền, bưng ra còn bốc khói.
Người mới tới thì có ăn. Người đặt trước hai ngày thì đứng nhìn.
Rồi thêm hai người nữa vào hỏi đồ đặt trước. Chị quản lý dò sổ, mười đơn, chưa có đơn nào được nấu. Ngoài cổng, mười hai anh thợ ngồi trên xe đợi cơm.

## 13 · dong-thuc-day · Dòng cấu hình thức dậy · line_wakes_up
Hình: Phát lại hai lượt cạnh nhau, dải đã mất. "Đơn mới thôi": bếp bước qua mười thẻ, đứng ở 21. "Từ đầu": bếp nấu lại 1 tới 10 rồi nấu 11 tới 20.
Bạn chạy ra quán, câu đầu tiên hỏi Khoa là: em có đụng gì không? Khoa lắc đầu. Bạn cũng đâu có đụng gì. Vẫn phần mềm trước Tết, vẫn cấu hình trước Tết.
Bạn lật log. Không có lỗi, không có cảnh báo. Chỉ có hai dòng nằm lẫn trong đám dòng bình thường. Dòng đầu nói không tìm thấy vị trí đã lưu. Dòng sau nói đặt vị trí về cuối sổ.
Sáng đó bếp mở lên, đi hỏi cái dải như mọi ngày, mà không còn ai ở đó để trả lời. Bếp mới quay sang tờ dặn trên tường, lần đầu tiên trong cả năm. Trên đó bạn ghi: đơn mới thôi.
Vậy là bếp nhảy tới cuối sổ, đứng chờ người kế tiếp. Mười đơn đặt trước nằm ngay sau lưng nó.
Mình chạy lại đúng chuyện này. Nói thật là mình không ngồi đợi bảy ngày, mình rút hạn giữ xuống còn một phút. Cùng phần mềm, cùng mười đơn, chỉ khác là nghỉ bao lâu. Nghỉ ngắn thì hai câu dặn ra y như nhau. Nghỉ quá hạn, câu đơn mới thôi bỏ quên đủ mười đơn. Còn câu đọc từ đầu thì nấu lại mười đơn cũ, nhưng không quên ai.
Cái câu bạn đổi để khỏi nấu trùng, tới lúc có người nghe, nó bỏ đói chú Thịnh.

## 14 · khi-nao-hoi · Khi nào bếp mới nhìn tờ dặn? · when_asked
Hình: Bếp hỏi dải trước, tờ dặn trên tường mờ. Dải mất, tờ dặn sáng lên. Rồi dải còn ở dòng 10 nhưng đầu sổ tới dòng 20 bị xé, tờ dặn lại sáng.
Vậy tờ dặn đó không phải là mỗi lần mở lên thì đọc từ đâu. Nó là câu để dành cho lúc bếp không biết hỏi ai.
Mất dải là một lúc như thế. Còn một lúc nữa: dải vẫn còn, mà chỗ nó chỉ thì đã bị dọn khỏi sổ. Sổ cũng có hạn chứ đâu giữ mãi.
Mình xóa thử phần đầu sổ, tới hết đơn hai mươi, trong khi cái dải còn chỉ dưới đơn mười. Phía sau vẫn còn mười đơn chưa ai nấu. Dặn đọc từ đầu thì bếp nấu từ đơn hai mươi mốt, vớt được mười đơn đó. Dặn đơn mới thôi thì nó bước qua luôn cả mười đơn còn nằm sờ sờ trong sổ.
Kafka còn cho dặn kiểu thứ ba, đại ý là đừng tự đoán. Lúc đó bếp không nấu gì hết, cứ báo lỗi liên tục cho tới khi có người vào xem. Ồn, nhưng thật thà.
Ba câu đó, quán nên chọn câu nào thì tùy chỗ bạn chịu được chuyện gì, y như hồi chị quản lý chọn thà dư. Có điều lần trước là chọn lúc cúp điện. Lần này phải chọn trước cả một cái Tết.

## 15 · sua-lai · Hỏi trước khi mở cửa · ask_before_opening
Hình: Mười phần cơm đặt trước ra khỏi bếp, chú Thịnh ôm thùng cơm. Tờ dặn đổi lại "từ đầu". Tờ lịch nghỉ có dòng nhắc: dải còn không?
Trưa mùng mười, cả quán vô bếp. Chị quản lý đọc từng đơn trong sổ, Khoa nấu tay. Mười hai phần của chú Thịnh ra trước.
Bạn bưng thùng cơm ra tận xe, xin lỗi chú. Chú nói: chú gọi rồi, mà quán cũng nói có rồi. Bạn đứng im. Có trong sổ với có người nấu, hóa ra là hai chuyện.
Tối đó bạn đổi tờ dặn về lại đọc từ đầu. Quán đã chọn thà dư, thì lúc mất dải cũng nên dư. Có khi nó sẽ nấu lại vài đơn cũ, tùy sổ còn giữ được bao nhiêu.
Bạn xin anh giữ máy chủ cho cái dải ở lại lâu hơn kỳ nghỉ dài nhất của quán. Rồi bạn ghi thêm vào tờ việc phải làm trước khi mở cửa lại: hỏi Kafka xem cái dải còn không, đang nằm ở đâu. Hỏi trước khi bật bếp, chứ bật lên rồi là nó tự chọn mất.
Khoa đứng coi, hỏi: vậy từ giờ em cứ nấu xong mới báo, nghỉ lâu thì nhớ ngó cái dải, là hết chuyện hả anh?
Bạn tính gật. Mà đúng lúc đó, đèn chớp hai cái rồi tắt.

## 16 · bon-muoi-bon-giay · 44 giây đợi ai? · forty_four_seconds
Hình: Đèn sáng lại, Khoa đứng trước bếp, tay không có sổ. Thẻ đơn nằm chờ. Đồng hồ chạy tới 44. Bên kia bàn, Kafka nhìn về một chỗ trống.
Có điện lại, Khoa bật bếp lên liền. Lần này cậu biết trước sẽ nấu từ đơn nào rồi. Cái dải nằm đó, nói rõ ràng.
Nhưng bếp đứng im.
Đơn nằm chờ trong sổ. Bếp nóng rồi. Cả quán có một mình Khoa, không ai giành với cậu. Vậy mà Kafka không đưa sổ. Mười giây, hai mươi giây. Khoa quay qua nhìn bạn, bạn nhìn đồng hồ.
Mình cũng ngồi bấm giờ một lần như vậy, để nguyên mọi thứ theo mặc định. Hơn bốn mươi bốn giây sau khi bật máy, bếp mới được giao sổ. Còn bữa nào tắt bếp đàng hoàng rồi mở lại, chưa tới một giây là có.
Vậy trong bốn mươi bốn giây đó, Kafka đang đợi ai?
Khoa nghĩ một hồi rồi hỏi thêm: nếu lâu vậy nó mới biết một người đã đi, thì lỡ em còn đứng đây, mà món em nấu lâu quá, nó có tưởng em đi luôn rồi không anh?
Câu này bài sau mình chạy thử rồi mới dám trả lời. Bạn nào muốn tự tay cúp điện một cái bếp, hay cho nó nghỉ Tết trong một phút, hướng dẫn chạy lại mình để ở phần mô tả.
