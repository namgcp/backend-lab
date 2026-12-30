# Trong bếp có hai Khoa: vì sao Kafka đợi người đã đi, rồi cho người còn đứng đó ra khỏi nhóm

Góc mở: một chuyện ma hiền. Khoa đứng khoanh tay bốn mươi bốn giây, bạn hỏi Kafka trong nhóm có ai, và danh sách có hai Khoa. Kafka không thấy người, chỉ nghe tiếng: người đã đi thì nó còn đợi, người còn đứng đó thì có ngày bị coi như đã đi. Từ cái bóng của Khoa kể sang anh Sơn bị vạ lây, rồi tới nồi thịt kho nấu xong sáu lần mà trong sổ vẫn chưa ai nấu.

## 1 · hai-khoa · Trong bếp có hai Khoa · two_khoas
Hình: Danh sách nhóm của Kafka hiện hai dòng Khoa. Một cái bóng mờ ôm quyển sổ, một Khoa thật đứng khoanh tay. Cuối cảnh, một nồi thịt kho thoáng qua với bộ đếm 6.
Khoa đứng khoanh tay trước cái bếp đang đỏ lửa, đã hơn bốn mươi bốn giây. Đơn nằm sẵn trong sổ, khách ngoái đầu nhìn vào, mà Kafka nhất định không giao sổ cho cậu.

Hồi nãy đèn chỉ chớp có một cái. Bếp tắt ngang, Khoa bật lại liền, trong bếp cũng không có ai khác. Cậu hỏi bạn: nó đang đợi ai vậy anh?

Bạn là người viết phần mềm cho quán, nên bạn có chỗ để hỏi. Bạn hỏi thẳng Kafka: ngay lúc này, nhóm bếp đang có những ai?

Nó trả lời, có hai người. Cả hai đều là Khoa.

Một Khoa đang ôm quyển sổ. Một Khoa tay không. Người tay không thì đang đứng ngay cạnh bạn, và cậu vừa quay phắt lại nhìn sau lưng. Cậu nói nhỏ xíu: anh đừng giỡn nha anh.

Chuyện này đúng là hơi giống chuyện ma. Mà con ma đầu tiên coi vậy còn hiền. Ít bữa nữa, cũng trong cái bếp này, sẽ có một nồi thịt kho được nấu xong tới sáu lần. Hai người thay nhau nấu, không ai làm biếng, không ai bỏ đi đâu, vậy mà nhìn vào sổ thì nồi đó vẫn chưa có ai nấu.

## 2 · chi-nghe-tieng · Kafka chỉ nghe tiếng · only_hears
Hình: Kafka ngồi sau vách, quay lưng về bếp. Từ bếp, các chấm đập đều ba giây một. Đèn chớp, chấm cuối cùng dừng lại, thanh 45 giây bắt đầu chạy cạn.
Vậy cái người đang ôm sổ là ai?

Là Khoa của trước lúc đèn chớp. Bạn cứ hình dung Kafka ngồi sau một bức vách. Nó không thấy bếp, không thấy ai đứng ai ngồi. Nó chỉ nghe tiếng. Cứ ba giây, mỗi bếp nói vọng qua vách một câu: em còn đây. Tiếng báo đó trong nghề gọi là heartbeat, nhịp tim.

Lúc quán tắt bếp đàng hoàng, bếp có chào một tiếng rồi mới đi. Kafka nghe chào thì gạch tên liền. Còn khi điện tắt ngang, chẳng ai kịp chào. Phía bên kia vách, tự nhiên im re.

Mà im thì chưa chắc là đã đi. Biết đâu đường truyền nghẽn một chút. Cho nên Kafka ráng đợi. Hạn nó đợi tên là session timeout, bản mình đang dùng để mặc định bốn mươi lăm giây. Trong lúc đó, tên của Khoa cũ vẫn nằm trong nhóm, quyển sổ vẫn đứng tên cậu.

Còn Khoa vừa mở bếp lên, đối với Kafka, là một người mới toanh. Giọng thì quen đó, nhưng mã thành viên khác hẳn.

