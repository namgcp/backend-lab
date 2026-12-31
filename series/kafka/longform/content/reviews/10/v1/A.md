# Gom đơn trước khi gửi vào Kafka: đợi bao lâu là vừa?

Góc mở: khuya, người đưa thư đứng ở cửa với đúng một đơn trên tay, đơn của chị Thu, nhìn ra đường coi còn ai đi chung không. Khoa cầm đồng hồ bấm giờ đứng bên cạnh, muốn tìm cho ra con số đợi bao lâu là vừa.

## 1 · dung-o-cua · Một đơn trên tay · alone_at_the_door
Hình: Khuya, cửa quán mở ra con đường vắng. Người đưa thư cầm một thẻ đơn, ngó hai bên. Khoa đứng cạnh, ngón cái đặt trên đồng hồ bấm giờ. Phía sau, chị quản lý ngồi bên một xấp giấy dày.
Khuya thứ Hai, quán gần như trống. Người đưa thư đứng ở cửa, trên tay có đúng một đơn: một tô cháo của chị Thu, vừa xong ca trực ở bệnh viện.
Người đó chưa đi liền. Ngó ra đường một cái, coi còn ai gửi gì thì đi chung. Đường vắng hoe. Vậy là đi, một mình một đơn.
Người đưa thư này là thư viện Kafka nằm trong ứng dụng của bạn. Khách đặt món thì ứng dụng trao đơn cho nó, và nó mang qua tới Kafka.
Khoa đứng kế bên, tay cầm cái đồng hồ bấm giờ bạn đưa hôm qua. Cậu nói: bữa cầu gãy rồi nối lại, mười hai đơn đi chung một chuyến, coi đã con mắt. Còn đêm nay đơn nào cũng đi lẻ. Nếu nó chịu khó đứng đợi thêm chút nữa thì sao anh?
Bạn nói: thì em đo đi.
Khoa gật đầu, đầy tự tin. Đo thì có gì khó, bấm nút rồi đọc số.
Ở góc quán, chị quản lý đang ngồi trước một xấp giấy, hai trăm đơn đặt trước phải nhập vào máy. Chị nói với theo: đo xong thì qua coi giùm chị cái máy này, sao nó nhích từng chút.

## 2 · hai-muoi-khach · Hai mươi khách · twenty_lonely_trips
Hình: Trục thời gian, hai mươi chấm cách đều, mỗi chấm một chuyến. Khoảng đợi sau mỗi chấm kéo dài ra thành vệt, các vệt vẫn không chạm chấm kế. Bộ đếm đứng ở 20.
Mình dựng lại cảnh khuya đó trên quán thu nhỏ. Con đường tới Kafka thì mình giả lập, cố tình kéo cho dài, mỗi chuyến đi về mất chừng bốn phần trăm giây, chở nhiều hay ít cũng lâu như nhau.
Hai mươi người khách, cứ một phần tư giây lại có một người bấm đặt món. Người đưa thư chạy đúng hai mươi chuyến.
Mà để nguyên mặc định thì nó đã có đợi rồi đó, năm phần nghìn giây. Khoa nói: ít vậy thì ai mà tới cho kịp. Cậu tăng lên gấp hai mươi lần.
Chạy lại. Vẫn hai mươi chuyến, chẳng bớt được chuyến nào. Chỉ có khách là phải đợi lâu gần gấp ba.
Khoa nhìn trục thời gian một hồi thì hiểu. Một phần mười giây đứng ngóng, mà người kế tiếp phải một phần tư giây nữa mới tới. Có ai kịp tới đâu mà đi chung.
Cái khoảng đứng ngóng đó, trong cấu hình tên là linger. Nó dặn người đưa thư: cầm đơn rồi thì nán lại thêm tối đa chừng này, coi có ai nữa không. Đêm nay thì không có ai. Người ta đứng đợi một người không tới.

