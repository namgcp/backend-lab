# Hai bếp giỏi, một nồi bò kho nấu mãi không xong: Kafka đổi người lúc nào

Góc mở: chú Thịnh gọi một nồi bò kho, đang ngồi trước nồi thứ ba thì bếp bưng ra nồi thứ tư. Hai người bếp đều giỏi, đều chăm, cứ thay nhau nấu lại đúng một nồi. Lần ngược từ bốn mươi bốn giây Khoa đứng đợi, tới một người vẫn còn đứng đó mà tên đã bị rút khỏi nhóm.

## 1 · noi-thu-tu · Nồi thứ tư · fourth_pot
Hình: Bàn chú Thịnh có ba nồi bò kho, anh Sơn bưng tới nồi thứ tư. Trong bếp, Khoa bắc nồi thứ năm. Bên kia, một dãy bàn chưa có món gì.
Chú Thịnh gọi một nồi bò kho. Trước mặt chú bây giờ là nồi thứ ba.
Nồi đầu Khoa bưng ra, thơm lừng, chú khen. Nồi thứ hai là anh Sơn bưng, chú tưởng quán tặng. Tới nồi thứ ba thì chú buông đũa, ngồi nhìn. Và ngay lúc này, anh Sơn đang từ trong bếp đi ra, hai tay bưng nồi thứ tư.
Chú hỏi nhỏ: con ơi, chú gọi có một nồi thôi mà?
Anh Sơn cũng ngớ người. Trong sổ, nồi này vẫn chưa có ai báo xong, nên anh nấu. Khoa cũng thấy y như vậy. Ngay sau lưng anh, cậu vừa bắc lên nồi thứ năm.
Nửa quán bên kia thì nhìn sang mà nuốt nước miếng. Đơn của họ nằm ở quyển khác, có dính gì tới bò kho đâu. Vậy mà lúc đếm lại, bên đó có ba mươi sáu khách chưa có gì để ăn.
Hai người bếp này không ai lười, không ai vụng. Áo ai cũng ướt lưng. Họ chỉ đang thay nhau nấu lại đúng một nồi.
Bạn là người viết phần mềm cho cái bếp đó. Bạn đứng giữa quán, chưa hiểu chuyện gì. Nhưng Khoa thì nhớ ra. Mấy hôm trước cậu có hỏi bạn hai câu, mà bạn mới trả lời được một.

## 2 · hai-khoa · Trong bếp có hai Khoa · two_khoas
Hình: Danh sách nhóm của Kafka có hai dòng. Một Khoa mờ như cái bóng ôm quyển sổ, một Khoa thật đứng tay không bên cạnh.
Câu thứ nhất là từ bữa đèn chớp. Đèn tắt rồi sáng lại liền, cái bếp tắt ngang. Khoa mở bếp lên ngay, đơn nằm chờ sẵn, vậy mà hơn bốn mươi bốn giây sau cậu mới được giao sổ. Cậu hỏi: trong bếp có mình em, nó đang đợi ai vậy anh?
Bữa đó bạn cũng thắc mắc y như cậu. Nên bạn làm chuyện dễ nhất, là hỏi thẳng Kafka. Khoa còn đang đứng khoanh tay, bạn hỏi: nhóm bếp hiện giờ có những ai?
Nó kể ra hai người.
Khoa quay phắt lại nhìn sau lưng. Có ai đâu. Cậu nói nhỏ xíu: anh đừng giỡn nha anh.
Mình dựng lại cảnh đó trên một cái quán thu nhỏ, cũng ra đúng như vậy. Người thứ nhất là Khoa, đang cầm quyển sổ. Người thứ hai cũng là Khoa, tay không. Mỗi người một mã khác nhau.
Người cầm sổ là Khoa của trước lúc đèn chớp. Cái bếp đó đã tắt ngang, không còn nấu nướng gì nữa, nhưng tên vẫn nằm trong nhóm. Còn Khoa vừa mở bếp lên thì với Kafka là một người lạ, mới tới xin việc.
Khoa ngẫm nghĩ: vậy là em đang đứng đợi chính em hả?

