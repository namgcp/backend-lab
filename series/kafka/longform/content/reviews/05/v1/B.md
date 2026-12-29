# File ghi một đằng, máy chạy một nẻo: cấu hình Kafka nào mới có hiệu lực?

Góc mở: phá án. File ghi tên mới rõ ràng, khách lại chờ món không ra, người viết file thề là đã sửa. Hỏi từng nhân chứng xem ai nói dối, rồi gặp thêm những vụ cùng kiểu, vụ sau khó thấy hơn vụ trước, tới ba nhà đặt tiệc.

## 1 · anh-sua-roi · Anh sửa rồi mà · sworn_fixed
Hình: Quán trưa, một khách ngồi trước bàn trống. Bếp đứng chờ đơn. Anh đồng nghiệp giơ tờ cấu hình, trên đó ghi tên nhóm mới.
Trưa thứ Sáu, quán lại có khách ngồi đợi món mà không thấy ra. Bếp thì đứng không, bảo là có thấy đơn nào đâu.
Chị quản lý nhìn cảnh đó thấy quen quá. Mới hôm thứ Ba chứ đâu. Bữa đó có một ứng dụng chép cấu hình của bếp, chép luôn cả tên nhóm, thế là nó lấy mất đơn của bếp.
Chị đi thẳng tới bàn anh đồng nghiệp của bạn. Sáng nay chỉ có anh là vừa bật một ứng dụng lên, cái ứng dụng đếm món bán chạy, và cũng chép từ bếp.
Anh giãy nảy: em đổi tên nhóm rồi chị ơi, em thề. Anh mở file cấu hình ra cho cả phòng coi. Tên mới nằm rành rành ở đó, đúng chính tả, và file đã lưu từ sáng.
Bếp nói mình không nhận được đơn. File thì nói ứng dụng này đâu có dính gì tới bếp. Hai bên nói ngược nhau, vậy chắc phải có một bên nói dối.
Bạn kéo ghế ngồi xuống, và quyết định không hỏi hai bên đó nữa.

## 2 · hoi-kafka · Kafka thấy những ai? · ask_kafka
Hình: Bảng nhóm "bếp" có hai người, mỗi người ôm một quyển, một người cầm máy tính. Bảng nhóm tên mới trống trơn. Lưới 120 đơn: 45 ô sáng, 75 ô tối.
Bạn hỏi Kafka trước, vì nó là bên chia sổ cho mọi người. Nhóm mang tên mới hiện có những ai? Kafka trả lời là không có ai cả.
Thế còn nhóm bếp? Có hai thành viên, mỗi bên cầm một quyển. Mà trưa nay trong bếp chỉ có đúng một người nấu.
Vậy là đủ biết người thứ hai là ai. Trong file nó tên một đằng, tới gặp Kafka nó xưng một nẻo.
Mình dựng lại vụ này để xem thiệt hại cỡ nào. Bộ sổ có hai quyển, một bếp đang cầm cả hai. Mình bật thêm ứng dụng có cái file ghi tên mới kia, rồi cho khách gọi một trăm hai mươi đơn.
Bếp chỉ thấy bốn mươi lăm đơn. Bảy mươi lăm đơn còn lại chạy sang bên kia, được đếm rất cẩn thận, và không ai nấu. Mất nhiều hay ít là tùy đơn rơi vào quyển nào, nhưng đã chung tên thì thế nào cũng mất.
Anh đồng nghiệp nhìn con số, rồi nhìn lại cái file của mình. File đâu có sai. Vậy cái tên bếp ở đâu chui ra?

## 3 · hoi-chuong-trinh · Lời khai lúc khởi động · startup_words
Hình: Ứng dụng bật lên, một cuộn giấy dài tuôn ra. Kính lúp trượt xuống, dừng ở dòng tên nhóm: "bep". Bên cạnh là file ghi tên mới.
Còn một nhân chứng nữa chưa ai hỏi, là chính cái ứng dụng đang chạy.
Mỗi lần bật lên, phần đọc Kafka trong ứng dụng có in ra một danh sách dài, ghi hết những giá trị nó sẽ dùng. Danh sách đó nằm trong log từ sáng tới giờ. Có điều nó trôi qua trong một hai giây, và xưa nay ai cũng coi nó như tiếng máy khởi động, nghe cho biết là máy đã chạy.
Bạn lần xuống tới dòng tên nhóm. Nó ghi là bếp.
Anh đồng nghiệp im một lúc lâu. Trong file là tên mới, trong danh sách là tên cũ, và cả hai đều nằm trên cùng một cái máy.
Để ý thì hai tờ giấy đó nói hai chuyện khác nhau. File là điều anh mong. Danh sách kia là điều đang xảy ra. Thường thì hai thứ giống nhau, nên lâu dần mình quên mất chúng là hai thứ.
Bạn lướt lại log một lần nữa để tìm cảnh báo, và không thấy dòng nào. Ứng dụng này chẳng hề cho là có chuyện gì bất thường. Nghĩa là có một chỗ khác cũng khai tên nhóm, và ứng dụng tin chỗ đó hơn tin file.