## 3 · do-hai-luot · Ai đo trước? · stopwatch_doubt
Hình: Hai đồng hồ, "khỏi đợi" và "đợi 10". Đo xuôi: đồng hồ đợi 10 thắng. Đảo thứ tự: bên kia thắng. Khách đầu tiên phồng to thành một cột cao, người đưa thư đang mở bản đồ.
Vậy khuya thì khỏi đợi ai cho lẹ? Khoa đo thử luôn. Cậu tắt ứng dụng, mở lên lại, đo mười khách với lời dặn khỏi đợi. Xong đổi qua đợi mười phần nghìn giây, đo mười khách nữa.
Đợi mười lại nhanh hơn.
Khoa nhíu mày. Bắt người ta đứng thêm, mà người ta về đích sớm hơn à? Con số thì rành rành, nhưng cậu không dám tin nó. Cậu nói: để em đo ngược lại coi sao.
Mở lại từ đầu, lần này đo đợi mười trước. Giờ thì khỏi đợi thắng, thắng đậm. Mình lặp lại nhiều lượt, lần nào cũng vậy: ai đo sau thì người đó thắng.
Khoa lần từng người khách một, và thấy thủ phạm là người đầu tiên. Ứng dụng vừa mở, người đưa thư còn phải hỏi đường, làm quen với Kafka, nên người khách đó đợi gần hai phần mười giây. Một người mà kéo cả nhóm mười người chậm theo.
Cho cả hai chạy nóng máy rồi mới đo, thì khỏi đợi nhanh hơn, và nhanh hơn cỡ đúng khúc bắt người ta đứng thêm.
Té ra hồi nãy cậu đổi tới hai thứ một lúc mà không hay: đổi lời dặn, và đổi từ máy nguội sang máy nóng. Khoa ghi lên mu bàn tay: bỏ lượt đầu, mỗi lần đổi một thứ. Rồi cậu nhìn cái đồng hồ, bớt tự tin đi một chút.
Mà nãy giờ mới có khách khuya. Còn giờ trưa thì sao?

## 4 · giua-trua · Một nghìn khách · noon_rush
Hình: Trưa, dòng thẻ đổ xuống quầy dày đặc. Đồng hồ chạy đúng một giây. Bộ đếm khách lên 1.000, bộ đếm chuyến dừng quanh 120. Chị quản lý ghé đầu vào nhìn.
Trưa thì khác hẳn. Mình cho một nghìn khách bấm đặt món trong vòng một giây. Người đưa thư thì được dặn: cầm đơn là đi, khỏi ngóng ai hết.
Khoa ngồi xuống, đinh ninh sẽ đếm được một nghìn chuyến. Cậu đếm ra chừng một trăm hai chục.
Cậu đếm lại lần nữa. Vẫn vậy. Còn đơn thì đủ một nghìn, nằm ngay ngắn trong quyển.
Chị quản lý đi ngang, ghé vô ngó, rồi hỏi một câu tỉnh rụi: em dặn nó khỏi đợi, mà tính ra mỗi chuyến nó chở tới tám chín đơn. Vậy mấy đơn đó đứng đợi cái gì?
Khoa há miệng ra, rồi ngậm lại. Người đưa thư đâu có ngóng ai. Vậy mà rõ ràng có đơn đã phải nằm lại, đủ lâu để có bạn.
Cậu tua chậm một giây đó lại, đứng coi từng chuyến ra cửa.

