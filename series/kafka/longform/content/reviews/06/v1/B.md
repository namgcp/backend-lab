# Nấu dư hay bỏ sót? Khi bếp Kafka mở lại, nó đọc tiếp từ đơn nào

Góc mở: hai lần cúp điện, hai người khổ. Lần đầu chị quản lý bưng tô phở nấu dư, xót đồ ăn. Lần sau một bác xe ôm ngồi đợi mãi không có gì. Sửa cho người này vui thì người kia lãnh đủ, tới khi một lời dặn được đổi để chiều chị quản lý, rồi nằm im tới sau Tết mới sinh chuyện.

## 1 · hai-lan-cup-dien · Hai lần cúp điện · two_blackouts
Hình: Màn chia đôi. Bên trái chị quản lý bưng tô phở bốc khói, bàn nào cũng có tô rồi. Bên phải bác xe ôm ngồi trước bàn trống, áo mưa vắt ghế.
Mùa mưa, quán cúp điện hai lần trong một tuần.
Lần đầu, có điện lại được một lúc thì chị quản lý đứng giữa quán, tay bưng tô phở nóng hổi, không biết đưa cho ai. Khách gọi tô đó đang ngồi kia, tô của họ ăn gần hết rồi. Chị nhìn miếng thịt bò, xót đứt ruột.
Lần sau, có điện lại, chẳng dư tô nào. Nhưng ở cái bàn sát cửa có bác xe ôm, áo mưa còn vắt trên ghế. Bác gọi phở từ trước lúc cúp điện. Bác đợi, rồi đợi nữa, rồi hỏi khẽ: quán quên tôi hả?
Cả hai lần đều là Khoa đứng bếp, đều đang nấu dở đúng cái đơn ấy thì đèn tắt. Vậy mà một lần thì dư, một lần thì thiếu.
Giữa hai lần đó, có người đã sửa phần mềm. Người đó là bạn. Bạn sửa chính là để chị quản lý khỏi phải bưng tô phở dư thêm lần nào nữa.

## 2 · don-muoi-mot · Đọc tiếp từ đơn mười một · resume_at_eleven
Hình: Phát lại lượt thật. Thẻ 11–15 đã nấu, thẻ 16 đang dở, đèn tắt. Đèn sáng, tay Khoa quay về thẻ 11; năm thẻ đóng dấu lần hai.
Kể lần đầu trước đã, vì lần đó trả lời đúng câu Khoa hỏi bạn tối hôm nọ. Đang ôm một mẻ mười đơn, tới đơn thứ sáu thì mất điện, có điện lại thì nấu tiếp từ đâu?
Hôm đó Khoa đã nấu xong mẻ đầu, mười đơn. Cậu ôm tiếp mẻ thứ hai, từ đơn mười một tới đơn hai mươi. Xong được năm đơn, đang dở đơn mười sáu thì tối thui.
Mình dựng lại đúng cảnh này trên quán thu nhỏ, cho mất điện thật, tức là cắt ngang chương trình, không cho nó kịp dặn dò gì. Rồi bật lên lại.
Khoa đoán là đơn mười sáu, vì cậu đang làm dở nó mà. Bạn cũng đoán vậy.
Nó đọc tiếp từ đơn mười một.
Năm đơn đã bưng ra bàn, bếp nấu lại hết. Tô phở trên tay chị quản lý là một trong năm phần đó.
Khoa gãi đầu. Rõ ràng em nhớ em làm tới đơn mười sáu, sao mở lên nó lại không nhớ?

## 3 · hai-cai-moc · Hai cái mốc · two_positions
Hình: Một quyển sổ, hai mốc: ngón tay Khoa ở dòng 20, dải đánh dấu sau dòng 10. Đèn tắt, ngón tay tan mất, dải còn nguyên.
Vì chỗ Khoa nhớ với chỗ Kafka nhớ là hai chỗ khác nhau.
Lúc ôm mẻ thứ hai, bếp lật sổ một phát lấy luôn mười đơn. Trong đầu nó, ngón tay đã chỉ tới hết đơn hai mươi, lần sau cứ từ đó mà lật tiếp. Cái mốc này nằm trong bộ nhớ, nên cúp điện là bay.
Cái mốc kia là dải đánh dấu, nằm bên Kafka. Mình đo cả hai cùng lúc. Suốt mấy đơn mười một, mười hai, mười ba, ngón tay chỉ ở hai mươi, còn dải đứng yên sau đơn mười. Nó chỉ nhích khi có người báo lên: tôi làm tới đây rồi, ghi lại giùm. Trong nghề, cái việc báo lên đó gọi là commit. Còn số dòng được ghi thì gọi là offset.
Vậy ai báo? Bạn đâu có viết dòng nào. Là Spring báo giùm, và nếu không ai dặn khác, nó đợi xong nguyên mẻ rồi mới báo một lần.
Đèn sáng lại, ngón tay mất rồi, chỉ còn cái dải. Dải nằm sau đơn mười thì bếp nấu từ đơn mười một, vậy thôi.
Chị quản lý nghe tới đây thì đặt tô phở xuống bàn. Sao phải đợi xong mới báo? Cầm đơn lên là báo luôn đi, cho nó khỏi nấu lại.

