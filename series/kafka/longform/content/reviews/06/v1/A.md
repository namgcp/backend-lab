# Cúp điện giữa mẻ, Kafka đọc tiếp từ đơn nào? Và vì sao nghỉ Tết xong lại mất đơn

Góc mở: cúp điện thật, Khoa đang dở đơn thứ sáu của mẻ. Có điện lại, năm người khách nhận món hai lần, và Khoa nghĩ là tại cậu. Cậu áy náy tới mức bày cho bạn một cách sửa. Cách đó chạy êm từ mùa nóng tới tận Tết, rồi bỏ quên mười người khách đúng ngày quán mở cửa lại.

## 1 · to-thu-hai · Mỗi khách hai tô · second_bowl
Hình: Bếp đang sáng, 20 thẻ chờ, Khoa cầm thẻ 16. Đèn tắt phụt. Đèn sáng lại, thẻ 11 tới 15 chạy ra bàn lần nữa, mỗi bàn có hai tô giống nhau.

Khoa từng hỏi bạn một câu: đang ôm một mẻ mười đơn, nấu tới đơn thứ sáu thì mất điện, có điện lại thì nấu tiếp từ đơn nào? Hôm đó bạn há miệng, rồi thôi. Tối nay thì cúp điện thật.

Đang sáng trưng, tự nhiên tối thui. Khoa đứng bếp một mình, trong sổ có hai mươi đơn chờ sẵn. Mẻ đầu mười đơn, cậu nấu xong rồi. Mẻ sau cậu ôm từ đơn mười một tới đơn hai mươi. Xong được năm đơn, đang dở đơn mười sáu thì đèn tắt.

Có điện lại, cậu bật bếp, mở sổ, cắm cúi nấu tiếp. Lúc tối trời lại có thêm năm khách gọi món, nên cậu càng vội.

Lát sau, năm cái bàn ngoài kia lần lượt vẫy chị quản lý. Không ai bị thiếu món hết. Người nào cũng đang ăn dở một tô, thì được bưng ra thêm một tô y chang.

Có cô khách còn khen: quán này cúp điện mà được khuyến mãi hả em?

Chị quản lý bưng năm cái tô trở vô bếp. Khoa nhìn, hai tai đỏ lên. Dạ, chắc tại em.

Mà đâu phải tại Khoa. Sổ đưa đơn nào, cậu nấu đúng đơn đó. Vậy sao sổ lại đưa cho cậu năm đơn đã nấu rồi?

## 2 · hai-cai-moc · Hai cái mốc · two_marks
Hình: Một quyển sổ, hai mốc: ngón tay Khoa sau dòng 20, dải đánh dấu sau dòng 10. Đèn tắt, ngón tay biến mất, dải còn nguyên. Đèn sáng, ngón tay đặt xuống dòng 11.

Mình dựng lại tối đó trên một cái quán thu nhỏ, có một quyển sổ, một người bếp. Tới đơn mười sáu thì mình giết ngang chương trình, không cho nó kịp dọn dẹp gì. Rồi mình ngồi coi hai chỗ cùng lúc.

Chỗ thứ nhất là trong đầu Khoa. Cậu đã ôm mẻ về tay, nên trong đầu cậu, lần lật sổ tới sẽ bắt đầu sau đơn hai mươi.

Chỗ thứ hai là cái dải đánh dấu Kafka đang giữ. Suốt lúc Khoa nấu từ đơn mười một tới đơn mười sáu, cái dải nằm im re, ngay sau đơn mười.

Tức là có tới hai vị trí. Đang đọc tới đâu thì bếp tự nhớ. Đã lưu tới đâu thì Kafka giữ. Ngày thường hai chỗ này cứ đuổi theo nhau, nên ít ai để ý là chúng khác nhau.

Khổ cái, trí nhớ của bếp ở quán này nằm trong máy. Điện tắt một cái là trắng trơn. Có điện lại, Khoa chẳng nhớ đã nấu những gì, chỉ còn biết hỏi Kafka: em làm tới đâu rồi? Kafka nhìn cái dải rồi đáp, xong đơn mười rồi đó.