Nghe xong, Khoa thật ngẫm nghĩ: vậy là em đang đứng đợi chính em hả?

## 3 · dong-ho-cu · Đồng hồ chạy từ lúc nào? · whose_clock
Hình: Phát lại hai lượt thật, hai thanh đặt chồng. Thanh trên mở lại liền, thanh dưới mở lại sau 20 giây. Cả hai hết ở cùng một vạch.
Đúng rồi. Và vì đợi người cũ, nên cái đồng hồ cũng là của người cũ.

Mình dựng lại chuyện này trên một cái quán thu nhỏ, mỗi bếp là một ứng dụng chạy riêng. Lần đầu mình cắt điện rồi bật lên liền. Khoa đợi hơn bốn mươi bốn giây, y như trong chuyện.

Lần sau mình cắt điện, rồi để bếp tối thui hai mươi giây mới bật. Bạn thử đoán coi, lần này cậu đợi bao lâu?

Chưa tới hai mươi lăm giây.

Cộng thêm hai mươi giây tối đèn lúc đầu, thì ra vẫn là hơn bốn mươi bốn giây. Hai lần mở bếp ở hai lúc khác nhau, mà sổ được giao ra ở cùng một thời điểm, nếu tính từ khi mất điện. Kafka đếm từ tiếng báo cuối cùng mà nó nghe được. Lúc Khoa mới bước vào thì đồng hồ đã chạy sẵn rồi, và cậu có xin cỡ nào nó cũng không chạy nhanh hơn.

Hết hạn, cái bóng tan đi, sổ về tay người thật. Khoa thở ra một hơi. Rồi cậu tự rút ra một bài học: vậy lần sau mất điện, em cứ mở lại cho thật nhanh là được.

Nghe hợp lý. Chỉ tội cho anh Sơn.

## 4 · va-lay · Anh Sơn đứng theo · collateral
Hình: Dòng thời gian hai hàng, phát lại lượt thật. Hàng của Khoa xám đi. Khoa bật bếp lại, hàng của Sơn cũng xám theo, gần 42 giây. Hai người đứng khoanh tay cạnh nhau.
Cuối tuần đông khách, anh Sơn qua đứng bếp chung với Khoa. Hôm đó có hai quyển, mỗi người cầm một quyển, khách gọi món đều đều.

Rồi ổ cắm bên phía Khoa xẹt một cái. Bếp của cậu tắt ngang. Bếp anh Sơn thì dùng ổ khác, lửa vẫn cháy, anh vẫn đảo chảo như không.

Khoa nhớ bài học, bật lại liền. Mấy giây sau, tay anh Sơn khựng lại. Sổ của anh cũng không còn trên quầy.

Lửa vẫn đỏ, khách vẫn gọi, mà anh Sơn không có đơn nào để nấu. Anh nhìn qua Khoa. Khoa nhìn lại anh. Hai người cùng đứng khoanh tay.

Trên quán thu nhỏ, quyển của anh Sơn nằm không gần bốn mươi hai giây. Mấy chục khách của anh phải ngồi chờ, dù cái ổ điện hư chẳng dính gì tới họ.

Nhưng đó chưa phải chỗ kỳ nhất. Mình chạy lại một lần nữa, cũng mất điện như vậy, chỉ khác là Khoa đi luôn, không thèm mở lại bếp. Lần này anh Sơn cứ thế mà nấu. Lát sau, khi Khoa cũ hết hạn, Kafka giao luôn quyển kia cho anh.

Tức là Khoa bỏ mặc thì anh Sơn yên ổn. Khoa sốt sắng quay lại thì cả hai cùng đứng.

## 5 · tra-het-so · Đợi đủ mặt mới giao · everyone_returns
Hình: Kafka vỗ tay sau vách, xin lại hết sổ. Sơn đặt sổ lên quầy. Khoa mới tay không. Cái bóng Khoa cũ vẫn ôm sổ, không nhúc nhích.
Khoa mặt méo xẹo: em làm gì ảnh đâu?

