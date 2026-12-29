# Máy báo "đã nhận", sao quán không có đơn? Cấu hình Kafka nào đang thật sự chạy

Góc mở: trưa Chủ nhật, chú Thịnh dẫn cả họ tới mừng thọ mẹ, quán không hề có đơn, còn điện thoại chú ghi rõ "đã nhận". Hôm thứ Ba chú từng thấy báo lỗi, và lỗi đó vừa được "sửa". Kể ngược lại từ cái tên của anh đồng nghiệp, qua chuyện Khoa đứng khoanh tay, rồi về lại bữa tiệc.

## 1 · ca-ho-toi-quan · Cả họ tới rồi · family_arrives
Hình: Trưa Chủ nhật, một đoàn người đứng trước quán, bà cụ đi đầu. Trong quán không bàn nào kê sẵn. Điện thoại chú Thịnh sáng dấu xanh "Đã nhận".
Mười một giờ trưa Chủ nhật, chú Thịnh dẫn cả họ tới quán. Hơn hai chục người, con nít chạy trước, người lớn xách bánh kem theo sau. Đi giữa là mẹ chú, bà cụ vừa tròn tám mươi, bữa nay mặc áo dài.
Chú bước vào, nhìn quanh. Quán vẫn như mọi ngày, chẳng có bàn nào kê sẵn.
Chị quản lý chạy ra, lật danh sách tiệc trong ngày, lật tới lật lui. Chú ơi, bữa nay quán đâu có nhận tiệc nào.
Chú Thịnh không cãi. Chú rút điện thoại ra, chìa cho chị xem. Đặt từ thứ Ba, dấu xanh, hai chữ rõ ràng: đã nhận. Kèm theo là tấm ảnh chụp sơ đồ bàn chú vẽ tay. Bà ngồi chỗ này cho khuất gió, mấy đứa nhỏ ngồi đây cho xa bếp.
Bà cụ đứng sau lưng, hỏi nhỏ: hay là mình tới lộn quán hả con?

## 2 · loi-da-sua · Lỗi này sửa rồi mà · already_fixed
Hình: Bếp đỏ lửa vội, bàn ghế được kéo lại gần nhau. Bạn nhìn điện thoại của chú. Lịch lật ngược từ Chủ nhật, qua thứ Ba, về thứ Sáu tuần trước.
Quán xoay như chong chóng. Chị quản lý kê bàn, anh Sơn với Khoa gom hết đồ trong tủ ra nấu. Còn bạn, người viết phần mềm, đứng nhìn cái điện thoại mà nóng ran cả mặt.
Vì bạn biết cái đơn này. Hôm thứ Ba, chú Thịnh đặt tiệc thì máy báo lỗi. Chú gọi cho bạn, bạn sửa ngay trong buổi chiều, rồi chính bạn nói với chú: xong rồi đó, chú gửi lại đi.
Chú gửi lại, và máy báo đã nhận.
Nếu hôm đó bạn đừng sửa gì hết, chú thấy báo lỗi, chắc chú đã ghé quán đặt miệng. Bạn sửa xong thì chú yên tâm ở nhà.
Bạn sửa cái gì mà ra nông nỗi này? Thật ra bạn chỉ đổi có một con số trong file cấu hình. Mà chuyện con số ghi trong file, tuần đó bạn đã vấp tới hai lần rồi. Lần đầu là sáng thứ Sáu tuần trước, với cái file của anh đồng nghiệp.