## 4 · bao-truoc · Báo trước khi nấu · tell_before_cooking
Hình: Phát lại lượt thật. Mỗi thẻ được đóng dấu "xong" trước khi lên chảo. Đèn tắt ở thẻ 16. Mở lại, tay Khoa chỉ thẻ 17. Ô 16 trống.
Nghe cũng có lý. Bạn sửa liền tối đó. Từ giờ Spring khỏi báo giùm, bếp tự báo. Cầm đơn nào lên, bếp báo đơn đó xong, rồi mới bắc chảo.
Mấy hôm sau trời lại mưa, lại cúp điện. Y như kịch bản cũ: năm đơn của mẻ thứ hai xong rồi, đơn mười sáu đang nằm trên bếp.
Có điện, Khoa mở lên. Lần này bếp đọc tiếp từ đơn mười bảy. Chị quản lý đếm lại, không dư phần nào. Chị cười tươi, giơ ngón cái với bạn.
Rồi chị thấy bác xe ôm.
Đơn mười sáu là của bác. Khoa đã báo xong từ lúc tô phở còn chưa có nước lèo. Dải đánh dấu tin cậu, dời qua luôn. Lúc mở lại, đơn mười sáu nằm phía trên dải, coi như chuyện đã rồi. Nó không bị nấu trễ. Từ đó về sau, không có ai nấu nó nữa.
Trong sổ, dòng mười sáu vẫn còn đó. Không có lỗi nào hiện ra. Nếu bác không lên tiếng thì cũng chẳng ai biết.

## 5 · tha-du-tha-thieu · Thà dư hay thà thiếu? · extra_or_missing
Hình: Cái cân. Một bên tô phở dư, một bên cái bàn trống. Dải đánh dấu đứng giữa, chỉ cầm một con số.
Tối đó trong quán có cãi nhau.
Chị quản lý bảo: một bữa mưa mà đổ năm phần ăn, tháng này chị báo cáo làm sao? Khoa thì nhìn ra cái bàn sát cửa: nhưng mà chị ơi, bác ấy đợi gần cả tiếng.
Cả hai đều đúng. Kẹt một nỗi, Kafka không phân xử giùm được. Đơn nào chín, đơn nào còn sống, nó không thấy. Nó chỉ giữ một con số, do bếp gửi tới. Báo sau khi làm xong, xui thì làm lại. Báo trước khi làm xong, xui thì mất hẳn.
Nên bạn phải tự hỏi mình chịu được chuyện nào. Ở quán thì tương đối dễ. Tô phở dư còn đem mời anh bảo vệ được, chứ người khách bị bỏ quên thì có khi không bao giờ quay lại. Còn nếu mỗi đơn là một lần trừ tiền trong thẻ của người ta, làm lại lần hai cũng to chuyện lắm.
Chị quản lý im một lúc rồi chịu. Thôi, thà dư. Nhưng em làm sao cho nó dư ít ít thôi.

