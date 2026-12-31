# Hai bếp giỏi, một nồi bò kho nấu mãi không xong: Kafka đổi người lúc nào

Góc mở: chú Thịnh gọi một nồi bò kho, đang ngồi trước nồi thứ ba thì bếp bưng ra nồi thứ tư. Hai người bếp đều giỏi, đều chăm, cứ thay nhau nấu lại đúng một nồi, trong khi ba mươi sáu khách bên quyển kia chưa có gì. Lần theo từng manh mối, bắt đầu từ bốn mươi bốn giây Khoa đứng đợi, tới một người vẫn còn đứng đó mà tên đã bị rút khỏi nhóm.

## 1 · noi-thu-tu · Nồi thứ tư · fourth_pot
Hình: Bàn chú Thịnh có ba nồi bò kho, anh Sơn bưng tới nồi thứ tư. Trong bếp, Khoa bắc nồi thứ năm. Bên kia, dãy bàn trống kéo dài.
Chú Thịnh gọi một nồi bò kho. Trước mặt chú bây giờ là nồi thứ ba.
Nồi đầu Khoa bưng ra, thơm lừng, chú khen. Nồi thứ hai là anh Sơn bưng, chú tưởng quán tặng. Tới nồi thứ ba thì chú buông đũa, ngồi nhìn. Và ngay lúc này, anh Sơn đang từ trong bếp đi ra, hai tay bưng nồi thứ tư.
Chú hỏi nhỏ: con ơi, chú gọi có một nồi thôi mà?
Anh Sơn cũng ngớ người. Trong sổ, nồi này vẫn nằm ở chỗ chưa ai làm xong, nên anh làm. Khoa cũng thấy y như vậy. Ngay sau lưng anh, cậu vừa bắc lên nồi thứ năm.
Còn nửa quán bên kia thì nhìn sang mà nuốt nước miếng. Đơn của họ nằm ở quyển khác, có dính gì tới bò kho đâu. Vậy mà lúc đếm lại, bên đó có ba mươi sáu khách chưa có gì để ăn.
Hai người bếp này không ai lười, không ai vụng. Áo ai cũng ướt lưng. Họ chỉ đang thay nhau nấu lại đúng một nồi.
Bạn là người viết phần mềm cho cái bếp đó. Bạn đứng giữa quán, chưa hiểu chuyện gì. Nhưng Khoa thì nhớ ra. Mấy hôm trước cậu có hỏi bạn hai câu, mà bạn mới trả lời được một.

## 2 · hai-khoa · Trong bếp có hai Khoa · two_khoas
Hình: Danh sách nhóm của Kafka có hai dòng. Một Khoa mờ như cái bóng ôm quyển sổ, một Khoa thật đứng tay không bên cạnh.
Câu thứ nhất là từ bữa đèn chớp. Đèn tắt rồi sáng lại liền, bếp tắt ngang. Khoa mở bếp lên ngay, đơn nằm chờ sẵn, vậy mà hơn bốn mươi bốn giây sau cậu mới được giao sổ. Cậu hỏi: trong bếp có mình em, nó đang đợi ai vậy anh?
Bữa đó bạn cũng thắc mắc y như cậu. Nên bạn làm chuyện dễ nhất là hỏi thẳng Kafka. Ngay lúc Khoa đang đứng khoanh tay, bạn hỏi: nhóm bếp hiện giờ có những ai?
Nó kể ra hai người.
Khoa quay lại nhìn sau lưng. Có ai đâu.
Mình dựng lại cảnh đó trên quán thu nhỏ, cũng ra đúng như vậy. Người thứ nhất là Khoa, đang cầm quyển sổ. Người thứ hai cũng là Khoa, tay không. Mỗi người một mã khác nhau.
Người cầm sổ chính là Khoa của trước lúc đèn chớp. Cái bếp đó đã tắt ngang, không còn nấu nướng gì nữa, nhưng tên vẫn nằm trong nhóm. Còn Khoa vừa mở bếp lên thì với Kafka là một người lạ, mới tới xin việc.
Vậy ra nó đang đợi chính Khoa. Đợi cái người không bao giờ quay lại.

