# Khách hủy rồi, sao bếp vẫn nấu? Chọn key để Kafka giữ đúng thứ tự

Góc mở: món đã hủy mà vẫn bưng ra. Dòng hủy có trong sổ, bếp có đọc, không ai báo lỗi. Điều tra xong chuyện đó mới tới công ty đặt trăm suất.

## 1 · ban-khong-nguoi · Hủy rồi, vẫn nấu · empty_table
Hình: Bàn đầy món bốc khói, ghế trống. Điện thoại khách hiện dấu hủy. Cái bảng treo tường vẫn có tên bàn.
Mười hai giờ trưa, bếp bưng ra một bàn đồ ăn nóng hổi. Bàn không có ai ngồi.
Chị quản lý gọi cho khách. Đầu dây bên kia ngạc nhiên lắm: em hủy từ sáng rồi mà. Đặt xong em mới nhớ trưa nay có họp, nên em bấm hủy luôn, máy còn báo thành công đàng hoàng.
Chị quay vào hỏi bếp. Bếp chỉ lên cái bảng treo tường, trên đó có tên bàn này, có đủ món, không thấy ai ghi chữ hủy nào hết. Có tên thì bếp nấu.
Khách không sai, bếp cũng không sai. Vậy là mọi người cùng quay sang nhìn bạn, người viết phần mềm.
Chắc cái dòng hủy bị rơi ở đâu đó giữa đường. Bạn mở máy lên tìm chỗ nó rơi.

## 2 · dong-huy-van-con · Dòng hủy vẫn còn · cancel_found
Hình: Ba quyển sổ mở ra. Kính lúp dừng ở một dòng hủy, dấu đã đọc sáng xanh bên cạnh.
Quán này nhận đơn qua Kafka. Bạn cứ hình dung Kafka như một bộ sổ chung, chia làm ba quyển. Khách bấm gì trên điện thoại, ứng dụng ghi thành một dòng vào cuối một quyển nào đó. Trong bếp có ba người, mỗi người ôm một quyển, đọc lần lượt từ trên xuống, tới đâu thì dời dải đánh dấu tới đó.
Đơn hôm nay là đơn đặt trước. Bếp đọc tới dòng nào thì chép lên cái bảng chung, tới giờ mới nhìn bảng mà nấu.
Bạn lật sổ, và dòng hủy nằm ngay đó. Đúng mã đơn, đúng giờ khách bấm. Chẳng có gì rơi giữa đường cả.
Hay là bếp đọc sót? Cũng không phải. Bếp có đọc dòng ấy, đọc đúng một lần, đọc từ sáng sớm. Bếp còn ghi lại một câu: không thấy đơn này trên bảng, bỏ qua.
Lạ nhỉ. Đơn ấy đang nằm chình ình trên bảng, sao lúc đó bếp lại không thấy?

## 3 · dung-lai · 240 khách cùng hủy · rerun
Hình: Lưới 240 ô chạy theo lượt thật, ô nào còn trên bảng thì sáng đỏ. Cuối buổi còn 39 ô.
Mình dựng lại chuyện này rồi cho chạy thật. Hai trăm bốn mươi khách, ai cũng làm đúng ba việc: đặt món, nhắn thêm một món, rồi đổi ý, hủy. Từ lúc đặt tới lúc hủy chỉ chừng một giây.
Khách nào cũng hủy, nên đáp án biết trước rồi. Nếu mọi thứ đúng, cái bảng cuối buổi phải trắng trơn, và bếp được nghỉ trưa sớm.
Ba bếp cộng lại mỗi giây đọc được sáu mươi dòng, còn sổ mỗi giây chỉ thêm bốn mươi dòng. Dư sức.
Hết buổi, mình nhìn lên bảng. Còn ba mươi chín đơn. Ba mươi chín khách đã hủy mà món vẫn ra.
Đếm lại sổ thì đủ hết, bảy trăm hai mươi dòng, dòng nào cũng được đọc đúng một lần. Không có lỗi nào được báo, chỉ có mấy câu ghi là đã bỏ qua, mà chẳng ai để ý. Mình chạy thêm lượt nữa, lần này còn hai mươi sáu đơn. Con số thay đổi, nhưng lượt nào cũng có người bị.
Mình chọn ra một đơn, đi theo nó từ đầu tới cuối.