## 5 · nam-chuyen · Năm chuyến trên đường · five_on_the_bridge
Hình: Cây cầu có đúng năm chỗ, năm chuyến đang qua. Ở quầy, thẻ mới tới rơi chung vào một cái túi mở miệng. Một chuyến quay về, túi được buộc lại và lên cầu.
Chuyến đầu ra cửa, chở đúng một đơn. Mấy chuyến kế cũng vậy, lèo tèo. Tới chuyến thứ năm thì cửa đóng lại.
Để mặc định thì người đưa thư chỉ thả tối đa năm chuyến cùng lúc. Năm chuyến còn trên đường, chưa nghe Kafka trả lời, thì chuyến thứ sáu phải ở nhà.
Mà khách thì đâu có ngừng bấm. Đơn mới tới được bỏ chung vào một cái túi để ở quầy. Túi này trong phần mềm gọi là batch, tức là các đơn vào cùng một quyển, đóng chung lại để gửi. Hễ có một chuyến quay về, là cái túi được buộc lại rồi lên đường.
Khoa nói với chị quản lý: tụi nó đợi đường trống, chị.
Hèn gì bữa cầu gãy, mười hai đơn đi chung một chuyến. Có ai tính toán gom góp gì đâu, tụi nó bị kẹt lại một chỗ với nhau thôi.
Rồi mình trả về mặc định, cho ngóng năm phần nghìn giây, cũng ra cỡ một trăm chuyến. Lúc đông, chuyện gom gần như tự nó xảy ra.
Khoa nghĩ thêm một bước: mà nếu nhất định không cho đi chung thì sao?

## 6 · hang-dai · Mỗi đơn một chuyến · one_order_per_trip
Hình: Miệng túi khóa lại. Năm chỗ trên cầu, mỗi chỗ một thẻ. Hàng người dài ra khỏi cửa, qua đầu hẻm. Đồng hồ trên đầu người cuối cùng chạy tới 8.
Có một con số quy định cái túi to cỡ nào, tên là batch size. Mình dẹp luôn cái túi, bằng cách hạ con số đó xuống tới số không. Một nghìn người khách đó, con đường đó, mỗi đơn đi riêng.
Đúng một nghìn chuyến. Người đầu tiên có câu trả lời gần như tức thì. Người đứng thứ năm trăm đợi bốn giây.
Người cuối cùng đợi tám giây.
Khoa tưởng máy bị nghẽn, đi kiếm coi chỗ nào chạy chậm. Kiếm hoài không ra. Người đưa thư vẫn nhanh, Kafka vẫn trả lời đều. Nhìn ra cửa thì thấy năm chuyến đi, im một lát, năm chuyến về, rồi năm chuyến nữa đi. Cứ vậy hai trăm bận.
Chỉ có một cái hàng dài. Còn lúc có túi, cũng ngần đó khách, người xui nhất chỉ đợi cỡ một phần mười giây.
Vậy là Khoa có câu trả lời cho cái đêm Chủ nhật. Khách thưa mà mỗi đơn một chuyến thì chẳng sao, vì đâu ai phải xếp hàng. Khách đông mà mỗi đơn một chuyến thì người đứng cuối lãnh đủ.
Cậu xoay cái đồng hồ trong tay. Cái túi mới gom chơi chơi mà đã được vậy. Nếu mình gom cho đàng hoàng thì sao?

## 7 · hai-muoi-bon · Hai mươi bốn chuyến · the_pretty_number
Hình: Túi căng dần rồi tự buộc, đồng hồ đợi còn hơn nửa đã phải dừng. Chuyến to nối nhau qua cầu. Bộ đếm cả ngày: 24. Sếp ký vào mảnh giấy ghi "nửa giây".
Vẫn một nghìn khách buổi trưa, mình cho đợi tới một phần mười giây. Còn mười bốn chuyến. Túi nào cũng căng, chở bảy mươi mấy đơn.
Khoa để ý một chi tiết hay hay. Dặn đợi lâu vậy, mà túi đầy là người đưa thư đi liền, đâu có đứng cho hết giờ. Khách trưa đông, túi nào cũng đầy sớm.
Cậu suy ra: vậy có dặn lâu hơn nữa thì cũng đâu ai phải chịu. Cho dư ra luôn đi. Cậu ghi: tối đa nửa giây.
Lần này cậu đo kỹ. Bỏ lượt đầu, chạy nhiều lượt, đổi thứ tự đàng hoàng. Mình dựng cho cậu trọn một ngày thu nhỏ, một nghìn khách buổi trưa, rồi thêm mười khách khuya tới lẻ từng người.
Để mặc định, cả ngày hết hơn một trăm chuyến. Đợi nửa giây thì còn hai mươi bốn.
Đổi lại, tính trung bình mỗi khách đợi thêm chưa tới một phần mười giây. Cỡ một cái chớp mắt.
Sếp cầm tờ giấy lên, coi hai con số, hỏi có ai phàn nàn gì không. Chưa có ai. Sếp ký.
Từ hôm đó, quán chạy với nửa giây.