## 4 · cai-nhan · Cái nhãn chép theo · copied_label
Hình: Khúc code chỉ là một thẻ trơn có dán nhãn "bếp". Nhãn trượt lên che tên mới trong file. Gỡ quyền của nhãn, tên mới lộ ra, lưới 120 ô sáng đủ.
Chỗ đó nằm trong code. Hôm chép file cấu hình, anh chép luôn cả khúc code nhận đơn của bếp. Trên khúc đó có dán một cái nhãn, kiểu như bảng tên trước cửa phòng, để lúc xem log thì biết phòng nào đang nói. Nhãn ghi là bếp.
Anh có thấy nó, và để nguyên. Nhãn thôi mà, có phải tên nhóm đâu.
Nhưng Spring lại nghĩ khác. Mặc định, nó lấy luôn cái nhãn ấy làm tên nhóm, và cho nhãn thắng cái tên ghi trong file.
Mình thêm vào code một lời dặn: nhãn này chỉ là nhãn, đừng lấy làm tên nhóm. Chạy lại một trăm hai mươi đơn, bếp nấu đủ một trăm hai mươi, bên đếm món cũng nhận đủ chừng đó. Hỏi lại Kafka thì hai nhóm, hai tên, đâu ra đó.
Vậy là vụ này chẳng ai nói dối. Bếp nói thật, anh đồng nghiệp nói thật, file cũng ghi thật. Chỉ là không ai hỏi đúng người.
Anh thở phào, đi xin lỗi bếp. Còn bạn thì tự dặn, mình mà sửa cấu hình thì phải cẩn thận hơn anh. Qua hôm sau tới lượt bạn.

## 5 · khoa-dung-khong · Khoa đứng không · idle_helper
Hình: Phát lại lượt chạy thật. Anh Sơn nấu giữa chồng 400 thẻ. Khoa vào ở giây thứ hai, tay không, đồng hồ chờ chạy tới 18,5 giây. Hai quyển sổ vẫn bên anh Sơn.
Sáng thứ Bảy, quán có bốn trăm đơn đặt trước nằm sẵn trong bộ sổ đơn đặt trước, bộ này có hai quyển. Anh Sơn vào ca sớm, một mình ôm cả hai. Sếp thấy nhiều quá nên gọi thêm Khoa vào phụ.
Khoa tới, đeo tạp dề, xưng đúng tên nhóm bếp, rồi đứng đó. Anh Sơn nấu không kịp thở, mà Khoa hỏi có gì cho em làm không thì chẳng ai đưa sổ cho.
Mình dựng lại buổi đó thu nhỏ, mỗi đơn nấu có một phần hai mươi giây. Bếp chính nấu được hai giây thì bếp phụ vào. Bếp phụ đứng chờ mười tám giây rưỡi mới được giao sổ. Mà lúc được giao thì trong sổ chẳng còn đơn nào.
Rốt cuộc bếp chính nấu cả bốn trăm đơn, bếp phụ không nấu được đơn nào. Có người phụ mà cũng như không.
Sếp đi ngang, thấy Khoa khoanh tay, mặt sếp hơi khó coi. Khoa quay sang nhìn bạn, kiểu như xin bạn làm chứng giùm.