## 4 · don-38 · Đơn 38 đi đâu? · order_38
Hình: Phát lại lượt chạy thật. Đơn 38: đặt ở quyển 0 dòng 93, thêm ở dòng 109, hủy ở quyển 1 dòng 2. Đồng hồ 3,9 rồi 5,2 giây.
Đơn số ba mươi tám. Khách đặt món, dòng đó được ghi vào quyển đầu, ở dòng chín mươi ba. Khách nhắn thêm món, cũng vào quyển đầu, dưới đó một quãng.
Rồi khách bấm hủy. Dòng hủy lại nằm ở quyển giữa, dòng số hai.
Bạn thử đứng vào chỗ hai người bếp mà xem. Người ôm quyển đầu đang có một hàng dài chưa làm xong, dòng đặt món của khách nằm tít phía dưới. Người ôm quyển giữa thì vừa mới có việc, quyển còn trắng, liếc cái là tới dòng hủy.
Người ôm quyển giữa đọc: hủy đơn ba mươi tám. Ngó lên bảng, chưa có đơn ba mươi tám nào. Thì bỏ qua thôi, biết hủy cái gì bây giờ.
Lúc đó là ba phẩy chín giây tính từ đầu buổi. Tới năm phẩy hai giây, người bếp kia mới lần xuống được dòng chín mươi ba, và cẩn thận chép lên bảng: đơn ba mươi tám, có khách đặt.
Từ đó tới trưa, không còn dòng hủy nào nữa để mà gỡ nó xuống.
Ai cũng làm đúng thứ tự trong quyển của mình. Kafka cũng chỉ hứa có vậy: đúng thứ tự trong một quyển. Còn quyển này nhanh hay chậm hơn quyển kia thì nó không hứa gì.
Vậy ai đã đem một đơn hàng xé ra bỏ vào hai quyển?

## 5 · key-trong · Khi để trống key · empty_key
Hình: Thẻ đơn có ô key trống. Thẻ đổ liền vào quyển 0 tới 132 dòng, hai quyển kia trắng. Luồng thẻ đổi sang quyển 1, thẻ hủy của đơn 38 rơi theo.
Người chọn quyển là ứng dụng đặt món, ngay lúc ghi. Mỗi dòng gửi đi có một chỗ để ghi key. Có key thì ứng dụng nhìn vào đó mà chọn, cùng một key thì cứ vào cùng một quyển.
Bạn mở một dòng ra xem. Bài trước, chỗ này có mã đơn. Còn phần đặt trước này thì bỏ trống.
Hồi viết phần này, bạn đinh ninh là không ghi key thì Kafka tự chia đều, dòng này quyển đầu, dòng sau quyển giữa, cứ thế xoay vòng. Mình nhìn lại sổ thì không phải vậy. Một trăm ba mươi hai dòng đầu tiên của buổi vào hết quyển đầu. Hai quyển kia trắng tinh.
Đó là vì bên gửi muốn gom nhiều dòng đi chung một chuyến cho đỡ tốn công. Nó chọn đại một quyển rồi bám lấy, ghi đủ một lượng dữ liệu mới đổi sang quyển khác. Dòng của mình ngắn ngủn nên hơn trăm dòng nó mới đổi.
Vậy nên ba bếp dư sức mà vẫn có lúc hơn trăm dòng nằm đợi ở một quyển.
Còn đơn ba mươi tám thì xui đúng chỗ giao nhau. Lúc khách đặt món, ứng dụng còn đang bám quyển đầu. Lúc khách bấm hủy, nó vừa đổi sang quyển giữa.
Mà đó mới là một máy gửi thôi. Quán thật đâu chỉ chạy ứng dụng trên một máy.