## 3 · ten-trong-file · Tên trong file · name_in_file
Hình: Tờ cấu hình ghi "tích điểm". Ứng dụng bước ra vẫn đeo bảng tên "bếp". Phát lại lượt chạy thật: 120 thẻ đơn, bếp sáng 45 ô, 75 ô rơi sang tay ứng dụng.
Anh cũng có một ứng dụng chép từ bếp. Nghe chuyện của bạn xong, anh lật đật mở file, đổi tên nhóm, lưu, bật lên. File ghi tên mới rành rành.
Lát sau bếp than thiếu đơn.
Mình dựng lại chuyện này cho chạy thật, mượn ứng dụng tích điểm đóng vai ứng dụng của anh. File ghi tên nhóm là tích điểm. Bếp thì đang có một người, cầm hết sổ. Rồi khách gọi một trăm hai mươi đơn.
Bếp chỉ thấy bốn mươi lăm. Bảy mươi lăm đơn còn lại chạy hết qua ứng dụng tích điểm. Bữa khác thì con số sẽ khác, tùy đơn rơi vào quyển nào, nhưng kiểu mất thì vẫn vậy.
Anh đồng nghiệp chỉ vào màn hình: em coi nè, anh ghi tích điểm đàng hoàng mà.
Anh ghi đúng thật. Không sai một chữ nào, và cũng không có dòng cảnh báo nào hết. Có điều anh đang nhìn vào tờ giấy, chưa nhìn vào cái đang chạy.

## 4 · hoi-hai-ben · Hỏi hai bên · ask_both
Hình: Ứng dụng khai lúc khởi động: tên nhóm "bếp". Kafka mở danh sách nhóm: "bếp" có hai người, mỗi người một quyển; "tích điểm" trống.
Muốn biết tên thật thì có hai chỗ để hỏi.
Chỗ đầu tiên là chính ứng dụng. Lúc khởi động, phần nối với Kafka in ra một danh sách dài những giá trị nó sẽ dùng. Danh sách này nó tự khai, không phải ai viết cho nó. Dò tới dòng tên nhóm thì thấy: bếp.
Chỗ thứ hai là Kafka. Hỏi nhóm bếp đang có ai, nó trả lời hai người, mỗi người cầm một quyển. Hỏi tiếp nhóm tích điểm có ai, nó bảo chẳng có ai.
Hai bên nói khớp nhau, chỉ có cái file là nói khác.
Vậy chữ bếp chui ra từ đâu? Từ trong code. Ngay chỗ nhận đơn có một cái nhãn, kiểu như đặt tên cho dễ gọi, và nó cũng được chép từ bếp qua. Ứng dụng này viết bằng Spring. Nếu không ai dặn gì, Spring lấy luôn cái nhãn đó làm tên nhóm, và nó thắng cái tên ghi trong file.
Dặn thêm một câu, rằng nhãn chỉ là nhãn thôi, thì ứng dụng xưng đúng tên tích điểm. Bếp lại thấy đủ một trăm hai mươi đơn, bên tích điểm cũng đủ.
Anh đồng nghiệp thở ra: vậy file để làm gì ta?
File là điều mình mong. Còn chuyện gì đang xảy ra thì phải hỏi cái đang chạy. Câu này bạn gật đầu cái rụp, và hôm sau quên mất.

## 5 · khoa-khoanh-tay · Khoa đứng khoanh tay · idle_helper
Hình: Phát lại lượt chạy thật. Chồng 400 thẻ nằm gọn trong tay anh Sơn. Khoa đứng cạnh, đồng hồ chạy tới 18,5 giây. Bộ đếm món: 400 và 0.
Hôm sau là thứ Bảy, quán ứ đơn từ sớm. Anh Sơn nấu không ngơi tay, sếp gọi Khoa vào phụ. Khoa mang tạp dề, đứng cạnh, sẵn sàng. Rồi cứ đứng như vậy.
Lúc Khoa được giao sổ thì trong đó hết sạch đơn. Cậu chẳng nấu được món nào, tan ca còn áy náy hỏi: em có làm gì sai không anh?
Mình dựng lại cảnh đó: bốn trăm đơn dồn sẵn, hai quyển sổ. Bếp chính vào trước hai giây, bếp phụ vào sau. Bếp phụ đứng chờ mười tám giây rưỡi. Bếp chính nấu hết bốn trăm đơn, bếp phụ chẳng có đơn nào.
Muốn giao sổ cho Khoa thì phải chia lại, mà trước khi chia lại, anh Sơn phải làm cho xong mẻ đang ôm trong tay đã. Mẻ ấy to cỡ nào? To bằng cả buổi sáng.
Mỗi lần lật sổ, bếp được ôm về tối đa mấy đơn, cái đó có một con số. Không ai ghi thì Kafka dùng số có sẵn của nó, gọi là mặc định, ở đây là năm trăm. Sổ có bốn trăm đơn, anh Sơn vơ một phát là hết.
Vậy thì cho anh ôm ít lại, chắc Khoa sẽ có việc.