## 3 · chi-nghe-tieng · Kafka chỉ nghe tiếng · last_heartbeat
Hình: Kafka ngồi sau vách, quay lưng về bếp. Chấm báo ba giây một, rồi tắt. Hai thanh 45 giây đặt chồng: mở lại liền, mở lại sau 20 giây. Cùng cạn ở một vạch.
Đúng là vậy. Mà sao nó không biết người kia đi rồi?
Bạn cứ hình dung Kafka ngồi sau một bức vách. Nó không thấy bếp, không thấy ai đứng ai ngồi. Nó chỉ nghe. Cứ ba giây, mỗi bếp nói vọng qua vách một câu: em còn đây. Trong nghề gọi tiếng báo đó là heartbeat, nhịp tim.
Ai tắt bếp đàng hoàng thì có chào một tiếng rồi mới đi. Còn cúp điện thì làm sao kịp chào. Phía bên kia vách, tự nhiên im re.
Mà im thì chưa chắc là đã đi, nên Kafka ráng đợi. Hạn nó đợi tên là session timeout, ở quán này đang để mặc định bốn mươi lăm giây. Hết hạn mà vẫn im, nó mới gạch tên.
Nhưng bốn mươi lăm giây đó đếm từ lúc nào? Mình thử thêm một buổi. Cũng cúp điện, nhưng để bếp tối thui hai mươi giây rồi Khoa mới mở lên. Bạn thử đoán coi, lần này cậu đợi bao lâu?
Hơn hai mươi bốn giây thôi. Cộng thêm hai mươi giây tối đèn, vẫn là hơn bốn mươi bốn.
Vậy là đồng hồ không đợi Khoa mở bếp mới chạy. Nó chạy từ tiếng báo cuối cùng của người cũ. Lúc cậu bước vào thì nó đã chạy sẵn rồi, có năn nỉ cỡ nào cũng không nhanh hơn.

## 4 · anh-son-cung-dung · Sao anh cũng đứng? · neighbor_stops
Hình: Phát lại lượt thật, hai hàng. Hàng của Khoa xám đi, mấy giây sau hàng của anh Sơn cũng xám. Hai người đứng khoanh tay cạnh nhau.
Trả lời được một câu, bạn yên tâm. Rồi hôm sau, quán đông, anh Sơn với Khoa đứng cạnh nhau, mỗi người giữ một quyển. Khoa xoay người, quẹt chân trúng dây điện. Phụt một cái, chỉ bếp của cậu tắt.
Cậu hoảng, cắm lại, mở bếp lên thật nhanh. Rồi đứng đợi, cái đó thì cậu quen rồi. Nhưng cậu liếc qua bên cạnh. Anh Sơn cũng đang khoanh tay.
Cậu hỏi: ủa, sao anh cũng đứng?
Anh Sơn nhún vai: đang nấu ngon trớn thì bị đòi lại sổ.
Trên quán thu nhỏ, quyển của anh Sơn bị bỏ trống gần bốn mươi hai giây. Mấy chục khách của anh phải chờ, trong khi dây điện bên anh vẫn cắm chắc, bếp vẫn đỏ lửa.
Chưa hết. Mình chạy lại buổi đó, chỉ khác một chỗ: Khoa tắt bếp rồi thì thôi, không mở lại. Lần này anh Sơn cứ nấu đều tay. Đợi Kafka gạch tên Khoa xong, anh nhận luôn quyển của cậu.
Khoa nghe mà méo mặt: tức là em cứ đi uống nước thì anh ấy còn nấu được, em cuống lên chạy về phụ thì cả hai cùng đứng?
Nhớ cảnh sổ đổi tay này nghe. Lát nữa nồi bò kho cũng đi đúng con đường đó.