Cậu không làm gì sai. Chỉ là cậu bước vào, mà có người mới bước vào thì Kafka phải chia lại sổ cho cả nhóm. Trong nghề gọi việc này là rebalance.

Kiểu chia mặc định làm rất thẳng tay. Nó nói: mọi người trả hết sổ lại đây, đủ mặt rồi tôi giao lại từ đầu. Anh Sơn ngoan ngoãn trả liền. Khoa mới thì có gì đâu mà trả. Chỉ còn thiếu đúng một người.

Người đó là Khoa cũ. Cậu ấy đang ôm quyển sổ, và cậu ấy không còn ở đây nữa.

Vậy là cả bếp đứng đợi một cái bóng trả sổ. Người ta mà nhìn thấy nhau thì chuyện này buồn cười lắm. Có điều Kafka đâu có nhìn. Với nó, trong nhóm vẫn còn một người chưa lên tiếng, nên nó lịch sự đợi cho hết hạn.

Anh Sơn hiền, chỉ hỏi bạn một câu: anh đang cầm quyển của anh, có ai giành đâu, sao phải trả?

## 6 · ai-lam-cu-lam · Đang nấu thì cứ nấu · keep_cooking
Hình: Hai dòng thời gian phát lại lượt thật, đặt trên dưới. Trên: chia mặc định, hàng của Sơn có khoảng xám. Dưới: chia hợp tác, hàng của Sơn liền mạch, hàng của Khoa vẫn xám như cũ.
Hỏi trúng chỗ. Thật ra anh đâu cần phải trả.

Kafka còn một kiểu chia khác, gọi là chia hợp tác. Ai đang cầm quyển nào thì cứ nấu tiếp quyển đó. Chỉ quyển nào cần đổi chủ thì mới phải buông ra.

Mình cho Khoa mất điện rồi bật lại liền, y như lúc nãy, chỉ đổi kiểu chia. Lần này anh Sơn nấu một mạch, khách của anh không ai hay có chuyện gì.

Còn quyển của Khoa thì vẫn phải chờ hơn bốn mươi lăm giây, không bớt được chút nào. Cái bóng vẫn đang ôm nó mà. Chia kiểu gì thì cũng phải đợi bóng tan, khác ở chỗ người không liên quan khỏi phải đợi theo.

Sếp nghe vậy là muốn đổi ngay. Bạn thì ngần ngừ. Buổi này mình chỉ chạy trên một nhóm mới tinh, còn đổi kiểu chia cho một nhóm đang phục vụ khách thì mình chưa thử. Nên bạn ghi việc đó ra giấy, dán lên tường, để bữa nào làm cho đàng hoàng.

## 7 · bang-ten · Đeo bảng tên cho Khoa · name_tag
Hình: Khoa đeo bảng tên quay lại, cái bóng nhập vào người thật, sổ về tay ngay. Rồi Khoa cởi tạp dề về hẳn, bảng tên treo trên móc, quyển sổ nằm dưới nó, thanh chờ chạy gần 47 giây.
Khoa thì nghĩ cách khác. Nó không nhận ra em, vậy em đeo bảng tên được không?

Được chứ. Cách đó gọi là static membership, mỗi bếp đeo một cái tên cố định. Khoa mất điện, bật lên lại với đúng cái bảng tên cũ, Kafka gật đầu coi như người quen, đưa lại đúng quyển cũ. Quyển đó chỉ nằm không ba giây. Anh Sơn không hay biết gì.

Nghe đã quá. Nhưng bữa nào Khoa tắt bếp đàng hoàng, về hẳn, thì sao?

Bình thường, tắt bếp đàng hoàng là có tiếng chào, chưa tới hai giây sau đã có người nhận sổ. Còn đeo bảng tên thì Kafka nghĩ: cậu này thế nào cũng quay lại. Nó giữ chỗ. Quyển sổ nằm không gần bốn mươi bảy giây, trong khi Khoa đã về tới nhà.

Bảng tên hợp với người đi rồi về. Gặp người đi luôn thì nó lại đẻ thêm một cái bóng nữa.