## 6 · sai-tang · Ghi mười, chạy năm trăm · wrong_floor
Hình: Tủ nhiều ngăn. Tờ giấy ghi 10 được bỏ vào ngăn bên cạnh ngăn đúng. Khoa vẫn đứng, đồng hồ vẫn 18,5 giây. Danh sách tự khai hiện số 500.
Con số đó tên là max poll records. Bạn mở file cấu hình của bếp, ghi vào số mười, rồi cho chạy thử trên máy của bạn trước, với một anh Sơn giả và một cậu Khoa giả. Đèn xanh hết.
Khoa giả vẫn đứng đủ mười tám giây rưỡi.
Bạn mở file ra coi. Số mười vẫn nằm đó. Tới đây thì bạn sực nhớ câu hôm qua, bèn đi hỏi cái đang chạy. Bếp khai: mỗi lần ôm tối đa năm trăm.
Tức là số mười của bạn chưa tới tai ai hết. File cấu hình của Spring có nhiều ngăn. Bạn bỏ con số vào ngăn dành cho chỗ nhận đơn, trong khi nó phải nằm ở ngăn của người đọc sổ, ngay bên cạnh. Nghe cái tên thì ngăn nào cũng hợp lý.
Mà có ai nhắc bạn đâu. Mình lục hết những gì ứng dụng ghi ra, không có lấy một câu nào nói rằng số này đặt nhầm chỗ.
Mình thử thêm một kiểu sai nữa: đúng ngăn, nhưng gõ sót chữ s cuối cùng. Khoa vẫn đứng y vậy. Lần này có một câu nhắc, nói cấu hình này đưa vào mà chưa ai dùng, nhưng nó nằm lẫn giữa bao nhiêu dòng bình thường khác, chẳng tô vàng tô đỏ gì.
Ứng dụng chạy lên được, chưa có nghĩa là nó đã nghe lời bạn.

## 7 · mot-giay · Còn hơn một giây · one_second
Hình: Tờ giấy 10 sang đúng ngăn. Anh Sơn ôm mẻ 10 thẻ, quay lại, Khoa nhận một quyển. Đồng hồ dừng 1,1 giây. Bộ đếm món: 181 và 219.
Bạn dời số mười qua đúng ngăn. Mọi thứ khác giữ nguyên, vẫn bốn trăm đơn, vẫn hai người đó.
Khoa chờ hơn một giây là có sổ trong tay. Buổi ấy bếp chính nấu một trăm tám mươi mốt đơn, bếp phụ nấu hai trăm mười chín. Người vào sau còn nấu nhiều hơn người vào trước. Cả quán xong việc sớm hơn chừng sáu giây.
Bài trước mình có kể, người bếp mới vào có khi phải đợi khá lâu mới được giao sổ. Một lý do là vậy đó: người cũ còn đang ôm mẻ dở.
Nhưng bạn khoan về sửa số này thành mười. Ở đây đơn dồn sẵn bốn trăm cái, nên mẻ to mới hại rõ như vậy. Đơn tới lai rai thì khác, và mẻ nhỏ tốn thêm bao nhiêu công lật sổ thì mình chưa đo.
Chạy thử thấy ngon rồi, bạn đem đúng cái file đó ra quán. Khoa thật cột lại tạp dề, lần này tự tin hơn hẳn.