## 5 · tra-het-so · Trả hết rồi chia lại · hand_it_all_back
Hình: Mọi quyển đặt lên quầy, thiếu quyển của cái bóng, cả bếp đứng đợi. Rồi cách kia: anh Sơn giữ quyển mình, nấu tiếp, chỉ quyển của Khoa nằm đợi.
Tội cho Khoa, cậu có làm gì sai đâu. Chỉ là cứ có người vào hay ra, Kafka phải tính lại xem ai giữ quyển nào. Trong nghề gọi việc đó là rebalance.
Cách chia mặc định ở quán này rất sòng phẳng: ai đang cầm gì, đặt hết lên quầy, đủ mặt rồi mới phát lại. Anh Sơn nghe gọi thì đặt sổ xuống. Khoa mới thì có gì đâu mà đặt. Chỉ còn thiếu đúng một người, là Khoa cũ.
Thế là hai người thật đứng đợi một cái bóng.
Khổ cái, chia xong thì anh Sơn lại cầm đúng quyển hồi nãy của mình.
Có một cách chia khác, gọi là chia hợp tác. Ai đang giữ quyển nào thì cứ nấu tiếp, quyển nào cần đổi chủ mới phải buông ra. Mình chạy lại cú quẹt chân với cách này, anh Sơn nấu một mạch, không nghỉ nhịp nào. Còn quyển của Khoa thì vẫn nằm đó chừng bốn mươi lăm giây. Chia kiểu gì cũng phải đợi cho cái bóng tan.

## 6 · bang-ten · Đeo bảng tên · name_badge
Hình: Khoa gài bảng tên lên ngực. Bếp tắt, mở lại, quyển sổ chỉ nghỉ 3 giây. Rồi Khoa đi về, sổ nằm yên trên quầy, đồng hồ chạy tới 47.
Khoa thì vẫn ấm ức chuyện bị coi là người lạ. Cậu hỏi: hay em đeo cái bảng tên, cho nó nhớ mặt?
Có thiệt, gọi là static membership. Bếp khai một tên cố định, miễn mở lại kịp hạn với đúng tên đó thì Kafka coi như người cũ quay về, đưa lại quyển cũ. Cũng cú quẹt chân đó, quyển của Khoa chỉ nghỉ chừng ba giây. Anh Sơn không hề hay biết.
Nhưng rồi hết ca, Khoa tắt bếp đàng hoàng, đi về. Đeo bảng tên rồi thì lúc tắt, bếp không gửi lời chào nữa. Kafka cứ tưởng cậu ra ngoài chút xíu, nên giữ chỗ cho cậu, quyển sổ nằm đó, không ai nấu, cho tới hết hạn chờ. Còn bình thường, tắt đàng hoàng như vậy thì anh Sơn nhận sổ gần như liền tay.
Vậy bảng tên hợp với người đi rồi về. Gặp người đi luôn, nó lại giữ chỗ cho một cái bóng nữa.
Mà khoan, mấy chuyện này toàn là có người tắt bếp. Ngày bò kho, đâu có ai cúp điện.

## 7 · sau-giay · Sáu giây thôi · six_seconds
Hình: Sếp vặn thanh 45 xuống còn 6. Khoa rời đi, anh Sơn nhận sổ nhanh. Rồi máy Khoa đông cứng giữa chừng, chấm nhịp tắt, tay còn cầm vá.
Mấy hôm trước ngày bò kho, sếp cũng sốt ruột chuyện chờ này. Sếp nói: người ta đi rồi mà mình ngồi đợi tới bốn mươi lăm giây làm gì? Hạ xuống sáu giây đi.
Bạn hạ, rồi cho bếp báo dày hơn một chút cho kịp. Khoa thử tắt ngang, quyển của cậu mới trống chưa tới tám giây, anh Sơn đã cầm lên nấu. Sếp vỗ tay cái đét: thấy chưa.
Chiều đó, máy bên bếp Khoa bị đứng hình. Không tắt, chỉ đứng, như phim bấm nút tạm dừng. Khoa đang nấu dở tô hủ tiếu cho chị Hạnh, tay cầm cái vá, đứng như tượng. Mà bếp đã đứng thì tiếng báo cũng im theo.
Mình dựng cú này trên quán thu nhỏ, cho đứng mười hai giây.
Kafka nghe im, đợi hết hạn, gạch tên Khoa. Anh Sơn được giao sổ, thấy có tô hủ tiếu chưa ai báo xong thì nấu liền cho khách khỏi đợi.
Rồi máy Khoa chạy lại. Với cậu, chưa có giây nào trôi qua hết. Cậu cúi xuống, nấu nốt tô hủ tiếu.

