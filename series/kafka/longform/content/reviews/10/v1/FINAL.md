# Chỉnh cho nhanh, nó chậm gấp ba: Kafka gom đơn thì đang đợi ai?

Góc mở: chị quản lý nhập hai trăm đơn, thanh tiến độ nhích từng đơn một. Khoa chỉnh một con số cho nhanh, nó chậm gần gấp ba. Sửa xong rồi, con số đó vẫn nằm trong máy quán, và Khoa cầm đồng hồ đi tìm người khách nào được lợi nhờ nó.

## 1 · hai-tram-don · Nhích từng đơn · crawling_bar
Hình: Chị quản lý chống cằm trước thanh tiến độ, số đếm nhích từng đơn. Người đưa thư đi về trên cầu, mỗi lần một thẻ. Khoa đứng sau, tay cầm đồng hồ bấm giờ.
Sáng thứ Hai, chị quản lý nhập hai trăm đơn đặt trước cho hội chợ của trường tiểu học. Chị bấm nút, rồi chống cằm nhìn thanh tiến độ. Số trên màn hình nhích từng đơn một, chưa lần nào chịu nhảy hai.
Chị nói: có hai trăm đơn mà nó cũng bắt chị ngồi ngó.
Khoa đứng sau lưng chị, mắt sáng rỡ. Tối qua bạn vừa giao cho cậu cái đồng hồ bấm giờ, mà cậu chưa có gì để bấm.
Cậu nhìn thanh tiến độ một hồi, rồi nói: em biết bệnh rồi. Mỗi đơn đi riêng một chuyến, nên nó mới lâu.
Bữa mạng đứt, cậu tận mắt thấy mười hai đơn kẹt lại, rồi người đưa thư ôm hết đi chung một chuyến. Người đưa thư đó là thư viện Kafka nằm trong ứng dụng của bạn, chuyên mang đơn đi gửi. Ôm được mười hai đơn một lần, sao sáng nay lại đi từng tờ?
Khoa nói: chắc tại nó đi vội quá, đơn sau chưa kịp tới. Mình dặn nó nán lại chút xíu là gom được liền.
Nghe hợp lý. Bạn mở cấu hình ra cho cậu chỉnh.

## 2 · nan-lai · Nán lại chút xíu · wait_a_little
Hình: Núm "linger" xoay từ nấc nhỏ lên nấc lớn. Thanh tiến độ mới bò chậm hơn thanh cũ, hai đồng hồ 10 giây và 29 giây. Bộ đếm chuyến vẫn 200.
Con số Khoa muốn chỉnh tên là linger, nghĩa là nán lại. Nó dặn người đưa thư: có đơn rồi thì khoan đi, nán thêm tối đa chừng này nữa, coi còn ai đi chung không. Bạn chưa từng ghi gì ở đó, nên nó đang để mặc định, năm phần nghìn giây.
Khoa nâng lên gấp hai mươi lần, thành một phần mười giây. Rồi cậu mời chị quản lý bấm lại, với một danh sách khác.
Thanh tiến độ bò. Chị nhìn màn hình, rồi chị quay qua nhìn Khoa. Nó bò còn chậm hơn hồi nãy.
Cái này thì phải đo cho đàng hoàng. Mình dựng lại trên quán thu nhỏ, và cố ý kéo dài con đường tới Kafka. Một giây chỉ đủ đi về hai mươi lăm bận, chở nhiều hay ít cũng lâu như nhau.
Để mặc định, hai trăm đơn mất mười giây. Làm theo cách của Khoa, hai mươi chín giây.
Còn số chuyến thì trước hai trăm, sau cũng hai trăm. Nán lại hai trăm lần, mà không lần nào có thêm ai lên xe.
Chị quản lý hỏi, giọng hiền khô: nó đứng đó đợi ai vậy em?