## 8 · to-giay-de-len · Tờ giấy dán đè · top_note
Hình: Khoa lại đứng, 18,5 giây. Một xấp giấy dán chồng: tờ file ghi 10 nằm dưới, tờ "biến môi trường" ghi 500 dán đè lên trên. Tờ trên bóc ra, số 10 lộ ra.
Và cậu lại đứng, mười tám giây rưỡi, không sai một nhịp. Khoa nhìn bạn. Bạn nhìn Khoa.
Cũng file đó, đúng ngăn, đúng chữ. Bạn hỏi bếp: đang ôm tối đa bao nhiêu? Năm trăm.
Lần này bạn hỏi thêm: số đó ở đâu ra? Spring Boot trả lời được câu này. Nó kể ra hai nơi. Nơi đứng trước là biến môi trường, ghi năm trăm. Nơi đứng sau là file của bạn, ghi mười.
Biến môi trường là mấy giá trị đặt sẵn trên cái máy chạy ứng dụng, nằm ngoài file. Hồi nào đó có người đặt số năm trăm trên máy ở quán, rồi quên. Nó cứ nằm đó, không ai mở file mà thấy được.
Bạn cứ hình dung một xấp giấy ghi chú dán chồng lên nhau, ứng dụng chỉ đọc tờ trên cùng. File của bạn nằm dưới. Tờ dán đè lên nó là biến môi trường. Còn ghi thẳng trong code, ngay chỗ nhận đơn, thì tờ đó nằm trên hết. Mình thử cho file với biến môi trường cùng ghi năm trăm, riêng chỗ nhận đơn ghi mười, thì số mười thắng.
Bạn bóc tờ giấy cũ trên máy ở quán đi. Khoa có việc làm. Nhưng tuần đó chưa hết chuyện.

## 9 · dia-chi · Đúng cửa, sai đường · wrong_address
Hình: Ứng dụng gõ cửa Kafka, cửa mở, Kafka đưa tờ giấy "gặp tôi ở nhà bạn". Ứng dụng quay về nhà mình, căn phòng trống. Bốn điện thoại xanh, sổ 0 dòng.
Thứ Hai, bạn đem ứng dụng đặt món vào chạy thử trong một cái hộp riêng, dân trong nghề gọi là container, rồi gửi bốn đơn. Bốn lần đều báo đã nhận. Mở sổ ra thì trắng trơn.
Địa chỉ Kafka trong file là địa chỉ có thật, gọi vào có người bắt máy. Nhưng nó giống số tổng đài. Tổng đài nghe xong thì đọc cho bạn một địa chỉ khác, dặn từ giờ cứ tới đó mà gặp. Địa chỉ nó đọc lại là: ngay tại nhà bạn. Ứng dụng quay về tìm trong chính cái hộp của nó, dĩ nhiên không thấy ai. Mình dặn trước là chỉ tìm mười giây thôi, hết mười giây nó mới báo lỗi.
Đổi sang đúng cửa dành cho nó thì đủ bốn đơn.
Bạn mừng quá, nên bỏ qua một chi tiết. Sổ trắng trơn, vậy mà bốn khách thử đều thấy đã nhận. Phải chi hôm đó bạn dừng lại ở hai chữ này thêm một phút.