## 8 · mot-khach-hai-phan · Một khách, hai phần · two_bowls
Hình: Chị Hạnh nhìn hai tô giống hệt nhau. Khoa đưa phiếu báo xong lên quầy, bị đẩy lại. Thanh chờ kéo dài về 45.
Chị Hạnh nhận hai tô. Một tô của anh Sơn, một tô của Khoa.
Còn Khoa, bưng xong thì quay vào báo như mọi khi: đơn này em làm rồi nghe. Kafka trả lời: tôi không biết người này là ai.
Khoa quay qua bạn, mặt trắng bệch: giờ tới lượt em là ma hả anh?
Tội cậu. Tới lúc đó mới hay mình đã bị gạch tên, mà tô hủ tiếu thì khách cầm đũa rồi. Kafka chỉ chặn được lời báo. Nó đâu có chặn được cái tay đang nấu.
Bạn trả hạn chờ về bốn mươi lăm giây, cho máy đứng hình lại y vậy. Lần này Khoa tỉnh dậy trước khi hết hạn, sổ vẫn là của cậu, chị Hạnh có đúng một tô.
Sếp gãi đầu: vậy bốn mươi lăm mới đúng hả em?
Cũng không có con số nào đúng cho mọi quán. Người đứng hình với người đã đi, nghe qua vách đều là im lặng. Đợi ngắn thì có lúc đuổi oan. Đợi dài thì có lúc giữ chỗ cho cái bóng.
Hai tô hủ tiếu nằm cạnh nhau. Lúc đó bạn đâu có biết, ít hôm nữa sẽ tới lượt nồi bò kho.

## 9 · van-bao-deu · Khoa đâu có im · still_beating
Hình: Trở lại bếp ngày bò kho. Khoa khuấy nồi, các chấm nhịp vẫn đập đều. Dòng tên Khoa trong nhóm vẫn bị rút ra, từ đó chấm mới im.
Và đây, ngày bò kho. Cả quán xúm lại, và ai cũng đoán giống nhau: chắc máy Khoa lại đứng hình, tiếng báo bị đứt, Kafka tưởng cậu đi rồi.
Nghe hợp lý quá. Bạn mở lại các tiếng báo của Khoa ra coi.
Lúc cậu khuấy nồi, cứ ba giây một tiếng, đều như đếm. Kafka cũng đáp lại lần nào ra lần đó. Máy không đứng, điện không cúp, hạn chờ vẫn để bốn mươi lăm giây.
Vậy mà giữa lúc nồi đang sôi, tên của cậu bị rút khỏi nhóm.
Khoa buông cái vá xuống. Đây chính là câu thứ hai cậu từng hỏi mà bạn chưa trả lời: lỡ em còn đứng đây, mà nấu một món lâu quá, nó có tưởng em đi luôn rồi không?
Bạn dò tiếp xem ai đã rút tên cậu. Không phải anh Sơn. Cũng không phải Kafka hết kiên nhẫn. Lời xin ra khỏi nhóm được gửi đi từ chính cái bếp của Khoa.
Cậu lắc đầu lia lịa: em có xin nghỉ hồi nào đâu anh.