## 6 · lac-ma-chua-sai · Lạc quyển, chưa chắc sai · three_machines
Hình: Ba máy gửi cùng đổ vào ba quyển. 240 ô: 180 ô viền vàng, trong đó 82 ô chuyển đỏ.
Mình cho ứng dụng đặt món chạy trên ba máy, như ngoài đời hay làm. Khách bấm đặt thì trúng máy này, bấm hủy lại trúng máy kia. Mà mỗi máy tự chọn quyển theo ý nó.
Lần này có tới một trăm tám mươi đơn bị xé ra nhiều quyển, ba phần tư số khách. Vậy mà đếm lại, chỉ có tám mươi hai đơn bị làm sai thứ tự.
Gần trăm đơn còn lại cũng bị xé, sao không hề hấn gì?
Vì dòng đặt của họ may mắn rơi vào quyển vắng, ghi xong là được đọc liền. Lúc dòng hủy tới thì tên họ đã nằm trên bảng rồi. Muốn sai thì phải đủ hai chuyện cùng lúc: đơn bị xé, và dòng đi trước lại kẹt trong một quyển đang ứ.
Chỗ này mới đáng sợ. Mình ép khách bấm hủy sau một giây nên lỗi hiện ra hàng loạt. Ngoài đời, khách đặt xong vài phút sau mới hủy, bếp lại không ứ, thì có khi cả tháng không ai thấy gì. Rồi đúng hôm đông nhất, bàn đồ ăn kia mới được bưng ra.
Lỗi đã có sẵn từ ngày đầu, chỉ chờ một hôm đông khách. Giờ sửa nó ở đâu?

## 7 · ghi-ma-don · Key là mã đơn · order_key
Hình: Ô key trống được điền mã đơn. Ba thẻ của một đơn cùng rơi vào một quyển. Lưới 240 ô tắt hết.
Có người sẽ bảo, dặn bếp cẩn thận hơn, gặp dòng hủy của đơn chưa thấy thì ghi tạm ra giấy. Cách đó cũng có lý. Nhưng gỡ từ chỗ ghi thì nhẹ hơn.
Bạn điền mã đơn vào cái ô key đang trống.
Khách vẫn bấm y như cũ, ứng dụng vẫn chạy ba máy, bếp không sửa chữ nào.
Hết buổi, cái bảng trắng trơn. Không đơn nào bị xé, khách nào hủy rồi thì bếp không nấu nữa. Chạy lại lượt nữa cũng vậy.
Hàng chờ cũng dễ thở hơn hẳn. Ba quyển có quyển dày quyển mỏng, nhưng quyển nào cũng có việc.
Để ý xem mình vừa nói gì với Kafka. Mình đâu có dặn nó xếp cả buổi trưa thành một hàng. Key chỉ là một lời dặn: mấy dòng này là người một nhà, đừng tách chúng ra.
Chị quản lý vui, sếp cũng vui. Sếp còn hứng lên: vậy bữa nào đông, anh thêm một quyển nữa cho nhanh nhé? Bạn gật bừa, nghĩ bụng có key lo hết rồi. Cái gật đó lát nữa bạn sẽ thấy tiếc.
Còn bây giờ thì có điện thoại, từ khách sộp nhất của quán.

## 8 · tram-suat · Công ty đặt trăm suất · company
Hình: Tòa nhà năm tầng sáng đèn. Trăm thẻ suất ăn đi về quán. Ô key được điền mã công ty.
Gần quán có một công ty, trưa nào cũng đặt trăm suất cho năm tầng nhân viên. Họ chỉ có một yêu cầu: suất nào đặt trước thì phải ra trước. Tuần rồi có người đặt sớm mà ăn sau, phàn nàn dữ lắm.
Bạn vừa sửa xong vụ kia nên tự tin. Các dòng phải theo thứ tự với nhau thì cho chung một key, chứ gì nữa. Ở đây cả trăm suất đều phải theo thứ tự với nhau. Vậy lấy luôn mã công ty làm key, trăm suất vào một quyển, một người bếp đọc từ trên xuống.
Mình dựng một buổi trưa để thử. Sáu giây, hai trăm bốn mươi suất. Một trăm suất của công ty dồn vào khoảng giữa buổi, phần còn lại là khách lẻ gọi rải rác, vẫn dùng mã đơn như vừa sửa. Buổi này bếp đọc tới đâu nấu luôn tới đó.
Thứ tự thì đúng y như công ty muốn. Nhưng ở ngoài quầy, có người bắt đầu khó chịu.