## 8 · sep-sot-ruot · Đợi gì lâu dữ vậy? · impatient_boss
Hình: Sếp vặn núm hạn chờ từ 45 xuống 6. Phát lại lượt thật: bóng của Khoa tan sau vài giây, Sơn cầm luôn hai quyển. Sếp vỗ tay.
Sếp nghe nãy giờ, sốt ruột lắm rồi. Ma cỏ gì ở đây. Đặt hạn tới bốn mươi lăm giây thì phải đợi lâu thôi, bớt xuống không được hả?

Bớt được. Bạn hạ hạn chờ xuống còn sáu giây. Mình cũng thử trên quán thu nhỏ: Khoa mất điện, không quay lại, thì chưa đầy tám giây sau quyển của cậu đã có anh Sơn lo. Hồi nãy phải mất hơn bốn mươi sáu giây.

Sếp vỗ tay cái đét. Thấy chưa, có vậy mà cũng bày ra cho phức tạp.

Hai bữa sau thì tới lượt cái máy của Khoa giở chứng. Không mất điện, không ai tắt gì hết. Nó chỉ đơ ra. Màn hình đứng, mọi thứ đứng, chừng mười hai giây rồi chạy tiếp, làm như chưa có gì xảy ra.

Khoa đang làm dở một tô bún. Máy chạy lại thì cậu làm tiếp, chan nước lèo, bưng ra cho khách.

Trước mặt người khách đó đã có sẵn một tô bún.

## 9 · mot-khach-hai-phan · Một khách, hai phần · two_bowls
Hình: Phát lại lượt thật. Tiếng báo của Khoa im. Kafka gạch tên cậu, giao sổ cho Sơn; Sơn nấu cùng một thẻ. Khoa tỉnh lại, bưng tô thứ hai, bị Kafka lắc đầu.
Lúc máy đơ, tiếng báo của Khoa cũng im theo. Bên kia vách, Kafka đợi đủ sáu giây không nghe gì thì kết luận: cậu này đi rồi. Nó giao sổ cho anh Sơn. Anh Sơn mở ra, thấy tô bún chưa ai báo xong, thì nấu.

Mà Khoa có đi đâu. Cậu vẫn đứng đó, tay còn cầm cái vá. Làm xong tô bún, cậu báo lên: em xong rồi. Kafka đáp lại một câu nghe lạnh xương sống: tôi không biết người này là ai.

Khoa quay qua bạn, mặt trắng bệch: anh ơi, giờ tới lượt em là ma hả anh?

Mình cho máy đơ y như vậy, mà để hạn bốn mươi lăm giây như cũ. Không ai bị đổi sổ, một khách một phần. Vậy là cái chỗ đợi lâu lắc mà ai cũng ghét, thật ra đang che cho những người chỉ lỡ im một chút.

Đợi ngắn thì hay cho đi oan. Đợi dài thì lâu mới biết ai đi thật. Quán thu nhỏ này không tính giùm được con số nào vừa cho quán của bạn. Còn sếp, dòm hai tô bún nằm cạnh nhau, thì bảo thôi trả lại như cũ đi.

Khoa nhẹ cả người. Miễn em đừng im là được chứ gì. Em sẽ báo đều.

## 10 · noi-thit-kho · Nồi thịt kho đám giỗ · the_long_pot
Hình: Nồi thịt kho lớn trên bếp Khoa. Chấm báo của cậu vẫn đập đều. Bên kia, Sơn nhận thêm một quyển sổ, mở ra, bắc thêm một nồi y hệt.
Chú Thịnh đặt một nồi thịt kho. Nhà chú có đám giỗ, chú dặn kho lửa nhỏ cho thật mềm, lâu mấy chú cũng đợi. Đơn của chú rơi vào quyển của Khoa.

Khoa cưng cái nồi này lắm. Cậu đứng canh, hớt bọt, nếm nước. Và cậu báo đều răm rắp, cứ ba giây một tiếng: em còn đây. Kafka lần nào cũng đáp lại bình thường.

Đang kho dở, cậu nghe bên cạnh có tiếng bắc nồi.