## 10 · dong-ho-thu-hai · Cái đồng hồ thứ hai · second_clock
Hình: Hai đồng hồ trên bếp Khoa. Chấm nhịp đập đều. Vòng 10 giây đầy dần rồi đỏ, một tờ giấy xin ra tự trượt qua khe vách, Khoa vẫn quay lưng khuấy.
Khoa không nói dối. Phần mềm trong bếp xin giùm cậu.
Trong đó, việc nấu với việc báo là do hai luồng khác nhau lo. Khoa thì nấu. Còn câu em còn đây là một cái máy nhỏ sau lưng cậu nói giùm. Nhờ vậy cậu bận cỡ nào nó cũng báo đều.
Nhưng cũng vì vậy, lỡ Khoa kẹt cứng, đứng chết trân trước cái nồi, thì cái máy nhỏ kia vẫn cứ gọi: em còn đây. Nghe tiếng thì biết bếp còn mở, chứ đâu biết việc có chạy.
Nên mới có thêm đồng hồ thứ hai, tên là max poll interval. Nó đếm từ lần lật sổ này tới lần lật sổ sau. Lâu quá mà không thấy quay lại lấy đơn mới, bếp tự hiểu là có chuyện, rồi xin ra khỏi nhóm để nhường sổ cho người khác.
Mặc định là năm phút. Mà bò kho muốn mềm thì năm phút sao đủ.
Mình thì không ngồi canh nồi lâu vậy được. Trên quán thu nhỏ, mình rút năm phút xuống còn mười giây, nồi bò kho thành mười lăm giây. Còn để đủ năm phút thật thì mình chưa thử.
Qua khỏi mười giây, lời xin ra được gửi đi. Khoa còn đang nêm nếm, lưng quay ra ngoài.

## 11 · chuyen-tay · Đến lượt anh Sơn · passed_along
Hình: Quyển sổ chuyền từ Khoa sang anh Sơn rồi về Khoa. Trên mỗi tay, vòng 10 giây lại đầy trước khi nồi chín. Dải đánh dấu chưa qua được dòng bò kho.
Khoa bị rút tên, quyển của cậu về tay anh Sơn. Anh mở ra, thấy một nồi bò kho chưa ai báo xong. Anh làm đúng việc của mình, tức là bắc nồi lên.
Khoa thì chưa hay gì, vẫn đang khuấy nồi của mình. Sổ là của anh Sơn, mà trên bếp có tới hai nồi bò kho đang sôi.
Vài giây sau Khoa nấu xong. Cậu bưng ra cho chú Thịnh, làm nốt hai đơn cuối trong mẻ, rồi mới quay vào báo. Lời báo không đi được nữa. Bếp của cậu đã ở ngoài nhóm rồi. Cậu xin vào lại, đứng đợi tới lượt.
Còn anh Sơn thì sao? Anh giỏi hơn Khoa, tay nhanh hơn Khoa, nhưng nồi bò kho đâu có chín nhanh hơn vì ai. Đồng hồ của anh cũng chạy qua mười giây. Bếp của anh cũng xin ra giùm anh.
Vậy là sổ về lại tay Khoa. Cậu mở ra. Một nồi bò kho, chưa ai báo xong.
Nồi nào cũng chín thật, nồi nào cũng ngon. Chỉ là lúc chín thì người nấu đã hết quyền báo. Nồi cần mười lăm giây, mà ai cũng chỉ được cho mười. Đổi ai vào cũng vậy thôi.