## 3 · doi-chinh-minh · Nó đợi ai? · waiting_for_itself
Hình: Chị quản lý đóng vai phần nhập đơn, giữ tờ thứ hai sau lưng. Khoa đóng vai người đưa thư, đứng ở cửa với một tờ. Hai người nhìn nhau, đồng hồ chạy.
Khoa không trả lời được, nên bạn bày ra diễn thử. Chị quản lý làm phần mềm nhập đơn, cầm một xấp giấy. Khoa làm người đưa thư.
Chị đưa tờ thứ nhất. Khoa cầm, ra tới cửa thì đứng lại, đúng như đã dặn. Cậu nhìn chị. Chị nhìn cậu.
Khoa nói: chị đưa tờ thứ hai đi, em đang đợi nè.
Chị giấu xấp giấy ra sau lưng: đâu được. Em đi về, báo tờ thứ nhất xong rồi, chị mới đưa tờ kế.
Hai người đứng đó thêm một hồi, rồi cùng quay qua nhìn bạn.
Phần nhập đơn là bạn viết, lại viết đúng lúc đang sợ mất đơn. Gọi send để trao một đơn, đợi giấy hẹn có kết quả, rồi mới đụng tới đơn kế. Cẩn thận hết sức. Nhưng như vậy thì trong tay người đưa thư không bao giờ có quá một đơn. Người đưa thư đợi tờ thứ hai, còn phần nhập thì đợi người đưa thư về.
Thêm bao nhiêu thời gian ở đó cũng là thêm vào từng đơn, nhân lên hai trăm lần.
Chị quản lý bật cười: vậy là nãy giờ chị ngồi coi hai đứa nó nhường nhau.

## 4 · ba-chuyen · Hai trăm tờ giấy hẹn · three_trips
Hình: Chị đưa cả xấp, nhận lại 200 giấy hẹn trống. Ba túi qua cầu, 200 giấy hẹn cùng hiện dấu xanh. Thanh tiến độ nhảy thẳng tới cuối. Núm linger vẫn nằm ở nấc cao, chưa ai để ý.
Chị nói tiếp: thôi chị đưa hết xấp cho em luôn, được không?
Khoa ngập ngừng. Tuần trước mới dặn nhau, chưa có kết quả thì chưa được nói là xong.
Vẫn đợi chứ, chỉ đổi chỗ đợi thôi. Cứ gọi send đủ hai trăm lần, cầm về hai trăm tờ giấy hẹn, rồi mới ngồi xuống đợi cho tờ nào cũng có kết quả.
Mình trả linger về mặc định rồi chạy lại. Hồi nãy mười giây, bây giờ chưa tới một phần mười giây. Hai trăm đơn đi hết trong ba chuyến.
Người đưa thư đóng các đơn của cùng một quyển vào chung một cái túi, rồi mang cái túi đó đi. Muốn túi có nhiều đơn thì đơn phải tới tay người đó gần như cùng lúc. Mười hai đơn bữa mạng đứt cũng vậy, tụi nó kẹt một chỗ với nhau, nên cầu vừa nối là đi chung.
Bạn sửa cách gọi. Chị quản lý bấm thử, thanh tiến độ nhảy cái rụp tới cuối. Chị còn chưa kịp chống cằm.
Đứng dậy rồi, chị mới hỏi thêm: còn con số hồi nãy em chỉnh trên máy của quán, em để luôn hay trả lại?
Khoa khựng lại. Cậu quên mất nó.
Rồi cậu nói: khoan trả, chị. Khách quán mình mỗi người một cái điện thoại, đâu có ai phải chờ ai. Biết đâu con số này hợp với khách.