## 3 · tieng-bao-cuoi · Tiếng báo cuối cùng · last_heartbeat
Hình: Các chấm đập đều ba giây một rồi tắt. Hai thanh 45 giây đặt chồng: mở lại liền, mở lại sau 20 giây. Cùng cạn ở một vạch.
Khoa nghe xong nổi da gà, hỏi: sao nó không biết người kia đi rồi?
Vì Kafka có nhìn thấy bếp đâu. Nó chỉ nghe. Cứ ba giây, mỗi bếp gửi cho nó một tiếng, đại ý là em còn đây. Trong nghề gọi là heartbeat, nhịp tim. Ai tắt bếp đàng hoàng thì có chào một tiếng rồi mới đi. Còn bị cúp điện thì làm sao kịp chào.
Nên khi một người im bặt, Kafka chưa dám nói là họ đã đi. Nó đợi. Ở quán này, hạn đợi đang để mặc định là bốn mươi lăm giây, tên là session timeout. Hết hạn mà vẫn im, nó mới gạch tên.
Nhưng bốn mươi lăm giây đó đếm từ lúc nào? Mình thử thêm một buổi. Cũng cúp điện, nhưng lần này để Khoa thong thả hai mươi giây sau mới mở bếp. Cậu chỉ phải đợi hơn hai mươi bốn giây nữa thôi. Cộng lại, từ lúc điện tắt, vẫn là hơn bốn mươi bốn.
Vậy là đồng hồ không đợi Khoa mở bếp mới chạy. Nó chạy từ tiếng báo cuối cùng của người cũ.
Đó là manh mối đầu tiên cho nồi bò kho: Kafka giao sổ dựa trên cái nó nghe được. Mà cái nó nghe được, có khi không giống chuyện đang xảy ra trong bếp.

## 4 · anh-son-cung-dung · Sao anh cũng đứng? · neighbor_stops
Hình: Phát lại lượt thật, hai hàng. Hàng của Khoa xám đi, mấy giây sau hàng của anh Sơn cũng xám. Hai người đứng khoanh tay cạnh nhau.
Trả lời được một câu, bạn yên tâm. Rồi hôm sau, quán đông, anh Sơn với Khoa đứng cạnh nhau, mỗi người giữ một quyển. Khoa xoay người, quẹt chân trúng dây điện. Phụt một cái, chỉ bếp của cậu tắt.
Cậu hoảng, cắm lại, mở bếp lên thật nhanh. Rồi đứng đợi, cái đó thì cậu quen rồi. Nhưng cậu liếc qua bên cạnh. Anh Sơn cũng đang khoanh tay.
Cậu hỏi: ủa, sao anh cũng đứng?
Anh Sơn nhún vai: đang nấu ngon trớn thì bị đòi lại sổ.
Trên quán thu nhỏ, quyển của anh Sơn nằm không gần bốn mươi hai giây. Ba mươi mấy khách của anh phải chờ, trong khi dây điện bên anh vẫn cắm chắc, bếp vẫn đỏ lửa.
Chưa hết. Mình chạy lại buổi đó, chỉ khác một chỗ: Khoa tắt bếp rồi thì thôi, không mở lại. Lần này anh Sơn cứ nấu đều tay, đợi Kafka gạch tên Khoa xong thì nhận luôn quyển của cậu.
Khoa nghe mà méo mặt: tức là em cứ đi uống nước thì anh ấy còn nấu được, em cuống lên chạy về phụ thì cả hai cùng đứng?
Đúng là vậy. Người làm anh Sơn phải đứng là cái người mới xin vào.

