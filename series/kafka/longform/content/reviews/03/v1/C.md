# Thêm một quyển sổ giữa giờ trưa, tám đơn đã hủy vẫn được nấu. Chọn key trong Kafka

Góc mở: một thay đổi tưởng vô hại. Quán đông, có người mở thêm quyển sổ cho nhanh, thế là tám đơn khách đã hủy vẫn ra món. Phần mềm không ai động vào. Lần ngược từ đó về cách quyển được chọn, rồi tới cách chọn key.

## 1 · tam-phan-com · Đã hủy, vẫn nấu
Hình: Quầy trả món, tám phần cơm nằm trơ, không ai nhận. Điện thoại khách hiện "đã hủy". Ba quyển sổ, một bàn tay đặt thêm quyển thứ tư.
Hết giờ trưa, trên quầy còn tám phần cơm không ai tới lấy.
Chị quản lý gọi cho từng khách. Người đầu tiên bảo: ơ, em hủy rồi mà. Người thứ hai cũng nói vậy. Gọi hết tám người, cả tám đều đã bấm hủy từ sớm, trên điện thoại của họ vẫn còn chữ đã hủy.
Chị quay sang bạn: phần mềm hôm nay có sửa gì không em?
Không. Cả tuần nay chưa ai sửa một chữ nào.
Hỏi quanh một vòng thì chỉ có đúng một chuyện khác ngày thường. Quán có ba quyển sổ ghi đơn mà tới bốn bếp, nên bếp thứ tư ngồi không. Giữa trưa đơn dồn về, một bạn trong nhóm thấy sốt ruột, bèn mở thêm quyển thứ tư cho bếp ấy có việc.
Chỉ thêm một quyển sổ trắng thôi. Ba quyển cũ còn nguyên đó, chẳng ai xé trang nào. Vậy thì làm sao một quyển sổ trắng lại nấu ra được tám phần cơm?

## 2 · khong-mat-dong · Không mất dòng nào
Hình: 720 vạch nhỏ, vạch nào cũng được tích đúng một lần. Bảng chung hiện dần các đơn, dòng hủy tới thì gạch đi.
Quán này nhận đơn bằng Kafka. Khách bấm gì trên điện thoại thì ứng dụng ghi một dòng vào sổ, rồi bếp mở sổ ra đọc. Sổ chia làm nhiều quyển, mỗi quyển một bếp cầm.
Buổi đó là đơn đặt trước, nên bếp chưa nấu ngay. Đọc thấy dòng đặt thì ghi đơn lên một cái bảng chung, đọc thấy dòng hủy thì gạch đơn đi. Tới giờ, bảng còn đơn nào thì nấu đơn đó.
Mình dựng lại buổi trưa ấy, thu nhỏ rồi cho chạy thật. Hai trăm bốn mươi khách, ai cũng đặt, ai cũng nhắn thêm một món, rồi ai cũng hủy. Làm vậy cho dễ bắt lỗi, vì nếu mọi thứ đúng thì cuối buổi cái bảng phải trống trơn.
Bảng còn đúng tám đơn.
Nghi đầu tiên là mất dòng hủy. Mình đếm lại, đủ bảy trăm hai mươi dòng, dòng nào cũng được đọc đúng một lần. Nhật ký thì sạch bong, chẳng có lấy một dòng báo lỗi.
Dòng hủy có đó, bếp cũng đã đọc. Đọc rồi mà sao vẫn nấu?

## 3 · don-151 · Đơn 151
Hình: Phát lại đơn 151: thẻ "đặt" và "thêm" nằm sâu trong quyển cuối, thẻ "hủy" ở quyển giữa. Thẻ "hủy" sáng trước, bảng trống, bếp lắc đầu. Hai giây sau thẻ "đặt" mới sáng.
Mình lôi ra một đơn trong số đó, đơn một trăm năm mươi mốt.
Khách đặt, dòng ấy nằm ở quyển cuối. Khách nhắn thêm món, dòng ấy cũng ở quyển cuối. Tới lúc khách hủy thì dòng hủy lại nằm ở quyển giữa.
Hai quyển là hai bếp cầm. Bếp ở quyển giữa đọc tới dòng hủy trước, nhìn lên bảng, chẳng thấy đơn nào tên như vậy. Không có gì để gạch thì bỏ qua, đọc tiếp dòng sau.
Hai giây sau, bếp ở quyển cuối mới lần tới dòng đặt. Bếp này cẩn thận ghi đơn lên bảng. Mà người đáng lẽ gạch nó đi thì đã đi qua mất rồi.
Cả hai bếp đều làm đúng phần mình. Trong từng quyển, dòng trên được đọc trước, dòng dưới đọc sau, không ai nhảy cóc. Kafka chỉ hứa tới đó thôi. Còn giữa hai quyển, bên nào đọc nhanh hơn thì đi trước.
Nên câu cần hỏi là câu này: cùng một đơn, cùng một khách, sao ba dòng lại không nằm chung một quyển?