Thế là cậu bắt đầu lại từ đơn mười một. Câu Khoa hỏi hôm nọ, giờ đã có câu trả lời: em nấu lại từ đầu mẻ.

Nhưng Khoa nấu xong năm đơn rồi kia mà. Sao không ai nhích cái dải lên giùm cậu?

## 3 · ai-doi-dai · Ai dời cái dải? · who_moves_it
Hình: Khoa đưa từng món ra cửa, Spring đứng cạnh ghi nhận. Dải đứng yên suốt mười món rồi trượt một phát mười dòng. Kafka chỉ thấy một con số.

Người dời dải là Spring, đứng ngay cạnh Khoa.

Bạn viết một hàm nhận đơn. Có đơn tới thì Spring gọi hàm đó, hàm chạy xong thì Spring hiểu là đơn này xong. Nhưng nó chưa báo cho Kafka vội. Mặc định, nó đợi hết cả mẻ rồi mới báo một lần, và cái dải nhảy một phát qua mười dòng. Trong nghề, việc báo để lưu vị trí đó gọi là commit.

Đơn thứ sáu thì mẻ chưa hết, nên chưa có gì được lưu.

Còn Kafka thì đâu có đứng trong bếp mà thấy năm cái tô đã bưng ra. Nó chỉ biết con số bên bếp gửi qua. Gửi sao thì nó giữ vậy.

Khoa nghe xong thở ra được một chút. Vậy là em không quên, tại chưa ai ghi lại giùm em.

Chị quản lý thì vẫn đứng nhìn năm cái tô nguội ngắt. Chị hỏi bạn: vậy sao không ghi sớm hơn đi?

## 4 · gach-truoc · Gạch sổ trước rồi nấu · mark_first
Hình: Khoa cầm thẻ 16, dải trượt qua dòng 16 trước, rồi chảo mới lên lửa. Đèn tắt. Đèn sáng, Khoa cầm thẻ 17. Ô 16 trống, một cậu sinh viên ngồi trước bàn trống.

Ý chị là vầy: cầm tờ đơn lên thì gạch sổ luôn, rồi hẵng nấu. Gạch rồi thì có cúp điện mấy lần cũng đâu ai đưa lại tờ đó nữa. Đồ ăn chứ có phải giấy đâu mà làm dư hoài.

Nghe xuôi tai lắm. Bạn sửa phần mềm, để Khoa tự báo với Kafka từng đơn, báo xong mới bắc chảo lên.

Mùa nóng, điện yếu. Mấy hôm sau lại cúp, éo le sao cũng đúng lúc cậu đang dở đơn mười sáu.

Có điện lại, Khoa bật bếp. Lần này không bàn nào bị bưng ra hai tô. Chị quản lý nhìn bạn, gật đầu một cái.

Chỉ có cậu sinh viên ngồi góc trong là cứ ngó về phía bếp. Cậu gọi một đĩa cơm tấm. Người vào sau đã ăn xong, còn bàn cậu vẫn trống trơn. Đơn của cậu là đơn mười sáu.

Khoa lật sổ ra tìm. Đơn vẫn nằm đó, rõ từng chữ. Có điều nó đã nằm phía trên cái dải, mà phía trên dải nghĩa là xong rồi. Nên lúc mở lại, sổ đưa cho Khoa đơn mười bảy. Không ai đưa lại đơn mười sáu cho cậu nữa, tối nay không, mai cũng không.

Khoa nấu riêng một đĩa, bưng ra xin lỗi. Cậu sinh viên bảo không sao. Còn Khoa đi vào, nói nhỏ: thà em nấu dư còn hơn.

## 5 · du-hay-thieu · Thà dư hay thà thiếu? · extra_or_missing
Hình: Hai đường song song. Đường trên: nấu rồi ghi, đèn tắt ở giữa, ra hai tô. Đường dưới: ghi rồi nấu, đèn tắt ở giữa, bàn trống. Khoa đặt tay lên đường trên.

Câu Khoa nói, coi vậy mà gom được cả chuyện này.