## 5 · tra-het-so · Trả hết rồi chia lại · hand_it_all_back
Hình: Hai lối đi cạnh nhau. Bên trái mọi quyển đặt lên quầy rồi mới phát. Bên phải anh Sơn giữ quyển mình, chỉ một quyển nằm trên quầy.
Có người vào hay có người ra, Kafka phải tính xem ai giữ quyển nào. Chuyện chia lại sổ đó gọi là rebalance.
Cách chia mặc định ở quán này rất sòng phẳng: ai đang cầm gì, đặt hết lên quầy, đủ mặt rồi mới phát lại. Anh Sơn nghe gọi thì đặt sổ xuống. Khoa mới cũng đứng đó. Còn thiếu một người, là Khoa cũ. Và thế là hai người sống cùng đứng đợi một cái bóng.
Khổ cái, chia xong thì anh Sơn lại cầm đúng quyển hồi nãy của mình.
Có một cách chia khác, gọi nôm na là chia hợp tác. Ai đang giữ quyển nào thì cứ nấu tiếp, quyển nào cần đổi chủ mới phải buông ra. Mình chạy lại cú quẹt chân với cách này, anh Sơn không nghỉ nhịp nào. Quyển của Khoa thì vẫn nằm đó chừng bốn mươi lăm giây như cũ, vì người chết thì vẫn phải đợi cho hết hạn.
Mình mới thử nó trên một nhóm bếp mới tinh thôi. Nhóm đang chạy mà muốn đổi thì bạn đọc kỹ hướng dẫn rồi hẵng làm.
Manh mối thứ hai đây: các bếp trong một nhóm dính vào nhau. Một người vào ra, người kế bên có thể phải buông tay. Cứ giữ chuyện này trong đầu, lát nữa nó giải thích cho ba mươi sáu người khách kia.

## 6 · bang-ten · Đeo bảng tên · name_badge
Hình: Khoa gài bảng tên lên ngực. Bếp tắt, mở lại, sổ về tay sau 3 giây. Rồi Khoa đi về, sổ nằm yên trên quầy, đồng hồ chạy tới 47.
Khoa thì vẫn ấm ức chuyện bị coi là người lạ. Cậu hỏi: hay em đeo cái bảng tên, cho nó nhớ mặt?
Có thiệt, gọi là static membership. Bếp khai một tên cố định, mở lại với đúng tên đó thì Kafka coi như người cũ quay về, đưa lại quyển cũ, khỏi chia lại. Cũng cú quẹt chân đó, quyển của Khoa chỉ nghỉ chừng ba giây. Anh Sơn không hề hay biết.
Nhưng rồi hết ca, Khoa tắt bếp đàng hoàng, đi về. Cái bảng tên làm Kafka tin là cậu chỉ ra ngoài chút xíu. Nó giữ quyển sổ cho cậu, gần bốn mươi bảy giây không ai được đụng vào. Không đeo bảng tên, tắt đàng hoàng như vậy, anh Sơn nhận sổ gần như liền tay.
Được cái này thì mất cái kia. Mà sếp thì chỉ nghe thấy mỗi con số bốn mươi mấy giây.

## 7 · sau-giay · Sáu giây thôi · six_seconds
Hình: Sếp vặn thanh 45 xuống còn 6. Khoa rời đi, anh Sơn nhận sổ nhanh. Rồi máy Khoa đông cứng giữa chừng, chấm nhịp tắt, tay còn cầm vá.
Sếp nói: người ta đi rồi mà mình ngồi đợi tới bốn mươi lăm giây làm gì? Hạ xuống sáu giây đi.
Bạn hạ. Khoa thử tắt ngang, quyển của cậu nằm không chưa tới tám giây là anh Sơn đã cầm lên nấu. Sếp cười, vỗ vai bạn một cái.
Chiều đó, máy bên bếp Khoa bị đứng hình. Không tắt, chỉ đứng, như phim bấm nút tạm dừng. Khoa đang nấu dở tô hủ tiếu cho chị Hạnh, tay cầm cái vá, đứng im re. Mà bếp đã đứng thì tiếng báo cũng im theo.
Mình dựng cú này trên quán thu nhỏ, cho đứng mười hai giây.
Kafka nghe im, đợi hết hạn, gạch tên Khoa. Anh Sơn được giao sổ, thấy có tô hủ tiếu chưa xong thì nấu liền cho khách khỏi đợi. Ai cũng làm đúng phần của mình.
Rồi máy Khoa chạy lại. Với cậu, chưa có giây nào trôi qua hết. Cậu cúi xuống, nấu nốt tô hủ tiếu.