## 6 · bao-tung-don · Xong đơn nào báo đơn đó · one_by_one
Hình: Phát lại lượt thật. Dải bám sát tay Khoa, từng thẻ một. Đèn tắt ở 16, mở lại đúng 16. Hai mươi lăm ô đều có đúng một dấu.
Dư năm phần là do bếp gom cả mẻ mới báo. Vậy thì nấu xong đơn nào, báo luôn đơn đó.
Mình cho cúp điện lần nữa, cũng ngay đơn mười sáu. Lần này dải đi sát bên tay Khoa, đang nằm sau đơn mười lăm. Mở lên, cậu nấu lại đơn mười sáu từ đầu, vì hồi nãy mới làm dở. Buổi đó không khách nào nhận hai phần, cũng không ai bị sót.
Chị quản lý vui, bác xe ôm mà ở đó chắc cũng vui.
Mình phải nói thật một câu. Giữa lúc nấu xong với lúc báo xong vẫn có một kẽ hở nhỏ, buổi này điện không tắt đúng vào đó thôi. Chuyện cái kẽ này, mình để dành một bài riêng.
Nhưng sếp thì chưa vui. Mỗi đơn là một lần chạy đi báo Kafka, sếp lo ngày lễ khách đông thì sao. Tốn bao nhiêu thì mình chưa đo, có điều ở quán này, sếp lo là đủ rồi. Bạn trả bếp về kiểu cũ, xong mẻ mới báo.
Sếp còn nghĩ thêm một chiêu cho nhanh: tuyển thêm một người phụ.

## 7 · nguoi-phu · Đưa cho người phụ · the_helper
Hình: Phát lại lượt thật. 100 thẻ trao tay ào ào, dải chạy vọt xuống cuối. Người phụ mới cầm thẻ thứ hai. Đèn tắt ở 76, hai mươi lăm ô tối.
Cách làm mới thế này. Khoa chỉ đứng lật sổ, thấy đơn thì đưa cho người phụ đứng sau lưng, rồi quay lại lật tiếp. Trong code, đó là hàm nhận đơn ném việc sang một luồng khác rồi trả về ngay.
Mình thử với một trăm đơn. Khoa đưa hết chồng đơn trong chớp mắt. Nhìn từ ngoài vào thì mê lắm, đơn vừa tới đã nhận xong.
Có điều người phụ cũng chỉ có hai tay. Anh mới nấu tới đơn thứ hai thì dải đánh dấu đã nằm sau đơn một trăm rồi.
Anh nấu tới đơn bảy mươi sáu thì cúp điện. Có điện lại, bếp mở lên, nhìn dải, thấy không còn việc gì, bèn đứng chờ đơn mới. Hai mươi lăm đơn cuối, tính luôn cái đơn đang dở, không ai nấu nữa.
Vậy là hai mươi lăm người khách ngồi đợi y như bác xe ôm. Mà mở log ra tìm, không có lấy một dòng lỗi.
Khoa thề là em đâu có báo xong. Em chỉ đưa đơn đi thôi mà.

## 8 · tra-ve-la-xong · Trả về là xong · return_means_done
Hình: Khoa đưa thẻ ra sau lưng, tay kia vô tình gạt cái chuông "xong". Dải nghe chuông thì chạy. Lần sau, người phụ đặt tô lên quầy rồi Khoa mới gạt chuông.
Khoa nói thật, cậu không cố ý báo. Nhưng với Spring, khi cái hàm nhận đơn chạy tới dòng cuối rồi trả về êm xuôi, thì tức là đơn đó xong. Nó đâu biết trong hàm bạn chỉ mới nhờ người khác làm giùm.
Hồi nãy, báo trước khi nấu, ít ra bạn còn biết mình đang liều. Lần này bạn vẫn để kiểu mặc định, kiểu vốn đợi xong mới báo. Bạn chỉ đổi cái nghĩa của chữ xong, rồi quên nói với nó.
Mà mất cũng nhiều hơn. Hồi báo trước thì sót một đơn đang cầm. Giờ thì sót cả chồng đơn đang nằm trên tay người phụ.
Muốn giao việc cho người khác cũng được, nhưng phải đợi người ta nấu xong, rồi hàm mới được trả về. Bạn sửa lại như vậy, và chị quản lý đi xin lỗi từng bàn.
Anh đồng nghiệp ngồi cạnh thấy bạn vật vã cả tuần với chuyện ai báo, báo lúc nào, thì tội nghiệp. Sao em không để Kafka nó tự lưu cho khỏe? Có sẵn cái công tắc mà.