## 5 · khach-khuya · Hai mươi khách, hai mươi chuyến · nobody_else_came
Hình: Trục thời gian ban đêm, hai mươi chấm cách đều, mỗi chấm một chuyến. Vệt chờ sau mỗi chấm dài ra gấp hai mươi, vẫn chưa chạm chấm kế. Người đưa thư đứng ở cửa, đường vắng.
Khoa bắt đầu từ khách khuya, kiểu như chị Thu, hết ca trực ở bệnh viện mới đặt một tô cho con. Trên quán thu nhỏ, mình cho hai mươi người khách tới lai rai, cứ một phần tư giây một người.
Để mặc định, có hai mươi chuyến. Nâng lên một phần mười giây như Khoa vừa chỉnh, vẫn đúng hai mươi chuyến. Chỉ có người khách nào cũng phải đợi lâu gần gấp ba lúc trước.
Bạn thử đứng ở cửa với người đưa thư coi. Trên tay có đúng một đơn hủ tiếu. Ngó ra đường, vắng hoe. Nán thêm, cũng vắng hoe. Hết giờ, người đó đi, vẫn với một đơn hủ tiếu. Đi rồi thì khách kế mới tới.
Khoa gật gù: hèn gì bình thường em thấy đơn nào cũng đi một mình. Tại lúc đó có ai khác đâu.
Nán lại chỉ có ích khi có người tới kịp. Cậu lấy cuốn sổ tay ra, ghi: khuya, nán bao lâu cũng vậy.
Đáng lẽ tới đây cậu nên đi trả lại con số trên máy quán. Nhưng cậu nói: để em đo xong giờ trưa rồi tính luôn. Và cậu lật qua trang khác.

## 6 · do-nguoc · Ai vừa mở cửa? · order_flips_result
Hình: Hai quầy, "đi liền" và "nán". Quầy vừa mở cửa thua, đổi quầy thì kết quả lật. Mười chấm khách, chấm đầu cao vọt. Người đưa thư mới mở cửa, đang hỏi đường.
Trước khi qua giờ trưa, cậu thử thêm một câu cho chắc: ban đêm có đơn là đi liền, khỏi nán chút nào, thì có nhanh hơn không?
Cậu mở sẵn một ứng dụng dặn nán mười phần nghìn giây, cho chạy một hồi. Rồi mở thêm một ứng dụng dặn đi liền. Mỗi bên mười khách, bấm giờ, lấy trung bình.
Bên bị bắt nán lại xong sớm hơn.
Khoa nhìn tờ giấy, thấy cấn cấn. Bắt người ta đứng thêm mà người ta lại về sớm hơn, nghe kỳ quá.
Cậu làm ngược lại, cho bên đi liền chạy trước một hồi, còn bên nán lại thì mới mở. Kết quả lật ngược. Mình lặp lại mấy lượt trên quán thu nhỏ, lượt nào cũng vậy, bên nào vừa mở cửa thì bên đó thua.
Phải coi từng người khách mới ra lẽ. Ứng dụng vừa mở, người đưa thư còn phải đi hỏi đường, làm quen với Kafka. Người khách đầu tiên đợi gần hai phần mười giây, và một mình người đó kéo trung bình của cả nhóm lên.
Cho cả hai bên chạy quen rồi mới bấm giờ, thì bên đi liền nhanh hơn, hơn đúng cỡ cái khoảng bên kia bị bắt nán.
Khoa viết lên mặt sau cái đồng hồ: khách đầu tiên là khách lạ. Từ bữa đó, cậu tin mình đo kỹ lắm rồi.

## 7 · nam-chuyen · Năm chuyến trên đường · five_on_the_bridge
Hình: Hàng khách đông nghịt, linger 0. Cầu có năm chỗ, năm túi đang đi. Thẻ mới tới rơi vào túi đang mở ở quầy, một túi quay về, túi kế phồng to rồi đi.
Giờ trưa thì đông thiệt đông. Mình cho một nghìn khách đặt món trong vòng một giây, và tắt hẳn phần nán lại, có đơn thì đi, khỏi ngó ai. Khoa đoán: một nghìn đơn, một nghìn chuyến.
Đếm lại, có chừng một trăm hai mươi chuyến.
Chị quản lý ghé vô ngó: em dặn nó khỏi đợi, mà mỗi chuyến nó chở tới tám đơn. Vậy mấy đơn đó đứng đợi cái gì?
Khoa cũng đang muốn hỏi câu đó.
Bạn cho hai người coi chậm lại từng chuyến. Mấy đơn đầu tới là đi liền. Tới khi có năm chuyến đang ở trên đường, chưa nghe hồi âm, thì người đưa thư dừng lại. Mặc định, người đó chỉ thả ra tối đa năm chuyến cùng lúc.
Mà khách thì vẫn tới. Đơn của họ vô túi rồi nằm lại ở quầy. Nằm một chút thôi, nhưng giờ trưa thì một chút cũng đủ cho mấy người nữa bước vô. Tới khi có một chuyến về, cái túi đó lên đường, bên trong đã đông vui.
Tụi nó đợi đường trống. Vậy là tự gom, chẳng cần ai dặn. Trả về mặc định thì giờ trưa cũng gần giống vậy, hơn một trăm chuyến.
Khoa hơi hụt hẫng. Cậu cầm con số đi khắp nơi, mà chỗ nào người ta cũng làm xong trước rồi. Cậu hỏi: vậy lỡ không cho gom chút nào hết thì có sao không anh?