## 6 · om-het-mot-lan · Ôm hết một lần · one_big_armful
Hình: Anh Sơn lật sổ, cả 400 thẻ bay về tay. Khoa đợi sau lưng. Con số 500 hiện trên một thẻ mờ ghi "mặc định".
Bạn để ý cách anh Sơn làm. Anh đâu có đọc một đơn, nấu một đơn. Mỗi lần lật sổ anh ôm về cả một mẻ, nấu cho xong mẻ đó rồi mới lật tiếp.
Mà muốn chia lại sổ cho người mới thì Kafka phải đợi anh làm xong mẻ đang ôm. Mẻ càng to, Khoa đợi càng lâu.
Vậy một mẻ tối đa là bao nhiêu? Bạn mở file ra thì không thấy ai ghi. Không ai ghi thì lấy mặc định, tức là con số người làm ra phần mềm đã chọn sẵn cho mình. Ở đây là năm trăm.
Bốn trăm đơn đang nằm sẵn, một mẻ ôm được tới năm trăm, nên anh Sơn ôm hết ngay trong lần lật đầu tiên. Từ giây đó trở đi, Khoa có đứng tới trưa cũng chẳng còn gì để chia.
Tìm ra rồi thì sửa dễ thôi. Con số này có tên là max poll records. Bạn mở file cấu hình của bếp, ghi thêm một dòng, mỗi lần ôm về tối đa mười đơn, lưu lại rồi bật lên.
Khoa vẫn đứng chờ mười tám giây rưỡi, y như chưa ai sửa gì.

## 7 · nham-ngan · Đúng giấy, nhầm ngăn · wrong_drawer
Hình: Tủ nhiều ngăn. Tờ giấy ghi 10 bỏ vào ngăn "listener", ngăn "consumer" trống. Rồi tờ thứ hai đúng ngăn, thiếu chữ s cuối, có dấu chấm xám nhỏ trong dòng log dài.
Anh đồng nghiệp ngó qua, cười một cái rất hiền. Hôm qua ai bảo anh phải hỏi chương trình ta?
Bạn mở danh sách lúc khởi động, lần tới dòng đó, thấy vẫn là năm trăm.
File cấu hình giống như cái tủ nhiều ngăn. Có ngăn dành cho phần đọc sổ, có ngăn dành cho phần Spring đứng ngoài gọi phần đọc sổ ấy. Hai ngăn nằm cạnh nhau, tên cũng na ná. Bạn ghi đúng con số, mà bỏ vào ngăn bên cạnh.
Bỏ nhầm ngăn thì có ai nhắc không? Mình lục hết log của buổi chạy đó, không có lấy một dòng.
Bạn chuyển sang đúng ngăn, nhưng lúc gõ lại thì rớt mất chữ s ở cuối. Lần này trong log có nhắc: có một cấu hình được đưa vào mà chưa ai dùng tới. Nhưng câu đó được ghi như một thông tin bình thường, không phải cảnh báo, nằm lẫn giữa cả đống dòng khác. Còn Khoa thì vẫn đứng chờ mười tám giây rưỡi.
Mình cứ hay đợi máy kêu lên thì mới biết là sai. Mà máy có biết bạn định làm gì đâu. Với nó, bạn chỉ vừa để một tờ giấy vào chỗ nó không bao giờ mở ra xem.

## 8 · muoi-don · Một giây có sổ · ten_at_a_time
Hình: Phát lại lượt chạy thật. Thẻ về từng mẻ 10. Khoa chờ 1,1 giây rồi nhận một quyển. Hai cột món: 181 và 219. Đồng hồ xong việc 14,4 giây.
Bạn thêm chữ s vào. Lần này chưa vội gọi Khoa, bạn xem danh sách trước đã, và ở dòng đó giờ là mười.
Chạy lại từ đầu, cũng bốn trăm đơn, cũng hai giây sau thì bếp phụ vào. Bếp phụ đợi hơn một giây là có sổ trong tay. Từ mười tám giây xuống còn một giây, mà chỉ đổi đúng một con số.
Tính ra bếp phụ còn nấu được nhiều hơn bếp chính một chút. Cả buổi xong sau hơn mười bốn giây, thay vì hơn hai mươi.
Đừng vội chép con số mười này về nhà nhé. Ở đây đơn dồn sẵn một đống nên mẻ nhỏ mới có lợi rõ như vậy, còn mẻ nhỏ thì phải trả giá gì, mình chưa đo.
Cái nên mang về là thói quen vừa rồi: sửa xong thì nhìn giá trị đang chạy, rồi hẵng nói là đã sửa.
Khoa có việc làm, sếp cũng hết khó coi. Bạn đem bản này lên máy chủ thật của quán. File y chang, code y chang, chẳng lẽ còn sai được nữa?