Khoa ngó qua. Anh Sơn vừa được giao thêm một quyển sổ. Anh mở ra, thấy ngay một đơn chưa ai báo xong. Một nồi thịt kho, lửa nhỏ, thật mềm, cho chú Thịnh. Anh Sơn làm đúng việc của mình, tức là bắc nồi lên.

Hai người đứng sát vai nhau, kho cùng một nồi thịt cho cùng một đám giỗ.

Khoa lắp bắp: ủa, đơn đó của em mà. Anh Sơn giơ quyển sổ cho cậu coi. Trên đó giờ đứng tên anh.

Lần này điện không tắt, máy không đơ. Khoa vẫn đứng đó, vẫn lên tiếng, vậy mà vẫn bị coi như đã đi.

## 11 · chuyen-tay · Hai người thay nhau nấu · passing_the_pot
Hình: Phát lại lượt thật. Nồi thứ nhất xong, dấu báo của Khoa bị bật ra. Sổ sang tay Sơn, rồi về tay Khoa, rồi lại sang Sơn. Dải đánh dấu đứng yên trước thẻ nồi thịt.
Khoa kho xong trước. Cậu bưng nồi ra cho chú Thịnh, làm luôn hai đơn đứng sau trong mẻ, rồi báo. Kafka không nhận. Sổ có còn là của cậu nữa đâu.

Khoa đành xin vào nhóm lại từ đầu, như người mới, rồi đứng đợi. Nhưng đợi không lâu. Bên kia anh Sơn đang canh nồi thịt thì tới phiên anh, cũng đang đứng sờ sờ ra đó, bị cho ra khỏi nhóm.

Trong nhóm giờ chỉ còn Khoa, nên Kafka giao cho cậu hết cả hai quyển. Khoa mở quyển đầu tiên. Nồi thịt kho của chú Thịnh, chưa ai báo xong.

Cậu bắc nồi lên, kho lại từ đầu.

Lát sau anh Sơn kho xong nồi của ảnh, bưng ra, báo, cũng bị từ chối. Anh xin vào lại. Rồi tới lượt Khoa quá lâu, bị cho ra. Sổ về tay anh Sơn. Anh mở ra, và bạn biết anh thấy đơn nào rồi đó.

Ngoài kia, nồi đầu tiên bưng ra, chú Thịnh khen thơm. Nồi thứ hai, chú tưởng quán khuyến mãi. Tới nồi thứ ba thì chú buông đũa, đứng dậy đi vô bếp coi thử.

## 12 · noi-thu-sau · Nồi thứ sáu · sixth_pot
Hình: Bàn chú Thịnh xếp sáu nồi, bộ đếm nhảy 1 tới 6. Dải đánh dấu vẫn đứng trước thẻ nồi thịt. Hàng thẻ của quyển kia dài dần tới 36.
Mình ngồi nhìn cái quán thu nhỏ trong bảy mươi lăm giây. Nồi thịt đó được bắc lên bếp tám lần, nấu xong sáu lần. Chạy lại lượt nữa, cũng tám với sáu.

Vậy mà dải đánh dấu chưa nhích qua nó được một dòng. Sáu nồi đã nằm trên bàn, còn với cuốn sổ thì chú Thịnh vẫn chưa có gì để cúng.

Mình cũng không thấy dấu hiệu nào là nó sắp dừng. Ai nhận nồi này cũng quá giờ, ai quá giờ cũng bị cho ra, mà cứ cho ra thì người kế tiếp lại kho từ đầu.

Chú Thịnh nhìn vào bếp, thấy hai đứa mồ hôi nhễ nhại, thì không nỡ la. Chú chỉ nói: nhà chú có mười mấy người thôi con.

Còn chị quản lý thì nhìn ra ngoài. Ngoài đó có ba mươi sáu người khách khác, đơn nằm bên quyển kia, chưa ai đụng tới. Họ gọi món bình thường, không dính gì tới đám giỗ. Chỉ là người nào ở lại nhóm cũng phải ôm cả hai quyển, rồi kẹt luôn ở nồi thịt.