## 8 · tam-giay · Người cuối hàng · eight_seconds
Hình: Mỗi túi chỉ đựng một thẻ, năm chỗ trên cầu, hàng dài ra khỏi cửa. Đồng hồ trên đầu người cuối chạy tới 8 giây. Bên cạnh, hàng mặc định đã tan từ lâu.
Muốn cấm hẳn thì phải đụng tới cái túi. Cỡ túi có tên là batch size. Mình hạ nó xuống tới mức mỗi túi chỉ còn chứa được một đơn. Rồi vẫn một nghìn khách đó, vẫn con đường đó.
Mấy người đầu tiên chẳng thấy gì lạ. Người thứ năm trăm đợi chừng bốn giây.
Còn người cuối cùng đợi tám giây.
Khoa nghi có cái máy nào đó bị nghẹt. Nhưng mở từng chuyến ra coi thì thấy năm chuyến đi. Im. Năm chuyến về, năm chuyến khác đi. Lại im. Một nghìn đơn mà mỗi lượt chỉ qua cầu được năm đơn, thì phải đi hai trăm lượt. Một giây đi về được hai mươi lăm lượt, vậy là tám giây, không trốn đâu được.
Còn để mặc định, người xui nhất chỉ đợi một thoáng, chưa kịp ngó lên.
Khoa từng hỏi gom lại có đỡ hơn không. Đỡ chứ. Giờ trưa mà thôi gom là hàng dài ra tới ngoài đường. Có điều mặc định đã gom sẵn cho bạn rồi.
Khoa nhìn ông khách cuối hàng trên màn hình, rồi nhìn lại con số linger. Cậu nói: gom sương sương mà đã đỡ vậy, thì gom nhiều chắc còn đã nữa.

## 9 · nua-giay · Hai mươi bốn chuyến · half_a_second
Hình: Giờ trưa, túi đầy 73 thẻ thì đi ngay, kim đồng hồ chờ chưa chạm vạch. Núm linger xoay tới nửa giây. Bộ đếm chuyến cả ngày: 24. Cuối cảnh: hai cô bạn trong hàng, một máy xanh, một máy còn xoay.
Cậu lấy lại con số một phần mười giây, thứ vẫn còn nằm trong máy quán. Giờ trưa, nó chạy đẹp thật. Một nghìn khách mà chỉ còn mười bốn chuyến.
Lại còn một điều làm Khoa khoái hơn. Khách đông, chưa hết giờ nán thì túi đã đầy, mà đầy thì người đưa thư đi liền.
Khoa nói: vậy là vặn lớn cỡ nào cũng có mất gì đâu anh.
Cậu vặn thẳng lên nửa giây.
Mình đo trọn một ngày thu nhỏ, trưa một nghìn khách, khuya thêm mười khách lẻ. Có bỏ người khách lạ ra đàng hoàng. Mặc định thì cả ngày hơn một trăm chuyến. Vặn lên nửa giây, còn hai mươi bốn. Đổi lại, tính trung bình, mỗi khách đợi thêm một chút, chưa bằng cái chớp mắt.
Sếp đọc tờ giấy một lần, hỏi: số chuyến còn chừng một phần năm, mà khách không thấy gì hả? Vậy thì ghi vô máy quán luôn đi. Bạn cũng coi tờ giấy. Bạn cũng gật.
Trưa hôm sau, có hai cô bạn đứng sát nhau trong hàng, chơi trò đếm tới ba rồi cùng bấm đặt món, máy ai báo sau thì người đó trả tiền. Một máy xanh liền. Máy kia khựng một nhịp.
Cô thua quay qua hỏi: quán có ghét em không anh?
Khoa cười: chắc tại mạng đó em.

