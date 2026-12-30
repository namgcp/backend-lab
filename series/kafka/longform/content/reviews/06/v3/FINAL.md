# Nấu dư hay bỏ sót? Khi bếp Kafka mở lại, nó đọc tiếp từ đơn nào

Góc mở: hai lần cúp điện, hai người khổ. Lần đầu chị quản lý bưng tô phở nấu dư, xót đồ ăn. Lần sau một bác xe ôm ngồi đợi mãi không có gì. Sửa cho người này vui thì người kia lãnh đủ, tới khi một lời dặn được đổi để chiều chị quản lý, rồi nằm im tới sau Tết mới sinh chuyện.

## 1 · hai-lan-cup-dien · Hai lần cúp điện · two_blackouts
Hình: Màn chia đôi. Bên trái chị quản lý bưng tô phở bốc khói, bàn nào cũng có tô rồi. Bên phải bác xe ôm ngồi trước bàn trống, áo mưa vắt ghế.
Mùa mưa, quán cúp điện hai lần trong một tuần.
Lần đầu, có điện lại được một lúc thì chị quản lý đứng giữa quán, tay bưng tô phở nóng hổi, không biết đưa cho ai. Người khách gọi tô đó đang ngồi kia, ăn gần hết rồi. Chị nhìn miếng thịt bò, xót đứt ruột.
Lần sau, có điện lại, chẳng dư tô nào. Nhưng ở cái bàn sát cửa có bác xe ôm, áo mưa còn vắt trên ghế. Bác gọi phở từ trước lúc cúp điện. Bác đợi, rồi đợi nữa, rồi hỏi khẽ: quán quên tôi hả?
Cả hai lần đều là Khoa đứng bếp, đều đang nấu dở một đơn thì đèn tắt. Vậy mà một lần thì dư, một lần thì thiếu.
Giữa hai lần đó, có người đã sửa phần mềm. Người đó là bạn. Bạn sửa chính là để chị quản lý khỏi phải bưng tô phở dư thêm lần nào nữa.
Mà đó chưa phải lần sửa tai hại nhất. Lần tai hại nhất, bạn thử kỹ rồi, thấy êm ru, vậy mà tới sau Tết mới lòi ra.

## 2 · don-muoi-mot · Đọc tiếp từ đơn mười một · resume_at_eleven
Hình: Phát lại lượt thật. Thẻ 11–15 đã nấu, thẻ 16 đang dở, đèn tắt. Đèn sáng, tay Khoa quay về thẻ 11; năm thẻ đóng dấu lần hai.
Kể lần đầu trước đã, vì lần đó trả lời đúng một câu Khoa từng hỏi bạn. Đang ôm một mẻ mười đơn, tới đơn thứ sáu thì mất điện, có điện lại thì nấu tiếp từ đơn nào?
Hôm đó Khoa đã nấu xong mẻ đầu, mười đơn. Cậu ôm tiếp mẻ thứ hai, từ đơn mười một tới đơn hai mươi. Xong được năm đơn, đang dở đơn mười sáu thì tối thui.
Mình dựng lại đúng cảnh này trên quán thu nhỏ, cho mất điện thật, tức là cắt ngang chương trình, không cho nó kịp dặn dò gì. Rồi bật lên lại.
Khoa đoán là đơn mười sáu, vì cậu đang làm dở nó mà. Bạn cũng đoán vậy.
Nó đọc tiếp từ đơn mười một.
Năm đơn đã bưng ra bàn, bếp nấu lại hết. Tô phở trên tay chị quản lý là một trong năm phần đó.
Khoa gãi đầu. Rõ ràng em nhớ em làm tới đơn mười sáu, sao mở lên nó lại không nhớ?

