# Kéo nhầm một dải, cả quán nấu lại từ đầu? Tên nhóm và chuyện đọc lại trong Kafka

Góc mở: nối thẳng câu treo bài 03. Tay đang trên bàn phím, bạn dựng một quán giả để kéo nhầm dải của bếp cho biết. Bếp mở thì Kafka chặn, bếp đóng thì cả bếp nấu lại những món không ai gọi. Hú hồn xong mới tới ứng dụng tích điểm, nơi lỗi còn kín hơn.

## 1 · tay-tren-ban-phim · Kéo nhầm thì sao? · frozen_hands
Hình: Hai bàn tay treo trên bàn phím. Bên kia tấm kính, bếp đang đỏ lửa. Một dải đánh dấu nằm giữa quyển sổ, con trỏ chuột đứng sát bên.
Tay bạn vẫn đang để trên bàn phím, chưa dám gõ.
Chị quản lý chờ một danh sách. Trước cái hôm bếp nấu cho bàn trống, còn khách nào đã hủy mà quán vẫn nấu không? Muốn biết thì phải lật lại sổ cũ, đọc từ dòng đầu.
Khổ nỗi bếp cũng đang đọc bộ sổ đó. Bếp có một dải đánh dấu, nhớ là đã làm tới đâu. Bạn chỉ cần gõ nhầm một chỗ, kéo cái dải ấy về đầu, thì biết đâu cả quán lại lao vào nấu những món khách đã ăn từ đầu tuần.
Có người sẽ nói, thì cẩn thận là được. Nhưng bạn biết tính mình rồi. Mười một giờ đêm, mắt díu lại, màn hình nào nhìn cũng giống nhau.
Vậy thay vì ngồi sợ, mình dựng hẳn một quán giả. Cũng sổ ba quyển, cũng có bếp, chỉ là không có khách thật nào. Rồi mình cố tình kéo nhầm một lần, xem chuyện gì xảy ra.

## 2 · bep-dang-mo · Kéo lúc bếp mở · reset_refused
Hình: Hai bếp sáng đèn. Bàn tay kéo dải đánh dấu về đầu sổ, dải bật ngược lại chỗ cũ. Số tô đứng yên ở 240.
Quán giả có hai bếp, chung một tên. Mình cho vào hai trăm bốn mươi đơn, đợi hai người nấu xong hết. Khách về rồi, hai bếp vẫn mở cửa, đứng chờ đơn mới.
Giờ thì làm chuyện dại dột. Mình ra lệnh cho Kafka: dời dải đánh dấu của bếp về đầu sổ.
Kafka không chịu. Nó trả lời đại ý rằng nhóm này đang có người làm việc, không dời được. Mình nhìn sang bếp, hai người vẫn đứng đó, không ai bắc thêm cái chảo nào. Dải đánh dấu nằm yên chỗ cũ. Chạy lại lượt nữa, vẫn bị từ chối y như vậy.
Nghe tới đây chắc bạn thở ra một cái. Hóa ra có người canh cửa giúp mình rồi, lo hão cả buổi tối.
Mình cũng suýt dừng ở đó. Nhưng câu trả lời của Kafka có một chữ làm mình ngứa ngáy. Nó nói nhóm này đang có người. Thế lúc không có ai thì sao?

