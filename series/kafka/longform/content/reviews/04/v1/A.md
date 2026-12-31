# Đơn có trong sổ, sao bếp không thấy? Khi hai ứng dụng Kafka trùng tên nhóm

Góc mở: buổi tối, mấy chục khách ngồi chờ món không bao giờ ra, còn bếp thề đã nấu hết những gì mình thấy. Người bị nghi đầu tiên là bạn, vì mấy hôm nay bạn đang lật lại sổ cũ.

## 1 · mon-khong-ra · Món không bao giờ ra
Hình: Quán buổi tối. Bàn trong góc trống trơn, điện thoại hiện đơn 247 đã nhận. Bàn bên cạnh, đơn 248, đồ ăn bốc khói. Bếp sáng đèn mà không còn gì để nấu.
Bảy giờ tối, anh Phúc ngồi ở cái bàn trong góc, chờ một ổ bánh mì. Điện thoại của anh báo quán đã nhận đơn. Bàn bên cạnh vào sau, gọi sau, mà ăn gần xong rồi.
Anh ngoắc chị quản lý lại hỏi. Chị đang định xin lỗi thì bàn khác cũng giơ tay. Rồi thêm bàn nữa. Đếm sơ cũng mấy chục khách đang ngồi nhìn cái bàn trống.
Chị chạy vô bếp, tưởng trong đó đang ngập đầu. Ai dè hai anh bếp đang lau dao. Anh Hòa, bếp trưởng, chỉ vào chồng phiếu đã xong: tụi anh thấy đơn nào là nấu đơn đó, còn sót cái nào đâu.
Chị tin anh Hòa. Nhưng mấy chục người ngoài kia thì bịa làm gì.
Rồi chị sực nhớ ra một người, và bấm máy gọi cho bạn. Mấy hôm nay em đang lục lại sổ cũ đúng không? Em có lỡ tay đụng gì vào sổ của bếp không vậy?

## 2 · keo-dai-cua-bep · Lỡ kéo dải của bếp?
Hình: Dải đánh dấu của bếp ở cuối sổ. Bếp mở: tay kéo dải, dải bật lại. Bếp tắt đèn: dải trượt về đầu, đèn sáng lên, 240 thẻ cũ đổ ra lần nữa.
Bạn chột dạ thật. Bữa trước chị hỏi còn bàn nào bị nấu oan nữa không, nên bạn mới viết một ứng dụng nhỏ để lật lại sổ. Và ngay lúc đặt tay lên bàn phím, bạn đã sợ đúng chuyện này: kéo nhầm dải đánh dấu của bếp thì cả quán nấu lại từ đầu tuần.
Nỗi sợ đó có thật không? Mình đã thử. Cho bếp nấu xong hai trăm bốn mươi đơn, rồi ra lệnh dời dải của bếp về đầu sổ.
Lúc bếp còn đang mở, Kafka không cho. Nhóm này đang có người làm, nên lệnh bị từ chối, bếp không nấu lại đơn nào.
Mình cho bếp nghỉ, tắt hết, rồi ra lại đúng lệnh đó. Lần này Kafka nhận. Sáng ra bếp mở cửa, nhìn dải thấy nằm ở đầu sổ, thế là bắc chảo lên nấu lại từ dòng đầu tiên, đủ hai trăm bốn mươi đơn, dù chẳng có ai gọi món.
Vậy là có, nấu lại hết thật, nếu bạn kéo đúng lúc bếp đóng cửa.
Nhưng tối nay ngược lại mà. Bếp đâu có nấu thừa. Bếp nấu thiếu. Với lại lúc lật sổ, bạn có mượn dải của bếp đâu.

## 3 · ten-moi-toanh · Đọc cũ, bếp có hay?
Hình: Một sổ, hai dải khác màu. Dải mới chạy từ dòng đầu qua 3.000 dòng cũ. Dải của bếp vẫn nhích đều ở cuối sổ.
Bữa đó bạn đặt cho ứng dụng dò đơn một cái tên mới toanh, chưa ai dùng, rồi dặn nó đọc từ dòng đầu. Tên mới thì có dải mới. Muốn lật tới đâu cũng được, dải của bếp vẫn nằm yên chỗ cũ.
Chị quản lý vẫn chưa yên tâm: nhưng em lật sổ ngay lúc bếp đang nấu, lỡ bếp bị chậm thì sao?
Câu này cũng thử được. Mình để sẵn trong sổ ba nghìn đơn cũ, rồi cho khách gọi thêm giữa lúc ứng dụng kia đang cắm đầu đọc lại. Nó đọc hết đơn cũ, đọc luôn cả đơn mới, không sót dòng nào. Còn bếp nấu đủ, mỗi đơn đúng một lần. Khách chờ lâu nhất chưa tới ba phần mười giây, y như buổi không có ai lật sổ.
Mấy nghìn dòng thì vậy. Chứ lật vài trăm triệu dòng thì máy chủ Kafka cũng phải thở, cái đó mình chưa thử.
Vậy bạn vô can. Mà anh Phúc vẫn chưa có bánh mì.