## 3 · hai-cai-moc · Hai cái mốc · two_positions
Hình: Một quyển sổ, hai mốc: ngón tay Khoa ở dòng 20, dải đánh dấu sau dòng 10. Đèn tắt, ngón tay tan mất, dải còn nguyên.
Vì chỗ bếp nhớ với chỗ Kafka nhớ là hai chỗ khác nhau.
Lúc ôm mẻ thứ hai, bếp lật sổ một phát lấy luôn mười đơn. Trong đầu nó, ngón tay đã chỉ qua đơn hai mươi, lần sau cứ từ đó mà lật tiếp. Cái mốc này nằm trong bộ nhớ, nên cúp điện là bay.
Cái mốc kia là dải đánh dấu, nằm bên Kafka. Mình đo cả hai cùng lúc. Suốt mẻ thứ hai, ngón tay chỉ ở hai mươi, còn dải đứng yên sau đơn mười. Nó chỉ nhích khi có người báo: tôi làm tới đây rồi, ghi lại giùm. Trong nghề, việc báo đó gọi là commit. Còn số thứ tự của từng dòng trong sổ thì gọi là offset.
Vậy ai báo? Bạn đâu có viết dòng nào. Là Spring báo giùm, và nếu không ai dặn khác, nó đợi xong nguyên mẻ rồi mới báo một lần.
Đèn sáng lại, ngón tay mất rồi, chỉ còn cái dải. Dải nằm sau đơn mười thì bếp nấu từ đơn mười một, vậy thôi.
Chị quản lý nghe tới đây thì đặt tô phở xuống bàn. Sao phải đợi xong mới báo? Cầm đơn lên là báo luôn đi, cho nó khỏi nấu lại.

## 4 · bao-truoc · Báo trước khi nấu · tell_before_cooking
Hình: Phát lại lượt thật. Mỗi thẻ được đóng dấu "xong" trước khi lên chảo. Đèn tắt ở thẻ 16. Mở lại, tay Khoa chỉ thẻ 17. Ô 16 trống.
Nghe cũng có lý. Bạn sửa liền tối đó. Từ giờ Spring khỏi báo giùm, bếp tự báo. Cầm đơn nào lên, bếp báo đơn đó xong, rồi mới bắc chảo.
Mấy hôm sau trời lại mưa, lại cúp điện. Y như lần trước: năm đơn của mẻ thứ hai xong rồi, đơn mười sáu đang nằm trên bếp.
Có điện, Khoa mở lên. Lần này bếp đọc tiếp từ đơn mười bảy. Chị quản lý đếm lại, không dư phần nào. Chị cười tươi, giơ ngón cái với bạn.
Rồi chị thấy bác xe ôm.
Đơn mười sáu là của bác. Bếp đã báo xong từ lúc tô phở còn chưa có nước lèo. Kafka nghe vậy thì dời dải qua luôn. Lúc mở lại, đơn mười sáu nằm phía trên dải, mà bếp thì chỉ nhìn từ dải trở xuống. Không phải nấu trễ đâu. Là không ai nấu nó nữa.
Trong sổ, dòng mười sáu vẫn còn đó, rõ từng chữ. Nếu bác không lên tiếng thì cũng chẳng ai biết.

## 5 · tha-du-tha-thieu · Thà dư hay thà thiếu? · extra_or_missing
Hình: Cái cân. Một bên tô phở dư, một bên cái bàn trống. Dải đánh dấu đứng giữa, chỉ cầm một con số.
Tối đó trong quán có cãi nhau.
Chị quản lý bảo: một bữa mưa mà đổ năm phần ăn, tháng này chị báo cáo làm sao? Khoa thì nhìn ra cái bàn sát cửa: nhưng mà chị ơi, bác ấy đợi gần cả tiếng.
Cả hai đều đúng. Kẹt một nỗi, Kafka không phân xử giùm được. Đơn nào chín, đơn nào chưa, nó không thấy. Nó chỉ giữ một con số, do bếp gửi tới. Nấu xong mới báo, xui thì nấu lại. Báo xong mới nấu, xui thì mất luôn.
Mà dư thì có người la lên liền, tô phở nằm sờ sờ ra đó. Còn thiếu thì im ru.
Nên bạn phải tự hỏi mình chịu được chuyện nào. Tô phở dư còn đem mời anh bảo vệ được, chứ người khách bị bỏ quên thì có khi không bao giờ quay lại. Còn nếu mỗi đơn là một lần trừ tiền trong thẻ của người ta, làm lại lần hai cũng to chuyện lắm.
Chị quản lý im một lúc rồi chịu. Thôi, thà dư. Nhưng em làm sao cho nó dư ít ít thôi.