## 3 · bep-dong-cua · Kéo lúc bếp tắt · reset_accepted
Hình: Đèn bếp tắt, dải trượt về đầu cả ba quyển. Đèn sáng lại, tô phở nối nhau ra những bàn trống, bộ đếm chạy lên 240 lần nữa.
Quán nào mà chẳng có lúc đóng cửa. Hết giờ thì tắt bếp. Nâng cấp phần mềm cũng phải tắt bếp vài phút. Mà người ta lại hay dọn dẹp, sửa sang đúng vào những lúc như vậy.
Mình tắt cả hai bếp, rồi ra lại đúng cái lệnh hồi nãy, không khác một chữ.
Lần này Kafka nhận. Nó làm luôn, chẳng hỏi mình có chắc không.
Mình cho mở cửa lại. Hai người bếp tới, bật đèn, mở sổ ra. Dải đánh dấu nằm ngay đầu quyển. Với họ thì rõ ràng là chưa có món nào được nấu. Thế là đỏ lửa.
Bánh mì, phở, bún chả, cứ thế bưng ra. Hai trăm bốn mươi món, nấu lại đủ, không sót món nào. Mà ngoài kia không có một khách nào gọi.
Vậy câu trả lời cho nỗi sợ của bạn là có. Kéo nhầm dải của bếp đúng lúc bếp đóng cửa, thì sáng ra quán nấu lại thật, từ dòng đầu tiên còn trong sổ. Và người bếp không có cách nào biết là mình đang làm chuyện vô ích.
Bạn rụt tay khỏi bàn phím. Thế thì đọc lại sổ cũ bằng cách nào?

## 4 · xung-ten-moi · Xưng một tên mới · new_name
Hình: Ba bếp nấu đơn tối, dải của bếp chạy đều. Một dải màu khác xuất hiện ở đầu sổ, lướt qua 3.000 dòng cũ rồi bắt kịp dòng mới.
Cách làm lại nhẹ nhàng hơn bạn tưởng. Đừng đụng tới dải của bếp nữa, bạn đi lấy một dải mới.
Dải đánh dấu đi theo tên. Bếp xưng tên bếp thì có dải của bếp. Ứng dụng của bạn xưng một cái tên chưa ai dùng, rồi dặn thêm là đọc từ đầu, thì nó có dải riêng nằm ở đầu sổ. Hai bên đọc chung sổ mà không chung dấu.
Mình vẫn muốn thử cho chắc, và thử đúng lúc bếp đang bận. Sổ có sẵn ba nghìn đơn cũ. Buổi tối, bốn trăm tám mươi đơn nữa đổ vào, ba bếp đang nấu, thì bạn bật ứng dụng lên.
Nó lật hết ba nghìn đơn cũ, đuổi kịp bếp, rồi đọc luôn những đơn vừa tới. Không thiếu đơn nào.
Còn bếp thì không hay biết gì. Không ai nấu trùng, không ai phải ngừng tay. Khách chờ lâu nhất vẫn chưa tới ba phần mười giây, bằng với buổi tối không có ai ngồi lật sổ.
Vài nghìn đơn thì êm vậy, chứ lật hàng trăm triệu dòng thì máy chủ Kafka cũng phải thở, cái đó mình chưa thử.
Sáng ra, chị quản lý có danh sách trong tay. Và chị đem nó cho sếp xem.

## 5 · tinh-tu-dau-thang · Sổ còn tới đâu? · seven_days
Hình: Sếp cầm danh sách, một ngôi sao điểm thưởng sáng lên. Cuốn lịch ba mươi ô, chỉ bảy ô cuối còn chữ.
Sếp đọc xong thì xót. Khách hủy rồi mà mình vẫn tính tiền món, thôi, tặng mỗi người ít điểm đền bù.
Ngồi thêm một lúc, sếp lại nghĩ xa hơn. Tích điểm hay đấy chứ. Hay là làm cho tất cả khách đi em, mỗi đơn một điểm, tính luôn cả đơn từ đầu tháng cho người ta vui.
Bạn suýt gật đầu. Mà lần trước gật bừa rồi, nên lần này bạn thử trước.
Mình làm một cuốn sổ có đơn rải đều ba mươi ngày, rồi để Kafka dọn theo mặc định, tức là giữ bảy ngày. Sau đó cho một tên mới toanh vào đọc từ đầu. Nó đọc ngon lành, và chỉ thấy những đơn của bảy ngày gần nhất.
Chuyện sổ chỉ giữ bảy ngày thì bạn biết rồi. Cái đáng ngại là không ai kêu tiếng nào. Bạn dặn nó đọc từ ba mươi ngày trước, nó lẳng lặng bắt đầu ở chỗ còn chữ, rồi báo là đã xong.
Bạn nói lại với sếp: em tính được cho khách từ tuần này thôi, đơn cũ hơn thì sổ không còn. Sếp hơi tiếc, nhưng đồng ý. Tối nay chạy luôn nhé?