## 8 · mot-khach-hai-phan · Một khách, hai phần · two_bowls
Hình: Chị Hạnh nhìn hai tô giống hệt nhau. Khoa đưa phiếu báo xong lên quầy, bị đẩy lại. Thanh chờ kéo dài về 45.
Chị Hạnh nhận hai tô. Một tô của anh Sơn, một tô của Khoa.
Còn Khoa, bưng xong thì quay vào báo như mọi khi: đơn này em làm rồi nghe. Kafka trả lời: tôi không biết người này là ai.
Tội cậu. Tới lúc đó mới hay mình đã bị gạch tên, mà tô hủ tiếu thì khách cầm đũa rồi. Kafka chỉ chặn được lời báo. Nó đâu có chặn được cái tay đang nấu.
Bạn trả hạn chờ về bốn mươi lăm giây, cho máy đứng hình lại y vậy. Lần này Khoa tỉnh dậy trước khi hết hạn, sổ vẫn là của cậu, chị Hạnh có đúng một tô.
Sếp gãi đầu: vậy bốn mươi lăm mới đúng hả em?
Cũng không có số nào đúng cho mọi quán. Người đứng hình với người đã đi, nghe từ xa đều là im lặng. Đợi ngắn thì có lúc đuổi oan. Đợi dài thì có lúc giữ chỗ cho cái bóng.
Nhưng cái cảnh này nhìn quen lắm. Hai người bếp, một món, người đến sau tưởng chưa ai nấu, người đến trước không biết mình đã bị gạch tên. Chỉ khác là chị Hạnh có hai tô rồi thôi. Còn bò kho thì cứ ra hoài.

## 9 · van-bao-deu · Khoa đâu có im · still_beating
Hình: Trở lại bếp ngày bò kho. Khoa khuấy nồi, các chấm nhịp vẫn đập đều. Dòng tên Khoa trong nhóm vẫn bị rút ra.
Giờ quay lại ngày bò kho. Cả quán xúm lại, và ai cũng đoán giống nhau: chắc máy Khoa lại đứng hình, tiếng báo bị đứt, Kafka tưởng cậu đi rồi.
Nghe hợp lý quá. Bạn mở lại các tiếng báo của Khoa ra coi.
Không đứt tiếng nào. Lúc cậu khuấy nồi, cứ ba giây một tiếng, đều như đếm. Kafka cũng đáp lại lần nào ra lần đó, chẳng có gì lạ. Máy không đứng, điện không cúp, hạn chờ vẫn để bốn mươi lăm giây.
Vậy mà giữa lúc nồi đang sôi, tên của cậu bị rút khỏi nhóm.
Khoa tái mặt. Đây chính là câu thứ hai cậu từng hỏi mà bạn chưa trả lời: lỡ em còn đứng đây, mà nấu một món lâu quá, nó có tưởng em đi luôn rồi không?
Bạn dò tiếp xem ai đã rút tên cậu. Không phải anh Sơn. Cũng không phải Kafka hết kiên nhẫn. Lời xin ra khỏi nhóm được gửi đi từ chính cái bếp của Khoa.
Cậu lắc đầu lia lịa: em có xin nghỉ hồi nào đâu.