## 6 · bao-tung-don · Xong đơn nào báo đơn đó · one_by_one
Hình: Phát lại lượt thật. Dải bám sát tay Khoa, từng thẻ một. Đèn tắt ở 16, mở lại đúng 16. Hai mươi lăm ô đều có đúng một dấu.
Dư năm phần là do bếp gom cả mẻ mới báo. Vậy thì nấu xong đơn nào, báo luôn đơn đó.
Mình cho cúp điện lần nữa, cũng ngay đơn mười sáu. Lần này dải đi sát bên tay Khoa, đang nằm sau đơn mười lăm. Mở lên, cậu nấu lại đơn mười sáu từ đầu, vì hồi nãy mới làm dở. Buổi đó không khách nào nhận hai phần, cũng không ai bị sót.
Chị quản lý vui. Khoa thì hỏi một câu làm bạn khựng lại: lỡ em vừa bưng món ra, chưa kịp báo mà cúp điện thì sao anh?
Thì vẫn có một tô nấu lại. Kẽ hở đó hẹp thôi, nhưng nó có thật. Buổi này điện không tắt trúng vào đó.
Còn sếp thì ngại chuyện khác: mỗi đơn một lần chạy đi báo, ngày lễ khách đông thì sao? Tốn bao nhiêu, mình chưa đo. Nhưng sếp đã ngại thì bạn trả bếp về kiểu cũ, xong mẻ mới báo.
Rồi sếp nghĩ ra một chiêu cho nhanh: tuyển thêm người phụ.

## 7 · nguoi-phu · Đưa cho người phụ · the_helper
Hình: Phát lại lượt thật. 100 thẻ trao tay ào ào, dải chạy vọt xuống cuối. Người phụ mới cầm thẻ thứ hai. Đèn tắt ở 76, hai mươi lăm ô tối.
Cách làm mới thế này. Khoa chỉ đứng lật sổ, thấy đơn thì đưa cho người phụ đứng sau lưng, rồi quay lại lật tiếp. Trong code, đó là hàm nhận đơn giao việc cho một luồng khác rồi trả về ngay.
Mình thử với một trăm đơn. Khoa đưa hết chồng đơn trong chớp mắt. Nhìn từ ngoài vào thì mê lắm, đơn vừa tới đã nhận xong.
Có điều người phụ cũng chỉ có hai tay. Anh mới nấu tới đơn thứ hai thì dải đánh dấu đã nằm sau đơn một trăm rồi.
Anh nấu tới đơn bảy mươi sáu thì cúp điện. Có điện lại, bếp mở lên, nhìn dải, rồi nấu luôn từ đơn một trăm lẻ một, là đơn khách vừa gửi. Còn hai mươi lăm đơn cuối của chồng cũ, tính luôn cái đơn đang dở, không ai nấu nữa.
Vậy là hai mươi lăm người khách ngồi đợi y như bác xe ôm. Mà mở log ra tìm, không có lấy một dòng lỗi.
Khoa thề là em đâu có báo xong. Em chỉ nói em nhận rồi thôi mà.
Vậy ai là người nói câu: xong rồi?

## 8 · tra-ve-la-xong · Trả về là xong · return_means_done
Hình: Khoa đưa thẻ ra sau lưng, tay kia vô tình gạt cái chuông "xong". Dải nghe chuông thì chạy. Lần sau, người phụ đặt tô lên quầy rồi Khoa mới gạt chuông.
Là bạn đó. Bạn nói mà không biết mình đã nói.
Với Spring, khi cái hàm nhận đơn chạy tới dòng cuối rồi trả về êm xuôi, thì tức là đơn đó xong. Nó đâu biết trong hàm bạn chỉ mới nhờ người khác làm giùm. Khoa nói em nhận rồi, mà tới tai Kafka thì thành khách có món rồi.
Muốn giao việc cho người khác cũng được, nhưng phải đợi người ta nấu xong, rồi hàm mới được trả về. Bạn sửa lại như vậy, còn chị quản lý thì đi xin lỗi từng bàn.
Anh đồng nghiệp ngồi cạnh thấy bạn vật vã cả tuần với chuyện ai báo, báo lúc nào, thì tội nghiệp. Sao em không để Kafka nó tự lưu cho khỏe? Có sẵn cái công tắc mà.