Nấu với ghi là hai việc, nằm ở hai nơi. Kiểu gì cũng có việc trước việc sau, và điện thì cúp lúc nào nó thích. Nấu trước, ghi sau, cúp ở khúc giữa thì làm lại. Ghi trước, nấu sau, cúp ở khúc giữa thì mất hẳn.

Kafka không chọn giùm bạn được. Bạn phải tự hỏi quán này chịu nổi chuyện nào hơn.

Với cái bếp thì dễ trả lời. Tô dư nó nằm sờ sờ trên bàn, ai cũng thấy, chị quản lý xót tiền nhưng khách vẫn no. Còn đĩa cơm thiếu thì im lặng. Không có dòng lỗi nào, không có cái chuông nào. Nếu cậu sinh viên kia hiền quá, bỏ về luôn, thì tới giờ chắc cũng chưa ai hay.

Chứ nếu là tin nhắn quảng cáo thì có khi ngược lại. Mất một tin chẳng ai buồn, nhận hai lần mới bực.

Bạn trả lại thứ tự cũ: nấu xong mới ghi. Giờ chỉ còn mỗi chuyện năm cái tô. Có cách nào vẫn nấu trước, mà làm lại ít hơn không?

## 6 · tung-don · Xong đơn nào ghi đơn đó · one_by_one
Hình: Dải nhích từng dòng theo tay Khoa. Đèn tắt lúc đang nấu 16, dải ở sau dòng 15. Đèn sáng, thẻ 16 lên chảo lại, không bàn nào có hai tô.

Có. Nãy giờ cái dải nằm im là vì Spring đợi hết mẻ. Bạn đổi một chữ trong cấu hình, dặn nó xong đơn nào thì ghi luôn đơn đó.

Mình cho cúp điện lại, cũng ngay đơn mười sáu. Lần này cái dải bám sát theo tay Khoa, xong đơn mười lăm là nó đã nằm sau đơn mười lăm. Có điện, cậu mở sổ, gặp ngay đơn mười sáu đang nấu dở, bắc chảo làm lại từ đầu. Không ai bị hai tô, cũng không ai bị bỏ quên.

Chị quản lý mừng ra mặt. Khoa thì hỏi thêm một câu làm bạn hơi khựng: vậy lỡ em vừa bưng món ra khỏi bếp, chưa kịp ghi, thì cúp điện thì sao anh?

Thì vẫn có một tô bị nấu lại. Khe hở nó hẹp đi nhiều, nhưng nó còn đó. Tối nay chỉ là điện chưa cúp trúng khe thôi. Với lại, mỗi đơn giờ là một lần chạy qua hỏi Kafka, tốn thêm bao nhiêu thì mình chưa đo.

Nhưng Khoa vui rồi. Mấy tối liền cậu vừa nấu vừa huýt sáo.

Quán êm thì khách đông. Khách đông thì sếp lại nảy ra ý mới.

## 7 · nguoi-phu · Có người phụ cho nhanh · the_helper
Hình: Khay 100 thẻ. Khoa rút từng thẻ trao cho người phụ rồi quay lại ngay. Dải vọt xuống dòng 100, trong khi người phụ mới cầm thẻ thứ hai.

Sếp thấy Khoa vừa đọc sổ vừa nấu, thấy phí, bèn gọi thêm một người phụ. Từ nay Khoa chỉ việc nhận đơn, đưa qua tay người phụ, rồi quay lại lấy đơn khác. Người phụ lo đứng chảo.

Phần mềm cũng làm được y như vậy. Trong hàm nhận đơn, thay vì nấu tại chỗ, bạn giao đơn cho một luồng khác chạy riêng, rồi trả về ngay. Nhiều người viết kiểu này lắm, vì nó nhanh.

Nhanh thật. Trong quán thu nhỏ, mình cho dồn một trăm đơn, để Spring ghi dải theo kiểu mặc định. Chưa hết một cái chớp mắt, Khoa đã nhận sạch cả trăm đơn, rảnh tay đứng phủi tạp dề. Sếp ưng lắm.

Còn người phụ đứng sau lưng thì mới cầm tới đơn thứ hai.

Vậy mà cái dải đã nằm tuốt ở dưới, sau đơn cuối cùng.

