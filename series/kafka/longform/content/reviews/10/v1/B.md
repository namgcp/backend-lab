# Bấm cùng lúc, một người đợi gấp mười: Kafka gom đơn thì bắt ai đợi?

Góc mở: hai cô bạn đứng sát nhau trong hàng trưa, thi bấm đặt món, bấm gần như cùng lúc. Một người có câu trả lời liền, người kia đợi gấp mười. Máy không hỏng, mạng không rớt. Lần ngược lại thì ra một con số rất đẹp do chính Khoa đo.

## 1 · hai-co-ban · Bấm cùng lúc · two_in_line
Hình: Hàng trưa đông. Hai cô áo vàng, áo trắng giơ điện thoại sát nhau, hai ngón tay chạm cùng nhịp. Máy áo vàng sáng xanh, máy áo trắng còn xoay. Góc quầy, thanh tiến độ của chị quản lý nhích chậm.
Trưa thứ Năm, có hai cô bạn làm chung văn phòng đứng sát nhau trong hàng, chơi một trò: đếm tới ba thì cùng bấm đặt món, máy ai báo sau thì người đó trả tiền.
Một, hai, ba. Máy cô áo vàng hiện chữ xanh ngay, quán đã nhận đơn. Máy cô áo trắng còn xoay thêm một nhịp rồi mới xanh.
Cô áo trắng không chịu. Cô có quay lại đàng hoàng, mở ra coi chậm từng hình. Hai ngón tay chạm xuống gần như cùng lúc, vậy mà máy cô đợi lâu gấp mười lần máy bên cạnh.
Hai cái điện thoại cùng đời, xài chung một mạng, đặt cùng một món. Cô hỏi Khoa: quán có ghét em không anh?
Khoa cười trừ, nhưng tay cậu sờ xuống cái đồng hồ bấm giờ trong túi áo.
Phía sau quầy, chị quản lý ngồi nhập xấp đơn đặt trước, sáng nào cũng một xấp. Mắt chị dán vào thanh tiến độ, chị thở dài: bữa nay nó cũng ì ạch với chị nè.
Khoa không nói gì. Hôm thứ Ba, cậu có nhờ bạn chỉnh một con số trong phần mềm của quán.

## 2 · muoi-hai-don · Mười hai đơn, một chuyến · twelve_together
Hình: Lùi về tối Chủ nhật. Người đưa thư ôm 12 thẻ đi một chuyến. Bên cạnh, mỗi thẻ đi một mình. Khoa bấm đồng hồ. Con đường tới Kafka kéo dài ra.
Con số đó bắt đầu từ tối Chủ nhật, lúc bạn đẩy cái đồng hồ qua cho cậu.
Bữa đó Khoa coi lại buổi thử đứt mạng. Cầu vừa nối, mười hai đơn bị kẹt đi chung đúng một chuyến. Còn ngày thường thì đơn nào cũng thui thủi một mình. Cậu hỏi: gom lại có đỡ hơn không, mà bắt khách đợi bao lâu là vừa?
Người lo chuyện này là người đưa thư, tức là thư viện Kafka nằm trong ứng dụng của bạn. Kafka ở đầu bên kia chỉ nhận rồi ghi, nó không bắt ai đợi để gom.
Còn người đưa thư thì có một lời dặn sẵn: cầm được đơn rồi, nán lại thêm chút xíu, coi có ai đi chung không. Khoảng nán lại đó tên là linger. Không ai đụng vào thì nó là năm phần nghìn giây.
Khoa muốn tự đo. Mình dựng lại quán thu nhỏ, rồi kéo dài con đường tới Kafka ra, chuyến nào đi về cũng mất bốn phần trăm giây, chở nặng hay nhẹ đều vậy. Đường giả thôi, nhưng nhờ nó mà thấy rõ ai phải đợi ai.