## 10 · may-che-tiec · Máy chê tiệc của chú · party_refused
Hình: Lưới 20 điện thoại, 17 xanh, ba ô 5, 11, 17 đỏ. Phong bì có ảnh sơ đồ kẹt ở khe cửa của ứng dụng. Cửa được nới, cả 20 ô chuyển xanh.
Rồi tới thứ Ba. Chú Thịnh gọi: con ơi, cái máy nó chê tiệc của chú hay sao á, chú gửi mấy lần nó đều báo lỗi.
Cùng ngày còn hai nhà nữa bị như vậy, một nhà làm thôi nôi, một nhà làm đám hỏi. Cả ba nhà đều đính kèm ảnh sơ đồ bàn.
Mình dựng lại với hai mươi khách. Mười bảy người gọi món bình thường thì trót lọt. Ba đơn có ảnh, mỗi đơn chừng một triệu rưỡi byte, thì báo lỗi hết. Câu lỗi nói rất thẳng: đơn này vượt quá max request size, tức là mức mà ứng dụng tự đặt cho mình lúc gửi đi. Mặc định cỡ một triệu.
Bạn hỏi anh giữ máy chủ Kafka. Anh mở file của máy chủ ra: bên anh cho tới hơn bốn triệu lận, em cứ gửi.
Vậy là rõ rồi. Bạn nới số của ứng dụng lên ba triệu, và lần này cẩn thận lắm: đúng ngăn, đúng chữ, hỏi lại thì ứng dụng khai đúng ba triệu.
Bạn nhắn ba nhà gửi lại. Cả ba nhà đều thấy đã nhận. Chú Thịnh còn gửi thêm cái mặt cười.

## 11 · muoi-bay-dong · Hai mươi và mười bảy · twenty_seventeen
Hình: Quay lại trưa Chủ nhật. Phát lại lượt chạy thật: lưới 20 điện thoại đều xanh, cạnh đó cuốn sổ chỉ có 17 dòng, chỗ của đơn 5, 11, 17 trống.
Giờ quay lại trưa Chủ nhật. Trong bếp chảo đang xèo xèo, còn bạn ngồi ở góc quán, mở máy ra.
Bạn dò sổ của hôm thứ Ba. Đơn số mười là của người khác. Đơn mười hai cũng vậy. Đơn mười một, đơn của chú Thịnh, không có.
Mình chạy lại đúng cái buổi đã nới ứng dụng đó. Hai mươi khách, cả hai mươi đều được báo đã nhận, không ai thấy lỗi. Đếm trong sổ thì có mười bảy đơn. Thiếu đơn số năm, số mười một và số mười bảy. Ba nhà đặt tiệc.
Bạn để ý, trong sổ trước khi sửa là mười bảy, sửa xong cũng là mười bảy. Chỗ duy nhất thay đổi nằm trên màn hình của khách. Trước đó ba nhà biết là mình chưa đặt được. Giờ thì không ai biết.
Bạn có sửa được đơn nào đâu. Bạn chỉ dời cái lỗi ra khỏi mắt của người ta.
Nhưng ứng dụng khai đúng ba triệu rồi mà. Vậy ai đã trả ba đơn đó lại, và sao không ai nói với chú Thịnh?

## 12 · hai-canh-cua · Cửa thứ hai · second_door
Hình: Hai cánh cửa nối nhau. Khe cửa đầu đã nới, phong bì ảnh lọt qua, rồi kẹt ở cửa sau. Điện thoại đã xanh trước khi phong bì bị trả về. Ba dòng đỏ trong nhật ký, không ai nhìn.
Một đơn muốn vào sổ thì phải qua hai cửa. Cửa đầu ở ngay ứng dụng, cửa sau ở Kafka.
Hồi chưa sửa, đơn kẹt ở cửa đầu. Ứng dụng tự chặn, chưa gửi đi đâu cả, nên nó biết liền và báo khách liền.
Bạn nới cửa đầu ra. Đơn lọt qua, đi tới Kafka, và Kafka trả lại. Mà ứng dụng này gửi xong là quay sang nói với khách đã nhận rồi, không đợi Kafka trả lời. Lời từ chối về trễ khoảng một phần trăm giây. Chỉ chừng đó thôi, nhưng chú Thịnh đã thấy dấu xanh và cất điện thoại vào túi.
Vậy hai chữ đã nhận kia nghĩa là gì? Nghĩa là ứng dụng đã gửi đi. Còn có ai nhận hay chưa thì nó chưa biết.
Nói cho công bằng, vụ này có để lại dấu vết. Trong nhật ký của ứng dụng có đúng ba dòng lỗi, mỗi nhà một dòng, nằm đó từ hôm thứ Ba. Bạn đã không mở ra xem, vì khách hết kêu rồi.
Và câu lỗi lần này khác câu cũ. Câu cũ gọi thẳng tên con số của ứng dụng. Câu mới thì bảo đơn lớn hơn mức máy chủ chấp nhận. Đọc kỹ là biết kẹt ở cửa nào.
Có điều, máy chủ cho tới hơn bốn triệu kia mà?