## 4 · ai-chon-quyen · Ai chọn quyển?
Hình: Điện thoại cầm thẻ đơn, nhìn vào ô "key" rồi thả vào một quyển. Lần sau, ô "key" trống, điện thoại ngập ngừng.
Người chọn quyển là ứng dụng đặt món, và nó chọn ngay từ lúc ghi. Mỗi dòng gửi đi có một chỗ gọi là key. Quán này để mã đơn vào đó. Ứng dụng lấy key ra tính, được một con số, và con số ấy chỉ vào một quyển.
Cùng một mã thì tính lại bao nhiêu lần cũng ra quyển đó. Nên ba dòng của một đơn đáng lẽ phải đi cùng nhau, và mọi ngày vẫn vậy.
Hay là hôm đó có chỗ nào quên ghi mã? Key trống thì ứng dụng lấy gì mà tính?
Bạn mở lại mấy dòng của đơn một trăm năm mươi mốt. Cả ba đều có mã, rõ ràng. Vậy là chỗ này không có lỗi.
Nhưng khoan bỏ qua nó. Mình từng thấy nhiều nơi để trống key thật, và ai cũng nói một câu giống nhau: để trống thì Kafka tự chia đều, càng tốt chứ sao. Mình cũng muốn biết có tốt không, nên cho chạy thử luôn một buổi.

## 5 · key-trong · Để trống key
Hình: Phát lại buổi key trống, một máy: thẻ chảy hết vào quyển đầu, hai quyển kia trắng. Rồi dòng chảy bẻ sang quyển giữa.
Buổi này chỉ có ba quyển, ba bếp, chưa ai thêm bớt gì. Khách bấm chậm hơn buổi hồi nãy, ba bếp làm thừa sức. Chỉ khác là key bỏ trống.
Mình cứ hình dung dòng thứ nhất vào quyển đầu, dòng thứ hai vào quyển giữa, dòng thứ ba vào quyển cuối, xoay vòng như chia bài.
Nó không làm vậy. Hơn trăm dòng đầu tiên chui hết vào một quyển, hai quyển kia trắng tinh. Rồi đột nhiên nó bỏ quyển ấy, quay sang đổ vào quyển khác, cũng một mạch dài như thế.
Lý do là bên gửi thích gom nhiều dòng vào chung một chuyến cho đỡ tốn công, nên cứ bám lấy một quyển, đủ một lượng dữ liệu nhất định rồi mới đổi. Đổi sang quyển nào thì nó bốc ngẫu nhiên.
Mình chạy lại lần nữa, lần này có một quyển cả buổi chẳng nhận được dòng nào. Bếp cầm quyển ấy ngồi chơi tới lúc đóng cửa, trong khi quyển bên cạnh có lúc gần trăm rưỡi dòng xếp hàng.
Chia đều thì chưa thấy, nhưng cứ dồn cả cụm như vậy thì ba dòng của một đơn chắc là vẫn nằm gần nhau chứ?

## 6 · don-38 · Vắt qua chỗ đổi quyển
Hình: Phát lại đơn 38: "đặt" và "thêm" kẹt sâu trong quyển đầu đang dày, "hủy" rơi vào đầu quyển giữa còn mỏng. Đồng hồ 3,9 rồi 5,2.
Phần lớn thì đúng là vậy. Xui là những đơn nằm vắt ngang lúc nó đổi quyển.
Đơn ba mươi tám chẳng hạn. Dòng đặt với dòng thêm vào quyển đầu, lúc ấy đã dài gần trăm dòng, bếp đang làm toát mồ hôi. Một giây sau khách hủy. Đúng lúc đó ứng dụng vừa bỏ quyển đầu, sang quyển giữa còn mới tinh. Dòng hủy nằm gần như trên cùng, bếp mở ra là thấy ngay.
Gần bốn giây kể từ đầu buổi, dòng hủy đã đọc xong. Hơn năm giây, dòng đặt mới tới lượt. Lại một món ra cho người đã hủy.
Lượt đó hỏng ba mươi chín đơn, lượt sau hỏng hai mươi sáu. Quyển được bốc ngẫu nhiên nên mỗi lần chạy mỗi khác, bạn đừng nhớ con số làm gì.
Cái đáng nhớ là không ai báo lỗi cả. Mà đây mới chỉ có một máy gửi. Ứng dụng thật thì thường chạy vài máy cùng lúc.