## 6 · chep-cau-hinh · Tối đó, thiếu món · missing_food
Hình: Một tờ cấu hình của bếp được chép sang ứng dụng tích điểm, dòng tên nhóm đi theo. Tối: cô khách ngồi trước bàn trống, bàn bên đã có đồ ăn.
Tối nay thì gấp quá. Bạn nhờ một cậu trong nhóm làm phụ. Ứng dụng tích điểm cũng đọc bộ sổ đó, cũng nối tới Kafka đó, nên cậu ấy chép nguyên file cấu hình của bếp sang, sửa vài chỗ rồi bật lên.
Ứng dụng chạy ngay. Không dòng lỗi nào. Điểm bắt đầu nhảy lên. Cậu nhắn cho bạn một câu, xong rồi anh ơi, rồi đi ăn tối.
Trong quán, một cô gọi ổ bánh mì, đơn số hai trăm bốn mươi bảy. Bánh mì thì nhanh thôi, cô chẳng để ý. Mấy phút sau, người bàn bên gọi sau cô, là đơn hai trăm bốn mươi tám, đã có đồ ăn trên bàn.
Cô chờ thêm. Rồi cô giơ tay hỏi. Nhân viên chạy vào bếp, bếp lắc đầu: đơn nào tới tay thì anh làm hết rồi, làm gì có đơn đó.
Cách đó vài bàn, một người gọi bún chả cũng đang nhìn đồng hồ. Rồi một người gọi cơm tấm.
Chị quản lý gọi bạn: em ơi, bếp rảnh tay mà khách thì đói, là sao?

## 7 · sau-muoi-hai-don · 62 đơn đi đâu? · stolen
Hình: Phát lại lượt chạy thật. Lưới 240 đơn tối sáng dần, còn 62 ô tối. Soi vào ô 247: dấu đã đọc có màu của tích điểm.
Mình dựng lại đúng buổi tối đó, rồi đếm. Hai trăm bốn mươi đơn, bếp nấu một trăm bảy mươi tám. Còn sáu mươi hai đơn, bếp chưa từng thấy mặt.
Phản xạ đầu tiên là nghi sổ ghi thiếu. Bạn lật ra, đơn bánh mì của cô khách nằm ngay ngắn trong đó.
Thế thì chắc bếp đọc sót. Bạn dò tới chỗ ấy, và thấy lạ hơn nữa. Dải đánh dấu của bếp đã đi qua dòng bánh mì. Theo sổ sách, đơn này có người nhận rồi, và đã làm xong.
Mà đúng là có người nhận. Bạn mở ứng dụng tích điểm ra xem. Nó có đúng sáu mươi hai đơn, không hơn không kém. Đơn bánh mì của cô khách nằm ở đầu danh sách, kèm theo một điểm thưởng.
Cô ấy được cộng điểm cho ổ bánh mì mà cô không được ăn.
Bếp với tích điểm, không có đơn nào mà cả hai cùng nhận. Cứ đơn nào vào tay bên này thì bên kia không thấy. Ai đã chia đơn cho hai bên như vậy?