## 10 · chi-thu-goi · Đêm nào cũng khựng · every_single_night
Hình: Chị Thu ngồi trong phòng trực, điện thoại khựng nửa giây rồi mới xanh. Khoa giơ tờ giấy trung bình. Mười chấm khuya đều cao, đường trung bình nằm tuốt bên dưới. Cuốn sổ lật lại trang cũ.
Rồi điện thoại quán reo, lúc gần nửa đêm. Chị Thu vừa hết ca trực.
Chị nói: chị hỏi chơi thôi nghe. Dạo này máy của quán mệt hả em? Chị bấm đặt món, nó khựng một cái rồi mới hiện chữ xanh. Đêm nào cũng khựng, làm chị thót ruột, tưởng rớt mạng nữa.
Khoa với tay lấy tờ giấy, đọc cho chị nghe: dạ đâu có, trung bình khách chỉ đợi một phần mười giây thôi chị.
Chị hỏi: trung bình là gồm những ai vậy em?
Khoa mở miệng ra, rồi khép lại. Trong tờ giấy của cậu có một nghìn khách trưa, với mười khách khuya.
Mình tách riêng mười người đó ra. Cả mười, không sót ai, đều đợi hơn nửa giây, gấp chừng mười lần lúc để mặc định. Và mười người vẫn đi mười chuyến, mỗi chuyến một đơn.
Khoa lật ngược cuốn sổ tay. Chữ cậu còn nguyên ở đó: khuya, nán bao lâu cũng vậy. Cậu đã đo ra rồi, đã viết xuống rồi, rồi lật qua trang khác.
Cậu nói vô điện thoại: dạ không phải máy mệt đâu chị. Tại em bắt chị đợi người ta, mà người ta ngủ hết rồi.
Nửa giây thì chưa ai bỏ về. Nhưng chị trả cái giá đó mỗi đêm, mà chẳng mua được gì.

## 11 · khach-958 · Người 957, người 958 · the_unlucky_one
Hình: Một nghìn chấm khách trưa, thấp đều rồi dựng đứng từ chấm 958. Phóng to: khách 957 nhảy lên túi vừa đầy, khách 958 bước vào một túi rỗng, sau lưng còn 42 người. Hai cô bạn đứng hai bên vách.
Khoa cúp máy, vớt vát: ít ra khách trưa thì ai cũng vui.
Nói xong cậu mới nhớ tới cái cô thua tiền.
Lần này cậu không hỏi trung bình nữa. Cậu xin bạn vẽ mỗi người khách trưa của quán thu nhỏ thành một chấm, ai đợi lâu thì chấm nằm cao. Hàng chấm chạy là là dưới thấp, dài thiệt dài, rồi gần cuối thì dựng đứng lên như bức tường.
Khách số chín trăm năm mươi bảy bấm đặt món, có trả lời gần như liền. Khách số chín trăm năm mươi tám bấm ngay sau đó, cách nhau có một phần nghìn giây, mà đợi hơn nửa giây. Lâu gấp chừng mười lần.
Khoa hỏi: người này làm gì nên tội?
Chẳng làm gì hết. Người đứng trước vừa kịp nhảy vô cái túi sắp đầy, túi đầy thì đi liền. Người sau thì mở ra một cái túi mới. Mà sau lưng chỉ còn bốn mươi hai người nữa là hết giờ trưa, không đủ lấp cho đầy. Vậy là cả bốn mươi ba người nằm trong túi, đợi cho hết nửa giây.
Mình đo đi đo lại, lượt nào cũng đúng bốn mươi ba người đó.
Hai cô bạn hôm bữa có đúng là đứng hai bên bức tường này không thì không ai đo được nữa. Nhưng Khoa biết mình nợ người ta một lời xin lỗi.