## 9 · to-giay-cu · Tờ giấy dán đè · stale_note
Hình: Tờ file ghi 10. Tờ "biến môi trường" ngả vàng ghi 500 dán đè lên. Rồi tờ trong code ghi 10 dán trên cùng. Spring đọc tên từng tờ theo thứ tự.
Trên máy chủ, danh sách lúc khởi động lại ghi năm trăm.
Lần này file không có gì để trách, đúng ngăn, đúng chữ, đúng số. Bạn bèn hỏi thẳng Spring: con số này, có những nơi nào khai? Nó kể ra hai nơi. Đứng trước là một biến môi trường, ghi năm trăm. File của bạn đứng sau, ghi mười.
Biến môi trường là giá trị người ta đặt sẵn ở bên ngoài, chỗ chạy ứng dụng, để ứng dụng bật lên là nhận lấy. Mấy tháng trước có ai đó đặt con số này để thử gì đấy, thử xong thì quên gỡ. Từ đó, ai sửa file cũng như không.
Bạn cứ hình dung mỗi nơi khai là một tờ giấy, dán chồng lên nhau, ứng dụng chỉ đọc tờ trên cùng. File nằm dưới, biến môi trường dán đè lên file. Còn con số ghi trong code, ngay chỗ nhận đơn, thì đè lên cả hai. Mình thử cho file với biến môi trường cùng ghi năm trăm, code ghi mười, thì chạy ra mười.
Vậy nên cái nhãn hôm thứ Sáu mới thắng được file. Nó cũng nằm ngay chỗ nhận đơn.
Đó là mấy tờ giấy mình đã thử thôi, ngoài đời còn vài nơi khai khác nữa. Nên thay vì học thuộc thứ tự, bạn cứ hỏi xem tờ nào đang ở trên cùng.

## 10 · dia-chi · Địa chỉ ngay nhà mình · own_address
Hình: Ứng dụng gọi tổng đài, tổng đài đưa mảnh giấy ghi "localhost". Ứng dụng mở cửa nhà mình, bên trong trống. Kafka đứng ở nhà bên.
Có khi tờ giấy trên cùng lại không nằm bên nhà mình.
File ghi địa chỉ của Kafka. Địa chỉ có thật, gọi vào có người bắt máy đàng hoàng. Vậy mà ứng dụng gửi bốn đơn, không đơn nào vào sổ.
Nó giống như bạn gọi tổng đài, gọi đúng số, rồi hỏi: tôi gửi hàng tới đâu? Tổng đài đọc cho bạn một địa chỉ, mà nghe kỹ thì đó là nhà của chính bạn.
Địa chỉ trong file chỉ là chỗ để hỏi đường. Hỏi xong, ứng dụng đi theo địa chỉ mà Kafka trả lời. Lần đó Kafka trả lời là localhost, nghĩa là ngay trên máy này, và ứng dụng ngoan ngoãn quay về tìm trong máy của nó. Đổi qua đúng cửa thì bốn đơn vào đủ.
Vậy là phía Kafka cũng có giấy tờ của riêng nó. Bạn ghi nhớ điều này, mà nhớ chưa kỹ, nên mới có chuyện ba nhà đặt tiệc.

## 11 · so-do-ban-tiec · Ảnh sơ đồ bàn tiệc · banquet_photo
Hình: Hai mươi điện thoại đặt món. Ba phong bì dày có ảnh sơ đồ bàn. 17 máy xanh, 3 máy đỏ. Một khách bấm gọi điện cho quán.
Quán nhận đặt tiệc. Ai đặt tiệc thì đính kèm được tấm ảnh sơ đồ bàn, nhà nội ngồi đâu, nhà ngoại ngồi đâu.
Ngày đầu có hai mươi khách đặt món, trong đó có ba nhà đặt tiệc. Mười bảy khách kia trơn tru. Ba nhà đặt tiệc thì cùng bị báo lỗi, không gửi được.
Họ gọi điện lên quán. Chị quản lý vừa nghe vừa ghi ra giấy, ba nhà, ba cái sơ đồ, chị vẽ lại bằng tay. Cực thì có cực, nhưng nhà nào cũng có bàn.
Cúp máy xong chị qua chỗ bạn: em coi sao chứ lần nào cũng vậy thì chị vẽ không nổi.
Bạn mở log. Câu lỗi này tử tế lắm, nói rõ đơn nặng khoảng một triệu rưỡi byte, vượt quá giới hạn lúc gửi, và nêu đích danh giới hạn đó là max request size. Không ai ghi nó trong file, nên nó đang là mặc định, khoảng một triệu.
Giờ thì bạn có kinh nghiệm rồi. Bạn nới lên ba triệu, đúng ngăn, đúng chữ, rồi xem danh sách lúc khởi động. Ba triệu thật.