## 10 · dong-ho-thu-hai · Cái đồng hồ thứ hai · second_clock
Hình: Hai đồng hồ trên bếp Khoa. Chấm nhịp đập đều. Vòng 10 giây đầy dần rồi đỏ, một bàn tay máy đưa đơn xin ra, Khoa vẫn quay lưng khuấy.
Khoa không nói dối. Cậu không xin thật. Phần mềm trong bếp xin giùm cậu.
Tiếng báo em còn đây là do một người phụ nhỏ trong ứng dụng lo riêng. Khoa có bận tới đâu, người phụ đó vẫn gọi đều. Nhờ vậy cậu nấu món nào cũng khỏi phải chạy ra báo. Nhưng cũng vì vậy mà tiếng báo chẳng nói lên được là món ăn có đang nhúc nhích hay không. Lỡ cậu kẹt cứng ở một nồi, nó vẫn gọi: em còn đây.
Nên người ta mới đặt thêm đồng hồ thứ hai, tên là max poll interval. Nó đếm từ lần lật sổ này tới lần lật sổ sau. Lâu quá mà không thấy quay lại lấy đơn mới, ứng dụng tự hiểu là bếp này kẹt rồi, và xin ra để nhường sổ cho người khác.
Mặc định là năm phút. Bò kho thì nấu cả tiếng.
Mình không ngồi canh nồi cả tiếng. Trên quán thu nhỏ, mình rút năm phút xuống còn mười giây, nồi bò kho thành mười lăm giây. Bản đủ năm phút mình chưa chạy.
Qua mười giây, lời xin ra được gửi đi. Khoa còn đang nêm nếm, lưng quay ra ngoài.

## 11 · chuyen-tay · Đến lượt anh Sơn · passed_along
Hình: Quyển sổ chuyền từ Khoa sang anh Sơn rồi về Khoa. Trên mỗi tay, vòng 10 giây lại đầy trước khi nồi chín. Dải đánh dấu đứng yên trước dòng bò kho.
Tới đây thì cái vòng lặp lộ ra.
Khoa bị rút tên, quyển của cậu được giao cho anh Sơn. Anh mở ra, dải đánh dấu còn nằm trước nồi bò kho, tức là chưa ai làm xong. Anh bắc nồi. Lúc đó nồi của Khoa còn đang sôi ngay bên cạnh.
Vài giây sau Khoa nấu xong, bưng ra cho chú Thịnh, làm nốt hai đơn cuối trong mẻ, rồi mới quay vào báo. Sổ không còn là của cậu, lời báo bị trả lại. Cậu xin vào nhóm, đứng đợi tới lượt.
Còn anh Sơn thì sao? Anh giỏi hơn Khoa, tay nhanh hơn Khoa, nhưng nồi bò kho đâu có chín nhanh hơn vì ai. Đồng hồ của anh cũng chạy qua mười giây. Ứng dụng của anh cũng xin ra giùm anh.
Vậy là sổ về lại tay Khoa. Cậu mở ra. Nồi bò kho, chưa ai làm xong.
Chuyện hay ở chỗ này: nồi nào cũng chín thật, nồi nào cũng ngon. Chỉ là lúc chín thì người nấu đã hết quyền báo. Đây đâu phải chuyện trễ, vì trễ thì còn có lúc tới nơi. Nồi cần mười lăm giây mà ai cũng chỉ được cho mười, thì đổi bao nhiêu người giỏi vào cũng vậy.