## 12 · sau-noi · Sáu nồi, chưa ai báo xong · six_pots
Hình: Phát lại lượt thật. Bộ đếm nồi xong nhảy 1 tới 6, dải chưa qua được dòng bò kho. Hàng thẻ của quyển kia dài dần tới 36.
Mình để quán thu nhỏ chạy tiếp, ngồi nhìn bảy mươi lăm giây.
Nồi bò kho được bắc lên tám lần. Nấu xong sáu lần. Vậy mà dải đánh dấu, cái cho biết đã báo xong tới đâu, chỉ nhích được đúng một dòng, rồi kẹt lại trước cái nồi. Mình chạy lại từ đầu, vẫn bắc tám, xong sáu. Lúc mình thôi nhìn, nồi thứ bảy với nồi thứ tám đang nằm trên bếp, và không có dấu hiệu gì là nó sắp dừng.
Hai đơn xui xẻo đứng sau nồi đó trong cùng mẻ cũng bị làm đi làm lại sáu lần. Có ông khách gọi ly cà phê, chắc thức tới sáng.
Giờ thì tới ba mươi sáu người khách bên kia. Người này bị rút tên thì người ở lại ôm cả hai quyển. Mà ôm cả hai thì lại mắc ở nồi bò kho. Đơn bên quyển kia cứ dồn thêm, còn hai người biết nấu thì thay nhau đứng canh một cái nồi.
Trong log có bảy dòng cảnh báo, nói rằng bếp này lâu quá không quay lại lấy đơn. Không dòng nào ghi mức lỗi. Spring không dừng bếp, nó cứ lật sổ tiếp, vậy là bếp lại xin vào. Chăm y như hai người bếp của mình.
Anh Sơn chống tay lên bếp, thở: anh đỡ cho em hoài, sao càng đỡ càng chết vậy Khoa?

## 13 · noi-gio · Cho đủ giờ để chín · enough_time
Hình: Vòng 10 giây nới thành 30. Nồi chín khi vòng mới đầy một nửa, dải bước qua dòng bò kho. Chú Thịnh xách mấy nồi ra cửa.
Biết là đồng hồ nào rồi thì gỡ cũng dễ. Mình nới giới hạn lên ba mươi giây, cho dài hơn cái nồi, rồi chạy lại buổi đó từ đầu.
Khoa nấu mười lăm giây, bưng ra, quay vào báo. Kafka ghi nhận. Dải bước qua dòng bò kho, êm như chưa từng có chuyện gì. Đơn nào cũng nấu đúng một lần, không ai bị rút tên.
Chị quản lý đi một vòng, bưng món ra cho mấy bàn bên kia, xin lỗi từng người. Tới bàn chú Thịnh, chú chỉ mấy cái nồi, hỏi: vậy chú trả tiền mấy nồi đây con?
Chị cười: dạ một nồi thôi chú, mấy nồi kia là quán lỡ tay.
Chú chừa lại một nồi cho bếp, còn bao nhiêu xách về biếu hàng xóm. Nghe nói cả hẻm ăn bò kho ba ngày.
Bạn thở ra, ghi vào giấy: món nào nấu lâu thì nới giờ. Khoa đọc xong gật gù: vậy từ giờ gặp món lâu, em la lên trước là được.
Nghe thì đủ rồi. Mà chưa đủ.

## 14 · dem-ca-me · Mười cái bánh nhỏ · whole_batch
Hình: Mười thẻ bánh xèo xếp vào thanh 10 giây, tràn ra ngoài. Xếp ba thẻ thì lọt, còn dư chỗ. Dải bước qua từng ba thẻ.
Mình vặn cái max poll interval đó về lại mười giây, cất nồi bò kho đi. Lần này khách chỉ gọi bánh xèo. Mười cái, mỗi cái làm có giây rưỡi, không món nào lâu hết.
Vậy mà cái nào cũng bị làm đi làm lại, ba tới năm lần, dải đánh dấu thì chưa nhích được dòng nào.
Khoa trố mắt. Rồi cậu bấm đốt ngón tay, lẩm nhẩm một hồi, tự nói ra: mười cái, mỗi cái giây rưỡi, là mười lăm giây. Bằng đúng nồi bò kho!
Phải rồi. Đồng hồ đó đâu có đếm từng cái bánh. Nó đếm giữa hai lần lật sổ, mà Khoa lật một lần là ôm về nguyên mẻ mười đơn.
Mình bớt mẻ lại còn ba đơn. Ba cái bánh thì lọt qua thoải mái, cái nào cũng làm đúng một lần, không ai bị cho ra.
Khoa nhớ chuyện mùa mưa, bèn hỏi: nếu em làm xong cái nào báo luôn cái đó thì sao? Mình thử luôn, vẫn để mẻ mười. Lần này đi hết được mẻ, vì cái nào báo rồi thì không ai làm lại nữa. Nhưng cả mẻ vẫn mất mười lăm giây, nên cậu vẫn bị cho ra một lần, và có một cái bánh phải làm lại.
Vậy bạn gạch câu vừa ghi, viết lại: cả mẻ, lúc chậm nhất, có kịp giờ không?