## 3 · nguoi-dau-tien · Đo cái nào trước? · first_customer
Hình: Hai làn, "0" và "10". Làn đo sau luôn thắng, Khoa tráo thứ tự, kết quả lật ngược. Khách đầu tiên đứng đợi, người đưa thư cầm bản đồ hỏi đường.
Khoa mở ứng dụng lên, đo liền tay. Mười khách khỏi phải nán lại gì hết, rồi mười khách bắt nán lại mười phần nghìn giây. Nán lại thắng.
Cậu mừng, định ghi vào sổ, rồi thấy kỳ. Bắt người ta đợi thêm mà lại nhanh hơn sao?
Cậu tắt đi mở lại, đo ngược thứ tự. Lần này thì khỏi nán lại thắng, mà thắng đậm. Mình lặp đi lặp lại, lần nào cũng vậy: hễ ai được đo sau thì người đó nhanh.
Cậu lần ra từng người khách, và gặp đúng một người lạ. Người đầu tiên sau khi mở ứng dụng phải đợi gần hai phần mười giây, vì lúc đó người đưa thư còn đang đi hỏi đường, làm quen với Kafka. Một người đó kéo trung bình của cả mười người lên.
Cho chạy nóng máy hết rồi mới đo lại, thì bên khỏi nán lại nhanh hơn thật, hơn đúng cỡ khoảng bị bắt đợi.
Khoa viết lên bìa cuốn sổ: bỏ người đầu tiên. Từ đó cậu cẩn thận lắm.

## 4 · khuya-lai-rai · Khách khuya · nobody_else
Hình: Đêm, đường vắng. Hai mươi chấm rải trên trục thời gian, mỗi chấm một chuyến. Khoảng nán lại kéo dài ra mà không chạm chấm kế bên. Chị Thu ngồi trong phòng trực.
Giờ thì đo đàng hoàng được rồi. Tối Chủ nhật quán vắng, nên cậu bắt đầu bằng khách khuya, kiểu như chị Thu, hết ca trực ở bệnh viện mới đặt một món.
Mình cho hai mươi khách tới lai rai, cứ một phần tư giây một người. Để nguyên mặc định thì ra hai mươi chuyến. Mỗi đơn một chuyến, y như Khoa thấy.
Cậu nói: tại nán lại ít quá. Vậy cho nán lâu gấp hai mươi lần, lên một phần mười giây.
Vẫn hai mươi chuyến. Chỉ khác là khách nào cũng đợi lâu gần gấp ba.
Người đưa thư ôm một đơn đứng ở cửa, ngó ra con đường vắng. Hết giờ, chẳng thấy ai, thì vẫn đi với đúng một đơn đó. Khách kế tiếp còn lâu mới tới.
Hóa ra mười hai đơn bữa trước đi chung được, là nhờ chúng bị kẹt lại cùng một chỗ, cùng một lúc. Còn khuya thì lấy đâu ra bạn đường.
Khoa ghi vào sổ: khuya, nán bao lâu cũng vậy. Rồi cậu lật qua trang mới, viết hai chữ thật to: giờ trưa.

## 5 · nam-chuyen · Khỏi đợi mà vẫn gom · five_on_the_road
Hình: Trưa đông. Năm chuyến trên đường, cửa quầy khép. Thẻ mới dồn lại ở quầy, chui vào túi. Một chuyến về, túi vừa dồn đi ngay.
Giờ trưa của quán thu nhỏ đông khiếp. Một nghìn khách bấm trong vòng một giây.
Để có cái mà so, Khoa dặn người đưa thư khỏi nán lại chút nào, có đơn là đi. Cậu đoán sẽ ra một nghìn chuyến.
Đếm lại chỉ có chừng một trăm hai chục.
Cậu tưởng mất đơn, mở quyển ra dò, đủ một nghìn dòng. Vậy ai gom, trong khi mình đã dặn đừng đợi?
Chỗ này phải nhìn ra đường. Người đưa thư chỉ được thả tối đa năm chuyến một lúc. Chuyến nào có Kafka trả lời rồi thì mới được thả chuyến kế. Nên khi cả năm còn ở ngoài đường, đơn mới tới đành nằm lại quầy, tức là nằm trong bộ nhớ của ứng dụng. Nằm lại thì gặp nhau. Tới lúc có chỗ trống, những đơn cùng một quyển được bỏ chung vào một cái túi, rồi đi.
Cái túi đó, trong nghề gọi là batch.
Khoa gật gù: vậy đông thì nó tự gom, giống mười hai đơn bị kẹt cầu.
Đúng là một chuyện. Bữa đó kẹt vì cầu gãy, còn bữa nay kẹt vì đông.
Cậu lại hỏi: vậy gom có ích thật không, hay chỉ là chuyện chẳng đặng đừng?