## 7 · lac-chua-chac-sai · Lạc quyển, vẫn đúng
Hình: Ba điện thoại đổ thẻ vào ba quyển. Lưới 240 ô: 180 ô vàng, trong đó 82 ô chuyển đỏ.
Với ba máy, mỗi máy bám một quyển theo ý riêng của nó. Dòng đặt đi qua máy này, dòng hủy đi qua máy kia, thế là lạc nhau từ đầu.
Trong lượt đầu, một trăm tám mươi đơn bị xé ra nhiều quyển. Mình tưởng hỏng hết chừng đó, đếm lại thì chỉ có tám mươi hai đơn bị làm sai thứ tự. Gần trăm đơn kia lạc mà vẫn đúng.
Chúng đúng nhờ may. Dòng đặt ở quyển này, dòng hủy ở quyển khác, nhưng quyển có dòng đặt đang ngắn, bếp đọc tới trước, thế là êm. Muốn hỏng thì phải có thêm một điều nữa: dòng đặt kẹt trong một quyển đang ứ.
Đây mới là chỗ đáng sợ. Buổi trưa của mình bị nén lại, khách đặt xong chừng một giây là hủy. Ngoài đời vài phút sau người ta mới hủy, bếp lại đang rảnh, thì có khi cả tháng chẳng hỏng đơn nào. Tới đúng hôm đông nhất thì nó mới lòi ra, còn bạn chạy thử kiểu gì cũng thấy đúng.
Còn khi để mã đơn làm key thì sao? Cũng ba máy, cũng ba quyển, chạy hai lượt, không đơn nào lạc, không đơn nào sai.
Quán mình thì có key đàng hoàng. Vậy tám phần cơm kia vẫn chưa biết do đâu.

## 8 · phep-tinh-doi · Ba thành bốn
Hình: Lưới 240 ô tô ba màu theo quyển. Số 3 đổi thành 4, cả lưới nháy, 180 ô đổi màu.
Còn mỗi quyển sổ trắng là chưa hỏi tới. Ứng dụng tính key ra một con số. Con số ấy rất to, còn sổ thì chỉ có vài quyển, nên bước cuối nó phải chia cho số quyển rồi lấy phần dư. Ba quyển thì chia cho ba. Có người thêm một quyển, nó chia cho bốn.
Mã đơn vẫn y như cũ mà số chia thì khác, phần dư cũng khác theo.
Mình cứ tưởng chỉ một ít đơn dọn sang quyển mới, còn lại ai ở đâu ở yên đấy. Nhưng tính cho cả hai trăm bốn mươi mã thì có tới một trăm tám mươi mã đổi chỗ. Cứ bốn mã thì ba mã phải đi.
Lạ hơn nữa là đi đâu. Chỉ sáu mươi chín mã sang quyển mới. Hơn một trăm mã còn lại nhảy qua nhảy lại giữa ba quyển cũ, chẳng dính gì tới quyển vừa thêm. Đơn một trăm năm mươi mốt đi từ quyển cuối sang quyển giữa là vì thế.
Có điều, một trăm tám mươi mã đổi chỗ mà chỉ hỏng có tám đơn. Tám đơn này khác gì những đơn kia?

## 9 · don-dang-do · 26 đơn đang dở
Hình: Phát lại lúc thêm quyển. Vạch dọc "4 quyển". Đơn xong trước vạch mờ đi, đơn đến sau vạch mờ đi, còn 26 đơn vắt qua. 20 ô vàng, 8 ô đỏ.
Chúng khác ở thời điểm.
Đơn nào đã gửi đủ ba dòng trước khi đổi thì cả ba nằm chung một quyển cũ. Đơn nào bắt đầu sau khi đổi thì cả ba dòng cùng tính theo bốn quyển, cũng lại chung một chỗ. Hai loại này đều bình an.
Chỉ khổ những người đang dở tay. Đặt rồi, mà chưa kịp hủy. Đúng lúc ứng dụng biết là đã có bốn quyển, có hai mươi sáu đơn như thế. Hai mươi đơn trong số đó bị xé làm đôi, dòng đầu một nơi, dòng sau một nẻo.
Bạn sẽ hỏi, sao Kafka không dời mấy dòng cũ sang chỗ mới cho khớp? Nó không dời. Dòng đã viết vào quyển nào thì ở yên trong quyển đó, kể cả khi chưa ai đọc tới.
Mà hôm ấy các quyển cũ đang ứ. Khách bấm nhanh hơn bếp làm, dòng đặt nằm chờ dài cổ, còn dòng hủy thì rẽ sang quyển khác vắng hơn. Hai điều kia gặp nhau, và tám đơn hỏng.
Mình chạy lại, vẫn từng ấy phần cơm bị nấu nhầm.
Nghĩ mà buồn cười. Người ta chỉ thêm quyển vào lúc đông, mà lúc đông lại chính là lúc thêm quyển dễ hỏng nhất. Thôi thì ít ra giờ trưa cũng nhanh hơn chứ?

