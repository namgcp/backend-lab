# Khách hủy rồi, sao bếp vẫn nấu? Chọn key để Kafka giữ đúng thứ tự

Góc mở: món đã hủy mà vẫn bưng ra. Dòng hủy có trong sổ, bếp có đọc, không ai báo lỗi. Điều tra xong chuyện đó mới tới công ty đặt trăm suất.

## 1 · ban-khong-nguoi · Hủy rồi, vẫn nấu
Hình: Bàn đầy món bốc khói, ghế trống. Điện thoại khách hiện chữ "Đã hủy". Bếp vẫn sáng đèn.
Mười hai giờ trưa, bếp bưng ra một bàn đồ ăn nóng hổi. Bàn không có ai ngồi.
Chị quản lý gọi cho khách. Đầu dây bên kia ngạc nhiên lắm: em hủy từ sáng rồi mà. Đặt xong em mới nhớ trưa nay có họp, nên em bấm hủy luôn, máy còn báo thành công đàng hoàng.
Chị quay vào hỏi bếp. Bếp chỉ lên cái bảng treo tường, trên đó có tên bàn này, có đủ món, không thấy ai ghi chữ hủy nào hết. Có tên thì bếp nấu.
Khách không sai, bếp cũng không sai. Vậy là mọi người cùng quay sang nhìn bạn, người viết phần mềm.
Chắc cái dòng hủy bị rơi ở đâu đó giữa đường. Bạn mở máy lên tìm chỗ nó rơi.

## 2 · dong-huy-van-con · Dòng hủy vẫn còn
Hình: Ba quyển sổ mở ra. Kính lúp dừng ở một dòng "hủy", dấu đã đọc sáng xanh bên cạnh.
Quán này nhận đơn qua Kafka. Bạn cứ hình dung Kafka như một bộ sổ chung, chia làm ba quyển. Khách bấm gì trên điện thoại, ứng dụng ghi thành một dòng vào cuối một quyển nào đó. Trong bếp có ba người, mỗi người ôm một quyển, đọc lần lượt từ trên xuống.
Đơn hôm nay là đơn đặt trước. Bếp đọc tới dòng nào thì chép lên cái bảng chung, tới giờ mới nhìn bảng mà nấu.
Bạn lật sổ, và dòng hủy nằm ngay đó. Đúng mã đơn, đúng giờ khách bấm. Chẳng có gì rơi giữa đường cả.
Hay là bếp đọc sót? Cũng không phải. Bếp có đọc dòng ấy, đọc đúng một lần, đọc từ sáng sớm. Còn để lại một câu ghi chú: không thấy đơn này trên bảng, bỏ qua.
Lạ nhỉ. Đơn ấy đang nằm chình ình trên bảng, sao lúc đó bếp lại không thấy?

## 3 · dung-lai · 240 khách cùng hủy
Hình: Lưới 240 ô, mỗi ô lần lượt nhận ba thẻ: đặt, thêm, hủy. Đồng hồ chạy. Cuối buổi 39 ô còn sáng đỏ.
Mình dựng lại chuyện này rồi cho chạy thật. Hai trăm bốn mươi khách, ai cũng làm đúng ba việc: đặt món, nhắn thêm một món, rồi đổi ý, hủy. Từ lúc đặt tới lúc hủy chỉ chừng một giây.
Khách nào cũng hủy, nên đáp án biết trước rồi. Nếu mọi thứ đúng, cái bảng cuối buổi phải trắng trơn, và bếp được nghỉ trưa sớm.
Ba bếp cùng làm, mỗi giây đọc được sáu mươi dòng. Khách thì mỗi giây chỉ gửi có bốn mươi. Dư sức.
Hết buổi, mình nhìn lên bảng. Còn ba mươi chín đơn. Ba mươi chín khách đã hủy mà món vẫn ra.
Đếm lại sổ thì đủ hết, bảy trăm hai mươi dòng, dòng nào cũng được đọc đúng một lần. Suốt buổi không có lấy một thông báo lỗi. Mình chạy thêm lượt nữa, lần này còn hai mươi sáu đơn. Con số thay đổi, nhưng lượt nào cũng có người bị.
Mình chọn ra một đơn, đi theo nó từ đầu tới cuối.