## 8 · chi-thu-goi · Đêm nào cũng khựng · the_night_call
Hình: Điện thoại bàn reo. Bên kia, chị Thu ngồi ở trạm xe trước bệnh viện. Về lại hình ảnh cảnh 1: người đưa thư đứng cửa, một thẻ trên tay, đồng hồ chạy mãi. Mười thẻ khuya, mười chuyến.
Khuya thứ Năm, điện thoại quán reo. Chị Thu hỏi: dạo này máy quán chậm hả em?
Khoa ngó xuống bảng số. Con số trung bình vẫn đẹp. Mấy hôm trước thì chắc cậu đã nói: dạ đâu có chị. Lần này cậu hỏi lại: chị thấy sao?
Chị Thu nói: chị bấm xong là nó khựng một cái rồi mới chịu báo. Có chút xíu à. Mà đêm nào cũng khựng, hồi tuần trước đâu có.
Khoa lấy buổi đo cũ ra, lần này chừa hết khách trưa, chỉ nhìn mười người khách khuya. Người thứ nhất, hơn nửa giây. Người thứ hai, hơn nửa giây. Cả mười người đều vậy, lâu gấp chừng mười lần hồi để mặc định.
Cậu nhìn ra cửa. Người đưa thư đang đứng đó, tay cầm tô cháo của chị Thu, ngóng con đường vắng. Cậu dặn nó đợi, thì nó đợi, cho tới hết giờ.
Rồi nó đi, vẫn đúng một đơn. Khoa nhẩm lại hai mươi bốn chuyến mình đem khoe. Mười chuyến trong đó là của mười người này. Bắt họ đứng nửa giây, mà chẳng bớt được cho ai chuyến nào.
Khoa nói vào điện thoại: chị nói đúng rồi. Để em coi lại.

## 9 · hai-nguoi-sat-nhau · Khách 957, khách 958 · two_neighbours
Hình: Một nghìn chấm khách xếp theo thứ tự bấm, độ cao là thời gian đợi. Chấm thấp đều tới 957, dựng đứng lên từ 958. Hai người đứng sát vai nhau: một túi đầy vừa đi, một túi mới gần như rỗng.
Cúp máy xong, cậu chưa đổi lại liền. Cậu hỏi bạn: khách khuya mà em còn sót, thì khách trưa em có sót ai không anh?
Hai anh em trải một nghìn người khách trưa ra thành một hàng, theo đúng thứ tự họ bấm. Ai đợi lâu thì chấm nằm cao. Hàng chấm chạy là là dưới thấp, dài thiệt dài. Gần tới cuối thì nó dựng đứng lên như bức tường.
Chân tường là khách số chín trăm năm mươi tám.
Người đứng ngay trước, khách chín trăm năm mươi bảy, có câu trả lời gần như liền. Hai người bấm cách nhau một phần nghìn giây. Người sau đợi lâu gấp chừng mười lần.
Khoa tìm coi hai đơn khác nhau chỗ nào. Chẳng khác gì. Khác ở cái túi. Khách trước vừa kịp leo vào một túi sắp đầy, và túi đó đi luôn. Khách sau mở miệng một cái túi mới, mà sau lưng chỉ còn bốn mươi hai người nữa là hết giờ trưa.
Bấy nhiêu người thì không đầy nổi túi. Vậy là cả nhóm nằm đó, đợi cho hết nửa giây, như mấy người khách khuya.
Khoa chỉ vào chân tường: túi đầy thì đi liền, em thấy hoài. Mà em chưa hỏi, lỡ nó không đầy thì sao.