Vì sao thì hồi nãy mình nói rồi: với Spring, hàm nhận đơn trả về nghĩa là đơn đã xong. Mà hàm này thì vừa trao tay đã trả về. Khoa đâu có nói dối. Cậu chỉ nói em nhận rồi, còn Kafka lại nghe thành khách có món rồi.

Lúc đó chưa ai thấy có gì sai. Điện vẫn đang sáng.

## 8 · hai-muoi-lam-khach · Khay đơn bay mất · vanished_tray
Hình: Người phụ đang cầm thẻ 76, đèn tắt, khay thẻ trên tay tan biến. Đèn sáng: Khoa mở sổ sau dòng 100, trang trắng. Lưới 100 ô, 25 ô cuối tối.

Người phụ nấu tới đơn bảy mươi sáu thì cúp điện.

Hai mươi lăm đơn, tính luôn cái đang dở trên chảo, lúc đó chỉ nằm trên tay người phụ. Mà trên tay, trong đầu, thì cúp điện là mất, giống hệt trí nhớ của Khoa.

Có điện lại, Khoa mở sổ. Dưới cái dải có năm đơn mới, cậu nhận đủ cả năm, món ra đàng hoàng. Nhìn vào tưởng bếp chạy ngon lành.

Ngoài kia, hai mươi lăm người khách ngồi chờ. Vẫn là cái lỗi gạch sổ trước khi nấu, có điều lần này nó mang tên khác, là làm cho nhanh.

Không có dòng lỗi nào hết. Chị quản lý phải đi từng bàn, cầm giấy ghi lại tay. Khoa đi theo sau, cúi đầu xin lỗi đủ hai mươi lăm lần, cho một việc cậu làm đúng y lời dặn.

Tối đó bạn gỡ đoạn giao tay ra. Khoa lại tự nấu, nấu xong mới được trả lời là xong. Còn muốn chia việc thì phải đợi người kia làm xong đã, rồi mới trả lời.

Thấy bạn vò đầu bứt tai hoài với cái dải, anh đồng nghiệp ngồi cạnh mới chen vô: sao em cực vậy, để nó tự lưu đi.

## 9 · de-no-tu-luu · Để nó tự lưu · auto_save
Hình: Đồng hồ nhịp 5 giây, dải nằm sau dòng 50. Khoa được báo nghỉ, nấu nốt tới 80, trả sổ, tắt đèn. Dải vẫn ở 50. Mở lại, 30 thẻ có dấu nấu lần hai.

Bữa trước bạn có gặp một dòng lạ, enable auto commit, thư viện Kafka để bật mà qua Spring thành tắt. Bật nó lên thì thư viện tự lưu vị trí theo nhịp, mặc định năm giây một lần, khỏi ai phải nhớ.

Mình bật thử, rồi cho cúp điện. Nó không làm mất đơn nào, nhưng nó lưu thưa hơn, nên Khoa phải làm lại nhiều hơn. Thôi thì cúp điện, ai mà đỡ được.

Vậy tắt cho đàng hoàng xem sao. Mình ra lệnh nghỉ, Khoa nấu nốt mẻ trên tay, dọn dẹp rồi mới tắt bếp. Mở lại, cậu nấu lại ba mươi đơn. Còn nhiều hơn cả lúc cúp điện.

Hóa ra với bản Spring mình đang dùng, lúc nghỉ nó trả sổ cho Kafka trước, rồi mới đóng cửa. Tới lúc đóng, thư viện muốn lưu lần cuối thì trong tay đâu còn quyển nào.

Bạn tắt chế độ tự lưu, trả lại cho Spring lo như cũ. Nhưng ba mươi cái tô nguội thì Khoa nhớ hoài.

## 10 · khoa-bay-cach · Cách của Khoa · khoas_idea
Hình: Tờ dặn trên tường: "từ đầu" được thay bằng "đơn mới thôi". Bếp tắt, 10 thẻ rơi vào sổ, bếp sáng, đủ 10 thẻ lên chảo. Tờ dặn cũ và mới cho hai kết quả giống hệt nhau.