## 4 · dau-da-doc · Ai đọc dòng 247?
Hình: Sổ mở ra. Dòng 247, 249, 250 đều nằm phía trên dải của bếp. Bảng nhóm hiện ba người, trong khi bếp chỉ có hai.
Bạn mở sổ ra tìm. Đơn hai trăm bốn mươi bảy, bánh mì, còn nguyên trong đó. Nhưng dải đánh dấu mang tên bếp đã đi qua dòng ấy từ lâu. Theo sổ sách thì bếp đọc rồi.
Anh Hòa nghe vậy thì nổi nóng: đọc hồi nào? Anh mà thấy là anh nấu liền, có ổ bánh mì chứ mấy.
Hai bên nói ngược nhau, mà nhìn bên nào cũng thấy thật thà.
Bạn nghĩ một lúc, rồi để ý một chuyện nhỏ. Trên cái dải đó chỉ ghi tên nhóm. Người nào trong nhóm đã đọc thì không thấy ghi.
Vậy bạn hỏi Kafka: nhóm bếp tối nay gồm những ai? Kafka trả lời: ba người, mỗi người đang cầm một quyển.
Bạn đếm lại trong bếp. Anh Hòa, anh Sơn. Hết. Tối nay quán chỉ có hai bếp.
Vậy người thứ ba là ai?

## 5 · chep-cau-hinh · Người thứ ba là ai?
Hình: Ứng dụng tích điểm đội mũ bếp, ôm một quyển. Hai tờ cấu hình đặt cạnh nhau, dòng tên nhóm giống hệt.
Chuyện bắt đầu từ lòng tốt của sếp.
Nhờ lật sổ cũ, bạn tìm ra mấy khách từng bị nấu oan. Sếp bảo tặng họ ít điểm coi như xin lỗi. Tặng xong sếp thấy hay quá, muốn làm luôn cho mọi khách: cứ một đơn được một điểm.
Việc này giao cho Duy, ngồi cạnh bạn. Ứng dụng tích điểm cũng chỉ cần đọc sổ đơn, mà bếp thì đọc sổ đơn ngon lành cả năm nay rồi. Duy chép nguyên file cấu hình của bếp sang cho nhanh. Địa chỉ máy chủ giống, tên sổ giống. Bạn có liếc qua, thấy ổn, gật đầu.
Trong file đó còn một dòng nữa, là tên nhóm. Duy chép luôn cả dòng ấy.
Chiều nay ứng dụng tích điểm được bật lên. Nó chạy ngay, không báo lỗi gì. Hai người còn đập tay nhau rồi đi về.
Với Kafka thì chiều nay bếp vừa có thêm người.

## 6 · chia-lai-so · Một quyển đổi chủ
Hình: Phát lại lượt thật. Hòa cầm hai quyển, Sơn một quyển. Tích điểm bước vào, một quyển sang tay nó. Lưới 240 đơn tối, 62 ô không ai nấu lần lượt tối đi.
Bạn đã biết trong cùng một nhóm thì mỗi quyển chỉ về tay một người. Trước đó anh Hòa cầm hai quyển, anh Sơn cầm một. Giờ có thêm người mang đúng tên nhóm, đọc đúng bộ sổ này, Kafka thu hết lại rồi chia đều, mỗi người một quyển.
Từ lúc ấy, đơn nào rơi vào quyển của ứng dụng tích điểm thì chỉ mình nó thấy. Nó đọc đơn bánh mì của anh Phúc, cộng cho anh một điểm, rồi lật sang dòng kế.
Mình dựng lại buổi tối này cho chạy thật. Hai trăm bốn mươi đơn tối, bếp không hề thấy sáu mươi hai đơn. Đó là bữa tối của bốn mươi ba khách.
Con số này còn tùy quyển nào bị lấy. Mình chạy thêm lượt nữa, trúng quyển dày hơn, nên bếp mất còn nhiều đơn hơn.
Mà cả hai lượt đều không có dòng báo lỗi nào. Nhìn từ phía Kafka thì có gì sai đâu. Đơn nào cũng có người trong nhóm đọc, đọc đúng một lần, quá gọn gàng.
Có điều cái người vừa đọc ấy chẳng biết nấu ăn.