## 8 · nguoi-cung-doi · Kafka tưởng cùng đội · same_name
Hình: Người giữ sổ nhìn ba thẻ tên giống hệt nhau, phát mỗi người một quyển. Người cầm quyển thứ ba đội mũ tích điểm, không có chảo.
Bạn mở hai file cấu hình đặt cạnh nhau, và thấy nó ở ngay dòng tên nhóm, chỗ Kafka gọi là consumer group. Hai file ghi cùng một tên. Cậu kia chép cả dòng đó sang.
Thử đứng ở phía Kafka mà nhìn. Đang có hai người bếp chung một tên, một người ôm hai quyển, người kia một quyển. Bỗng có người thứ ba bước vào, xưng đúng tên của đội bếp.
Kafka đâu có thấy người này không mang chảo. Nó không biết ai nấu ăn, ai cộng điểm. Nó chỉ nhìn cái tên, và nghĩ: à, đội này vừa thuê thêm người. Thế là nó thu sổ lại, chia đều, mỗi người một quyển.
Từ giây phút đó, khách nào có đơn rơi vào quyển của người thứ ba thì coi như xui. Mình chạy thêm lượt nữa, lần đó mất tám mươi mốt đơn, vì trúng một quyển dày hơn.
Vì sao không ai báo lỗi? Vì với Kafka chẳng có gì sai để mà báo. Nó đang giúp đội bếp làm nhanh hơn, và nó làm rất đúng việc của mình.
Biết thủ phạm rồi thì tắt nó đi là xong, phải không?

## 9 · tat-di-van-mat · Tắt rồi, đơn vẫn mất · not_coming_back
Hình: Tích điểm tắt, ba quyển về lại hai bếp, đơn khuya sáng đủ. 62 ô vẫn tối, nằm phía trên dải đánh dấu.
Bạn tắt ứng dụng tích điểm. Kafka thu sổ, chia lại cho hai bếp. Khách khuya gọi thêm ba mươi đơn, bếp nấu đủ cả ba mươi.
Vậy là ổn. Bạn ngồi chờ bếp quay lại làm nốt sáu mươi hai đơn kia.
Mình đợi thêm chừng mười lăm giây, bếp vẫn không quay lại. Nghĩ ra thì cũng phải. Hai bên chung tên, tức là chung luôn dải đánh dấu. Lúc tích điểm đọc xong đơn bánh mì, nó dời dải qua khỏi dòng đó. Bếp cầm lại quyển sổ, nhìn dải, thấy phía trên đã xong hết, nên làm tiếp từ dưới.
Dòng chữ thì vẫn còn trong sổ. Chỉ là cả đội bếp không ai có lý do gì để lật ngược lên.
Tối đó chị quản lý phải đi từng bàn xin lỗi. Còn cô gọi bánh mì thì đã về từ lâu.
Bạn chưa kịp hoàn hồn thì sếp nhắn: ủa em, sao khách ăn buổi trưa không ai có điểm hết vậy?

## 10 · hong-ca-hai · Bên kia cũng hỏng · both_broken
Hình: Bảng điểm: đơn trưa trống trơn. Dòng tên nhóm được xóa, viết tên mới. Dải mới hiện ở đầu sổ, bảng điểm đầy lên tới 510.
Thì ra bên tích điểm cũng chẳng khá hơn. Cả ngày có năm trăm mười đơn, nó chỉ biết có sáu mươi hai. Riêng buổi trưa, nó không thấy lấy một đơn.
Cậu làm phụ cãi: em có dặn nó đọc từ đầu mà.
Cậu nói thật, trong file có ghi hẳn hoi. Nhưng lời dặn đó chỉ dành cho một cái tên chưa có dải. Còn tên này là của bếp, dải đã nằm sẵn ở cuối buổi trưa. Kafka thấy có dải thì cứ theo dải mà đọc tiếp, lời dặn kia không ai ngó tới.
Bạn sửa đúng một chỗ, là cái tên. Đặt cho nó một tên riêng, nói lên việc nó làm. Bật lại, nó đọc từ đầu sổ, đủ năm trăm mười đơn, và thôi không giành sổ với bếp nữa.
Từ hôm đó quán có một luật nhỏ: khác việc thì khác tên. Chép file của ai thì chép, riêng dòng tên phải tự tay gõ lại.
Tích điểm chạy êm được một thời gian. Cho tới bữa có người khách quen rất kỹ tính, tự ngồi đếm điểm của mình.