Hôm sau Khoa tới tìm bạn, tay còn cầm cái khăn lau. Anh ơi, em nghĩ mãi. Hay là tại cái câu anh dặn em đọc từ đầu? Mở bếp lên là em lôi đồ cũ ra nấu lại. Anh dặn em chỉ nhận đơn mới thôi, được không?

Câu dặn đó tên thật là auto offset reset. Offset là số thứ tự của từng dòng trong sổ, còn dòng này dặn nên bắt đầu từ đâu. Đọc từ đầu thì ghi earliest, chỉ nhận đơn mới thì ghi latest.

Hồi trước mình có nói, câu này chỉ dành cho cái tên chưa có dải đánh dấu. Bạn cũng nhớ mang máng. Nhưng nhìn mặt Khoa, bạn nghĩ đổi một chữ thì có mất gì đâu.

Bạn cũng cẩn thận lắm. Đổi xong, bạn tắt bếp đàng hoàng, để khách gửi vào mười đơn, rồi mở lại xem có sót không. Khoa nấu đủ mười đơn đó, không trùng, không thiếu. Mình thử lại với cả hai câu dặn, kết quả giống nhau từng đơn một.

Khoa cười: hết nấu trùng rồi anh. Thật ra thì đâu phải nhờ câu đó. Câu đó còn chưa được ai hỏi tới. Nhưng chẳng ai sai chuyện gì, nên cũng chẳng ai ngó lại.

Đêm nào quán cũng tắt bếp, sáng nào cũng mở. Từ mùa nóng qua mùa mưa, câu dặn mới nằm im trong file, chưa một lần gây chuyện.

## 11 · dong-cua-an-tet · Đóng cửa ăn Tết · closing_for_tet
Hình: Khoa nấu nốt mẻ cuối, dải trượt về cuối sổ, đèn tắt. Cửa quán dán giấy nghỉ Tết. Lịch bay từng tờ. Mười thẻ đặt trước lần lượt rơi vào sổ, một thẻ mang tên chú Thịnh.

Rồi tới Tết. Sếp cho quán nghỉ mười ngày.

Chiều cuối năm, Khoa là người tắt bếp. Cậu làm kỹ lắm. Nấu nốt mẻ trên tay, đợi Spring dời cái dải xuống sau đơn cuối cùng, rồi mới tắt đèn. Bao nhiêu lần cúp điện rồi, cậu sợ để lại cái gì dở dang.

Cậu khóa cửa, xách bánh chưng sếp cho, ra bến xe về quê.

Quán nghỉ, nhưng ứng dụng đặt món thì đâu có nghỉ. Mấy ngày cuối kỳ nghỉ, khách bắt đầu đặt trước cho hôm mở cửa. Được mười đơn, đơn nào cũng nằm ngay ngắn trong sổ.

Trong đó có đơn của chú Thịnh. Chú làm tổ trưởng một tổ thợ, sáng hôm đó anh em ra quân đầu năm. Chú đặt bún chả cho cả tổ, dặn mười một giờ chú ghé lấy. Điện thoại báo quán đã nhận đơn. Lần này là nhận thật, đơn đã vào tới sổ rồi.

Bếp tắt đúng cách. Đơn vào đủ. Phần mềm không ai đụng tới một chữ.

## 12 · ngay-mo-cua · Ngày mở cửa lại · reopening_day
Hình: Quán treo hoa, bếp sáng, Khoa đứng thẳng, trang sổ trước mặt trống. Đơn mới 21 tới, món ra ngay. Chú Thịnh đứng ở quầy với giỏ rỗng, dấu xanh trên điện thoại.

Sáng mở cửa, Khoa lên sớm nhất. Bật bếp, xưng tên nhóm, nhận sổ. Rồi cậu đứng đợi.

Chưa có đơn nào. Cậu nghĩ bụng, đầu năm chắc người ta còn ăn đồ ở nhà.

Lát sau có khách vào gọi món. Đơn hiện lên liền, Khoa nấu liền, món ra nóng hổi. Rồi thêm khách nữa, cũng trơn tru. Chị quản lý lì xì cho Khoa, bảo năm nay chắc êm.