## 7 · dan-doc-tu-dau · Dặn đọc từ đầu mà
Hình: Tờ dặn "đọc từ đầu" dán lên ứng dụng tích điểm. Nó mở quyển, dải của bếp đã nằm sẵn giữa sổ. Phần đơn trưa phía trên mờ đi.
Vậy ít nhất bên tích điểm cũng được lợi chứ? Cũng không.
Duy mở sổ điểm ra xem, thấy vắng hoe. Khách buổi trưa không ai có điểm nào. Duy cãi liền: em có dặn nó đọc từ đầu mà, em nhớ rõ, dòng cấu hình đây nè.
Dòng đó có thật. Nhưng Kafka chỉ dùng tới lời dặn ấy khi cái tên kia chưa có dải đánh dấu nào. Giống như bạn dặn người mới: chưa biết đọc từ đâu thì đọc từ trang đầu nhé. Còn tên này là tên của bếp. Dải của bếp đã kẹp sẵn sau đơn trưa rồi, nên ứng dụng tích điểm cứ theo đó mà đọc tiếp.
Thành ra đơn trưa nó không thấy đơn nào. Đơn tối nó cũng chỉ thấy đúng một quyển. Hai bên xài chung cái tên, rồi bên nào cũng thấy thiếu đơn, mà bên nào cũng tưởng mình đã thấy đủ.
Thôi, lỗi tìm ra rồi. Giờ tắt nó đi là anh Phúc có bánh mì chứ gì?

## 8 · tat-di-roi-sao · Tắt đi là xong?
Hình: Ứng dụng tích điểm tắt, quyển sổ về lại tay bếp. 30 đơn khuya sáng lên. 62 ô kia vẫn tối, dải đánh dấu nằm phía dưới chúng.
Bạn tắt ứng dụng tích điểm. Quyển sổ về lại tay bếp. Khách khuya gọi thêm ba mươi đơn, bếp nấu đủ cả ba mươi.
Còn ổ bánh mì của anh Phúc thì vẫn chưa thấy đâu.
Mình ngồi canh thêm mười lăm giây nữa, bếp vẫn không đụng tới đơn nào trong sáu mươi hai đơn kia. Mà có canh nữa chắc cũng vậy. Dải đánh dấu là của chung cả nhóm. Ứng dụng tích điểm đọc tới đâu thì nó dời dải tới đó. Anh Hòa nhận lại quyển sổ, nhìn dải, thấy mấy dòng phía trên có người làm rồi, vậy thì làm tiếp từ đây.
Tới lúc này chẳng còn cách nào đẹp. Muốn kéo dải của bếp ngược lên thì phải đóng bếp ngay giữa giờ khách ngồi. Mà kéo lố tay một chút, bếp lại nấu thêm lần nữa những món đã bưng ra rồi.
May là bên tích điểm có ghi lại nó đã nhận những đơn nào. Bạn in danh sách đó ra giấy, đem vào cho anh Hòa nấu tay từng món. Chị quản lý đi từng bàn xin lỗi. Anh Phúc thì về từ nãy rồi.

## 9 · sua-mot-dong · Tên này để làm gì?
Hình: Dòng tên nhóm đổi từ "bếp" sang "tích điểm". Một dải mới hiện ra. Hai bên cùng đọc đủ sổ, không ai lấy của ai.
Sáng hôm sau, Duy sửa đúng một dòng: tên nhóm. Không còn là tên của bếp nữa mà là tên riêng của tích điểm.
Bật lên lại, nó đọc từ đơn trưa đầu tiên cho tới đơn khuya cuối cùng, năm trăm mười đơn, không thiếu đơn nào. Lời dặn đọc từ đầu giờ mới có tác dụng, vì tên này chưa có dải.
Duy ngồi thừ ra: có đúng một dòng thôi hả?
Ừ, đúng một dòng. Cái tên đó, trong Kafka gọi là consumer group, nghe thì tưởng cái nhãn dán cho dễ nhìn. Thật ra bạn đang khai với Kafka rằng mình thuộc đội nào. Khai trùng thì nó cho vào chung đội và chia bớt việc của người ta cho bạn. Nó không hỏi lại xem em có biết nấu ăn không.
Nên lần sau chép cấu hình của ai, chỗ đầu tiên cần nhìn là chỗ này. Làm việc khác thì khai tên khác.
Quán yên được mấy hôm. Rồi có một khách ruột nhắn tin tới, hỏi sao dạo này ăn bún chả hoài mà điểm đứng im.