## 6 · tat-gom · Mỗi đơn một chuyến · eight_seconds
Hình: Cây cầu có đúng năm chỗ, mỗi chỗ một thẻ. Hàng người dài ra khỏi khung. Đồng hồ người cuối chạy tới 8. Kế bên, mặc định: hàng tan ngay.
Muốn biết thì tắt nó đi. Mình cất hết túi, ép mỗi đơn đi riêng một chuyến, rồi cho đúng một nghìn khách đó vào lại.
Người đầu tiên có câu trả lời ngay. Người thứ một trăm đợi gần một giây. Người đứng giữa hàng đợi bốn giây.
Khoa không dám bấm dừng đồng hồ. Người cuối cùng, tám giây.
Cũng một nghìn khách đó mà để mặc định, người lâu nhất chỉ đợi chừng một phần mười giây.
Cậu tìm coi máy nào chậm. Không có máy nào hết. Năm chuyến đi, cả quầy đứng im đợi trả lời, rồi năm chuyến nữa. Một nghìn đơn mà cứ nhích từng năm đơn như vậy, thì chỉ riêng tiền đường đã đủ tám giây.
Vậy câu hỏi tối Chủ nhật có câu trả lời rồi. Gom có đỡ, đỡ nhiều lắm. Lúc đông, nó giữ cho cái quầy khỏi nghẹt, mà mặc định đã gom sẵn từ đó tới giờ, chỉ là quán không ai để ý.
Mắt Khoa sáng lên. Mới gom sương sương mà đã đỡ được chừng đó, vậy gom nhiều hơn thì sao? Cậu lật qua trang kế, bắt đầu tăng dần con số.

## 7 · con-so-dep · Hai mươi bốn chuyến · a_beautiful_number
Hình: Dòng thời gian một ngày: trưa dày đặc, khuya mười chấm thưa. Số chuyến rút từ hơn một trăm xuống 24. Sếp ký. Khoa viết 24 lên bảng.
Tới sáng thứ Ba, cậu có một con số ưng ý: cho nán lại tối đa nửa giây.
Bạn nghe là giật mình. Nửa giây lận?
Khoa giải thích, rất rành. Túi có cỡ của nó, gọi là batch size, đầy là đi liền, khỏi đợi cho hết giờ. Trưa đông như vậy thì túi đầy vèo vèo, có mấy ai phải đợi tới nửa giây đâu.
Mà cậu còn cẩn thận đo trọn một ngày của quán thu nhỏ, một nghìn khách trưa, rồi thêm mười khách khuya. Máy cũng đã chạy nóng rồi mới tính.
Mặc định thì cả ngày hơn một trăm chuyến. Cho nán nửa giây, còn hai mươi bốn. Đổi lại, trung bình mỗi khách đợi thêm chưa tới một phần mười giây.
Sếp coi xong, nói một câu gọn lỏn: lời vậy mà không đổi thì uổng. Bạn cũng thấy êm tai, nên tự tay gõ con số đó vào phần mềm của quán.
Chị quản lý hỏi với qua: vậy chị nhập xấp đơn đặt trước, nó cũng lẹ hơn hả em?
Khoa đáp: dạ, gom được thì lẹ chứ chị.
Hai ngày sau thì tới trưa thứ Năm, và cái trò đếm tới ba.