## 12 · hai-muoi-may-xanh · Hai mươi máy xanh · all_green
Hình: Phát lại lượt chạy thật. Lưới 20 điện thoại đều xanh. Cuốn sổ mở ra bên cạnh, có 17 dòng, ba ô 5, 11, 17 trống. Trước cửa quán, một gia đình đứng chờ.
Đợt sau lại có hai mươi khách, cũng có ba nhà đặt tiệc. Lần này cả hai mươi điện thoại đều hiện đã nhận đơn. Không ai bị báo lỗi, cũng không ai phải gọi lên quán.
Chị quản lý khen bạn. Cái điện thoại ở quầy im re cả buổi, chị rảnh tay ngồi uống hết ly cà phê.
Tới hôm tiệc, có một gia đình kéo tới quán, ông bà đi trước, con cháu ôm bánh kem theo sau. Họ hỏi bàn của nhà mình ở đâu. Chị quản lý ngớ người ra. Hôm nay làm gì có tiệc nào đâu.
Họ chìa điện thoại ra. Đã nhận đơn, có ngày, có giờ, có cả tấm ảnh sơ đồ.
Chị chạy đi tìm bạn, bạn lật sổ ra đếm. Hai mươi khách được báo là đã nhận, mà trong sổ có mười bảy đơn. Thiếu đơn số năm, số mười một, số mười bảy. Đúng ba nhà đặt tiệc.
Lúc chưa sửa, ba nhà bị báo lỗi, bực mình, rồi gọi điện, và có bàn. Bạn sửa xong thì chẳng nhà nào bực mình hết. Họ yên tâm chờ tới ngày.

## 13 · cua-thu-hai · Còn một cửa nữa · second_door
Hình: Hai cánh cửa nối nhau, khe cửa đầu đã nới cao, khe cửa sau vẫn thấp. Phong bì qua cửa đầu, kẹt cửa sau. Dấu xanh đã bay về máy khách trước đó một nhịp.
Bạn xem lại danh sách khởi động, vẫn là ba triệu. Lần này máy chạy đúng y như file, vậy mà đơn vẫn mất.
Vì từ khách tới sổ có hai cái cửa. Cửa thứ nhất nằm trong ứng dụng, cửa thứ hai nằm bên Kafka, và mỗi cửa có một giới hạn riêng. Bạn mới nới cửa thứ nhất.
Lúc chưa nới, ứng dụng tự chặn đơn trước khi gửi. Nó biết liền, nên khách cũng biết liền.
Nới rồi thì đơn đi lọt, tới cửa Kafka mới bị trả về. Mà ứng dụng này viết theo kiểu vừa gửi đi là quay sang báo khách đã nhận, không đợi Kafka trả lời. Lời từ chối về tới nơi trễ hơn câu báo khách chừng một phần trăm giây. Có chút xíu vậy thôi mà câu kia đã nói ra rồi.
Nói cho công bằng thì dấu vết có đủ. Trong log có ba dòng lỗi, mỗi đơn một dòng. Nhưng khách đâu có đọc log, còn bạn hôm đó thì đang được khen.
Lỗi cũ vẫn còn nguyên. Bạn chỉ dời nó từ chỗ khách nhìn thấy sang chỗ không ai nhìn. Còn cánh cửa bên Kafka thì đang để mức bao nhiêu?

## 14 · hoi-nguon · Bộ sổ có mức riêng · book_own_limit
Hình: Ba tờ giấy bên phía Kafka: trên cùng "bộ sổ này" khoảng 1 triệu, dưới là file máy chủ hơn 4 triệu, dưới nữa là mặc định. Nới tờ trên cùng, 20 thẻ vào đủ sổ.
Bạn nhắn hỏi anh giữ máy chủ Kafka, dân trong nghề gọi máy chủ này là broker. Anh gửi liền cho bạn file cấu hình của nó. Trong đó ghi rõ, nhận tới hơn bốn triệu byte.
Bốn triệu, mà đơn có một triệu rưỡi lại không lọt. Nghe quen không? Lại một cái file, và lại một người thề là mình ghi đúng.
Câu lỗi lần này cũng khác. Hồi trước nó nêu đích danh giới hạn nào. Giờ nó chỉ bảo là đơn lớn hơn mức máy chủ chấp nhận, không nói mức đó bao nhiêu, đặt ở đâu.
Nên bạn không cãi nhau với file, bạn hỏi Kafka: riêng bộ sổ nhận đơn này đang giới hạn bao nhiêu, và ai đặt? Kafka trả lời kèm luôn xuất xứ. Trên cùng là mức đặt riêng cho bộ sổ này, khoảng một triệu. Bên dưới mới tới mức hơn bốn triệu trong file của máy chủ. Dưới nữa là mặc định.
Vẫn là chuyện mấy tờ giấy dán chồng. Bộ sổ, trong nghề gọi là topic, có mức riêng thì mức riêng thắng mức chung.
Bạn nới mức riêng đó lên ba triệu. Hai mươi khách được báo đã nhận, và trong sổ có đủ hai mươi đơn. Mình thử cả cách gỡ hẳn mức riêng, để bộ sổ theo mức chung của máy chủ, thì cũng đủ hai mươi.