## 10 · bun-cha-mat-diem · Bún chả không có điểm
Hình: Hàng thẻ đơn chạy qua, thẻ bún chả đi qua mà cột điểm không nhích. Cột của khách 36 dừng ở 15, vạch đúng ở 18.
Cứ gọi là khách ba mươi sáu, theo đúng số trong sổ. Người này gọi mười tám đơn, đáng ra có mười tám điểm, mà mới thấy mười lăm.
Duy dò lại thì biết ngay. Giữa buổi hôm đó có thay bản mới, và bản mới quên mất món bún chả. Đọc đơn bún chả xong, nó đi qua luôn, không cộng điểm, cũng không nhắn tin cho khách.
Trong lượt mình chạy có sáu mươi khách thì năm mươi hai người bị thiếu điểm. Hóa ra dân ở đây ghiền bún chả.
Sửa phần mềm thì năm phút. Cái khó là phần điểm đã tính sai. May là đơn vẫn nằm nguyên trong sổ, chỉ cần đọc lại rồi tính lại.
Duy nói tỉnh bơ: vậy tắt ứng dụng đi, kéo dải của chính nó ngược về trước lúc hỏng, bật lên lại cho nó chạy. Lần này mình kéo dải của mình, có đụng gì tới bếp đâu.
Nghe hợp lý ghê. Mình làm thử đúng như vậy.

## 11 · tua-tai-cho · Tua lại tại chỗ
Hình: Phát lại lượt thật. Dải trượt lên, thẻ đơn chạy lại. Cột khách 36 đi từ 15, vượt vạch 18, dừng ở 29. Điện thoại khách rung liên tục.
Khách ba mươi sáu đang ngồi làm việc thì điện thoại rung. Bạn vừa được cộng một điểm. Rung nữa. Lại thêm một điểm. Mười bốn tin nhắn dồn tới một lúc.
Người ta mở ra xem điểm của mình. Hai mươi chín.
Hôm qua thì thiếu, hôm nay lại thừa. Mà thừa còn nhiều hơn thiếu.
Vì đoạn sổ được đọc lại đâu chỉ có bún chả. Còn có phở, có cơm tấm, những đơn đã cộng đàng hoàng từ bữa trước. Ứng dụng đọc lại là làm lại, thấy đơn nào thì cộng đơn đó rồi nhắn tin. Kafka đưa cho nó dòng cũ y như đưa dòng mới, không hề dặn kèm là đơn này em làm rồi nghe.
Trước khi sửa thì phần lớn khách bị thiếu điểm. Sửa xong thì có tới năm mươi tám người bị thừa.
Sổ điểm với tin nhắn ở đây là đồ giả mình dựng lên để thử, chưa có ai bị làm phiền thật. Chứ ngoài đời, tin gửi rồi là hết rút lại. Còn điểm thì bạn thử nhắn cho khách đòi lại xem họ trả lời sao.

## 12 · tinh-rieng · Tính ra chỗ khác
Hình: Hai bảng điểm cạnh nhau. Ứng dụng tên mới ghi vào bảng nháp, chuông tin nhắn gạch chéo. Hai bảng áp vào nhau, chỗ lệch sáng lên rồi được thay.
Duy tua lại không sai chỗ nào về Kafka cả. Chỉ là cho nó làm thẳng lên sổ điểm đang xài.
Làm lại lần nữa, lần này từ tốn hơn. Lấy bản đã sửa lỗi, đặt cho nó một cái tên mới, bảo nó ghi điểm ra một bảng nháp riêng. Và tắt tin nhắn trước khi bật nó lên. Chỗ này dễ quên lắm, mà quên là khách biết trước bạn.
Rồi cho nó đọc lại từ đơn đầu tiên. Bảng thật cứ để yên đó, khách vào xem vẫn thấy số cũ, chưa ai hay gì hết.
Đọc xong, hai bảng đặt cạnh nhau. Bên thật, khách ba mươi sáu có mười lăm điểm. Bên nháp là mười tám. Dò hết sáu mươi khách, ai lệch cũng chỉ vì bún chả. Lúc đó mới lấy số bên nháp thay vào.
Không ai còn sai điểm. Không một tin nhắn nào bay ra.
Bạn có thể hỏi, sao không viết cho ứng dụng tự nhớ đơn nào nó cộng rồi? Được chứ, khi đó tua lại chắc cũng không cộng đôi. Mình chưa thử, để dành cho một bài sau.