## 10 · co-nhanh-khong · Có nhanh hơn không?
Hình: Bếp thứ tư đứng tay không, đồng hồ chạy tới 6,4 thì quyển mới mới tới tay. Hai thanh "giữ ba quyển" và "thêm quyển" cùng dừng ở 15,6.
Mình bấm giờ. Để nguyên ba quyển, mười lăm phẩy sáu giây thì xong hết. Thêm quyển thứ tư, cũng mười lăm phẩy sáu giây.
Lượt sau thì sớm hơn được hơn một giây. Lúc được lúc không, chẳng ai dám hứa với sếp.
Sổ thì có ngay, nhưng bếp chưa cầm được ngay. Các bếp phải chia lại xem ai giữ quyển nào, và hơn sáu giây sau bếp thứ tư mới có sổ trong tay. Trong lúc chia lại, có bếp làm hết phần mình rồi mà vẫn phải đứng đợi gần bốn giây.
Đống dòng cũ thì vẫn nằm trong ba quyển cũ, quyển mới không đỡ được dòng nào trong đó.
Ở đây mình cài cho mọi bên cứ hai giây lại hỏi xem có mấy quyển. Mặc định của Kafka là năm phút, cái đó mình chưa thử.
Vậy là quán mất tám phần cơm để đổi lấy một thứ không chắc có. Nhưng cũng có hôm đông thật, ba quyển không đủ thật. Lúc đó phải làm sao?

## 11 · lam-het-roi-them · Làm hết rồi hãy thêm
Hình: Cửa đặt món khép lại, ba quyển cũ vơi dần tới hết, quyển thứ tư đặt vào, cửa mở. Đồng hồ nhỏ đếm 5,6 giây.
Đơn hỏng vì sổ cũ còn dở, thì mình thử làm cho nó hết dở.
Tới giữa buổi, quán ngừng nhận đơn. Bếp làm cho bằng hết ba quyển cũ. Sổ sạch rồi mới thêm quyển thứ tư, đợi mọi bên đều thấy đủ bốn quyển, rồi mới mở cửa nhận tiếp.
Mã đơn vẫn đổi chỗ y như lần trước, vẫn có đơn bị xé ra hai quyển. Nhưng không đơn nào sai. Lúc dòng hủy được viết vào quyển mới thì dòng đặt ở quyển cũ đã làm xong từ lâu, chẳng còn gì để vượt.
Cái giá là khách không đặt được món trong hơn năm giây rưỡi. Nghe thì ít, mà giờ trưa thu nhỏ của mình có chín giây thôi. Giữa trưa mà treo biển tạm nghỉ, sếp nào chịu nổi.
Thế nên việc này rẻ nhất là làm từ trước. Lúc mở bộ sổ, bạn nghĩ xem hôm đông nhất cần mấy bếp, rồi chia dư ra một chút. Bếp ít hơn quyển thì một người cầm vài quyển, chẳng sao cả.
Chị quản lý nghe xong thì gật, rồi đưa ra một tờ giấy. Vậy em tính giúp chị vụ này, tuần sau có công ty gần đây đặt cả trăm suất.