## 12 · sau-noi · Sáu nồi, dải đứng yên · six_pots
Hình: Phát lại lượt thật. Bộ đếm nồi xong nhảy 1 tới 6, dải không nhúc nhích. Hàng thẻ của quyển kia dài dần tới 36.
Mình để quán thu nhỏ chạy tiếp, ngồi nhìn bảy mươi lăm giây.
Nồi bò kho được bắc lên tám lần. Nấu xong sáu lần. Dải đánh dấu không nhích qua nó được một dòng. Mình chạy lại lần nữa từ đầu, vẫn tám với sáu. Lúc mình thôi nhìn, nồi thứ bảy với nồi thứ tám đang nằm trên bếp, và không có dấu hiệu gì là nó sắp dừng.
Hai đơn xui xẻo đứng sau nồi đó trong cùng mẻ cũng bị làm đi làm lại sáu lần. Có ông khách gọi ly cà phê, chắc thức tới sáng.
Giờ thì tới ba mươi sáu người khách. Còn nhớ manh mối thứ hai không? Người này bị rút tên thì người còn lại ôm cả hai quyển. Mà ôm cả hai thì lại mắc ở nồi bò kho. Đơn mới bên quyển kia cứ dồn thêm, còn hai người biết nấu thì thay nhau đứng canh một cái nồi.
Trong log có bảy dòng cảnh báo, nói rằng bếp này lâu quá không quay lại lấy đơn. Không dòng nào ghi là lỗi. Spring thấy bếp bị cho ra thì lẳng lặng xin vào lại, chăm chỉ y như hai người bếp của mình.
Mà càng chăm thì bò kho càng nhiều.

## 13 · noi-gio · Cho đủ giờ để chín · enough_time
Hình: Vòng 10 giây nới thành 30. Nồi chín khi vòng mới đầy một nửa, dải bước qua dòng bò kho. Chú Thịnh xách mấy nồi ra cửa.
Biết bệnh rồi thì thuốc cũng dễ tìm. Mình nới giới hạn lên ba mươi giây, cho dài hơn cái nồi, rồi chạy lại y nguyên buổi đó.
Khoa nấu mười lăm giây, bưng ra, quay vào báo. Kafka ghi nhận. Dải bước qua dòng bò kho, êm như chưa từng có chuyện gì. Đơn nào cũng nấu đúng một lần, không ai bị rút tên.
Chị quản lý đi một vòng, bưng món ra cho mấy bàn bên kia, xin lỗi từng người. Tới bàn chú Thịnh, chú chỉ mấy cái nồi, hỏi: vậy chú trả tiền mấy nồi đây con?
Chị cười: dạ một nồi thôi chú, mấy nồi kia là tại quán.
Chú chừa lại một nồi cho bếp, còn bao nhiêu xách về biếu hàng xóm. Nghe nói cả hẻm ăn bò kho ba ngày.
Bạn định ghi vào giấy: món nào nấu lâu thì nới giờ. Ghi được nửa câu thì Khoa gọi: anh ơi, em đang đứng bên quán cũ, chỗ mình chưa nới giờ. Ở đây đâu có món nào lâu, toàn đổ bánh xèo, mà nó cũng làm đi làm lại nữa rồi.

## 14 · dem-ca-me · Đếm cả mẻ · whole_batch
Hình: Mười thẻ bánh xèo xếp vào thanh 10 giây, tràn ra ngoài. Xếp ba thẻ thì lọt, còn dư chỗ. Dải bước qua từng ba thẻ.
Mười cái bánh xèo, mỗi cái đổ có giây rưỡi. Mình dựng cảnh đó với giới hạn mười giây như hồi chưa sửa. Món nào cũng nhanh, vậy mà trong bốn mươi lăm giây mình nhìn, cái nào cũng bị đổ xong ba tới năm lần, còn dải thì đứng yên.
Bạn nhớ đồng hồ thứ hai đếm từ đâu không? Từ lần lật sổ này tới lần lật sổ sau. Mà Khoa lật một lần là ôm về mười đơn. Mười cái, mỗi cái giây rưỡi, thành mười lăm giây. Vẫn là nồi bò kho đó, chỉ là cắt nhỏ ra cho mình khỏi nhận mặt.
Mình bớt mẻ lại còn ba đơn. Ba cái bánh thì lọt qua thoải mái, cái nào cũng đổ đúng một lần, không ai bị cho ra.
Khoa nhớ chuyện mùa mưa, bèn hỏi: nếu em làm xong cái nào báo cái đó thì sao? Mình thử luôn, vẫn để mẻ mười. Cậu vẫn bị cho ra một lần, cái bánh thứ bảy bị đổ hai lần. Nhưng sáu cái trước đã báo rồi nên không ai làm lại, và sau đó thì đi hết được mẻ.
Vậy bạn gạch câu đang ghi dở, viết lại: cả mẻ, lúc chậm nhất, có kịp giờ không?