## 4 · don-38 · Đơn 38 đi đâu?
Hình: Phát lại lượt chạy thật. Đơn 38: "đặt" ở quyển 0 dòng 93, "thêm" ở dòng 109, "hủy" ở quyển 1 dòng 2. Hai đồng hồ 3,9 và 5,2.
Đơn số ba mươi tám. Khách đặt món, dòng đó được ghi vào quyển đầu, ở dòng chín mươi ba. Khách nhắn thêm món, cũng vào quyển đầu, dưới đó một quãng.
Rồi khách bấm hủy. Dòng hủy lại nằm ở quyển giữa, dòng số hai.
Bạn thử đứng vào chỗ hai người bếp mà xem. Người ôm quyển đầu đang có một hàng dài chưa làm xong, dòng đặt món của khách nằm tít phía dưới. Người ôm quyển giữa thì vừa mới có việc, quyển còn trắng, liếc cái là tới dòng hủy.
Người này đọc: hủy đơn ba mươi tám. Ngó lên bảng, chưa có đơn ba mươi tám nào. Thì bỏ qua thôi, biết hủy cái gì bây giờ.
Lúc đó là ba phẩy chín giây tính từ đầu buổi. Tới năm phẩy hai giây, người bếp kia mới lần xuống được dòng chín mươi ba, và cẩn thận chép lên bảng: đơn ba mươi tám, có khách đặt.
Từ đó tới trưa, không còn dòng hủy nào nữa để mà gỡ nó xuống.
Ai cũng làm đúng thứ tự trong quyển của mình. Kafka cũng chỉ hứa có vậy: đúng thứ tự trong một quyển. Còn quyển này nhanh hay chậm hơn quyển kia thì nó không hứa gì.
Vậy ai đã đem một đơn hàng xé ra bỏ vào hai quyển?

## 5 · key-trong · Khi để trống key
Hình: Thẻ đơn có ô key trống. Điện thoại dồn 132 thẻ vào quyển 0, hai bếp kia ngồi không. Rồi luồng thẻ đổi sang quyển 1, thẻ hủy của đơn 38 rơi theo.
Người chọn quyển là ứng dụng đặt món, ngay lúc ghi. Mỗi dòng gửi đi có một chỗ để ghi key. Có key thì ứng dụng nhìn vào đó mà chọn, cùng một key thì cứ vào cùng một quyển.
Bạn mở một dòng ra xem. Chỗ đó để trống.
Hồi viết phần này, bạn đinh ninh là không ghi key thì Kafka tự chia đều, dòng này quyển đầu, dòng sau quyển giữa, cứ thế xoay vòng. Mình nhìn lại sổ thì không phải vậy. Một trăm ba mươi hai dòng đầu tiên của buổi vào hết quyển đầu. Hai quyển kia trắng tinh.
Đó là do bên gửi muốn đỡ tốn công. Nó chọn đại một quyển, dồn vào đó cho đủ một loạt, rồi mới đổi sang quyển khác. Đủ hay chưa thì nó tính theo dung lượng, mặc định chừng mười sáu nghìn byte. Dòng của mình ngắn ngủn nên mới nhét được nhiều đến thế.
Vì vậy mà ba bếp dư sức, vẫn có lúc hơn trăm dòng nằm đợi ở một quyển, và có khách chờ tới bảy giây rưỡi. Lượt chạy thứ hai còn có một quyển trống trơn, người ôm nó ngồi không cả buổi.
Còn đơn ba mươi tám thì xui đúng chỗ giao nhau. Lúc khách đặt món, ứng dụng còn đang dồn vào quyển đầu. Lúc khách bấm hủy, nó vừa đổi sang quyển giữa.
Nghe thì có vẻ hiếm. Nhưng quán thật đâu chỉ chạy ứng dụng trên một máy.