## 9 · tu-luu · Tự lưu cho khỏe · autosave
Hình: Phát lại lượt thật. Đồng hồ gõ nhịp năm giây, dải nhảy tới 50 rồi đứng. Bếp nấu nốt tới 80, tắt êm. Mở lại, mâm ba mươi tô chạy ra.
Cái công tắc đó là enable auto commit, cái dòng bài trước mình thấy tự nhiên bị tắt, mà trong quán chẳng ai đụng tới. Bật nó lên, cứ khoảng năm giây, lúc bếp quay lại lật sổ, thư viện Kafka lưu giùm một lần.
Hôm sau thợ điện tới sửa dây. Lần này có báo trước, nên quán tắt bếp đàng hoàng. Khoa nấu nốt mẻ đang cầm, tới đơn tám mươi, lau tay rồi mới nghỉ. Còn gì êm hơn nữa.
Thợ về, bếp mở lên, và nấu lại ba mươi đơn.
Lần lưu gần nhất là ở đơn năm mươi. Còn lúc nghỉ, bản Spring mình dùng trả sổ lại cho Kafka xong rồi mới tới bước lưu. Mà sổ trả rồi thì bếp hết quyền lưu.
Con số ba mươi là của riêng buổi này, bữa khác sẽ khác. Nhưng lưu càng thưa thì càng dễ làm lại nhiều.
Chị quản lý bưng nguyên một mâm ra, đặt xuống trước mặt bạn. Chị không nói gì. Chị kéo ghế ngồi xuống, đòi xem cái file.

## 10 · doi-loi-dan · Đây rồi, thủ phạm đây · wrong_culprit
Hình: Ngón tay chị quản lý chỉ vào tờ giấy ghi "đọc từ đầu". Tờ đó bị thay bằng tờ "đơn mới thôi". Bên cạnh, công tắc tự lưu lặng lẽ gạt xuống.
Chị không biết lập trình, nhưng chị biết đọc. Chị dò từng dòng rồi gõ ngón tay lên màn hình. Đây nè. Đọc từ đầu. Em dặn nó đọc từ đầu, hèn chi nó cứ nấu lại hoài.
Dòng đó tên là auto offset reset. Quán đang để earliest, nghĩa là đọc từ đơn cũ nhất còn trong sổ. Nó còn một lựa chọn khác là latest, tức là chỉ lấy đơn mới, từ giờ trở đi.
Khoa đứng sau lưng, nói nhỏ xíu: mà bữa cúp điện, em nấu lại từ đơn mười một, có phải đơn số một đâu chị.
Không ai nghe cậu hết. Bạn thì mệt rồi, mà chị quản lý vừa mất ba mươi phần ăn. Bạn đổi earliest thành latest cho chị vui. Sẵn tay, bạn gạt luôn cái công tắc tự lưu về như cũ.
Vậy là trong một buổi tối, bạn sửa hai chỗ.

## 11 · thu-roi-van-vay · Thử rồi, êm lắm · looks_the_same
Hình: Hai quán thu nhỏ song song, một tờ "đọc từ đầu", một tờ "đơn mới thôi". Cả hai mở lại đều chỉ vào thẻ 11, đều nấu đủ tới thẻ 20.
Mà bạn đâu có đổi ẩu. Trước khi để luôn, bạn thử đàng hoàng.
Bạn cho bếp nấu mười đơn, tắt êm. Trong lúc bếp tắt, khách đặt thêm mười đơn nữa. Nếu lời dặn mới làm sót đơn thì sẽ lòi ra ngay chỗ này. Bạn mở lên, bếp đọc từ đơn mười một, nấu đủ cả mười.
Đổi về lời dặn cũ, làm lại y vậy, cũng đủ mười. Mình cũng chạy cặp này trên quán thu nhỏ, và hai bên giống nhau từng đơn một.
Đáng lẽ chỗ này phải thấy lạ. Hai lời dặn ngược nhau hẳn, mà kết quả lại y chang. Nhưng thấy chạy đúng thì mình mừng, chứ ai lại đi hỏi vì sao nó đúng.
Bạn để luôn latest. Từ hôm sau, tắt mở bếp không còn dư phần nào, cả quán tin là nhờ đổi lời dặn. Đêm nào cũng tắt, sáng nào cũng mở, gần một năm trời không sót đơn nào.
Rồi tới Tết, sếp cho cả quán nghỉ mười ngày.