## 15 · gia-cua-cho-doi · Nới giờ thì ai đợi? · price_of_patience
Hình: Quán ba quyển. Người thứ ba đứng ở cửa, Khoa khuấy nồi, anh Sơn tay không, đồng hồ tới 11. Bên cạnh, kiểu chia hợp tác: anh Sơn vẫn nấu.
Sếp nghe xong thì mừng, bảo bạn: vậy nới lên một tiếng đi, khỏi lo gì nữa.
Khoan đã. Đồng hồ đó sinh ra là để bắt được cái bếp bị kẹt thật. Cho nó một tiếng, thì bếp kẹt thật cũng phải cỡ một tiếng mới có người nhận sổ thay.
Mà chưa cần ai kẹt, anh Sơn đã phải đợi rồi. Mình dựng một quán có ba quyển, anh Sơn giữ hai, Khoa giữ một, giới hạn để nguyên năm phút. Khoa đang dở món mười lăm giây thì có người mới xin vào phụ. Phải chia lại sổ, mà Khoa thì chưa buông nồi ra được. Hôm cậu đứng khoanh tay đợi mẻ bốn trăm đơn cũng là chuyện này.
Anh Sơn trả cả hai quyển, rồi đứng không gần mười một giây, đợi Khoa nấu cho xong. Với cách chia hợp tác thì anh vẫn nấu tiếp trong lúc đợi. Còn người mới, cách nào cũng phải chờ tới khi Khoa rảnh tay.
Mấy con số trong quán thu nhỏ, bạn đừng chép về. Thứ đáng đem về là câu hỏi. Quán bạn, một mẻ chậm nhất mất bao lâu? Và lỡ có người kẹt, bạn chịu được bao lâu mới biết?

## 16 · da-bung-ra-roi · Bưng ra rồi mới tắt · already_served
Hình: Quán vắng, một nồi bò kho còn khói. Khoa đặt tô xuống bàn khách, quay vào, tay chưa chạm chuông báo thì đèn tắt. Dải đứng yên trước dòng đó.
Tối, quán vắng. Bạn, Khoa với anh Sơn ngồi quanh nồi bò kho chú Thịnh chừa lại.
Khoa tự trả lời câu của mình: vậy là em đi rồi thì nó còn đợi, mà em đứng sờ sờ ở đây thì lại có đứa xin nghỉ giùm em.
Anh Sơn cười sặc: ừ, tiếng báo chỉ nói là em còn sống. Còn em có làm xong việc không thì phải nhìn cái dải.
Ai muốn tự tay nấu ra sáu nồi, hướng dẫn chạy lại mình để ở phần mô tả.
Khoa múc một chén, ngồi nghĩ rồi hỏi: nãy giờ mình toàn nói chuyện ai cầm sổ. Nhưng lúc sổ đổi chủ, món ăn có đổi theo đâu anh? Giả sử em nấu xong, bưng ra tới bàn, khách cầm đũa rồi. Em quay vào, chưa kịp báo thì cúp điện. Người nhận sổ sau em nhìn vào, chỉ thấy một đơn chưa ai làm.
Anh Sơn đáp liền: thì họ nấu nữa chứ sao. Quán mình chọn thà dư mà.
Khoa nhìn nồi bò kho, nói nhỏ: nhưng mà anh, họ cứ nhận đơn đó lần nữa, mà khách vẫn chỉ có một phần thôi, có làm được không?