## 8 · chin-nam-tam · 957 và 958 · nine_fifty_eight
Hình: Một nghìn chấm theo thứ tự bấm, chiều cao là thời gian đợi. Thấp đều tới 957, dựng đứng ở 958, cao mãi tới 1000. Hai cô đứng ngay hai bên vách dựng.
Hai cô bạn bưng mì đi rồi, Khoa vẫn đứng đó. Cậu xin lại đoạn quay, coi thêm ba lần nữa.
Mình cho chạy lại buổi trưa trên quán thu nhỏ, với đúng con số nửa giây. Lần này khỏi tính trung bình, chỉ xếp một nghìn khách thành hàng theo thứ tự bấm, rồi coi từng người đợi bao lâu.
Mấy trăm người đầu, ai cũng chỉ đợi một thoáng. Bảy trăm, tám trăm, chín trăm, vẫn vậy. Người thứ chín trăm năm mươi bảy cũng vậy, nhanh như chớp.
Người thứ chín trăm năm mươi tám đợi hơn nửa giây.
Khoa tưởng máy bị giật. Mình chạy lại, vẫn đúng người đó. Chạy thêm mấy lượt nữa, lượt nào cũng là khách chín trăm năm mươi tám, mà người đó bấm chỉ sau người đứng trước có một phần nghìn giây.
Rồi từ đó tới người thứ một nghìn, không ai được nhanh nữa. Bốn mươi ba người, ai cũng phải đợi chừng nửa giây.
Cậu đặt đoạn quay của hai cô kế bên cái hàng đó. Áo vàng một bên, áo trắng một bên.

## 9 · sau-lung · Sau lưng còn mấy người · the_last_bag
Hình: Túi thứ mười ba vừa đầy với thẻ 957, đi ngay. Túi mới mở ra với thẻ 958, thêm 42 thẻ rồi hết người. Túi hở miệng, đồng hồ chạy.
Bạn với cậu đi theo cái túi của khách chín trăm năm mươi bảy. Đơn đó bỏ vào vừa khít, túi đầy, người đưa thư đi liền.
Khách kế tiếp thì phải mở một túi mới. Túi rộng, chứa được hơn bảy chục đơn. Mà sau lưng người đó chỉ còn có bốn mươi hai người nữa là hết khách.
Túi lưng lửng, không đầy. Không đầy thì phải nằm lại cho hết giờ, và giờ thì Khoa đã cho hẳn nửa giây.
Cậu ngồi nhìn cái túi hở miệng, nói chậm rãi: vậy là trưa nay con số của em gần như không bắt ai đợi lâu, tới chừng hết khách nó mới bắt. Nó để dành cho mấy người đứng chót.
Lúc đông, túi tự đầy, nên có dặn nán tới nửa giây thì cũng gần như chẳng ai thấy. Chỉ khi sau lưng thưa người, con số đó mới lộ mặt.
Đợi có ích khi còn người tới kịp để đi chung. Cô áo trắng thua là vì trong hàng, sau lưng cô không còn đủ người.
Khoa đang định thở ra, vì bốn mươi ba người trên một nghìn thì cũng ít. Rồi mặt cậu đổi sắc. Cậu hỏi: anh ơi, ở quán mình, giờ nào mà ai bấm xong, sau lưng cũng trống trơn?