## 12 · nguoi-doi-lau · Nhìn người đợi lâu · look_at_the_slowest
Hình: Khách xếp thành hàng từ nhanh tới chậm. Mũi tên trung bình chỉ vào khúc thấp, mũi tên p99 chỉ gần cuối hàng. Rồi hàng tách làm hai, "trưa" và "khuya". Khoa vặn núm về nấc cũ.
Hôm sau, Khoa kể hết cho sếp nghe. Sếp hỏi: vậy từ nay phải coi từng chấm một hả em?
Khỏi. Cho khách đứng xếp hàng, ai đợi ít đứng trước, ai đợi lâu đứng sau. Đi dọc cái hàng đó, qua hết chín mươi chín phần trăm số người thì dừng, hỏi người đứng đó đợi bao lâu. Trong nghề gọi con số đó là p99.
Để mặc định thì người đứng đó đợi cũng ngắn thôi. Vặn lên nửa giây, người đó đợi hơn nửa giây. Con số này mà nằm trên tờ giấy bữa trước, chắc sếp chưa ký.
Khoa định viết p99 lên bảng, rồi dừng tay. Cậu nhẩm: mình bỏ ra một phần trăm cuối hàng, cả ngày một nghìn lẻ mười khách, vậy là bỏ ra mười người. Mà khách khuya cũng đúng mười người.
Nếu trưa đó không có bốn mươi ba người kia, chị Thu lại chui lọt nữa rồi. Cậu ghi thêm: khuya phải xếp hàng riêng.
Rồi cậu trả con số về lại năm phần nghìn giây. Giờ trưa quán vẫn tự gom, còn ban đêm thì chị Thu gần như khỏi phải đợi ai.
Sếp thấy tiếc hai mươi bốn chuyến lắm: chẳng lẽ không có lúc nào mình được gom cho đã tay sao?
Chị quản lý từ kho đi ra, ôm một thùng giấy, đặt cái phịch lên bàn: có. Đơn từ hồi chưa xài Kafka, chị muốn chép hết vô một quyển riêng để cuối năm còn đếm. Hai mươi nghìn đơn.

## 13 · thung-giay · Nhanh gấp bảy · old_orders
Hình: Thùng đơn cũ đổ vào hai mươi nghìn thẻ. Hai cần gạt "túi" và "nén" cùng gạt lên. Đồng hồ rút xuống. Khoa viết lên bảng "muốn nhanh thì nén", chị quản lý giơ hai ngón tay.
Khoa cầm đồng hồ lên, rồi hỏi một câu mà đầu tuần cậu chưa biết hỏi: mấy đơn này, có ai đang ngồi đợi không chị?
Chị cười: người ta ăn xong từ năm ngoái rồi em.
Vậy thì cứ thoải mái mà gom. Đơn nằm sẵn cả đống, túi nào cũng đầy liền, nán lại cũng chẳng thêm được ai. Nên bạn đề nghị cho túi to gấp tám.
Khoa thì vừa đọc được một thứ khác, là nén. Đơn của quán đơn nào cũng na ná nhau, cũng chừng đó chữ, lặp đi lặp lại. Nén là viết gọn mấy chỗ lặp, người đọc mở ra vẫn y nguyên. Việc này người đưa thư làm, cho từng túi, trước khi đi.
Hai anh em bật luôn cả hai. Trên quán thu nhỏ, để mặc định thì đổ hết mất chừng hai giây rưỡi. Bật cả hai lên, nhanh gấp chừng bảy lần.
Khoa đập bàn: nén hay quá trời! Nhẹ hơn thì phải chạy nhanh hơn chứ.
Cậu viết liền lên bảng của quán: muốn nhanh thì nén.
Chị quản lý đứng coi, không cãi. Chị chỉ giơ hai ngón tay lên, hỏi: hồi nãy em đổi mấy thứ?
Khoa đáp: dạ, hai.