## 10 · nguoi-doi-lau · Nhìn người đợi lâu · the_longest_wait
Hình: Đường trung bình nằm sát cụm chấm khách trưa, cách xa cụm chấm nửa giây ở trên. Khoa kéo một vạch khác lên gần đỉnh, nhãn "p99". Kim linger trả về 5. Chị quản lý giơ tay phía góc quán.
Khoa kẻ một đường ngang ngay chỗ con số trung bình. Đám đông khách trưa nằm quanh đó trở xuống. Còn mấy người đợi nửa giây thì nằm tuốt phía trên, cách một khoảng trống hoác. Cậu nói: em đem khoe con số này, mà nhìn vô nó thì đâu có biết là có mấy người kia.
Trong nghề có một con số để nhìn cho ra mấy người kia. Cứ hình dung một trăm người khách, xếp từ đợi ít tới đợi nhiều. Bỏ người cuối hàng ra, rồi hỏi người đứng chót bây giờ đợi bao lâu. Con số đó gọi là p99, chín mươi chín phần trăm khách đợi không quá mức này.
Đo lại bằng con số đó, để mặc định thì cỡ một phần mười giây trở lại. Dặn đợi nửa giây thì ra hơn nửa giây, khỏi giấu ai được.
Thật ra nửa giây thì chưa ai bỏ quán mà đi. Nhưng đêm nào họ cũng chịu, và chịu mà chẳng được gì. Khoa trả linger về lại năm phần nghìn giây.
Rồi cậu ngẩng lên, thấy chị quản lý vẫn ngồi ở góc quán, bên cái xấp giấy của bữa thứ Hai.
Chị hỏi: khách nào em cũng bấm giờ hết rồi ha. Vậy còn chị?

## 11 · hai-tram-don · Hai trăm đơn của chị · her_progress_bar
Hình: Thanh tiến độ 200 nhích từng nấc, mỗi nấc một thẻ qua cầu rồi mới tới thẻ kế. Khoa vặn linger lên. Thanh chậm hẳn đi. Đồng hồ: 10 rồi 29. Chị quản lý quay qua nhìn Khoa.
Khoa kéo ghế qua ngồi kế chị. Chị bấm nhập, thanh tiến độ bò từng nấc. Mình cho nhập đúng hai trăm đơn như vậy trên quán thu nhỏ, mất mười giây, và chạy hết hai trăm chuyến.
Bây giờ cậu đã biết phải hỏi gì trước. Trong lúc đứng ngóng, có ai tới kịp không? Cậu ngó xấp giấy. Có chứ, cả hai trăm đơn đang nằm sẵn ở đây, đông như giờ trưa.
Vậy chỗ này thì đáng để đợi. Cậu tăng linger lên một phần mười giây, chỉ cho riêng phần nhập của chị, để nó gom.
Chị bấm lại. Thanh tiến độ bò chậm hơn cả hồi nãy. Mười giây trôi qua, chưa được một nửa. Hai mươi giây. Tới giây thứ hai mươi chín mới xong.
Chậm gần gấp ba. Và vẫn đủ hai trăm chuyến, mỗi chuyến một đơn.
Chị quản lý không nói gì, chỉ quay qua nhìn cậu.
Khoa nhìn lại xấp giấy. Đơn có đủ, giờ đợi cũng có. Vậy mà người đưa thư vẫn đứng một mình ngoài cửa, y như đêm chị Thu đặt cháo.