## 10 · chi-thu-goi · Khựng một cái · the_night_caller
Hình: Chị Thu trong phòng trực, ngón tay vừa bấm, màn hình khựng lại. Mười chấm khuya đều cao ngang nửa giây. Đường trung bình nằm thấp, không chạm chấm nào.
Đêm đó Khoa ngồi lại đợi chị Thu gọi. Mà chị gọi thật.
Chị nói: dạo này máy quán chậm hả em? Tối nào chị bấm nó cũng khựng một cái. Từ bữa dưới hầm xe tới giờ, hễ nó khựng là chị thót ruột, tưởng rớt mạng nữa.
Khoa hỏi: từ hôm nào vậy chị?
Chị nhớ lại rồi nói: từ hôm thứ Ba.
Cậu mở lại số đo của chính mình, trọn một ngày thu nhỏ, chỗ mười khách khuya. Trước giờ cậu chưa hề nhìn riêng từng người. Giờ thì thấy. Mười người, đủ cả mười, ai cũng đợi hơn nửa giây, lâu gấp chừng mười lần lúc để mặc định. Mà chuyến của họ vẫn chở đúng một đơn. Đợi cho cố rồi cũng đi một mình.
Vậy sao trung bình lại đẹp? Tối Chủ nhật, có mười khách thôi nên một người lạ cũng kéo được cả trung bình. Bữa nay thì mười người chìm nghỉm trong một nghìn người trưa.
Khoa lật ngược cuốn sổ, về trang tối Chủ nhật. Chữ cậu còn nguyên: khuya, nán bao lâu cũng vậy. Cậu đã đo ra rồi, đã viết xuống rồi, rồi lật qua trang khác.
Cậu nói vào điện thoại: chị ơi, cái này là tại em.

## 11 · nguoi-cho-lau · Hỏi người gần chót · ask_the_slowest
Hình: Mọi khách xếp hàng từ nhanh tới lâu. Khoa bước qua người đứng giữa, đi gần tới cuối, dừng ở mốc p99. Hai cột: mặc định thấp, nửa giây cao vọt. Kim linger xoay về chỗ cũ.
Sáng thứ Sáu, Khoa kể cho sếp nghe, mặt buồn hiu. Sếp hỏi: vậy từ nay em đo kiểu gì cho khỏi sót?
Cậu nói: đâu thể ngồi dò từng người mỗi ngày. Nhưng em xếp họ lại được, từ người có câu trả lời nhanh nhất tới người đợi lâu nhất. Rồi em đi gần tới cuối hàng, chừa lại một phần trăm chót thôi, coi mốc ở đó là bao lâu.
Cái mốc đó dân trong nghề gọi là p99. Cứ một trăm khách thì chín mươi chín người đợi không quá chừng đó.
Mình tính lại cho ngày thu nhỏ. Để mặc định, mốc đó chừng một phần mười giây. Cho nán nửa giây, nó vọt lên hơn nửa giây. Con số trung bình giấu được chị Thu, còn con số này thì giấu không nổi.
Sếp nói: mà có nửa giây, khách cũng đâu có bỏ về.
Khoa đáp: dạ không bỏ. Nhưng tối nào chị Thu cũng thót ruột một lần, mà đổi lại chị đâu có được gì.
Sếp im một chút, rồi gật. Bạn xóa con số nửa giây đi, trả người đưa thư về lời dặn mặc định.
Chị quản lý bấm nhập thử xấp đơn sáng nay, rồi giơ tay lên: khoan, còn chị nữa. Có lẹ hơn hôm qua, mà sao nó vẫn nhích từng đơn một vậy em?

## 12 · hai-tram-don · Gom với ai? · waiting_for_herself
Hình: Thanh tiến độ hai trăm đơn. Một thẻ đi, về, rồi thẻ kế mới được cầm lên. Người đưa thư đứng nán lại ở cửa, sau lưng chỉ có chị quản lý, hai tay khoanh.
Xấp của chị có hai trăm đơn đặt trước. Mình cho quán thu nhỏ nhập y như phần mềm của chị đang làm. Mặc định, mười giây mới xong.
Rồi mình thử cho nán lại một phần mười giây, còn nhẹ hơn con số của Khoa nhiều. Mất hai mươi chín giây, gần gấp ba. Mà đếm lại, kiểu nào cũng hai trăm chuyến, chẳng gom được đơn nào với đơn nào.
Khoa lúng túng: rõ ràng có tới hai trăm đơn, đâu phải vắng khách.
Chị quản lý hỏi, giọng thật tình: mà nó đứng nán lại là để đợi ai vậy em?
Khoa đáp: dạ, đợi đơn kế tiếp của chị.
Chị nói: đơn kế tiếp đang nằm trên tay chị đây nè. Chị có được đưa đâu, chị đang đợi nó làm xong đơn này mà.
Cả quán im re. Bạn mở phần nhập đơn ra, đúng là tay bạn viết: gọi send, cầm tờ giấy hẹn, đợi trên giấy có kết quả, rồi mới gọi send cho đơn kế.
Bạn viết vậy cho chắc ăn. Nên người đưa thư đứng đợi chị, còn chị thì đứng đợi người đưa thư. Chỉnh nán lại lâu hơn, chỉ là bắt hai bên ngó nhau lâu hơn, hai trăm lần.