## 12 · khai-truong · Ngày khai trương · reopening_day
Hình: Lịch Tết bay từng tờ. Quán treo đèn, bếp đỏ lửa. Chú Thịnh dắt tổ thợ vào. Bàn khách vãng lai có đồ ăn, bàn chú Thịnh trống.
Quán nghỉ, nhưng ứng dụng vẫn nhận đơn đặt trước cho ngày khai trương. Mấy hôm cuối kỳ nghỉ có mười đơn vào sổ.
Trong đó có chú Thịnh. Chú đặt cơm cho cả tổ thợ ăn bữa đầu đi làm lại, lấy hên đầu năm. Lần trước chú đặt tiệc mà quán không hề có đơn, nên giờ chú kỹ lắm, đặt xong còn gọi hỏi bạn: vô sổ thật chưa con? Bạn mở sổ ra xem hẳn hoi, đọc cho chú nghe đúng số dòng. Vô rồi chú, lần này chắc chắn.
Sáng khai trương, Khoa mở bếp. Khách ghé ngang gọi món, món ra vèo vèo. Ai cũng khen đầu năm quán làm ăn suôn sẻ.
Rồi chú Thịnh dắt tổ thợ tới, áo còn mới tinh. Chị quản lý vào bếp hỏi phần của chú. Khoa ngơ ngác: chú Thịnh nào chị? Từ sáng tới giờ em có thấy đơn nào của chú đâu.
Người vừa ghé thì có ăn. Người đặt trước mấy ngày thì đứng nhìn. Cả mười đơn đặt trước, bếp không hề hay biết.
Bạn mở sổ. Đơn của chú vẫn nằm đúng cái dòng bạn đã đọc qua điện thoại.

## 13 · dai-da-mat · Dải đâu mất rồi? · missing_marker
Hình: Bạn soi quyển sổ: dải mới nằm dưới mười đơn đặt trước, chỗ dải cũ sau đơn 10 trống trơn. Lùi lịch: từng ngày một, dải nhạt dần, tới ngày thứ bảy thì tan. Tờ "đơn mới thôi" sáng lên.
Không ai sửa phần mềm. Không ai đụng tới cấu hình. Bạn lục log, thấy hai dòng nằm lẫn trong đám dòng thường ngày. Dòng đầu nói: không tìm thấy vị trí đã lưu. Dòng sau nói: đặt lại vị trí, về cuối sổ.
Không tìm thấy? Cái dải đó đi theo bếp cả năm nay mà.
Thì ra dải đánh dấu cũng có hạn. Một nhóm không còn ai chạy, Kafka giữ dải thêm bảy ngày, đó là mức mặc định, rồi dọn. Quán nghỉ mười ngày.
Sáng khai trương, bếp tới xưng tên. Cái tên dùng cả năm trời, mà Kafka cứ như gặp người lạ. Người lạ thì đọc từ đâu? Tới lúc này nó mới giở lời dặn ra xem. Trên đó ghi: đơn mới thôi.
Vậy là bếp bước thẳng xuống cuối sổ, đứng chờ khách mới. Mười đơn đặt trước nằm ngay sau lưng.
Câu nói nhỏ xíu của Khoa hôm đó đúng. Khi dải vẫn còn dùng được, bếp đâu có ngó tới lời dặn. Cái công tắc tự lưu mới là thứ bạn sửa trúng. Còn dòng kia nằm im gần một năm, đợi đúng một kỳ nghỉ đủ dài.

## 14 · nghi-ngan-nghi-dai · Nếu đừng đổi thì sao? · short_or_long_break
Hình: Phát lại lượt thật, bốn quán nhỏ. Nghỉ ngắn: hai quán cùng chỉ thẻ 11. Nghỉ dài: một quán nhảy tới thẻ 21, một quán quay về thẻ 1.
Vậy nếu hôm đó bạn để nguyên câu đọc từ đầu, chú Thịnh có cơm không?
Mình dựng lại kỳ nghỉ đó để xem. Đợi bảy ngày thì lâu quá, mình rút hạn giữ dải xuống còn một phút. Bạn muốn thử theo thì hướng dẫn ở phần mô tả. Còn lại giữ nguyên: mười đơn đã nấu, mười đơn gửi tới trong lúc nghỉ.
Với lời dặn đơn mới thôi, bếp đọc từ đơn hai mươi mốt, bỏ quên đủ mười đơn. Với lời dặn đọc từ đầu, bếp quay về tận đơn số một, nấu lại mười đơn cũ, rồi nấu đủ mười đơn đặt trước. Có mười phần dư, nhưng chú Thịnh có cơm.
Còn một trường hợp nữa bếp cũng giở lời dặn ra: dải vẫn còn, mà cái dòng nó chỉ tới đã bị dọn khỏi sổ. Lúc đó, câu đơn mới thôi cũng làm nó nhảy thẳng xuống cuối.
Chị quản lý nhìn hai kết quả, một bên dư mười phần, một bên mười khách ngồi đợi. Lại là câu hỏi hồi mùa mưa. Hôm đó cả quán đã chọn thà dư, rồi vô tình chọn ngược lại, ở một dòng tưởng chẳng ăn nhằm gì.