## 11 · khach-dem-diem · Thiếu ba điểm · missing_points
Hình: Khách số 36 cầm điện thoại, 15 điểm, bên cạnh là 18 tờ hóa đơn. Ba tờ bún chả sáng lên.
Khách này mang số ba mươi sáu, mình gọi là anh Tâm cho dễ nhớ. Anh Tâm ăn ở quán mười tám bữa, giữ đủ hóa đơn. Mở điện thoại ra thì chỉ có mười lăm điểm.
Ba điểm thì đáng gì đâu. Nhưng anh hỏi một câu mà bạn không trả lời ngay được: vậy em tính điểm kiểu gì?
Bạn rải mấy tờ hóa đơn ra bàn. Phở có điểm, cơm tấm có điểm. Ba tờ không có điểm đều là bún chả.
Hóa ra hôm nọ có người thay bản mới cho ứng dụng. Bản này đọc đủ đơn, không sót dòng nào, chỉ quên mất rằng bún chả cũng là một món. Gặp bún chả thì nó bỏ qua, dời dải đi tiếp, không kêu ca gì.
Mình dựng lại chuyện này với sáu mươi khách, cũng là khách giả thôi. Năm mươi hai người bị thiếu điểm. Chỉ thoát mấy người không gọi bún chả từ lúc đổi bản.
Sửa bản lỗi thì dễ, thêm bún chả vào là được. Còn những điểm đã mất thì phải tính lại. May mà sổ vẫn còn.

## 12 · tua-tai-cho · Tua lại cho nhanh · rewind_in_place
Hình: Dải của tích điểm bị kéo lùi. Điện thoại anh Tâm rung liên tục, cột điểm leo từ 15 qua vạch 18, dừng ở 29.
Lần này bạn thấy tự tin. Tích điểm có tên riêng, dải riêng, kéo dải của nó thì có đụng gì tới bếp đâu. Vậy cứ kéo lùi về trước lúc thay bản lỗi, cho nó đọc lại đoạn đó, tự khắc bún chả sẽ được cộng.
Bạn ra lệnh, Kafka từ chối. À quên, nó đang chạy. Bạn đã biết mẹo này rồi: tắt ứng dụng, kéo dải, bật lại bằng bản đã sửa.
Mọi thứ chạy trơn tru. Bạn đứng dậy đi pha ly cà phê.
Ở nhà, điện thoại anh Tâm rung. Bạn được cộng một điểm. Anh mỉm cười, vậy là quán có sửa cho mình. Rồi máy rung nữa, rung hoài. Anh đang ăn cơm với gia đình, cả nhà quay sang nhìn.
Tổng cộng mười bốn tin nhắn. Anh mở điểm ra xem. Từ mười lăm, giờ thành hai mươi chín.
Anh gọi cho quán, lần này giọng hoang mang hơn là giận: em ơi, rốt cuộc là anh có bao nhiêu điểm?

## 13 · doc-lai-la-lam-lai · Đọc lại là làm lại · replay_repeats
Hình: Sáu mươi ô khách. Trước khi tua: 52 ô thiếu điểm. Sau khi tua: 58 ô thừa điểm. Một dòng phở được đọc hai lần, hai con dấu.
Bạn đếm lại cả quán. Trước khi sửa, năm mươi hai khách bị thiếu điểm. Sửa xong, năm mươi tám khách bị thừa.
Tức là bạn vừa sửa cho nó tệ hơn.
Lúc kéo dải, bạn chỉ nghĩ tới bún chả. Nhưng dải đã lùi lại thì ứng dụng đọc hết, cả phở, cả cơm tấm, cả những đơn đã cộng đàng hoàng từ lần trước. Nó gặp đơn nào thì cộng đơn đó, cộng xong thì nhắn tin. Vẫn là việc nó làm hằng ngày.
Mình hay nói tua lại, nghe như tua một đoạn phim, xem lần hai thì chuyện trong phim vẫn vậy. Còn ở đây, mỗi dòng đọc lên là một việc được làm thật. Bếp đọc lại thì nấu lại. Tích điểm đọc lại thì cộng lại, nhắn lại.
Kafka không cản, vì nó đâu biết. Nó chỉ giữ dòng chữ và cái dải đánh dấu. Tô phở nào đã bưng, điểm nào đã cộng, chuyện đó nằm ngoài cuốn sổ.
Có những ứng dụng tự nhớ mã đơn đã cộng rồi để khỏi cộng đôi, mình để dành cho một bài sau. Còn với cái đang có trong tay thì làm sao cho anh Tâm về đúng mười tám?