## 9 · quyen-phinh · Một quyển phình ra · hot_partition
Hình: Hai khách bấm cách nhau hai phần trăm giây, đơn 171 và 172. Phát lại lượt thật: quyển 0 dày lên, 55 dòng đợi. Hai đồng hồ: 2,9 giây và dưới 0,1 giây.
Chị Lan với anh Phú đứng cạnh nhau, tình cờ bấm đặt món gần như cùng lúc. Chị Lan bấm trước, sớm hơn chưa tới một cái chớp mắt. Món của anh Phú xong gần như tức thì. Còn chị Lan đợi gần ba giây, tức là gần nửa cái giờ trưa thu nhỏ này.
Chị vào quầy hỏi rất nhẹ nhàng: em ơi, chị làm gì sai à?
Bạn mở sổ ra. Từ lúc công ty bắt đầu đặt, quyển đầu dày lên thấy rõ, có lúc năm mươi lăm suất đợi. Hai quyển kia chưa bao giờ quá sáu. Người bếp ôm quyển đầu làm không ngẩng mặt lên, hai người còn lại thì ngồi chơi nhiều hơn là làm.
Mã đơn của chị Lan tính ra trúng ngay quyển đầu. Chị không quen ai trong công ty kia, cũng chẳng đòi thứ tự gì, chỉ xui là đứng sau lưng họ. Cả buổi có ba mươi tám khách lẻ phải đợi hơn một giây như vậy.
Dân trong nghề gọi cảnh này là partition nóng, một quyển nóng rực trong khi mấy quyển bên cạnh nguội tanh. Bạn có mở mười quyển, trăm suất kia vẫn chui vào đúng một chỗ.
Vậy là cái key này to quá. Thử cắt nó ra cho thật nhỏ xem.

## 10 · cat-nho-qua · Cắt nhỏ, mất thứ tự · split_small
Hình: Trăm thẻ tản ra ba quyển, hàng chờ xẹp. Rồi 29 thẻ của công ty nháy vàng vì bị vượt.
Bạn cho suất của công ty dùng mã đơn, giống hệt khách lẻ. Trăm suất tản ra khắp ba quyển, và hàng chờ xẹp xuống ngay. Ai cũng vậy, chờ lâu nhất chỉ chừng ba phần mười giây. Khách vừa ngừng gọi thì bếp cũng vừa xong việc.
Đang mừng thì công ty gọi.
Trong một trăm suất, có hai mươi chín suất bị suất đặt sau vượt lên. Đúng cái chuyện họ đã dặn phải tránh từ đầu.
Cũng phải thôi. Mỗi suất giờ là một key riêng, tức là mình vừa nói với Kafka rằng suất nào đi đường nấy, không ai cần đi với ai. Nó làm đúng lời mình nói.
Key to thì kẹt, key nhỏ thì loạn. Tới đây dễ nản, tưởng là phải chọn một bên mà chịu.
Nhưng có một câu mà từ đầu tới giờ bạn chưa hỏi công ty.

## 11 · hoi-lai · Thứ tự để làm gì? · ask_again
Hình: Xe đẩy cơm dừng ở từng tầng. Trong 29 thẻ bị vượt, 9 thẻ bị người cùng tầng vượt. Key ghép: công ty và tầng.
Bạn gọi lại cho họ: chị ơi, bên chị cần đúng thứ tự để làm gì vậy?
Chị bên kia cười. À, cơm đưa tới thì tụi chị mang lên theo từng tầng. Người cùng tầng ngồi ăn chung, ai đặt trước mà thấy người đặt sau cầm hộp cơm thì khó chịu. Chứ tầng hai với tầng năm có thấy mặt nhau đâu mà so.
Bạn dò lại hai mươi chín suất hồi nãy, xem ai vượt ai. Chỉ có chín suất bị chính người cùng tầng vượt. Còn lại là tầng này vượt tầng kia, có ai biết đâu mà buồn.
Té ra chưa bao giờ có một hàng trăm người cả. Có năm hàng, mỗi tầng một hàng.
Bạn đổi key thành mã công ty kèm số tầng, rồi chạy lại buổi trưa đó. Trong từng tầng, không suất nào bị vượt. Người chờ lâu nhất cũng chỉ hơn nửa giây, và không còn ai phải đợi như chị Lan nữa.
Mà năm tầng ấy chia vào ba quyển cũng chẳng đều, có quyển không được tầng nào. Key đâu biết nhìn xem quyển nào đang rảnh. May là chừng đó đã đủ hết kẹt.
Bạn mang kết quả lên khoe sếp, và sếp nhớ ngay tới cái gật đầu hôm nọ.