Mười một giờ, chú Thịnh tới, xách theo hai cái giỏ. Chúc mừng năm mới cả nhà nghe. Bún của chú xong chưa?

Khoa nhìn chị quản lý. Chị quản lý nhìn Khoa. Dạ, bún nào chú?

Chú chìa điện thoại ra, vẫn cái dấu xanh đó. Rồi chú cười, mà cười hơi gượng: đừng nói với chú là lại nữa nha con.

Sau lưng chú, một chị đã bước vô hỏi mấy phần cơm tấm đặt hôm kia. Rồi thêm một người nữa. Tất cả là mười người. Không ai trong số họ có món.

Khoa đứng chết trân. Hai cái tai lại đỏ lên. Dạ, chắc tại em.

## 13 · cai-dai-dau-roi · Cái dải đâu rồi? · where_is_the_mark
Hình: Mười thẻ 11 tới 20 nằm nguyên trong sổ. Chỗ dải của "bếp" chỉ còn vệt mờ. Tua lại lịch: bếp vắng, tờ thứ bảy rơi thì dải phai mất.

Bạn mở sổ ra trước tiên. Mười đơn đặt trước còn đủ trong đó, không mất chữ nào. Vậy là đơn thì có, mà không ai đưa cho Khoa.

Bạn lật log của bếp, tìm tới lúc Khoa bật máy sáng nay. Có một dòng làm bạn phải đọc lại hai lần: nhóm bếp không có vị trí nào đã lưu. Tức là không có dải. Dòng kế bên thì nói, đặt lại về cuối sổ. Cả hai ghi như chuyện thường ngày, chẳng phải cảnh báo.

Chiều cuối năm, Khoa còn thấy cái dải nằm ngay ngắn ở cuối sổ mà.

Thì ra dải đánh dấu cũng có hạn. Kafka không giữ chỗ cho người vắng mặt mãi mãi. Nhóm nào không còn ai chạy, nó bắt đầu đếm ngày, mặc định đủ bảy ngày thì nó dọn cái dải đi. Quán nghỉ mười ngày.

Vậy là sáng nay Khoa bước vào, xưng cái tên mà cậu dùng cả năm, và Kafka nhìn cậu như nhìn một người chưa gặp bao giờ.

Gặp người lạ thì Kafka làm gì? Nó giở câu dặn ra xem: người mới tới thì bắt đầu từ đâu?

Cái dòng nằm ngủ từ mùa nóng tới giờ, sáng nay mới có người hỏi tới lần đầu. Và nó trả lời đúng như bạn với Khoa đã ghi: chỉ nhận đơn mới thôi.

## 14 · nghi-bao-lau · Chỉ khác ngày nghỉ · how_long_closed
Hình: Hai quán giống hệt chạy song song. Trái nghỉ ngắn, dải còn, Khoa cầm thẻ 11. Phải nghỉ dài, dải mất, Khoa bước qua mười thẻ, cầm thẻ 21. Đổi tờ dặn, quán bên phải bắt đầu từ thẻ 1.

Mình dựng lại cả kỳ nghỉ đó. Nói thật là mình rút hạn giữ dải từ bảy ngày xuống còn một phút, chứ không ngồi đợi nổi.

Khoa nấu xong mười đơn đầu, tắt bếp đàng hoàng. Lúc đóng cửa, khách gửi thêm mười đơn, từ đơn mười một tới đơn hai mươi.

Mở lại sớm, dải còn, Khoa nấu tiếp từ đơn mười một, đủ hết. Mở lại trễ, dải mất, Khoa đứng đợi ở cuối sổ. Đơn đầu tiên cậu thấy là đơn hai mươi mốt. Mười đơn đặt trước bị bước qua hết.

Cùng phần mềm, cùng câu dặn, cùng mấy đơn đó. Khác nhau đúng một chuyện là đóng cửa bao lâu.

Còn nếu ngày đó bạn cứ để nguyên câu đọc từ đầu? Mình cũng chạy thử. Dải mất, Khoa lật lại từ đơn đầu tiên, nấu lại mười đơn cũ, rồi nấu tới mười đơn đặt trước. Lại có người được hai tô. Nhưng chú Thịnh có bún.