## 6 · lac-ma-chua-sai · Lạc quyển, chưa chắc sai
Hình: Ba máy gửi cùng đổ vào ba quyển. 240 ô: 180 ô viền vàng, trong đó 82 ô chuyển đỏ.
Mình cho ứng dụng đặt món chạy trên ba máy, như ngoài đời hay làm. Khách bấm đặt thì trúng máy này, bấm hủy lại trúng máy kia. Mà mỗi máy tự chọn quyển theo ý nó.
Lần này có tới một trăm tám mươi đơn bị xé ra nhiều quyển, ba phần tư số khách. Vậy mà đếm số đơn bị làm sai thứ tự, chỉ có tám mươi hai.
Gần trăm đơn còn lại cũng bị xé, sao không hề hấn gì?
Vì ba người bếp lúc ấy làm gần kịp nhau. Dòng đặt nằm quyển này, dòng hủy nằm quyển kia, nhưng hai bên không ai ứ nhiều, nên cái gì bấm trước vẫn được đọc trước. Muốn sai thì phải đủ hai chuyện cùng lúc: đơn bị xé, và có quyển đang ứ hơn quyển kia.
Chỗ này mới đáng sợ. Mình ép khách bấm hủy sau một giây nên lỗi hiện ra hàng loạt. Ngoài đời, khách đặt xong vài phút sau mới hủy, bếp lại không ứ, thì có khi cả tháng không ai thấy gì. Rồi đúng hôm đông nhất, bàn đồ ăn kia mới được bưng ra. Bạn ngồi bấm thử cả buổi chiều, lần nào cũng đúng.
Lỗi đã có sẵn từ ngày đầu, chỉ chờ một hôm đông khách. Giờ sửa nó ở đâu?

## 7 · ghi-ma-don · Key là mã đơn
Hình: Ô key trống được điền mã đơn. Ba thẻ của một đơn cùng rơi vào một quyển. Lưới 240 ô tắt hết, số 0.
Có người sẽ bảo, dặn bếp cẩn thận hơn. Gặp dòng hủy của đơn chưa thấy thì đừng bỏ qua, ghi tạm ra giấy, đợi dòng đặt tới rồi gạch cả hai. Cách đó có lý, mình chưa chạy thử. Nhưng mai mốt có thêm kiểu đổi món, đổi giờ, bếp lại ôm thêm một mớ giấy tạm.
Gỡ từ chỗ ghi thì nhẹ hơn. Bạn điền mã đơn vào cái ô key đang trống.
Khách vẫn bấm y như cũ, ứng dụng vẫn chạy ba máy, bếp không sửa chữ nào.
Hết buổi, mình nhìn lên bảng. Trắng trơn. Không đơn nào bị xé, không món nào của khách đã hủy còn được nấu. Chạy lại lượt nữa, vẫn trắng trơn.
Hàng chờ cũng dễ thở hơn hẳn, người đợi lâu nhất chưa tới một giây rưỡi. Ba quyển có quyển dày quyển mỏng, nhưng quyển nào cũng có việc.
Để ý xem mình vừa nói gì với Kafka. Mình đâu có dặn nó xếp cả buổi trưa thành một hàng. Mình chỉ nói, mấy dòng này là của một đơn, cho chúng đi cùng nhau. Key là để nói câu đó.
Chị quản lý vui rồi. Đang định gập máy thì có điện thoại, lần này là từ khách sộp nhất của quán.

## 8 · tram-suat · Công ty đặt trăm suất
Hình: Tòa nhà năm tầng sáng đèn. Một trăm thẻ suất ăn xếp hàng trước quán. Ô key hiện dấu hỏi.
Gần quán có một công ty, trưa nào cũng đặt trăm suất cho năm tầng nhân viên. Họ chỉ có một yêu cầu: suất nào đặt trước thì phải ra trước. Tuần rồi có người đặt sớm mà ăn sau, phàn nàn dữ lắm.
Bạn vừa sửa xong vụ kia nên tự tin. Các dòng phải theo thứ tự với nhau thì cho chung một key, chứ gì nữa. Ở đây cả trăm suất đều phải theo thứ tự với nhau. Vậy lấy luôn mã công ty làm key, trăm suất vào một quyển, một người bếp đọc từ trên xuống.
Mình dựng một buổi trưa để thử. Sáu giây, hai trăm bốn mươi suất. Một trăm suất của công ty dồn vào khoảng giữa buổi, phần còn lại là khách lẻ gọi rải rác, và khách lẻ thì vẫn dùng mã đơn như vừa sửa.
Thứ tự thì đúng y như công ty muốn. Còn giờ xong thì sao?