## 15 · gia-cua-cho-doi · Nới giờ thì ai đợi? · price_of_patience
Hình: Quán ba quyển. Người thứ ba đứng ở cửa, Khoa khuấy nồi, anh Sơn tay không, đồng hồ tới 11. Rồi kiểu chia hợp tác: anh Sơn vẫn nấu.
Sếp nghe xong thì mừng, bảo bạn: vậy nới hẳn lên một ngày đi, khỏi lo gì nữa.
Khoan đã sếp. Đồng hồ đó sinh ra là để bắt được cái bếp bị kẹt thật. Cho nó một ngày, thì bếp có kẹt thật cũng phải hết ngày mới nhường sổ.
Mà chưa cần ai kẹt, anh Sơn đã phải đợi rồi. Mình để nguyên năm phút, Khoa đang dở món mười lăm giây thì có người mới xin vào phụ. Anh Sơn trả sổ liền, rồi khoanh tay đứng đợi gần mười một giây. Khoa đang bận tay mà, phải nấu xong, quay lại lật sổ thì mới trả ra được. Kafka chịu đợi cậu tới chừng nào, cũng tính theo chính cái đồng hồ thứ hai đó. Nới càng dài, cả nhóm càng có thể phải đợi lâu.
Đổi qua chia hợp tác thì trong lúc đợi, anh Sơn vẫn có sổ mà nấu. Có điều mình mới thử trên nhóm bếp mới tinh. Quán đang chạy mà muốn đổi, bạn đọc kỹ hướng dẫn rồi hẵng làm.
Còn mấy con số trong quán thu nhỏ thì đừng chép về. Về quán mình, bạn coi thử một mẻ chậm nhất mất bao lâu, rồi cho đồng hồ dài hơn chừng đó, chừa dư một khoảng. Nhưng đừng dư cả ngày. Muốn tự tay nấu ra sáu nồi thì hướng dẫn ở phần mô tả.

## 16 · da-bung-ra-roi · Bưng ra rồi mới tắt · already_served
Hình: Quán vắng, một nồi bò kho còn khói. Khoa đặt tô xuống bàn khách, quay vào, chưa kịp báo thì đèn tắt. Quyển sổ sang tay anh Sơn, dòng đó vẫn trống.
Tối, quán vắng. Bạn, Khoa với anh Sơn ngồi quanh nồi bò kho chú Thịnh chừa lại.
Khoa tự trả lời câu của mình: vậy là em đi rồi thì nó còn đợi, mà em đứng sờ sờ ở đây thì cái bếp lại xin nghỉ giùm em.
Anh Sơn nhìn miếng gân trong chén, thở dài: bữa nay anh ngán bò kho lắm rồi.
Khoa cười, rồi ngồi im một lúc. Bạn quen kiểu im này rồi, sắp có câu hỏi.
Cậu nói: nãy giờ mình toàn nói chuyện ai cầm sổ. Nhưng lúc sổ đổi chủ, món ăn có đổi theo đâu anh? Giả sử em nấu xong, bưng ra tới bàn, khách cầm đũa rồi. Em quay vào, chưa kịp báo thì cúp điện. Anh Sơn nhận sổ của em, đâu có biết là khách đã ăn.
Anh Sơn đáp liền: thì anh nấu nữa chứ sao. Quán mình chọn thà dư mà.
Khoa nhìn nồi bò kho, nói nhỏ: vậy có cách nào để đơn tới tay mình hai lần, mà khách vẫn chỉ nhận một phần thôi không anh?