## 14 · tinh-rieng · Tính nháp trước · side_ledger
Hình: Bảng điểm thật có khóa. Bên cạnh là bảng nháp, chuông tin nhắn gạch chéo. Hai bảng đối chiếu, cột của khách 36 dừng đúng vạch 18.
Mình quay lại lúc chưa tua, và làm theo cách khác.
Gặp chuyện này, người làm kế toán không cầm bút sửa thẳng vào sổ cái. Họ lấy tờ giấy khác, tính lại ở đó, dò cho khớp rồi mới chép vào.
Ứng dụng cũng vậy. Bạn bật bản đã sửa dưới một tên mới, để bản đang chạy khỏi bị đụng tới. Điểm nó tính ra thì ghi vào một bảng nháp. Và trước khi bấm chạy, bạn tắt phần nhắn tin.
Nó đọc lại ba trăm tám mươi lăm đơn, từ ngay trước lúc bản lỗi được thay vào. Không điện thoại nào rung cả.
Đọc xong, bạn ngồi dò. Đơn nào có trong bảng nháp thì lấy theo bảng nháp, còn lại giữ nguyên. Anh Tâm mười tám điểm. Cả sáu mươi khách, không ai thiếu, cũng không ai thừa.
Lúc đó bạn mới thay vào bảng thật. Việc thay này bạn tự làm, Kafka không làm hộ đâu. Bù lại, lỡ tính nháp sai thì xóa đi tính lại, khách không hề hay biết.
Có điều, mình vừa nói lướt qua một chỗ. Ngay trước lúc thay bản lỗi, là trước bao nhiêu?

## 15 · chon-moc · Lùi về lúc nào? · which_moment
Hình: Trục giờ. Bản cũ tắt, khoảng trống 2,8 giây có 70 thẻ đơn rơi vào hàng chờ, bản lỗi bật. Mốc muộn cắt sau 70 thẻ, mốc sớm cắt trước chúng.
Kafka cho mình hỏi theo giờ. Bạn đưa một mốc giờ, nó chỉ ra trong từng quyển, dòng đầu tiên ghi từ giờ đó trở đi. Số dòng ấy, tức là offset, mỗi quyển mỗi khác, nên hỏi theo giờ tiện hơn nhiều.
Vậy đưa mốc nào? Bản lỗi bắt đầu đọc lúc nào thì mình lấy đúng lúc đó, nghe quá hợp lý.
Mình thử, và tính ra còn mười tám khách vẫn sai điểm.
Bạn nhìn lại lúc thay bản. Tắt bản cũ, bật bản mới, cho tới khi bản mới cầm được sổ thì mất gần ba giây. Trong ba giây đó khách đâu có ngừng gọi món. Bảy mươi đơn nằm chờ, rồi vào hết tay bản lỗi.
Giờ trên mỗi dòng là giờ khách đặt, đâu phải giờ có người đọc. Bảy mươi đơn ấy được ghi trước khi bản lỗi mở sổ, nên lấy mốc kia thì bỏ sót cả đám, trong đó có bún chả.
Mốc đúng phải là lúc tắt bản cũ, và mình còn lùi thêm một giây cho chắc. Lùi dư thì chỉ đọc thừa vài đơn, đằng nào cũng là tính nháp. Đọc luôn từ đầu sổ cũng ra đúng, chỉ lâu hơn.
Anh Tâm nhận đủ điểm. Bạn vừa ngả lưng ra ghế thì chị Mai ở dưới bếp gọi lên.