## 13 · dua-het · Đưa hết một lượt · hand_over_all
Hình: Chị quản lý đặt cả xấp lên quầy, nhận một xấp giấy hẹn. Ba túi đi. Hai trăm tờ giấy hẹn lần lượt hiện chữ. Thanh tiến độ đầy ngay.
Khoa hỏi: vậy phải bỏ cái vụ đợi kết quả hả anh? Mới tuần trước mình còn dặn nhau, chưa có kết quả thì chưa được nói là xong.
Vẫn đợi chứ. Chỉ đổi chỗ đợi thôi. Đưa hết hai trăm đơn cho người đưa thư trước, cầm về một xấp hai trăm tờ giấy hẹn, rồi mới ngồi xuống đợi cho đủ chữ trên cả xấp.
Lời dặn cho người đưa thư thì để nguyên mặc định, mình không đụng vào. Chạy lại trên quán thu nhỏ, ba chuyến là hết hai trăm đơn. Từ mười giây, xuống còn chưa tới một phần mười giây.
Bạn sửa phần nhập đơn của quán theo cách đó. Chị quản lý bấm nút, với tay lấy ly trà. Ly trà chưa chạm môi thì thanh tiến độ đã đầy.
Chị nhìn nó, có vẻ nghi ngờ: xong thật hay nó nói cho chị vui?
Khoa dò xấp giấy hẹn, đủ hai trăm tờ có kết quả. Cậu nói: xong thật chị. Hồi giờ mình cứ vặn ông đưa thư, mà ổng đâu có lỗi. Tại mình không chịu đưa đơn cho ổng.
Chị quản lý uống một ngụm, rồi lấy trong ngăn bàn ra một cái USB cũ xì: vậy còn đống này. Đơn cũ của phần mềm hồi trước, chưa ai chuyển qua.

## 14 · dong-don-cu · Không ai đứng đợi · nobody_is_waiting
Hình: Chiếc USB cũ, 20.000 thẻ đổ ra. Khoa nhìn quanh, không có khách nào. Hai cần gạt "túi" và "nén" cùng gạt lên, đồng hồ tụt từ 2,5 giây xuống một phần ba giây.
Khoa nhìn cái USB, và lần này cậu hỏi trước khi bấm giờ: có khách nào đang đợi mấy đơn này không chị?
Chị cười: người ta ăn xong từ đời nào rồi.
Vậy thì khác hẳn buổi trưa. Không ai đứng đợi thì cứ việc gom cho thật nhiều. Cậu đề nghị hai thứ. Một là đổi cái túi to gấp tám. Hai là nén, tức là thấy chữ nào lặp đi lặp lại thì ghi gọn lại cho nhẹ. Hai việc này cũng do người đưa thư làm, trước khi đi.
Mình đổ hai mươi nghìn đơn vào quán thu nhỏ. Để mặc định, chừng hai giây rưỡi. Bật cả hai thứ lên, còn khoảng một phần ba giây, nhanh hơn chừng bảy lần.
Anh Sơn đi ngang, khen liền: nén hay ghê ta, nhẹ thì chạy lẹ là phải.
Khoa cũng nghĩ y vậy. Nhưng cây bút của cậu dừng lại trên trang giấy. Cậu nói: em mới đổi hai thứ một lúc, sao biết đứa nào làm?