## 9 · tu-luu · Tự lưu cho khỏe · autosave
Hình: Phát lại lượt thật. Đồng hồ gõ nhịp năm giây, dải nhảy tới 50 rồi đứng. Bếp nấu nốt tới 80, tắt êm. Mở lại, mâm ba mươi tô chạy ra.
Cái công tắc đó là enable auto commit, cái dòng lạ bữa trước Khoa thấy trong danh sách. Bật nó lên thì phần nối với Kafka tự lưu lấy, theo nhịp đồng hồ, mặc định năm giây một lần.
Hôm sau thợ điện tới sửa dây. Lần này có báo trước, nên quán tắt bếp đàng hoàng. Lúc nghe lệnh nghỉ, Khoa đang nấu dở đơn bảy mươi sáu. Cậu nấu nốt mẻ, tới đơn tám mươi, lau tay rồi mới nghỉ. Còn gì êm hơn nữa.
Thợ về, bếp mở lên, và nấu lại ba mươi đơn.
Hồi còn để Spring báo giùm, tắt đàng hoàng thì nó nấu nốt mẻ, báo xong rồi mới nghỉ, không dư phần nào. Cúp điện ngang cũng chỉ dư có năm. Vậy mà giờ dư tới ba mươi. Là vì nhịp lưu gần nhất dừng ở đơn năm mươi. Lúc nghỉ, bản Spring mình dùng trả sổ lại trước, rồi mới đóng cửa, nên tới lúc đóng thì trong tay không còn quyển nào để mà lưu nốt.
Con số ba mươi là của riêng buổi này, bữa khác sẽ khác. Nhưng lưu càng thưa thì càng dễ làm lại nhiều.
Chị quản lý bưng nguyên một mâm ra, đặt xuống trước mặt bạn. Chị không nói gì. Chị kéo ghế ngồi xuống, đòi xem cái file.

## 10 · doi-loi-dan · Đây rồi, thủ phạm đây · wrong_culprit
Hình: Ngón tay chị quản lý chỉ vào tờ giấy ghi "đọc từ đầu". Tờ đó bị thay bằng tờ "đơn mới thôi". Bên cạnh, công tắc tự lưu lặng lẽ gạt xuống.
Chị không biết lập trình, nhưng chị biết đọc. Chị dò từng dòng rồi gõ ngón tay lên màn hình. Đây nè. Đọc từ đầu. Em dặn nó đọc từ đầu, hèn chi nó cứ nấu lại hoài.
Dòng đó tên là auto offset reset. Quán đang để earliest, nghĩa là đọc từ đơn cũ nhất còn trong sổ. Nó còn một lựa chọn khác là latest, tức là chỉ lấy đơn mới, từ giờ trở đi.
Khoa đứng sau lưng, nói nhỏ xíu: mà bữa cúp điện, em nấu lại từ đơn mười một, có phải đơn số một đâu chị.
Không ai nghe cậu hết. Bạn thì mệt rồi, mà chị quản lý vừa mất ba mươi phần ăn. Bạn đổi earliest thành latest cho chị vui. Sẵn tay, bạn gạt luôn cái công tắc tự lưu về như cũ.
Vậy là trong một buổi tối, bạn sửa hai chỗ. Từ hôm sau, mỗi lần tắt mở bếp, không còn dư phần nào.
Cả quán tin là nhờ đổi lời dặn. Chẳng ai nhắc tới cái công tắc.

## 11 · thu-roi-van-vay · Thử rồi, êm lắm · looks_the_same
Hình: Hai quán thu nhỏ song song, một tờ "đọc từ đầu", một tờ "đơn mới thôi". Cả hai mở lại đều chỉ vào thẻ 11, đều nấu đủ tới thẻ 20.
Bạn cũng kỹ tính lắm. Đổi lời dặn xong, chưa dám để luôn, bạn thử trước đã.
Bạn cho bếp nấu mười đơn, tắt đàng hoàng. Trong lúc bếp tắt, khách đặt thêm mười đơn nữa. Nếu lời dặn mới làm sót đơn thì sẽ lòi ra ngay chỗ này. Bạn mở lên, bếp đọc từ đơn mười một, nấu đủ cả mười.
Bạn đổi về lời dặn cũ, làm lại y vậy. Cũng từ đơn mười một, cũng đủ mười. Mình cũng chạy cặp này trên quán thu nhỏ, và hai bên giống nhau từng đơn một.
Đáng lẽ chỗ này phải thấy lạ. Hai lời dặn ngược nhau hẳn, một bên đọc từ đầu, một bên chỉ lấy đơn mới, mà kết quả lại y chang. Nhưng thường thì thấy chạy đúng, mình mừng, chứ ai lại đi hỏi vì sao nó đúng.
Bạn để luôn latest. Từ đó, đêm nào quán cũng tắt bếp, sáng nào cũng mở, gần một năm trời không sót đơn nào.
Rồi tới Tết, sếp cho cả quán nghỉ mười ngày.