## 12 · tram-suat · Key là mã công ty
Hình: Phát lại buổi có công ty: 100 thẻ cùng màu đổ hết vào quyển đầu, quyển phình lên, 55 dòng chờ. Hai quyển kia thấp lè tè.
Chính là vụ mình để ngỏ bài trước. Trên tờ giấy có một câu gạch chân: suất nào đặt trước phải ra trước.
Muốn các dòng đi cùng nhau thì cho chúng chung một key. Khách lẻ cứ dùng mã đơn, còn trăm suất kia lấy mã công ty làm key, tất cả vào một quyển, một bếp đọc lần lượt từ trên xuống.
Mình cho chạy một buổi hai trăm bốn mươi suất, một trăm suất của công ty dồn vào khoảng giữa. Thứ tự thì hoàn hảo, không suất nào chen lên trước suất nào.
Nhưng nhìn sang mấy quyển sổ thì thấy không ổn. Một quyển nhận một trăm năm mươi hai dòng, trong khi hai quyển kia cộng lại chưa tới chín mươi. Có lúc quyển ấy năm mươi lăm dòng nằm đợi, còn bên cạnh nhiều nhất chỉ có sáu.
Bếp cầm nó làm gần như không ngơi tay. Hai bếp kia phần lớn thời gian là đứng nhìn, mà quyển đó có chủ rồi, muốn đỡ cũng không được.
Bạn nào nhanh ý sẽ bảo: thì thêm quyển. Nhưng một key thì chỉ vào được một quyển. Bạn có mở mười quyển, trăm suất kia vẫn chui vào đúng một chỗ.
Công ty đặt đông thì công ty chờ, nghe cũng công bằng. Nhưng trong quyển đó đâu chỉ có công ty.

## 13 · va-lay · Hai khách, hai số phận
Hình: Hai khách bấm gần cùng lúc. Thẻ 171 rơi vào quyển phình, thẻ 172 rơi vào quyển cuối. 172 xong ngay, 171 chờ tới 2,9 giây.
Có hai người khách lẻ, bấm đặt cách nhau hai phần trăm giây. Coi như cùng lúc.
Người bấm sau có món gần như lập tức, chưa tới một phần mười giây. Người bấm trước chờ gần ba giây.
Người bấm trước chẳng làm gì sai, cũng chẳng quen ai ở công ty kia. Chỉ là mã đơn của họ tính ra trúng cái quyển đang ngập.
Cả buổi có ba mươi tám khách lẻ dính như vậy, phải chờ quá một giây. Bên hai quyển kia thì ai cũng xong trong nháy mắt.
Dân trong nghề có tên cho cái quyển này, gọi là partition nóng. Nó khó chịu ở chỗ nhìn chung cả quán thì vẫn ổn, ba bếp cộng lại vẫn dư sức. Chỉ có một nhóm khách cứ kêu chậm, và bạn hỏi mãi cũng không ra họ có điểm gì chung. Điểm chung là nằm nhầm quyển.
Vậy thì xé trăm suất đó ra. Đằng nào mình cũng đang có sẵn mã đơn.

## 14 · ma-don · Hết ùn, lộn xộn
Hình: Vẫn trăm thẻ cùng màu, giờ tỏa ra ba quyển. Hàng chờ thấp. Rồi vài thẻ của công ty nhảy lên trước thẻ khác, 29 thẻ chớp đỏ.
Mình đổi đúng một thứ. Suất của công ty giờ cũng lấy mã đơn làm key như mọi người, mỗi suất một mã.
Hết ùn ngay. Người chờ lâu nhất cũng chỉ chừng ba phần mười giây, khách lẻ không ai phải chịu trận thay ai nữa. Cả buổi xong trong hơn sáu giây, lần trước mất hơn tám giây rưỡi.
Nhìn đẹp quá, mình đã định dừng ở đây. Rồi mới nhớ ra câu gạch chân trên tờ giấy.
Dò lại trăm suất ấy thì có hai mươi chín suất bị suất đặt sau vượt mặt. Đúng thôi. Mỗi suất một mã, tức là mình đã nói với Kafka rằng mấy suất này không liên quan gì tới nhau. Nó nghe theo.
Gom hết lại thì đúng hàng mà ngập một bếp. Xé hết ra thì chạy nhanh mà lộn xộn. Ngồi thử mãi cũng chẳng tới đâu, bạn nhấc điện thoại gọi cho công ty.