## 15 · doi-roi-hay-hua · Đợi rồi hãy hứa · wait_then_promise
Hình: Phong bì qua cửa thứ hai, dấu xác nhận từ Kafka quay về, lúc đó điện thoại khách mới đổi màu. Chị quản lý kê thêm bàn, gia đình ngồi vào, bánh kem ở giữa.
Hôm đó quán kê tạm bàn ngoài hiên cho nhà kia. Bạn đứng xếp ghế, chị quản lý gọi cho hai nhà còn lại, may là họ chưa tới ngày.
Vừa xếp ghế chị vừa hỏi: rồi lỡ mai mốt còn cái cửa thứ ba nào nữa thì sao em?
Chị hỏi trúng chỗ bạn đang lo. Nới cửa thì cứu được mấy đơn nặng cỡ này. Mai có người gửi tấm ảnh to gấp ba, nó lại kẹt nữa.
Mình quay về đúng cái buổi mới nới có một cửa, và chỉ sửa câu báo khách: đợi Kafka trả lời đã ghi vào sổ, rồi mới nói là đã nhận. Mười bảy khách được báo đã nhận, ba nhà đặt tiệc thấy báo lỗi. Trong sổ cũng là mười bảy.
Đơn nặng vẫn chưa vào được đâu. Nhưng quán không còn hứa suông với ai, và ba nhà kia biết đường mà gọi điện. Đổi lại, khách phải đợi thêm một chút.
Chị nghe xong thì gật: thà nó báo lỗi cho người ta biết, chứ đừng có gật đại.

## 16 · mot-tram-hai-muoi · 120 giá trị · hundred_twenty
Hình: Ba dòng tự khai, rồi cuộn giấy 120 dòng trải dài qua sàn bếp. Một dòng sáng lên. Bếp ôm mẻ 10 thẻ, tới thẻ thứ sáu thì đèn tắt, dải đánh dấu treo lơ lửng.
Xong bữa tiệc, quán đóng cửa, bạn với anh đồng nghiệp ngồi lại. Từ hôm mất đơn tới giờ, vụ nào cũng có người chỉ vào file mà thề là mình đã sửa. Lần nào gỡ được cũng nhờ thôi nhìn file, quay sang hỏi thứ đang chạy, rồi hỏi Kafka.
Anh tò mò, mở danh sách khởi động của bếp ra đếm thử. Chưa kể con số mười bạn mới thêm, phần Kafka của bếp chỉ khai có ba thứ: địa chỉ, tên nhóm, và lời dặn đọc từ đầu. Còn danh sách thì dài một trăm hai mươi giá trị.
Tức là hơn trăm con số kia có người chọn giùm mình hết rồi. Bạn đem so với một chương trình đọc Kafka trần, không có Spring. Gần như giống hệt, trừ mấy chỗ mình tự khai, và đúng một dòng không ai khai mà Spring đã lẳng lặng đổi, từ bật thành tắt.
Dòng đó nói về cái dải đánh dấu: Kafka có tự dời dải giùm bếp hay không.
Anh gãi đầu: vậy giờ ai dời, và dời lúc nào? Bạn nhìn vào bếp. Mẻ của bếp giờ là mười đơn. Giả sử bếp nấu tới đơn thứ sáu thì mất điện. Có điện lại, bếp lật sổ ra, sẽ nấu tiếp từ đơn nào?
Bài sau mình cho mất điện thật để xem. Còn bạn nào muốn tự tay làm mất ba đơn tiệc một lần cho nhớ, thì hướng dẫn chạy lại mình để ở phần mô tả.