## 12 · khai-truong · Ngày khai trương · reopening_day
Hình: Lịch Tết bay từng tờ. Quán treo đèn, bếp đỏ lửa. Chú Thịnh dắt tổ thợ vào. Bàn khách vãng lai có đồ ăn, bàn chú Thịnh trống.
Quán nghỉ, nhưng ứng dụng vẫn nhận đơn đặt trước cho ngày khai trương. Mấy hôm cuối kỳ nghỉ có mười đơn vào sổ.
Trong đó có chú Thịnh. Ngày đầu đi làm lại, chú đặt cơm cho cả tổ thợ, lấy hên đầu năm. Sau vụ tiệc mừng thọ, chú cẩn thận hơn trước, đặt xong còn gọi hỏi bạn: vô sổ thật chưa con? Bạn mở sổ ra xem hẳn hoi, đọc cho chú nghe đúng số dòng. Vô rồi chú, lần này chắc chắn.
Sáng khai trương, Khoa mở bếp. Khách ghé ngang gọi món, món ra vèo vèo. Ai cũng khen đầu năm quán làm ăn suôn sẻ.
Mười một giờ, chú Thịnh dắt tổ thợ tới. Chị quản lý vào bếp hỏi phần của chú. Khoa ngơ ngác: chú Thịnh nào chị? Từ sáng tới giờ em có thấy đơn nào của chú đâu.
Người vừa ghé thì có ăn. Người đặt trước mấy ngày thì không. Cả mười đơn đặt trước, bếp không hề hay biết.
Bạn mở sổ. Đơn của chú vẫn nằm đúng cái dòng bạn đã đọc qua điện thoại.

## 13 · dai-da-mat · Dải đâu mất rồi? · missing_marker
Hình: Bạn soi dọc quyển sổ, không thấy dải nào. Lùi lịch: từng ngày một, dải nhạt dần, tới ngày thứ bảy thì tan. Tờ "đơn mới thôi" sáng lên.
Không ai sửa phần mềm. Không ai đụng tới cấu hình. Bạn lục log, không lỗi, cũng không cảnh báo. Chỉ có hai dòng nằm lẫn trong đám dòng thường ngày. Dòng đầu nói: không tìm thấy vị trí đã lưu. Dòng sau nói: đặt lại vị trí, về cuối sổ.
Không tìm thấy? Cái dải đó đi theo bếp cả năm nay mà.
Thì ra dải đánh dấu cũng có hạn. Một nhóm không còn ai chạy, Kafka giữ dải thêm bảy ngày, đó là mức mặc định, rồi dọn. Quán nghỉ mười ngày.
Sáng khai trương, bếp tới xưng tên. Kafka tìm không ra dải nào mang tên đó, nên coi như người mới tới lần đầu. Người mới thì đọc từ đâu? Tới lúc này nó mới giở lời dặn ra xem. Trên đó ghi: đơn mới thôi.
Vậy là bếp bước thẳng xuống cuối sổ, đứng chờ khách mới. Mười đơn đặt trước nằm ngay sau lưng.
Câu nói nhỏ xíu của Khoa hôm đó đúng. Mấy lần nấu dư đâu phải tại lời dặn, vì còn dải thì có ai hỏi tới nó. Cái công tắc tự lưu mới là thứ bạn sửa trúng. Còn dòng kia nằm im gần một năm, đợi đúng một kỳ nghỉ đủ dài.