## 13 · so-rieng · Số riêng của bộ sổ · own_limit
Hình: Ba tờ giấy dán chồng trên cửa Kafka: trên cùng là số của bộ sổ này, 1 triệu; dưới là số của máy chủ, 4 triệu; dưới nữa là mặc định. Bóc tờ trên cùng, khe cửa rộng ra.
Bạn gọi anh giữ máy chủ. Anh lại mở file ra đọc: hơn bốn triệu, anh nói có sai đâu.
Nghe quen không? Y như anh đồng nghiệp hôm thứ Sáu. Anh ấy đang đọc tờ giấy.
Bạn hỏi thẳng Kafka: riêng bộ sổ nhận đơn này thì cho tới bao nhiêu? Nó trả lời khoảng một triệu, và nói luôn là lấy từ đâu ra. Đứng đầu là con số đặt riêng cho bộ sổ này. Bên dưới mới tới số trong file của máy chủ, hơn bốn triệu. Dưới nữa là mặc định.
Lại một xấp giấy dán chồng, lần này dán bên phía Kafka. Máy chủ, trong nghề gọi là broker, đặt một mức chung cho mọi bộ sổ. Còn bộ sổ nào có số riêng thì theo số riêng của nó. Chắc hồi mở bộ sổ, có ai đó đã ghi vào cho chắc ăn, vì lúc ấy đâu ai nghĩ có người đặt cơm mà gửi kèm ảnh.
Mình thử xóa con số riêng đó đi. Bộ sổ quay về theo mức của máy chủ, và cả hai mươi đơn vào sổ đủ.
Còn nếu hôm thứ Ba bạn làm ngược lại, chỉ nới bộ sổ mà quên ứng dụng thì sao? Mình cũng thử rồi. Ba nhà vẫn bị báo lỗi như cũ. Hai cửa thì phải nới cả hai.

## 14 · doi-tra-loi · Đợi rồi hãy báo · wait_for_answer
Hình: Ứng dụng đứng chờ ở cửa sau, cầm điện thoại chưa sáng. Lưới 20 ô: 17 xanh, 3 đỏ. Rồi cả hai khe cửa cùng nới, 20 ô xanh, sổ 20 dòng.
Nới cửa xong thì đơn hôm nay vào được. Nhưng mai mốt lỡ có nhà gửi tấm ảnh to hơn nữa thì sao? Lại dấu xanh, lại dắt cả họ tới à?
Nên thứ đáng sửa trước là hai chữ đã nhận. Bạn cho ứng dụng đợi Kafka trả lời xong rồi mới nói với khách.
Mình thử riêng chỗ này, cửa sau để nguyên không nới. Kết quả là mười bảy khách được báo nhận, ba khách thấy lỗi, trong sổ mười bảy đơn. Nhìn lại thì y chang hôm chưa sửa gì. Vậy mà lần này nhìn thấy ba dòng lỗi đó, mình lại nhẹ cả người. Màn hình của khách với cuốn sổ đã nói cùng một chuyện.
Đổi lại thì khách phải đợi thêm một chút. Hôm nào Kafka chậm thì đợi bao lâu, mình chưa đo.
Rồi mới tới chuyện nới cho đủ hai cửa. Hai mươi khách báo nhận, trong sổ đúng hai mươi đơn. Còn về lâu dài, ảnh nên cất ở một chỗ khác, trong đơn chỉ gửi đường dẫn thôi, khỏi phải nới cửa hoài.
Bạn nhìn lại ba dòng lỗi hôm thứ Ba. Một dòng là chú Thịnh. Còn hai dòng nữa, thôi nôi với đám hỏi. Bạn chụp lấy điện thoại.