## 12 · nho-ma-du · Gom vừa đủ · smallest_group
Hình: Ba vòng tròn lồng nhau: công ty, tầng, đơn. Rồi một người bước từ tầng 2 sang tầng 5.
Sếp bảo: hay quá, quán đang đông đây, thêm luôn cho anh quyển thứ tư nhé, thêm trong giờ bán cũng được.
Bạn chưa kịp trả lời thì sếp hỏi thêm: mà lần sau gặp khách khác, làm sao em biết phải lấy cái gì làm key?
Bạn đáp: em sẽ hỏi trước, những việc nào mà làm ngược là có người chịu thiệt. Rồi em gom đúng những việc đó lại, không gom thêm. Với chuyện đặt rồi hủy, nhóm đó là một đơn. Với công ty này, nhóm đó là một tầng.
Sếp vặn lại: thế có anh nào đang đặt ở tầng hai rồi chuyển chỗ lên tầng năm thì sao?
Câu này hay. Mình chưa chạy thử, nhưng tầng đổi thì key đổi, những dòng sau có thể sang quyển khác, và lại lạc nhau y như đơn ba mươi tám. Nên key phải là thứ ít thay đổi trong lúc công việc còn dở.
Còn mã đơn thì chẳng bao giờ đổi. Vậy key là mã đơn rồi, thêm một quyển sổ thì có gì mà sợ?

## 13 · quyen-thu-tu · Thêm quyển thứ tư · fourth_book
Hình: Hàng chờ dài ra ở ba quyển. Bếp thứ tư đứng đợi. Quyển 3 xuất hiện giữa buổi. Lưới đơn hiện lại 8 ô đỏ.
Kafka cho thêm quyển ngay lúc đang chạy, không cần đóng cửa. Mình thử đúng như sếp muốn.
Mình lấy lại buổi khách nào cũng đặt rồi hủy, key là mã đơn đàng hoàng. Lần này khách bấm nhanh gấp đôi, bếp làm không kịp nên hàng chờ cứ dài ra. Người bếp thứ tư đã đứng sẵn, chỉ thiếu sổ. Tới giữa buổi, mình thêm quyển thứ tư.
Thêm xong cũng chưa đỡ ngay. Phải năm, sáu giây sau người thứ tư mới được giao sổ. Mình chạy hai lượt, có lượt cả buổi chẳng xong sớm hơn chút nào.
Và cuối buổi, trên bảng còn tám đơn. Tám khách đã hủy, món vẫn ra.
Key ghi đầy đủ, không dòng nào bỏ trống. Còn một buổi y hệt mà giữ nguyên ba quyển, thì không đơn nào sai.
Lỗi cũ quay lại, mà lần này bạn chẳng quên gì hết.

## 14 · don-151 · Đơn 151 đổi quyển · order_151
Hình: Phát lại lượt chạy thật. Đơn 151: đặt ở quyển 2 dòng 161, thêm ở dòng 170. Quyển 3 mở ra, dòng hủy rơi vào quyển 1 và được đọc trước.
Mình lần theo đơn một trăm năm mươi mốt, thấy y như đơn ba mươi tám. Dòng đặt nằm ở quyển cuối, còn đang xếp hàng. Dòng hủy lại sang quyển giữa.
Khoan đã, quyển giữa là quyển cũ mà? Thêm quyển mới thì mấy quyển cũ phải y nguyên chứ.
Không phải vậy. Ứng dụng biến key thành một con số thật to, chia cho số quyển, rồi lấy phần dư. Chẳng hạn số mười, chia ba thì dư một, chia bốn lại dư hai. Đếm cả buổi thì ba phần tư số mã đơn đổi chỗ, mà nhiều mã chỉ nhảy loanh quanh giữa mấy quyển cũ.
Còn những dòng đã ghi thì nằm yên, Kafka không dời chúng đi đâu cả.
Đơn nào xong xuôi trước lúc đổi thì không sao. Đơn nào bắt đầu sau khi các máy đều thấy quyển mới cũng không sao. Chỉ những người đang đặt dở mới có thể dính, dòng đầu ở nhà cũ, dòng cuối sang nhà mới. Tám người kia là như vậy.
Cùng key thì cùng quyển, câu đó vẫn đúng. Chỉ là nó có một vế nhỏ hay bị quên: miễn là số quyển đừng đổi.
Vậy muốn thêm quyển mà không ai dính thì làm thế nào?