## 14 · nghi-ngan-nghi-dai · Khác nhau mỗi kỳ nghỉ · short_or_long_break
Hình: Phát lại lượt thật, bốn quán nhỏ. Nghỉ ngắn: hai quán cùng chỉ thẻ 11. Nghỉ dài: một quán quay về thẻ 1, một quán nhảy tới thẻ 21.
Mình không muốn chỉ đoán, nên dựng lại kỳ nghỉ đó. Đợi bảy ngày thì lâu quá, mình rút hạn giữ dải xuống còn một phút. Còn lại giữ nguyên: mười đơn đã nấu, mười đơn gửi tới trong lúc nghỉ.
Nghỉ ngắn, dải còn, hai lời dặn cho ra một kết quả, như bữa bạn thử.
Nghỉ dài thì khác. Dặn đơn mới thôi, bếp đọc từ đơn hai mươi mốt, bỏ quên đủ mười đơn. Dặn đọc từ đầu, bếp quay về tận đơn số một, nấu lại mười đơn cũ, rồi nấu đủ mười đơn đặt trước.
Vẫn phần mềm đó, vẫn cấu hình đó, chỉ khác là đóng cửa bao lâu. Nên bài thử của bạn hồi năm ngoái không sai, nó chỉ chưa nghỉ đủ dài để đụng tới dòng này.
Còn một ngả nữa cũng dẫn tới lời dặn ấy. Dải thì còn, mà cái dòng nó chỉ tới đã bị dọn khỏi sổ. Mình xóa bớt phần đầu sổ để thử. Với latest, bếp cũng nhảy xuống cuối, bước qua cả mười đơn vẫn còn đọc được.
Chị quản lý nhìn hai kết quả của kỳ nghỉ dài. Một bên dư mười phần, một bên mười khách ngồi đợi. Lại là câu hỏi cũ.

## 15 · thuc-don-moi · Lần này chị chọn · she_chooses
Hình: Mười tờ giấy nấu tay lên bếp, tổ thợ ăn cơm. Tờ "đọc từ đầu" dán lại. Cạnh cửa bếp treo mảnh giấy: dải đang ở dòng mấy.
Trước hết phải lo cho người đang đói. Bạn in mười đơn ra giấy, Khoa nấu tay từng phần. Chị quản lý bưng cơm ra cho tổ thợ, xin lỗi chú Thịnh. Chú xua tay: đầu năm đầu tháng, có ăn là được rồi con.
Rồi chị quay vào, nói với bạn: đổi lại đi em. Đồ ăn dư thì chị xót, chứ để người ta ngồi đợi, chị chịu không nổi.
Bạn đổi latest về lại earliest. Nhưng bạn cũng biết nó chưa phải phép màu. Nghỉ lâu quá thì đơn cũ trong sổ cũng có thể hết hạn, mà đơn còn lại thì bếp nấu lại hết. Nên trước kỳ nghỉ dài, bạn ghi ra giấy dải đang nằm ở dòng nào. Mở cửa lại, hỏi Kafka xem dải còn không đã, rồi hẵng cho bếp vào.
Khoa hỏi có cách nào để nó đừng tự đoán không. Có, dặn none. Mình thử với một cái tên chưa có dải, bếp không chịu mở, báo lỗi đỏ lòm. Hơi ồn, nhưng nó bắt con người phải quyết.
Chị quản lý gật gù, thà nó la lên. Chị vừa dứt câu thì đèn trong quán tắt phụt.

## 16 · bon-muoi-bon-giay · Bốn mươi bốn giây · forty_four_seconds
Hình: Đèn sáng lại, Khoa đứng sẵn, sổ khép trên quầy với các thẻ đơn chờ. Đồng hồ chạy tới 44. Bên cạnh Khoa có một chỗ đứng trống mờ mờ.
Lần này không ai hốt hoảng. Khoa còn đọc vanh vách: đang dở mẻ, chưa báo, nên mở lên em nấu lại từ đầu mẻ. Dư vài phần, chị đừng la em nghe. Chị quản lý phì cười.
Có điện, Khoa mở bếp lên liền. Đơn đang nằm chờ trong sổ. Cả quán chỉ có mình cậu đứng bếp, không ai giành.
Vậy mà Kafka không giao sổ. Mười giây. Hai mươi giây. Khách bắt đầu ngoái đầu nhìn vào. Khoa đứng đó, hai tay từ từ khoanh lại, y như hôm mới vào làm.
Mình đo trên quán thu nhỏ, từ lúc bật máy tới lúc được giao sổ là hơn bốn mươi bốn giây. Còn nếu trước đó tắt bếp đàng hoàng, thì mở lại chưa tới một giây đã có sổ.
Khoa quay qua hỏi bạn: nó đang đợi ai vậy anh? Trong bếp có mình em chứ mấy.
Mà nếu phải lâu cỡ đó nó mới tin là một người đã đi, thì một người vẫn đứng đây, chỉ là nấu hơi lâu, có khi nào nó tưởng đã đi rồi không?
Bài sau mình kể tiếp chuyện đó. Còn bạn muốn tự tay cúp điện của Khoa một lần thì hướng dẫn chạy lại nằm ở phần mô tả.