## 13 · moc-gio · Tua từ mấy giờ?
Hình: Trục thời gian. Bản cũ tắt, khoảng trống 2,8 giây đầy thẻ đơn nằm chờ, bản lỗi bắt đầu đọc. Mốc đặt ở bên phải bỏ sót, rồi dời sang bên trái.
Sổ ngắn thì đọc từ đầu cho chắc. Sổ dài thì ai cũng muốn đọc từ lúc hỏng thôi. Kafka chiều được: bạn đưa một mốc giờ, nó tìm trong từng quyển dòng đầu tiên được ghi từ giờ đó trở đi, rồi báo lại số dòng, tức là cái offset bữa trước mình kể.
Vậy mốc là mấy giờ? Duy mở nhật ký, thấy bản lỗi bắt đầu đọc sổ lúc nào thì lấy đúng lúc đó. Nghe chính xác quá còn gì.
Vẫn tính ra bảng nháp như vừa rồi. Tính xong, vẫn còn mười tám khách sai điểm.
Lạ thật. Bản lỗi đọc từ giây đó, mình cũng tua từ giây đó cơ mà.
Chuyện nằm ở lúc thay bản. Từ khi tắt bản cũ tới khi bản mới cầm được sổ có một khoảng trống, gần ba giây. Ứng dụng nghỉ chứ khách đâu có nghỉ, đơn vẫn được ghi vào sổ, nằm đó đợi. Bản lỗi vừa vào là làm luôn đám đơn này, và làm sai. Nhưng giờ ghi của chúng lại sớm hơn cái mốc Duy chọn.
Giờ mà Kafka tra là giờ ghi đơn. Ứng dụng của bạn đọc đơn ấy lúc nào thì nó không xét tới.
Duy lùi mốc về lúc tắt bản cũ, rồi trừ thêm một giây cho chắc. Lần này đúng hết. Có đọc dư mấy đơn cũng chẳng sao, vì lúc thay thì đơn nào đắp đúng chỗ đơn nấy, không cộng chồng lên.

## 14 · so-thang-truoc · Sổ còn đủ không?
Hình: Lịch 30 ngày, mỗi ngày một chồng thẻ. Ứng dụng đọc từ đầu, chỉ 7 ngày cuối sáng lên. Đèn báo vẫn xanh.
Sếp thấy tính lại dễ vậy thì khoái: thế tính điểm cho khách từ đầu tháng luôn đi em.
Khoan. Bài đầu mình có nói sổ mặc định chỉ giữ bảy ngày. Vậy nếu đòi nhiều hơn thì Kafka trả lời sao?
Mình thử với một bộ sổ có đơn rải đều ba mươi ngày. Lấy tên mới, dặn đọc từ đầu. Nó đọc rất ngoan, rồi dừng, không một lời cảnh báo. Đếm lại chỉ có đơn của bảy ngày gần nhất. Mình đổi cách hỏi, đưa hẳn cái mốc ba mươi ngày trước, thì cũng ra đúng chừng đó.
Đọc từ đầu nghĩa là từ dòng cũ nhất còn trong sổ. Phần đã dọn mất thì nó không nhắc bạn.
Nên trước khi hứa với sếp, lật dòng đầu tiên ra xem ngày. Chứ khách hỏi sao điểm đầu tháng không có, mà mình lại bảo hệ thống không báo lỗi gì, thì nghe buồn cười lắm.