## 12 · tu-doi-minh · Đợi chính mình · waiting_for_itself
Hình: Người nhập đơn đứng nhìn tờ giấy hẹn trống, sau lưng là 199 thẻ. Ngoài cửa, người đưa thư ngóng về phía người đó. Hai ánh mắt chạm nhau. Rồi cả xấp thẻ trút vào túi, ba chuyến đi, 200 tờ giấy hẹn cùng hiện chữ.
Khoa hỏi: cái máy nó nhập làm sao hả anh?
Bạn ngó lảng đi chỗ khác. Phần nhập đó bạn viết, và viết rất cẩn thận. Gửi một đơn, cầm tờ giấy hẹn, đứng đợi cho tới khi trên giấy có kết quả. Có rồi mới gửi đơn kế.
Khoa ngồi im, lần theo từng bước, rồi bật cười. Người đưa thư đứng ở cửa, ngóng đơn thứ hai. Còn phần nhập thì đứng ở quầy, ngóng kết quả của đơn thứ nhất. Đơn thứ hai còn nằm trong tay nó, mà nó chưa chịu đưa.
Hai người đứng đợi lẫn nhau, cho tới khi hết giờ ngóng. Hai trăm lần như vậy.
Cho nên tăng linger ở đây chỉ kéo dài thêm khúc đứng nhìn nhau. Chỗ phải sửa là cách gọi send trong ứng dụng của bạn. Trao hết hai trăm đơn trước, gom đủ hai trăm tờ giấy hẹn, rồi mới ngồi đợi từng tờ có kết quả. Vẫn đợi đủ, tờ nào báo lỗi thì vẫn biết.
Mình trả linger về mặc định, chỉ sửa đúng chỗ đó, rồi chạy lại.
Ba chuyến. Xong trước khi Khoa kịp bấm đồng hồ, chưa tới một phần mười giây.
Chị quản lý ngó màn hình, ngó xấp giấy, rồi nói: vậy là mấy bữa nay chị ngồi coi hai đứa nó nhường nhau.

## 13 · so-cu · Hai mươi nghìn đơn cũ · nobody_is_waiting
Hình: Sếp đặt một chồng sổ giấy bám bụi lên quầy. Khoa nhìn quanh quán, không có ai ngồi đợi. Hai cần gạt "túi" và "nén" cùng gạt lên. Đồng hồ rút từ 2,5 xuống còn chưa tới nửa giây.
Sếp thấy vậy thì khoái, bê ra một chồng sổ giấy từ hồi quán chưa có máy. Hai mươi nghìn đơn cũ, nhờ Khoa đưa hết vào Kafka.
Khoa hỏi trước: có ai đang ngồi đợi mấy đơn này không sếp?
Sếp phủi bụi trên bìa: người ta ăn xong từ đời nào rồi.
Vậy thì khỏi sợ bắt ai đứng lâu, cứ cho chở nặng tay. Phần nhập này đã sửa rồi, trao đơn liên tục, túi nào cũng đầy. Khoa cho may cái túi to gấp tám. Rồi sẵn tay, cậu bật thêm một thứ nữa là nén.
Nén là viết gọn lại trước khi gửi. Đơn nào cũng lặp lại chừng đó chữ, nào mã đơn, tên món, số bàn. Bỏ chung một túi thì mấy chữ giống nhau chỉ cần viết một lần, chỗ sau ghi là như trên.
Mình cho chạy. Mặc định thì hai giây rưỡi. Bật hai thứ lên, nhanh gấp bảy lần.
Sếp vỗ tay: cái nén này hay thiệt!
Khoa cũng đang cười, rồi cậu nhìn xuống mu bàn tay. Hàng chữ bữa trước đã phai gần hết. Cậu nói: khoan sếp, em đổi hai thứ một lúc.

## 14 · hai-can-gat · Công của ai? · two_levers
Hình: Hai cần gạt "túi", "nén", hai đồng hồ "chuyến", "byte". Gạt nén: chỉ kim byte tụt. Gạt túi: chỉ kim chuyến tụt, đồng hồ thời gian tụt theo. Một mẩu giấy tí hon chui vào phong bì to hơn nó.
Khoa trả túi về cỡ cũ, chỉ để nén. Chữ trên đường còn chừng một phần sáu. Còn thời gian thì vẫn hai giây rưỡi, chẳng nhanh hơn chút nào.
Rồi cậu làm ngược lại, bỏ nén, chỉ để túi to. Chữ còn nguyên, mà số chuyến rớt từ gần ba trăm xuống còn hơn ba chục. Và nhanh y như lúc bật cả hai.
Vậy khúc nhanh là công của cái túi. Nén cũng có công, mà công khác, là bớt chữ phải chở.
Khoa hỏi: chở nhẹ đi sáu lần, sao nó không tới sớm hơn hả anh?
Tại con đường mình giả lập thì dài, chứ không hẹp. Xe chở đầy hay chở vơi, chạy cũng chừng đó thời gian. Gặp đường hẹp thì nén có thể khác hẳn, cái đó mình chưa đo.
Khoa thử thêm một chuyện cho vui. Cậu lấy một lời nhắn ngắn ngủn, chỉ có mã đơn với chữ xong, cho đi một mình, rồi nén. Nó to ra. Đi lẻ thì lấy đâu ra chữ lặp mà bớt, lại phải mang thêm cái vỏ.
Khoa nói: vậy nén cũng cần có bạn đi chung.
Sếp nhìn hai cái cần gạt, gãi đầu: hên là em chưa cho anh ký.