## 9 · quyen-phinh · Một quyển phình ra
Hình: Phát lại lượt chạy thật. Quyển 0 dày lên tới 152 dòng, 55 dòng đợi, bếp bốc khói. Hai quyển kia mỏng, bếp nhàn.
Đầu buổi thì êm. Tới lúc công ty bắt đầu đặt, quyển đầu dày lên thấy rõ, còn hai quyển kia vẫn lưa thưa.
Lúc căng nhất có năm mươi lăm suất đợi ở quyển đầu. Hai quyển kia chưa bao giờ quá sáu.
Người bếp ôm quyển đầu làm gần như không ngẩng mặt lên, bận chín phần mười cả buổi. Hai người còn lại thì ngồi chơi nhiều hơn là làm.
Đếm sổ thì quyển đầu có một trăm năm mươi hai dòng, nhiều hơn cả hai quyển kia cộng lại. Dân trong nghề gọi cảnh này là partition nóng, một quyển nóng rực trong khi mấy quyển bên cạnh nguội tanh.
Thuê thêm bếp cũng chẳng ăn thua, vì mỗi quyển chỉ giao cho một người, người khác không với tay vào được.
Suất của công ty có cái chờ gần ba giây. Đúng thứ tự đấy, nhưng đúng thứ tự của một hàng đang kẹt. Công ty đòi thì công ty chịu, nghe cũng công bằng.
Chỉ có điều, trong hàng đó đâu phải ai cũng là người của công ty.

## 10 · khach-le · Khách lẻ bị vạ lây
Hình: Đơn 171 rơi vào quyển 0, đơn 172 rơi vào quyển 2. Hai đồng hồ cạnh nhau: 2,9 giây và dưới 0,1 giây.
Quyển đầu có một trăm năm mươi hai dòng, công ty chiếm một trăm. Năm mươi hai dòng còn lại là khách lẻ, mã đơn của họ tính ra trúng quyển đó.
Có hai khách bấm gần như cùng lúc, cách nhau hai phần trăm giây. Đơn một trăm bảy mươi hai rơi vào quyển cuối, chưa tới một phần mười giây đã xong. Đơn một trăm bảy mươi mốt bấm trước, rơi vào quyển đầu, chờ gần ba giây.
Người này không quen ai trong công ty kia, cũng chẳng đòi thứ tự gì. Chỉ là mã đơn trúng phải quyển đang kẹt.
Cả buổi có ba mươi tám khách lẻ như vậy, phải đợi hơn một giây vì một yêu cầu không phải của mình. Họ gọi lên than chậm, bạn mở màn hình ra thì thấy hai bếp đang rảnh, chẳng hiểu họ đang than chuyện gì.
Vậy là cái key này to quá, nó kéo cả trăm suất về một chỗ rồi đè lên người đứng cạnh. Thử cắt nó ra cho thật nhỏ xem.

## 11 · cat-nho-qua · Cắt nhỏ, mất thứ tự
Hình: Trăm thẻ tản ra ba quyển đều hơn, hàng chờ xẹp. Rồi 29 thẻ của công ty nháy vàng vì bị vượt.
Bạn cho suất của công ty dùng mã đơn, giống hệt khách lẻ. Trăm suất tản ra khắp ba quyển, và hàng chờ xẹp xuống ngay. Ai cũng vậy, chờ lâu nhất chỉ chừng ba phần mười giây. Khách vừa ngừng gọi thì bếp cũng vừa xong việc.
Đang mừng thì công ty gọi.
Trong một trăm suất, có hai mươi chín suất bị suất đặt sau vượt lên. Đúng cái chuyện họ đã dặn từ đầu.
Cũng phải thôi. Mỗi suất giờ là một key riêng, tức là mình vừa nói với Kafka rằng suất nào đi đường nấy, không ai cần đi với ai. Nó làm đúng lời mình nói.
Key to thì kẹt, key nhỏ thì loạn. Tới đây dễ nản, tưởng là phải chọn một bên mà chịu.
Nhưng có một câu mà từ đầu tới giờ bạn chưa hỏi công ty.

## 12 · hoi-lai · Thứ tự để làm gì?
Hình: Xe đẩy cơm dừng ở từng tầng. Key ghép: công ty + tầng. Các thẻ cùng tầng đi chung một màu.
Bạn gọi lại cho họ: chị ơi, bên mình cần đúng thứ tự để làm gì vậy?
Chị bên kia cười. À, cơm đưa tới thì bên chị mang lên theo từng tầng. Người cùng tầng ngồi ăn chung, ai đặt trước mà thấy người đặt sau cầm hộp cơm thì khó chịu. Chứ tầng hai với tầng năm có thấy mặt nhau đâu mà so.
Té ra chưa bao giờ có một hàng trăm người cả. Có năm hàng, mỗi tầng một hàng.
Bạn đổi key thành mã công ty kèm số tầng, rồi chạy lại buổi trưa đó. Trong từng tầng, không suất nào bị vượt. Người chờ lâu nhất cũng chỉ hơn nửa giây, và không còn khách lẻ nào phải đợi quá một giây.
Nếu đem cả công ty ra xếp chung thì vẫn có bốn mươi bốn suất bị tầng khác vượt. Cái đó chấp nhận được, vì chính họ nói là không cần.
Còn một chuyện nhỏ nữa. Năm tầng, ba quyển, bạn tưởng quyển nào cũng có phần. Vậy mà ba tầng vào quyển giữa, hai tầng vào quyển cuối, quyển đầu chẳng có tầng nào. Phép tính ra sao thì chịu vậy, nó đâu biết quyển nào đang rảnh. May là hai quyển chia nhau cũng đủ hết kẹt.
Bạn tắt máy, mang kết quả lên khoe sếp.