## 15 · thuc-don-moi · Lần này chị chọn · she_chooses
Hình: Mười tờ giấy nấu tay lên bếp, tổ thợ ăn cơm. Tờ "đọc từ đầu" dán lại. Cạnh cửa bếp treo mảnh giấy: dải đang ở dòng mấy.
Trước hết phải lo cho người đang đói. Bạn in mười đơn ra giấy, Khoa nấu tay từng phần. Chị quản lý bưng cơm ra cho tổ thợ, xin lỗi chú Thịnh. Chú xua tay: có ăn là được rồi con. Mà con nói vô sổ rồi mà?
Dạ, vô sổ thật. Có trong sổ với có người nấu, hóa ra là hai chuyện.
Chị quản lý quay vào, nói với bạn: đổi lại đi em. Đồ ăn dư thì chị xót, chứ để người ta ngồi đợi, chị chịu không nổi.
Bạn đổi về lại earliest. Nhưng nó chưa phải phép màu. Lỡ mất dải nữa, bếp sẽ nấu lại hết những đơn cũ còn trong sổ, còn đơn nào đã bị dọn khỏi sổ thì chịu. Nên trước kỳ nghỉ dài, bạn ghi ra giấy dải đang nằm ở dòng nào. Mở cửa lại, hỏi Kafka xem dải còn không đã. Mất rồi thì kéo dải về đúng dòng đã ghi, xong mới cho bếp vào.
Khoa hỏi có cách nào để nó đừng tự đoán không. Có, dặn none. Mình thử với một cái tên chưa có dải, bếp không chịu mở, báo lỗi đỏ lòm. Hơi ồn, nhưng ít ra nó chịu hỏi mình.
Chị quản lý gật gù, thà nó la lên. Nhưng thôi, quán mình cứ để đọc từ đầu đã.
Chị vừa dứt câu thì đèn trong quán chớp một cái, tắt rồi sáng lại liền.

## 16 · bon-muoi-bon-giay · Bốn mươi bốn giây · forty_four_seconds
Hình: Đèn sáng lại, Khoa đứng sẵn, sổ khép trên quầy với các thẻ đơn chờ. Đồng hồ chạy tới 44. Bên cạnh Khoa có một chỗ đứng trống mờ mờ.
Chỉ chớp một cái thôi, mà cái bếp đang nấu cũng đủ tắt ngang. Lần này không ai hốt hoảng. Khoa còn đọc vanh vách: đang dở mẻ, chưa báo, nên mở lên em nấu lại từ đầu mẻ. Dư vài phần, chị đừng la em nghe. Chị quản lý phì cười.
Khoa bật bếp lên liền tay. Đơn đang nằm chờ trong sổ. Cả quán chỉ có mình cậu đứng bếp, không ai giành.
Vậy mà Kafka không giao sổ. Mười giây. Hai mươi giây. Khách bắt đầu ngoái đầu nhìn vào. Khoa đứng đó, hai tay từ từ khoanh lại, y như hôm mới vào làm.
Mấy lần thử trước, mình có rút ngắn chỗ chờ này. Giờ để nguyên theo mặc định, cắt điện rồi bật lại liền, thì phải hơn bốn mươi bốn giây bếp mới được giao sổ. Còn mấy lần tắt bếp đàng hoàng, mở lại chừng một giây là có sổ.
Bốn mươi bốn giây. Nó đang đợi ai vậy anh? Trong bếp có mình em chứ mấy.
Rồi Khoa hỏi thêm một câu còn khó hơn: nếu lâu vậy nó mới biết một người đã đi, thì lỡ em còn đứng đây, mà nấu một món lâu quá, nó có tưởng em đi luôn rồi không?