## 15 · dang-doi-ai · Đang đợi ai? · who_is_waiting
Hình: Khuya, lặp lại khung hình cảnh 1. Người đưa thư ngó đường một cái rồi đi ngay. Điện thoại chị Thu sáng xanh. Khoa đặt đồng hồ bấm giờ xuống quầy, úp mặt số.
Khuya thứ Bảy, sếp ra quầy hỏi: rồi chốt lại, đợi bao lâu là vừa?
Khoa cầm cái đồng hồ lên, mà không bấm. Cậu hỏi ngược lại: đợi ai hả sếp?
Rồi cậu kể. Giờ trưa thì đơn tự kẹt lại với nhau, khỏi cần dặn thêm. Giờ khuya thì chẳng có ai tới, dặn đợi chỉ khổ người đang đứng. Còn xấp giấy của chị quản lý thì phải đưa đơn ra đã, rồi hẵng nói chuyện đợi.
Nên khách đặt món thì quán để nguyên mặc định. Đổ sổ cũ thì cho túi to, vì không ai ngồi ngóng. Đó là quán này, với con đường này. Quán của bạn phải tự bấm giờ, và nhớ bấm cả lúc vắng. Cách chạy lại mấy buổi đo có ghi ở phần mô tả.
Đang nói thì có đơn mới. Một tô cháo, của chị Thu.
Người đưa thư cầm đơn, ngó ra đường một cái, nhanh tới mức Khoa không kịp thấy. Rồi đi luôn, một mình một đơn.
Lát sau chị Thu nhắn cho quán: hết khựng rồi nha em.
Khoa úp cái đồng hồ xuống quầy. Một mình một đơn, mà lần này cậu thấy vậy là phải.

## 16 · chong-quyen · Trang đầu tiên · the_first_page
Hình: Khoa lật ngược quyển về những dòng đầu, thẻ đơn cũ vẫn sáng. Sau lưng, chồng quyển cao dần. Sếp ngước nhìn, một cây chổi dựng ở góc, không ai cầm.
Trước khi về, Khoa mở quyển ra dò coi hai mươi nghìn đơn cũ đã vào đủ chưa. Đủ hết. Cậu lật tiếp lên trên, rồi lật mãi, tới những trang đầu.
Đơn mười sáu vẫn còn đó, của cái chị được bưng hai tô hủ tiếu. Cả bữa tiệc của chú Thịnh, một trăm năm mươi phần, cũng còn đủ. Nấu xong rồi, ăn xong rồi, tiền cũng trả rồi. Chẳng ai xé đi trang nào.
Khoa gọi: sếp ơi, từ hồi mở quán tới giờ, nó giữ hết trơn.
Sếp đi lại, nhìn chồng quyển. Khoa nói: nén rồi thì mỗi ngày nó dày lên ít hơn.
Sếp hỏi: ít hơn, mà vẫn dày lên phải không?
Dạ, vẫn dày lên.
Sếp ngước nhìn chồng quyển thêm một hồi: vậy mình giữ tới chừng nào? Hay là Kafka nó tự dọn?
Khoa đang định gật đầu, thì sếp hỏi thêm câu nữa: mà lúc nó dọn, nó có hỏi mình không?