## 13 · nho-ma-du · Nhóm nhỏ nhất còn đủ
Hình: Ba vòng tròn lồng nhau: công ty, tầng, đơn. Vòng "tầng" sáng lên. Rồi một người bước từ tầng 2 sang tầng 5.
Sếp nghe xong hỏi: thế lần sau gặp khách khác, làm sao em biết phải lấy cái gì làm key?
Bạn kể lại cho sếp hai lần vấp vừa rồi. Lần trước mình không nói gì, dòng đặt với dòng hủy lạc nhau. Lần sau mình nói quá tay, bắt trăm người đứng chung một hàng trong khi họ chỉ cần đứng theo tầng.
Nên trước khi chọn key, em sẽ hỏi: những việc nào bắt buộc phải theo thứ tự với nhau? Rồi lấy cái nhóm nhỏ nhất mà vẫn đủ. Với chuyện đặt rồi hủy, nhóm đó là một đơn. Với công ty này, nhóm đó là một tầng.
Sếp vặn lại: thế có anh nào đang đặt ở tầng hai rồi chuyển chỗ lên tầng năm thì sao?
Câu này hay. Mình chưa chạy thử, nhưng tầng đổi thì key đổi, những dòng sau có thể sang quyển khác, và lại lạc nhau y như đơn ba mươi tám. Nên key phải là thứ ít thay đổi trong lúc công việc còn dở. Mã đơn thì đặt ra một lần là giữ tới cuối.
Sếp có vẻ chịu. Rồi sếp nói câu mà bạn hơi ngán: tháng sau đông lắm, em thêm cho anh quyển thứ tư nhé, thêm luôn trong giờ bán cũng được.

## 14 · quyen-thu-tu · Thêm quyển thứ tư
Hình: Hàng chờ dài ra ở ba quyển. Bếp thứ tư đứng đợi. Quyển 3 xuất hiện giữa buổi. Lưới đơn hiện lại 8 ô đỏ.
Thêm quyển thì Kafka cho phép, không cần đóng cửa. Mình thử đúng như sếp muốn.
Quay lại chuyện đặt, thêm món, rồi hủy, với key là mã đơn, cái cách vừa cho ra bảng trắng trơn. Lần này khách bấm nhanh gấp đôi, bếp làm không kịp nên hàng chờ cứ dài ra. Người bếp thứ tư đã đứng sẵn, chỉ thiếu sổ. Tới giữa buổi, mình thêm quyển thứ tư.
Thêm xong cũng chưa đỡ ngay. Hơn sáu giây sau người thứ tư mới được giao sổ. Trong lúc chia lại quyển, có người làm xong phần của mình rồi mà vẫn phải đứng chờ gần bốn giây.
Chậm thì còn chịu được. Nhưng cuối buổi nhìn lên bảng, mình thấy tám đơn. Tám khách đã hủy, món vẫn ra. Key vẫn là mã đơn, ghi đầy đủ, không dòng nào bỏ trống. Mình chạy một buổi y hệt mà giữ nguyên ba quyển, thì không đơn nào sai.
Lỗi cũ quay lại, mà lần này bạn chẳng quên gì hết.