## 15 · ban-cua-ba · Đúng chỗ bà ngồi · her_seat
Hình: Bàn tiệc kê đúng như sơ đồ vẽ tay, bà cụ ngồi chỗ khuất gió. Anh Sơn và Khoa bưng món ra. Hai nhà kia hiện trên lịch tuần sau, chuyển xanh.
Thôi nôi là thứ Tư tới, đám hỏi thì cuối tuần sau. Còn kịp. Bạn đọc lại từng món cho hai nhà nghe, xin lỗi, rồi đứng nhìn hai đơn đó hiện ra trong sổ mới dám cúp máy.
Lúc bạn quay ra thì bàn đã kê xong. Chị quản lý cầm điện thoại của chú Thịnh, kê theo đúng tấm sơ đồ. Bà cụ ngồi chỗ khuất gió. Mấy đứa nhỏ ngồi xa bếp. Khoa bưng món đầu tiên ra, mồ hôi đầm đìa, bữa nay cậu không đứng không phút nào.
Bạn tới xin lỗi chú. Con sửa mà con chỉ nhìn chỗ con sửa, con quên nhìn xem đơn của chú có tới nơi không.
Chú Thịnh gắp cho bạn miếng gà. Ăn đi con. Mà lần sau máy báo nhận rồi, chú cũng gọi hỏi cho chắc nghe.
Câu đó hiền mà đau. Cái dấu xanh sinh ra là để người ta khỏi phải gọi.

## 16 · con-so-khong-ai-ghi · Con số không ai ghi · unwritten_value
Hình: Danh sách tự khai của bếp cuộn dài, bộ đếm 120, ba dòng sáng là do người ghi. Một dòng khác nhấp nháy. Rồi bếp ôm mẻ mười đơn, đến đơn thứ sáu thì tắt đèn, dải đánh dấu hiện dấu hỏi.
Tối đó, quán về hết, bạn ngồi lại. Cả tuần toàn là chuyện file ghi một đằng, máy chạy một nẻo. Lần này bạn không chờ ai kêu nữa. Bạn mở danh sách bếp tự khai lúc khởi động, đọc từ trên xuống.
Không kể số mười vừa thêm, trong file của bếp chỉ có ba thứ: Kafka ở đâu, tên nhóm là gì, đọc từ đầu hay không. Còn danh sách nó khai ra thì có tới một trăm hai mươi giá trị. Hơn trăm cái còn lại, không ai trong quán từng ghi, mà bếp vẫn đang chạy theo.
Phần lớn cứ để yên cũng được. Nhưng có một dòng làm bạn dừng lại. Nó tên là enable auto commit. Kafka để mặc định là bật. Còn ở bếp của bạn thì nó đang tắt. Bạn không tắt, anh đồng nghiệp cũng không. Người tắt là Spring.
Bạn tra ra thì dòng đó nói về một chuyện quen lắm: ai là người dời dải đánh dấu, và dời vào lúc nào.
Thử nghĩ coi. Anh Sơn đang ôm một mẻ mười đơn, nấu tới đơn thứ sáu thì cúp điện. Có điện lại, anh mở sổ ra. Dải đánh dấu đang nằm ở đâu, và anh nấu tiếp từ đơn nào?
Bài sau mình cúp điện thật để xem. Còn bạn nào muốn tự tay làm mất ba bữa tiệc trên máy của mình, thì hướng dẫn chạy lại mình để ở phần mô tả.