## 15 · bep-thu-tu-that · Người thật vào thì sao?
Hình: Phát lại lần 1. Hòa quyển giữa, Sơn quyển cuối, Tâm quyển đầu. Khoa bước vào, cả ba trả sổ, phát lại: Khoa cầm quyển cuối, Sơn tay không.
Anh Hòa thì vẫn còn ấm ức vụ tối hôm đó. Ứng dụng tích điểm chen vào là tụi anh mất luôn một quyển. Vậy bữa nào có bếp thật vào thêm, có bị vậy không?
Quán sắp vào mùa cao điểm nên câu này đáng hỏi. Trưa thì có thêm chị Tâm, ba bếp ba quyển, vừa khít. Giờ sếp thuê thêm Khoa, phòng khi có người nghỉ. Bạn đã biết sẽ có một người ngồi không. Ai cũng nghĩ là Khoa, người vào sau cùng.
Khoa vừa bước vào, cả ba người kia phải buông sổ ra. Kafka phát lại từ đầu. Quyển cuối, anh Sơn đang làm dở dang, về tay Khoa. Còn anh Sơn đứng đó, tay không.
Có phải xui không? Mình mở bếp như vậy mười lần. Chín lần người mất sổ là người cũ, đang có việc hẳn hoi.
Cũng đừng vội nghĩ Kafka chuộng người mới. Với cách chia mặc định, nó xếp mọi người theo một cái mã, mà mã ấy sinh ngẫu nhiên mỗi lần bếp mở cửa. Ai tới trước, ai làm lâu năm, nó không nhìn tới.

## 16 · nguoi-du-phong · Tay không để làm gì?
Hình: Sơn đứng đợi. Hòa tắt đèn, Sơn nhận lại quyển cuối, Khoa chuyển sang quyển giữa. Đơn vẫn chảy đều.
Anh Sơn hỏi: vậy anh đứng đây làm gì?
Đứng đợi, và cái đợi này có ích. Anh Hòa về sớm, chưa tới một giây sau cả ba quyển đều có người cầm. Anh Sơn nhận lại quyển cuối, đúng quyển của mình hồi nãy. Khoa thì đổi sang quyển giữa anh Hòa vừa để lại. Không đơn nào sót, cũng không đơn nào nấu hai lần, vì ai nghỉ cũng nghỉ đàng hoàng.
Để ý là Khoa có nghỉ đâu mà cũng phải đổi sổ. Cứ có người vào hay ra là cả nhóm chia lại. Nên nếu ứng dụng của bạn đang nhớ gì đó trong đầu về quyển mình cầm, thì phải chuẩn bị tinh thần có lúc quyển ấy sang tay người khác.
Kafka có một kiểu nhóm mới hơn, phải tự bật lên. Mấy lần mình thử, ai đang cầm gì thì được giữ, người thứ tư vào chỉ đứng đợi.
Anh Hòa gật gù. Vậy thì tối hôm đó Kafka cũng chỉ làm việc nó vẫn làm mỗi ngày. Có người vào, nó chia sổ.

## 17 · ten-nao-la-that · Tên nào là tên thật?
Hình: Chị quản lý đưa phiếu mời, anh Phúc nhận bánh mì. Rồi một tờ cấu hình ghi "tích điểm", bên cạnh là ứng dụng vẫn đội mũ bếp.
Cuối tuần, chị quản lý mời anh Phúc quay lại, bánh mì quán đãi. Rồi chị hỏi bạn: rốt cuộc tối đó là sao, em nói cho chị hiểu coi.
Có một ứng dụng khai nhầm là người của bếp, chị ạ. Nó nhận đơn về cộng điểm, còn bếp thì không thấy đơn. Giờ nó có tên riêng rồi. Sau này tụi em có cần xem lại sổ cũ thì cũng lấy tên mới, tính ra nháp, tắt tin nhắn, chừng nào khớp mới thay. Còn dải đánh dấu của bếp thì để yên cho bếp.
Chị gật đầu. Ai muốn tự tay làm mất bữa tối của mấy chục khách thì chạy lại được, hướng dẫn mình để ở phần mô tả.
Còn một chuyện để bạn nghĩ tiếp. Giả sử sáng mai có ứng dụng khác mắc đúng lỗi này. Bạn mở file cấu hình, sửa tên nhóm, lưu lại, bật lên. Rồi bạn hỏi Kafka nhóm bếp đang có ai, và nó vẫn nằm trong đó.
File ghi một đằng, chương trình chạy một nẻo. Vậy cái tên nào mới là tên thật, và phải nhìn vào đâu mới biết? Bài sau mình kể tiếp.