## 14 · ai-co-cong · Ai có công? · one_lever_at_a_time
Hình: Hai đồng hồ đo "chuyến" và "byte". Gạt riêng "nén": chỉ kim byte tụt. Gạt riêng "túi": chỉ kim chuyến tụt, đồng hồ giờ rút ngắn. Cây cầu dài mà rộng thênh.
Vậy thì đổi lại, mỗi lần một thứ.
Chỉ nén, túi để nguyên cỡ cũ. Số byte phải chở còn chừng một phần sáu. Còn thời gian thì vẫn hai giây rưỡi, y như chưa làm gì. Khoa cầm đồng hồ lên lắc lắc, coi có hư chỗ nào.
Tới lượt chỉ cho túi to, không nén. Byte y nguyên. Mà nhanh cỡ lúc bật cả hai, vì từ hơn hai trăm bảy mươi chuyến chỉ còn ba mươi bốn.
Nhanh là thật, chỉ có cái bảng là khen nhầm người. Túi to thì bớt chuyến, nén thì bớt byte. Con đường mình dựng thì dài, nhưng rộng, nên ở đây nhẹ đi chẳng giúp được gì. Gặp đường hẹp thì có thể khác, cái đó mình chưa đo.
Khoa xóa bảng, mà vẫn thương cái nén. Cậu thử nén một lời nhắn ngắn ngủn, chỉ có mã đơn với chữ xong, cho đi một mình một túi. Nén xong, nó nặng hơn lúc đầu.
Bạn cười. Nén ăn vào chỗ giống nhau. Đi có một mình thì giống với ai, mà vẫn phải mang thêm cái vỏ bọc bên ngoài.
Khoa nói: vậy là nó cũng cần bạn đi chung.

## 15 · dang-doi-ai · Hỏi trước, bấm sau · who_is_waiting
Hình: Khoa cất đồng hồ vào ngăn kéo rồi lại lấy ra. Trên quầy hai núm: "khách" để nấc nhỏ, "sổ cũ" túi to. Người đưa thư ra cửa với một đơn hủ tiếu, đi liền.
Tối đó quán vắng, sếp ngồi xuống cạnh Khoa, hỏi: em bấm giờ cả tuần rồi, rốt cuộc bắt đợi bao lâu là vừa?
Đầu tuần mà nghe câu đó, Khoa đã đọc ra một con số. Bây giờ cậu hỏi lại: sếp hỏi cho ai?
Thùng đơn cũ thì có ai đợi đâu, cứ túi to mà đi. Khách trưa thì tự họ đã gom nhau rồi. Còn chị Thu, nửa đêm, đường vắng, thì nán lại để đón ai?
Nên quán giữ con số mặc định cho khách, còn túi to thì để riêng cho lúc đổ đơn cũ. Đó là lựa chọn của quán này, bạn đừng chép con số về. Chép câu hỏi của Khoa thì được.
Muốn tự tay vặn thử nửa giây rồi đi tìm người khách xui của mình, thì hướng dẫn nằm ở phần mô tả.
Khuya, có đơn mới. Một tô hủ tiếu, không hành. Khoa chụp lấy đồng hồ. Người đưa thư ngó ra đường một cái, rất nhanh, rồi đi. Chữ xanh hiện lên, êm ru.
Một mình một đơn, mà lần này cậu thấy vậy là phải.

## 16 · chong-quyen · Giữ tới bao giờ? · the_growing_pile
Hình: Khoa lật quyển về những trang đầu, đơn cũ còn nguyên. Bên cạnh, chồng quyển dày lên từng ngày. Sếp đứng nhìn, tay cầm chổi lơ lửng. Một dấu hỏi.
Trước khi về, Khoa dò coi hai mươi nghìn đơn cũ đã vô quyển đủ chưa. Đủ. Tiện tay, cậu mở luôn quyển đơn hằng ngày, lật ngược hoài tới mấy trang đầu.
Đơn của những ngày đầu xài Kafka vẫn còn đó. Nấu rồi, ăn rồi, trả tiền từ đời nào, mà không ai xé đi trang nào.
Khoa nói: đọc xong nó vẫn nằm lại, cái này em biết. Mà em chưa từng nghĩ là nó nằm lại hết.
Bạn nói: có bật nén thì mỗi ngày dày lên ít hơn. Nhưng vẫn dày lên.
Sếp nhìn chồng quyển, rồi nhìn cái tủ: vậy mình giữ tới bao giờ?
Chị quản lý đang tắt đèn, dừng tay lại: hay là Kafka nó tự dọn?
Khoa nói: nó mà dọn thì đỡ quá chị.
Chị hỏi: đỡ thì đỡ. Mà lúc dọn, nó có hỏi mình không?