Vẫn là câu hỏi hồi mùa nóng, thà dư hay thà thiếu. Bạn đã trả lời nó một lần, rồi vô tình trả lời ngược lại, ở một dòng mà bạn tưởng chẳng ăn nhằm gì.

## 15 · khong-phai-tai-em · Không phải tại em · not_your_fault
Hình: Khoa và bạn nấu mười phần theo tờ giấy viết tay. Tờ dặn trên tường đổi lại "từ đầu". Một quyển sổ khác mất trang đầu, dải chỉ vào khoảng trống. Chú Thịnh xách hai giỏ đầy.

Chị quản lý đọc từng đơn, Khoa nấu tay từng phần. Bạn đứng nhặt rau. Chú Thịnh kéo ghế ngồi, gọi về cho tổ thợ: anh em uống trà thêm chút, quán người ta đang làm nóng cho ăn.

Khoa vừa quạt chả vừa nói, không nhìn bạn: cách đó là em bày.

Bạn lắc đầu. Em bày, nhưng người gõ vào file là anh. Anh thử có mỗi kiểu tắt rồi mở liền, xong tin luôn. Còn em tắt bếp kỹ hơn ai hết. Kafka xóa cái dải lúc em đang ở quê ăn bánh chưng, em làm sao mà giữ.

Bạn sửa câu dặn, trả về đọc từ đầu. Bạn dán thêm một tờ giấy lên cửa: trước ngày mở lại sau kỳ nghỉ dài, phải hỏi Kafka xem cái dải còn không, rồi mới được bật bếp.

Mà sổ cũng có hạn, đơn cũ quá thì bị dọn, câu dặn nào cũng không cứu được. Mình có thử lúc dải còn mà chỗ nó chỉ đã bị dọn mất: Kafka cũng giở câu dặn ra. Dặn chỉ nhận đơn mới, nó nhảy thẳng xuống cuối, bước qua cả mười đơn còn nguyên trong sổ. Dặn đọc từ đầu, nó bắt từ dòng cũ nhất còn lại.

Gần mười hai giờ trưa, chú Thịnh xách hai giỏ đầy ra cửa. Chú quay lại nói với Khoa: bún ngon lắm con, mà năm sau chú gọi trước một tiếng nghe.

## 16 · bon-muoi-bon-giay · Kafka đang đợi ai? · forty_four_seconds
Hình: Đèn bếp sáng, Khoa đứng sẵn, thẻ đơn nằm trong sổ khép. Đồng hồ chạy tới 44 giây sổ mới mở. Cạnh bên, một bếp tắt đàng hoàng: chưa tới 1 giây.

Ra Giêng, trời nóng lại, điện lại cúp. Lần này Khoa bình tĩnh. Trong đầu thì mất, chứ cái dải bên Kafka vẫn còn, cứ theo đó mà nấu tiếp.

Có điện, cậu bật bếp liền. Đơn nằm sẵn trong sổ, người đứng sẵn ở bếp, trong quán không có ai khác giành.

Vậy mà không ai đưa sổ cho cậu.

Khoa đứng đợi. Rồi đợi nữa. Cậu ngó qua bạn, hai tay bắt đầu muốn khoanh lại như cái hôm đầu tiên.

Mình bấm giờ đúng cảnh đó, thời gian chờ để theo mặc định. Bốn mươi bốn giây sau khi bật máy, Khoa mới được giao sổ. Còn bữa nào tắt bếp đàng hoàng thì mở lại, chưa tới một giây là có. Bạn muốn tự cúp điện thử một lần thì hướng dẫn mình để ở phần mô tả.

Bốn mươi bốn giây, trong một cái quán chỉ có mỗi Khoa. Kafka đang đợi ai vậy?

Khoa nghĩ một hồi, rồi hỏi một câu còn khó hơn: nếu lâu vậy nó mới biết một người đã đi, thì lỡ em còn đứng đây, mà nấu một món lâu quá, nó có tưởng là em đi luôn rồi không anh?