Bạn mở log tìm chữ lỗi, không có chữ nào. Chỉ có bảy dòng cảnh báo, nói đi nói lại một chuyện: bếp này lâu quá không quay lại lấy đơn.

Lâu quá không quay lại. Mà Khoa có rời khỏi bếp bước nào đâu?

## 13 · ai-duoi-khoa · Ai xin cho Khoa ra? · who_said_goodbye
Hình: Hai đồng hồ trên một bếp. Bên trái, chấm báo đập đều. Bên phải, một vòng tròn đầy dần rồi đỏ. Từ chính bếp của Khoa, một mảnh giấy xin ra trượt qua khe vách.
Khoa quay sang hỏi tội Kafka: em báo đều mà, sao đuổi em? Bạn dò lại từng dòng thì ra Kafka bị oan. Lời xin ra khỏi nhóm được gửi đi từ chính bếp của Khoa.

Trong bếp đó, việc nấu với việc báo là do hai luồng khác nhau lo. Khoa thì nấu. Còn câu em còn đây là một cái máy nhỏ sau lưng cậu nói giùm. Nhờ vậy, cậu bận cỡ nào nó cũng báo đều.

Mà bạn nghĩ coi, lỡ Khoa kẹt cứng, đứng chết trân trước cái chảo, thì cái máy nhỏ kia vẫn cứ báo em còn đây, tới tối cũng chưa thôi. Nghe tiếng thì biết bếp còn mở, chứ đâu biết việc có chạy.

Nên phải có thêm một cái đồng hồ thứ hai, chạy ngay trong bếp. Mỗi lần Khoa lật sổ lấy mẻ mới, nó đếm lại từ đầu. Lâu quá mà không thấy lật nữa, bếp tự hiểu là có chuyện, và tự xin ra để người khác làm. Khoa thì đang lom khom hớt bọt, chẳng hay biết gì.

Đồng hồ này tên là max poll interval, mặc định năm phút. Nói thật với bạn, để khỏi ngồi canh cả buổi, mình đã rút nó còn mười giây, và nồi thịt là một món mười lăm giây. Với đúng năm phút thì mình chưa chạy.

Vậy là Khoa có câu trả lời cho câu hỏi hôm đèn chớp: nấu một món lâu quá, nó có tưởng em đi rồi không? Có. Cậu báo đều tới đâu cũng vậy.

## 14 · noi-gio · Nới giờ cho nồi thịt · more_time
Hình: Vòng đồng hồ thứ hai được nới từ 10 lên 30. Nồi thịt xong khi vòng mới đầy một nửa. Dải đánh dấu trượt qua. Bên cạnh, một người mới vào, Sơn trả sổ rồi đứng đợi.
Biết là đồng hồ nào rồi thì gỡ cũng nhanh. Bạn nới nó lên ba mươi giây, dài gấp đôi nồi thịt.

Khoa kho lại từ đầu lần cuối cùng. Xong nồi, cậu làm hai đơn đứng sau, báo một tiếng, và Kafka nhận. Dải đánh dấu trượt qua cái dòng đã kẹt cả buổi. Trong lần chạy đó, đơn nào cũng nấu đúng một lần, không ai phải rời nhóm.

Chị quản lý chạy đi lo cho ba mươi sáu người khách. Sếp thì khoái: vậy vặn hẳn lên một tiếng cho chắc ăn.

Khoan đã sếp. Nới càng dài thì lỡ có bếp kẹt cứng thật, càng lâu mới có người nhận ra. Mà trong lúc Kafka chịu khó đợi người đang nấu, người khác cũng phải đợi ké.

Mình có thử một buổi, để nguyên năm phút. Khoa đang dở món mười lăm giây thì có người thứ ba vào phụ. Vẫn cái kiểu chia mặc định, anh Sơn trả hết sổ rồi đứng không gần mười một giây, đợi Khoa nấu xong. Đổi qua kiểu chia hợp tác thì trong lúc đợi, anh vẫn có sổ mà nấu.