## 15 · ai-co-cong · Mỗi lần một cần · one_lever_at_a_time
Hình: Gạt riêng cần "nén": chỉ kim "byte" tụt. Gạt riêng cần "túi": chỉ kim "chuyến" tụt, đồng hồ nhanh hẳn. Một mẩu giấy nhỏ chui vào cái hộp to hơn nó.
Cậu tắt cả hai, rồi bật lại từng thứ.
Chỉ nén thôi thì hàng nhẹ đi thấy rõ, còn chừng một phần sáu. Mà đồng hồ vẫn hai giây rưỡi, không nhanh hơn chút nào.
Chỉ đổi túi to thôi thì hàng vẫn nặng y nguyên. Mà đồng hồ chạy nhanh ngang lúc bật cả hai.
Anh Sơn gãi đầu: vậy nãy giờ anh khen lộn đứa.
Túi to thì bớt chuyến, nén thì bớt chữ phải chở. Con đường của mình dài mà rộng, chở nặng hay nhẹ đi cũng lâu như nhau, nên bớt chuyến mới ăn thua. Gặp đường hẹp thì có thể khác, cái đó mình chưa đo.
Khoa tiện tay nén thử một lời nhắn ngắn ngủn, chỉ có mã đơn với chữ xong. Nén rồi, nó to ra. Cái vỏ gói còn nặng hơn phần bớt được.
Nén ăn vào chỗ giống nhau giữa các đơn, mà có một mẩu thì lấy gì để giống. Bỏ chung cả túi, nó mới có đất dụng võ.
Chuyển đống đơn cũ qua thì quán bật cả hai. Còn đơn của khách đang đứng đợi thì cứ để mặc định. Cùng một người đưa thư, mà mỗi việc dặn một kiểu.

## 16 · dang-doi-ai · Đang đợi ai? · who_is_waiting
Hình: Quán vắng. Cái đồng hồ nằm cạnh cuốn sổ, bìa có dòng mới. Chị Thu bấm, màn hình xanh liền. Sếp đứng trước chồng quyển cao, tay đặt lên quyển dưới cùng.
Trưa thứ Hai, hai cô bạn quay lại, đếm tới ba. Coi chậm từng hình cũng khó nói ai trước ai sau, nên hai cô chia đôi tiền.
Khuya đó chị Thu gọi, chỉ để nói là hết khựng rồi.
Bạn hỏi Khoa: vậy rốt cuộc, đợi bao lâu là vừa?
Hồi Chủ nhật tuần trước, chắc cậu đã đọc cho bạn một con số. Giờ cậu hỏi ngược lại: mà đang đợi ai, anh? Có người sắp tới để đi chung thì đợi còn đáng. Không có ai tới, thì người đang đứng đó chịu thay.
Trên bìa cuốn sổ, dưới dòng bỏ người đầu tiên, cậu viết thêm: nhớ coi người chót.
Quán mình chọn mặc định vì khách của quán như vậy, bạn đừng chép theo, cứ đo khách của bạn. Muốn tự tìm người thứ chín trăm năm mươi tám thì hướng dẫn nằm ở phần mô tả.
Khoa dò lại lần cuối coi đống đơn cũ đã vào đủ chưa. Lật mấy quyển đầu, cậu thấy đơn từ những tuần đầu tiên vẫn còn nguyên. Nấu rồi, ăn rồi, trả tiền rồi, mà chưa ai xé tờ nào.
Sếp đứng nhìn chồng quyển: nén rồi thì mỗi ngày nó dày lên ít hơn, chứ vẫn dày lên. Vậy mình giữ tới bao giờ?
Khoa nói: hay Kafka nó tự dọn hả anh?
Sếp quay qua nhìn bạn: mà nó có dọn, thì nó có hỏi mình trước không?