## 15 · lam-het-so-cu · Làm hết sổ cũ · drain_first
Hình: Cửa nhận đơn đóng, ba quyển cũ cạn dần về 0, quyển 3 mở ra, cửa mở lại. Đồng hồ khách đợi 5,6 giây.
Tám đơn kia sai vì dòng cũ còn nằm chờ mà dòng mới đã sang chỗ khác. Vậy thì đừng để còn dòng cũ nào nằm chờ.
Mình thử thêm một buổi. Tới giữa chừng thì ngừng nhận đơn, để bếp làm cho hết ba quyển đang có. Hết rồi mới thêm quyển thứ tư, đợi mọi bên cùng thấy đủ bốn quyển, rồi mở cửa nhận tiếp.
Mã đơn vẫn đổi chỗ y như trước. Nhưng không ai bị sai, vì lúc dòng hủy được ghi thì dòng đặt đã nằm trên bảng từ lâu.
Cái giá là hơn năm giây rưỡi khách bấm mà không đặt được. Chỉ mất chừng đó là nhờ mình đã chỉnh cho ứng dụng với bếp cứ hai giây lại hỏi Kafka xem có quyển mới chưa. Cứ để mặc định thì có khi năm phút sau mới biết, cái này mình chưa thử.
Nên tốt nhất là đừng để phải thêm. Hôm mở bộ sổ, bạn nghĩ luôn tới ngày đông nhất của năm sau, rồi mở dư ra một ít. Dư thì một người ôm hai quyển cũng được. Còn thiếu thì tới lúc cần thêm, thường cũng là lúc quán đông nhất và sổ cũ đang dày nhất.

## 16 · doc-lai · Trước đó có ai nữa? · before_that
Hình: Bàn trống giờ có khách mới. Chồng sổ cũ. Một dải đánh dấu trượt ngược lên đầu quyển, dải của bếp đứng yên với dấu hỏi.
Mấy hôm sau, bạn ngồi lại với chị quản lý, trả lời cái câu chị hỏi hôm đó: khách hủy rồi sao bếp vẫn nấu.
Dòng hủy có tới bếp, chị ạ. Nó tới sớm quá, lúc dòng đặt còn kẹt ở quyển khác. Em quên nói với Kafka là hai dòng đó phải đi cùng nhau, giờ em nói rồi. Còn sếp mà muốn thêm quyển thì chị nhắc giúp em, đừng thêm giữa giờ trưa.
Chị gật đầu, rồi hỏi thêm một câu: thế trước hôm đó, còn bàn nào bị nấu oan như vậy nữa không em?
Bạn định nói là không biết. Rồi bạn nhớ ra, sổ của những hôm trước vẫn còn đó. Đọc xong thì chữ có mất đi đâu. Chỉ cần viết một ứng dụng nhỏ, lật lại từ trang đầu, dò xem đơn nào có dòng hủy nằm khác quyển với dòng đặt, rồi gọi hỏi từng người.
Vừa đặt tay lên bàn phím, bạn khựng lại. Bếp cũng đang đọc chính bộ sổ này. Lỡ mình kéo nhầm dải đánh dấu của bếp, thì cả quán nấu lại từ đầu tuần à?
Bài sau mình kể tiếp. Còn bạn nào muốn tự tay làm lạc một đơn như hôm nay thì chạy lại được, hướng dẫn mình để ở phần mô tả.