## 15 · hoi-lai · Đúng thứ tự với ai?
Hình: Tòa nhà năm tầng, mỗi tầng một xe đẩy. Trăm thẻ tách thành năm màu, vào hai quyển. Quyển đầu chỉ còn khách lẻ.
Bạn hỏi người đặt cơm: chị ơi, sao phải đúng thứ tự vậy chị?
Bên kia kể. Công ty có năm tầng, cơm mang lên theo từng tầng. Lần trước cùng một tầng mà người đặt sau được ăn trước, thế là cãi nhau.
Bạn hỏi thêm: vậy tầng hai ăn trước tầng năm thì có sao không? Bên kia cười, ai mà biết được, có ngồi chung đâu.
Hóa ra thứ tự họ cần nhỏ hơn thứ tự họ đòi. Hai suất cùng tầng thì phải trước sau đàng hoàng. Hai suất khác tầng thì chẳng ai so với ai.
Nên bạn ghép mã công ty với số tầng làm key. Chạy lại, trong từng tầng không suất nào bị vượt. Người chờ lâu nhất chỉ hơn nửa giây, và khách lẻ hết bị vạ lây.
Tính chung cả công ty thì vẫn có bốn mươi bốn suất bị tầng khác vượt lên, đúng chỗ họ đã bảo là không sao. Giả sử họ bảo có sao, thì cách này hỏng.
Mà năm tầng cũng chẳng chia đều đâu. Ba tầng rơi vào một quyển, hai tầng vào quyển khác, quyển còn lại không có tầng nào. Key ít quá thì khó mà đều, may là hôm nay vậy đã đủ.
Một cú điện thoại mà gỡ được chỗ máy móc bó tay. Lần sau gặp bộ sổ khác thì hỏi thế nào đây?

## 16 · cau-de-hoi · Việc nào phải theo nhau?
Hình: Vòng tròn co giãn quanh các thẻ: cả công ty, từng tầng, từng suất. Dừng ở từng tầng. Sau đó ba thẻ "đặt", "thêm", "hủy" trong một vòng.
Lúc chọn key, người ta hay nhìn vào dữ liệu xem có sẵn cái mã nào thì bốc. Bạn thử hỏi câu khác trước: những việc nào bắt buộc phải theo thứ tự với nhau?
Đặt rồi hủy của cùng một đơn thì bắt buộc. Tầng hai với tầng năm thì thôi khỏi. Tìm được nhóm nhỏ nhất mà vẫn đủ đúng, thì lấy tên của nhóm đó làm key.
Lấy rộng hơn cho chắc ăn, như cả công ty, thì có ngày khách lẻ phải ngồi chờ thay người khác. Lấy hẹp quá thì hai việc cần đi cùng lại lạc nhau. Để trống thì coi như bạn bảo thứ tự ra sao cũng được. Có loại dữ liệu đúng là vậy thật, miễn là bạn cố ý.
Còn một chỗ phải cẩn thận. Kafka giữ thứ tự các dòng được ghi vào quyển. Hai máy cùng gửi một key sát nút nhau, thì dòng nào tới sổ trước là đứng trước, chưa chắc đã là người bấm trước.
Với cái bảng của bếp, bạn cũng nên dặn lại. Gặp dòng hủy của một đơn chưa thấy thì ghi chú vào đâu đó, đừng lẳng lặng bỏ qua. Cách này mình chưa chạy thử, nhưng ít nhất sẽ có người biết là có chuyện lạ.

## 17 · tra-loi · Trả lời chị quản lý
Hình: Tám phần cơm trên quầy, dây nối về tám thẻ "hủy" ở quyển khác. Rồi bốn quyển mở lại từ trang đầu, một dải đánh dấu mới kẹp vào, dải của bếp vẫn nằm yên.
Giờ bạn quay lại quầy, chỗ tám phần cơm đã nguội.
Phần mềm không ai sửa thật chị ạ. Nhưng thêm một quyển là mã đơn tính ra chỗ khác, ai đang đặt dở thì dòng đặt một nơi, dòng hủy một nẻo, và bếp đọc dòng hủy trước. Lần sau mình chia đủ quyển từ đầu, bí quá phải thêm giữa chừng, thì làm hết sổ cũ đã.
Bạn nào muốn tự tay thêm một quyển sổ rồi xem cơm ra nhầm, thì hướng dẫn chạy lại mình để ở phần mô tả.
Chị quản lý nghĩ một lúc rồi hỏi: tám người này là mình thấy cơm thừa nên mới biết. Thế mấy hôm trước, có hôm nào cũng bị vậy mà không ai để ý không em?
Câu này hay. Bếp thì đã đọc qua hết những dòng ấy từ lâu, nhưng chữ vẫn còn trong sổ. Bạn có thể viết một ứng dụng nhỏ, cho nó lật lại từ mấy hôm trước mà dò. Chỉ là lúc này bếp cũng đang đọc đúng bộ sổ đó, giao hàng đọc, thống kê cũng đọc.
Bạn kéo dải đánh dấu về trang cũ, thì kéo của ai? Kéo nhầm của bếp, cả quán nấu lại từ đầu tuần. Bài sau mình kể tiếp.