## 15 · don-151 · Đơn 151 đổi quyển
Hình: Phát lại lượt chạy thật. Đơn 151: "đặt" ở quyển 2 dòng 161, "thêm" ở dòng 170. Quyển 3 mở ra, "hủy" rơi vào quyển 1 và được đọc trước.
Đơn một trăm năm mươi mốt, khách đặt món, vào quyển cuối. Nhắn thêm món, cũng quyển cuối. Lúc ấy mới có ba quyển.
Rồi quyển thứ tư được thêm vào. Khách bấm hủy, và dòng hủy nhảy sang quyển giữa.
Khoan đã, quyển giữa là quyển cũ mà? Thêm quyển mới thì mấy quyển cũ phải y nguyên chứ.
Không phải vậy. Ứng dụng chọn quyển bằng cách lấy key ra tính, và phép tính đó có dùng tới số quyển. Ba thành bốn là kết quả đổi. Hai trăm bốn mươi mã đơn thì một trăm tám mươi mã đổi chỗ, tức là ba phần tư. Quá nửa số đó chẳng sang quyển mới, mà nhảy loanh quanh giữa ba quyển cũ.
Còn những dòng đã ghi thì nằm yên, Kafka không dời chúng đi đâu cả. Dòng đặt của khách vẫn đang xếp hàng trong quyển cuối, trong khi dòng hủy sang quyển giữa và được đọc trước tới hai giây.
Y như đơn ba mươi tám. Lúc thêm quyển có hai mươi sáu khách đang đặt dở, tám người dính.
Vậy muốn thêm quyển mà không ai dính thì làm thế nào?

## 16 · lam-het-so-cu · Làm hết sổ cũ
Hình: Cửa nhận đơn đóng, ba quyển cũ cạn dần về 0, quyển 3 mở ra, cửa mở lại. Đồng hồ khách đợi 5,6 giây.
Tám đơn kia sai vì dòng cũ còn nằm chờ mà dòng mới đã sang chỗ khác. Vậy thì đừng để còn dòng cũ nào nằm chờ.
Mình thử thêm một buổi. Tới giữa chừng thì ngừng nhận đơn, để bếp làm cho hết ba quyển đang có. Hết rồi mới thêm quyển thứ tư, đợi mọi bên cùng thấy đủ bốn quyển, rồi mở cửa nhận tiếp.
Mã đơn vẫn đổi chỗ y như trước. Vẫn có mười bảy khách bị xé đơn ra hai quyển. Nhưng không ai bị sai, vì lúc dòng hủy của họ được ghi thì dòng đặt đã nằm trên bảng từ lâu.
Cái giá là hơn năm giây rưỡi khách bấm mà không đặt được. Đó là mình đã cài cho các bên cứ hai giây hỏi lại số quyển, còn mặc định của Kafka tới năm phút. Mà hàng chờ càng dài thì cửa càng phải đóng lâu.
Nên tốt nhất là đừng để phải thêm. Hôm mở bộ sổ, bạn nghĩ luôn tới ngày đông nhất của năm sau, rồi mở dư ra một ít. Quyển dư thì một người ôm hai quyển cũng được. Còn quyển thiếu thì tới lúc cần thêm, thường cũng là lúc quán đông nhất và sổ cũ đang dày nhất.

## 17 · doc-lai · Trước đó có ai nữa?
Hình: Bàn trống giờ có khách mới. Chị quản lý chỉ vào chồng sổ cũ. Một dải đánh dấu trượt ngược lên đầu quyển, dải của bếp đứng yên.
Chiều hôm đó bạn ngồi lại với chị quản lý, trả lời cái câu hồi trưa: khách hủy rồi sao bếp vẫn nấu.
Dòng hủy có tới bếp, chị ạ. Nó tới sớm quá, lúc dòng đặt còn kẹt ở quyển khác. Em quên nói với Kafka là hai dòng đó phải đi cùng nhau, giờ em nói rồi. Còn sếp mà muốn thêm quyển thì chị nhắc giúp em, đừng thêm giữa giờ trưa.
Bạn nào muốn tự tay làm lạc một đơn như vậy thì chạy lại được, hướng dẫn mình để ở phần mô tả.
Chị gật đầu, rồi hỏi thêm một câu: thế mấy hôm trước, còn bàn nào bị nấu oan như vậy nữa không em?
Bạn định nói là không biết. Rồi bạn nhớ ra, sổ của mấy hôm trước vẫn còn đó. Đọc xong thì chữ có mất đi đâu. Chỉ cần viết một ứng dụng nhỏ, lật lại từ trang đầu, dò xem đơn nào có dòng đặt với dòng hủy nằm khác quyển.
Vừa đặt tay lên bàn phím, bạn khựng lại. Bếp cũng đang đọc chính bộ sổ này. Hai bên cùng đọc, mình kéo ngược về đầu, lỡ bếp cũng bị kéo theo rồi nấu lại hết đồ ăn của hôm qua thì sao?
Bài sau mình kể tiếp.