## 16 · chi-mai-tay-khong · Người cũ mất quyển · handover
Hình: Phát lại lần 1. Hùng, Mai, Tú mỗi người một quyển màu. Khoa bước vào, quyển của Mai sang tay Khoa. Hùng về, Mai cầm lại quyển cũ, Khoa sang quyển của Hùng.
Chị Mai hỏi nhỏ: em ơi, chị bị cho nghỉ hả?
Chuyện là quán có ba bếp, anh Hùng, chị Mai với anh Tú, mỗi người một quyển. Hôm nay sếp cho cậu Khoa vào ngồi dự phòng. Ba quyển, bốn người, thế nào cũng có người tay không, và ai cũng nghĩ là Khoa.
Vậy mà Khoa vừa xưng tên vào đội, quyển của chị Mai sang tay cậu ấy. Chị đang làm ngon lành thì thành người ngồi chơi.
Mình thử như thế mười lần, chín lần người tay không là một người cũ. Cứ có ai vào hay ra là Kafka thu hết sổ về rồi phát lại cả đội. Cách phát mặc định không nhìn xem ai tới trước. Nó xếp theo một cái mã, mà mã đó sinh ngẫu nhiên mỗi lần bếp bật lên.
Lát sau anh Hùng xin về sớm. Chưa tới một giây sau, chị Mai cầm lại đúng quyển hồi nãy, còn Khoa thì chuyển sang quyển của anh Hùng. Không món nào bị sót hay nấu hai lần, vì mọi người đều vào ra đàng hoàng.
Kafka có một kiểu nhóm mới hơn, phải tự bật, trong mấy lần mình thử thì người đang làm được giữ nguyên chỗ. Còn với kiểu mặc định, đừng đinh ninh rằng máy này sẽ giữ quyển này mãi.

## 17 · ten-nao-la-that · Tên nào là thật? · real_name
Hình: Chị quản lý và bạn ngồi cạnh nhau. Một tờ cấu hình ghi "tích điểm". Bên kia, ứng dụng bước vào bếp, thẻ trên ngực vẫn ghi "bếp".
Cuối tuần, chị quản lý ngồi xuống cạnh bạn, hỏi: thế sau này chị muốn xem lại sổ cũ thì có phải sợ như hôm đó nữa không?
Không chị ạ. Chị cứ để em lấy một cái tên mới mà đọc, đọc bao nhiêu lần bếp cũng không biết. Chỉ đừng ai mượn tên của bếp, và đừng ai kéo dải của bếp, nhất là lúc bếp tắt đèn. Còn ứng dụng nào đọc xong mà có nhắn tin, có cộng điểm, thì chị nhắc em tính nháp trước đã.
Chị gật gù, rồi chỉ vào màn hình: cái tên thì em ghi ở đâu?
Trong file cấu hình, chị. Bạn nói chắc như đinh đóng cột.
Nhưng thử tưởng tượng một tối khác. Bạn đã sửa tên trong file, lưu lại, bật ứng dụng lên. Vậy mà dưới bếp lại có khách ngồi chờ món không ra. Bạn mở file, tên đúng rồi. Bạn hỏi Kafka, nó bảo người vừa vào vẫn xưng tên của bếp.
Bạn nào muốn tự tay kéo nhầm dải trong một quán giả thì hướng dẫn mình để ở phần mô tả. Còn chuyện này để bài sau mình kể: file ghi một đằng, chương trình chạy một nẻo, vậy cái tên nào mới là tên thật, và phải nhìn vào đâu để biết?