Anh Sơn dòm lên tờ giấy bạn dán trên tường bữa trước, cái tờ ghi đổi kiểu chia. Anh không nói gì, chỉ gõ gõ ngón tay lên đó.

## 15 · muoi-dia-nho · Mười đĩa nhỏ cũng dính · ten_small_plates
Hình: Vòng mười giây. Mười thẻ nhỏ nối đuôi nhau xếp vào thì tràn ra ngoài. Lấy bớt còn ba thẻ thì lọt. Dải đánh dấu bắt đầu đi.
Khoa thì yên tâm rồi. Từ giờ thấy món nào nấu lâu, em la lên trước là được.

Vậy để mình thử một buổi không có món nào lâu. Đồng hồ thứ hai vặn về mười giây như cũ. Mười đơn, toàn đĩa nhỏ, mỗi đĩa chỉ mất một giây rưỡi.

Mình nhìn bốn mươi lăm giây. Đĩa nào cũng được nấu xong từ ba tới năm lần, mà dải đánh dấu vẫn chưa nhích.

Khoa trố mắt. Rồi cậu bấm đốt ngón tay, lẩm nhẩm một hồi, và lần này cậu tự nói ra: mười đĩa, mỗi đĩa giây rưỡi, là mười lăm giây. Bằng đúng nồi thịt kho!

Phải rồi. Đồng hồ đó đâu có đếm từng đĩa. Nó đếm từ lần lật sổ này tới lần lật sổ kế tiếp, nghĩa là đếm nguyên một mẻ. Đem so một đơn với giới hạn thì đơn nào cũng thấy dư giờ, mà cả mẻ thì tràn.

Mình cho mỗi lần chỉ ôm ba đĩa. Đĩa nào cũng nấu đúng một lần, không ai bị cho ra.

Khoa hỏi: còn cách bữa trước, xong đơn nào báo luôn đơn đó? Mình thử luôn. Khoa vẫn bị cho ra một lần, có một đĩa phải nấu lại, rồi cả mười cũng xong. Cách đó không cứu được chỗ đứng trong nhóm, nhưng xong đĩa nào là giữ được đĩa đó, nên nó không luẩn quẩn.

## 16 · chua-kip-bao · Bưng ra rồi, chưa kịp báo · served_not_told
Hình: Quán vắng, Khoa và bạn ngồi cạnh bếp. Khoa bưng tô ra bàn, quay lại, tay chưa chạm tới sổ thì đèn tắt. Người khác mở sổ, thẻ đó vẫn chưa có dấu.
Tối đó chú Thịnh về, xách theo hai nồi thịt. Mấy nồi còn lại cả quán ăn, ăn tới đâu cười tới đó.

Khoa vừa rửa nồi vừa gom lại cho dễ nhớ: em mất điện thì nó còn đợi em, vì nó đâu biết em đi rồi. Em đơ một chút, gặp cái hạn ngắn quá, thì nó tưởng em đi. Còn em mê nấu quá thì chính cái bếp của em xin nghỉ giùm em luôn.

Bạn gật đầu. Nên trước khi trách ai làm biếng, cứ hỏi Kafka xem trong nhóm đang có những ai. Rồi tính thử coi mẻ nặng nhất của quán nấu mất bao lâu, so với cái đồng hồ thứ hai. Muốn tự tay gọi cái bóng của Khoa lên một lần thì hướng dẫn chạy lại có ở phần mô tả.

Khoa úp cái nồi cuối cùng lên kệ, rồi đứng im một lúc. Bạn quen kiểu im này rồi, sắp có câu hỏi.

Khoa nói: mấy bữa nay toàn là chuyện ai được cầm sổ. Vậy còn cái nồi thì sao anh? Em nấu xong, bưng ra tới bàn cho khách rồi, mới quay vô, chưa kịp báo, thì cúp điện. Anh Sơn nhận sổ của em, ảnh đâu có biết là khách đã ăn.

Bạn định nói là thì dư một phần, như bữa trước. Mà Khoa hỏi tiếp, chậm rãi: có cách nào để khách không nhận dư, mà cũng không ai bị bỏ quên không anh?
