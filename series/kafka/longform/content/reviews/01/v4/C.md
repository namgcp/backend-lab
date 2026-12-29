# Kafka là gì? Gửi thành công có nghĩa là xong chưa?

Góc mở: Gửi thành công: mỗi bên đã hoàn thành việc gì?

## 1 · hook-result

Ứng dụng đặt món vừa báo gửi thành công. Vậy khách đã có thể nhận món chưa?

Chưa thể biết chỉ từ thông báo ấy. Thông tin đơn đã được nhận, bếp đọc được và món làm xong là những mốc khác nhau.

Trong một luồng đi qua Kafka, rất dễ gộp các mốc đó thành một chữ thành công rồi hiểu nhầm.

Mình sẽ theo một đơn phở để xem từng bên đang xác nhận phần việc nào.

Thử dừng bếp, rồi dừng Kafka, bạn sẽ thấy cùng một thao tác gửi lại cho những kết quả khác nhau.

Từ đó mình cùng tìm hiểu Kafka đứng ở đâu giữa bên tạo thông tin và bên dùng thông tin ấy.

## 2 · sent-vs-done

Gửi thành công nghe có vẻ như mọi việc đã xong. Nhưng với một đơn phở, vẫn còn nhiều bước sau đó.

Kafka nhận được thông tin đơn là một mốc. Ứng dụng bếp đọc được thông tin ấy là một mốc khác.

Còn làm xong món, giao cho khách hay thu tiền lại là những việc của ứng dụng và quy trình phía sau.

Ở lần thử này, consumer chỉ đọc đơn rồi ghi ra log. Dòng đó cho mình biết nó đã đọc được gì.

Bởi vậy, có dòng nhận DH-001 chưa có nghĩa một món phở đã được nấu xong.

Bạn có thể hình dung một người nhận tờ yêu cầu ở quầy. Nhận tờ giấy và hoàn thành yêu cầu là hai việc.

Thông báo của bên gửi cũng vậy: nó xác nhận thao tác gửi vào Kafka theo cấu hình đang dùng.

Muốn biết việc ở bếp đã xong chưa, hệ thống cần một kết quả riêng từ phần xử lý đó.

Tách các mốc ra sẽ giúp đọc thông báo chính xác hơn, nhất là khi có một bên đang nghỉ.

Để hiểu Kafka tham gia vào mốc nào, mình đặt tên cho từng bên rồi theo dõi đường đi của một đơn cụ thể.

## 3 · roles

Có ba bên tham gia vào chuyện này: ứng dụng đặt món, Kafka và ứng dụng bếp.

Ứng dụng đặt món tạo thông tin đơn hàng rồi gửi đi. Trong Kafka, bên làm việc đó được gọi là producer.

Bạn có thể nhớ producer là bên gửi. Nó có thông tin mới và muốn đưa thông tin ấy vào hệ thống.

Một ứng dụng bán hàng có thể gửi đơn; một cảm biến cũng có thể gửi số đo. Vai trò vẫn giống nhau.

Ở giữa là broker, máy chủ Kafka nhận và lưu dữ liệu mà producer gửi tới.

Có chỗ lưu ở giữa, bên gửi và bên đọc mới có thể làm việc ở những thời điểm khác nhau.

Thông tin của một đơn là một mẩu dữ liệu. Kafka gọi mẩu dữ liệu đó là record.

Đến đây, mình đã có bên tạo thông tin và nơi giữ thông tin. Còn ai lấy nó ra để dùng?

Đó là consumer, bên kết nối tới Kafka và đọc dữ liệu. Trong ví dụ này, consumer là ứng dụng bếp.

Producer và consumer là tên của hai vai trò. Một bên gửi vào; bên còn lại đọc ra.

Bạn thử thay tên các ứng dụng bằng ba động từ: gửi, lưu, đọc. Đường đi của đơn vẫn giữ nguyên.

Vậy khi một bên tạm nghỉ, mình cần nhìn xem nó đang giữ vai trò nào, thay vì coi cả hệ thống là một khối.

## 4 · journey

Mình chọn một đơn phở bò và gắn cho nó mã DH-001.

Mã này giúp theo dõi đơn từ lúc gửi đến lúc đọc. Ở hai đầu, mình sẽ tìm cùng một mã.

Tên món trả lời câu hỏi khách đặt gì. Mã đơn giúp phân biệt đơn đó với các đơn phở bò khác.

Bên gửi đưa thông tin đơn vào một luồng có tên don-hang. Trong Kafka, luồng có tên như vậy gọi là topic.

Bạn có thể hiểu topic là tên nơi hai bên đã thống nhất dùng để gửi và đọc loại dữ liệu này.

Bên đặt món gửi vào don-hang; ứng dụng bếp cũng chọn don-hang để đọc.

Nếu mỗi bên chọn một tên khác nhau thì có thể đều đang chạy, nhưng bếp vẫn không thấy đơn mình cần.

Giống như gửi đúng một bức thư nhưng người nhận lại mở nhầm hộp thư để tìm.

Khi thông tin đã vào Kafka, việc tiếp theo là consumer đọc nó ra. Đường đi này có hai chặng riêng.

Chặng đầu từ ứng dụng đặt món đến Kafka; chặng sau từ Kafka đến ứng dụng bếp.

Giữ hai chặng đó trong đầu sẽ rất có ích khi mình sắp dừng một bên để thử.

## 5 · first-guide

Bắt đầu với lượt dễ nhất: cho cả Kafka và ứng dụng bếp cùng hoạt động.

Mình bật Kafka trước, đợi nó sẵn sàng rồi mới làm các bước tiếp theo.

Topic don-hang cũng được chuẩn bị trong bước này, để bên gửi và bên đọc có cùng một nơi làm việc.

Tiếp theo, mở ứng dụng bếp. Nó kết nối tới Kafka và chờ có đơn để đọc.

Lúc chưa gửi gì, việc chưa thấy một đơn mới là bình thường. Bếp đang chờ chứ chưa có việc để nhận.

Hai ứng dụng trong lần thử này dùng Java với Spring Boot: một ứng dụng gửi và một ứng dụng nhận.

Bây giờ gửi đơn phở bò mang mã DH-001. Mình giữ mã đó để lát nữa tìm lại ở phía bếp.

Thứ tự này giúp quan sát lượt đầu rõ hơn: nơi nhận dữ liệu sẵn sàng, bên đọc đã mở, rồi đơn mới được gửi vào.

Sau thao tác gửi, mình xem ứng dụng đặt món nhận được kết quả gì.

Rồi nhìn sang phía bếp và tìm DH-001, thay vì chỉ thấy một dòng bất kỳ là chuyển sang bước khác.

Mình đang kiểm tra cả đường đi, từ lúc thông tin rời bên gửi tới lúc bên đọc lấy được nó.

## 6 · baseline

Bên gửi ghi nhận DH-001 đã gửi thành công. Đó là kết quả của chặng đi vào Kafka.

Phía bếp cũng đọc được DH-001, với tên món phở bò. Hai đầu đang nói tới cùng một đơn.

Vậy ở lượt đầu, thông tin đã đi qua cả hai chặng: gửi vào Kafka, rồi được consumer đọc ra.

Đây là điểm bắt đầu tốt để thử thay đổi. Mình đã biết các bên có thể nối với nhau khi cùng hoạt động.

Nếu chưa có lượt bình thường này, lúc gặp lỗi sẽ khó biết do vừa dừng một bên hay do môi trường vốn chưa chạy được.

Bạn có thể áp dụng cách đó khi kiểm tra hệ thống của mình: tìm một trường hợp đơn giản đang chạy đúng trước.

Sau đó chỉ thay một yếu tố, giữ các phần còn lại như cũ, rồi xem kết quả khác ở đâu.

Với đơn DH-001, phía gửi có kết quả và bên đọc thấy đúng thông tin. Mình giữ lại hai dấu mốc này.

Lượt sau sẽ dùng một mã mới, để dễ phân biệt với đơn đã đọc ở đây.

Đơn đã qua hai chặng. Tới đây mình phân biệt được kết quả gửi và kết quả đọc, rồi sẽ xem từng mốc thay đổi thế nào khi bếp nghỉ.

## 7 · problem

Thử đặt mình vào lúc một ứng dụng đặt món đang hoạt động bình thường.

Mỗi đơn mới đều cần chuyển tới một ứng dụng khác để bếp biết có món cần làm.

Nếu hai ứng dụng trao đổi trực tiếp, bên nhận tạm nghỉ có thể khiến bên gửi phải chờ hoặc xử lý lỗi.

Lúc ấy xuất hiện một câu hỏi rất thực tế: ai sẽ giữ thông tin trong khoảng thời gian chờ đó?

Cho bên gửi tự giữ cũng là một lựa chọn, nhưng nó sẽ phải lo thêm chuyện lưu lại và gửi tiếp.

Một cách khác là đặt một nơi nhận và lưu thông tin ở giữa hai ứng dụng.

Bên gửi giao thông tin cho nơi đó. Bên bếp kết nối vào đọc khi nó hoạt động.

Kafka có thể đảm nhận vai trò ở giữa như vậy. Điểm mình muốn tìm hiểu là sự tách rời hai thời điểm.

Thời điểm khách đặt món và thời điểm ứng dụng bếp đọc đơn có cần xảy ra cùng lúc hay không?

Để trả lời, mình sẽ cho luồng chạy bình thường trước, rồi lần lượt dừng bên bếp và dừng Kafka.

Cùng một cách gửi, nhưng thay chỗ đang dừng. Sự khác nhau ở kết quả sẽ giúp mình thấy trách nhiệm của từng bên.

## 8 · predict

Bây giờ mình dừng ứng dụng bếp, còn Kafka vẫn giữ nguyên và tiếp tục chạy.

Consumer đã nghỉ. Bên gửi vẫn có thể hoạt động, và nơi lưu thông tin ở giữa cũng còn đó.

Trước khi gửi đơn mới, bạn thử đoán: producer có cần chờ bếp mở lại không?

Hay nó chỉ cần giao được thông tin cho Kafka là đã hoàn thành chặng gửi của mình?

Đây là lúc ba vai trò trở nên hữu ích. Producer đang làm việc với Kafka, còn bếp là bên đọc từ Kafka.

Dừng bên đọc làm gián đoạn chặng thứ hai. Nó có nhất thiết chặn luôn chặng đầu tiên hay không?

Mình sẽ dùng DH-002 cho lượt này, để tách hẳn với DH-001 đã đọc lúc cả hai bên cùng chạy.

Thứ tự rất quan trọng: dừng consumer trước, xác nhận nó đã dừng, rồi mới gửi đơn DH-002.

Nếu chỉ đóng cửa sổ hiển thị mà ứng dụng vẫn chạy thì mình chưa thử đúng điều đang muốn biết.

Kafka và dữ liệu vẫn được giữ nguyên. Bây giờ chỉ có một thay đổi: ứng dụng bếp đang nghỉ.

## 9 · send-paused

Mình gửi DH-002 trong lúc consumer đang dừng. Kết quả phía gửi vẫn là thành công.

Ở bên bếp, lúc này chưa có kết quả đọc đơn mới, vì ứng dụng đó đang không hoạt động.

Điều vừa thấy trả lời một nửa câu hỏi: producer đã gửi được dù consumer không mở cùng lúc.

Nơi nó giao thông tin là Kafka, và Kafka vẫn đang chạy. Đó là khác biệt quan trọng của lượt này.

Producer không phải giữ kết nối trực tiếp với ứng dụng bếp để nhờ bếp nhận ngay đơn vừa tạo.

Mình có thể tách việc tiếp nhận thông tin khỏi thời điểm chương trình ở phía sau đọc thông tin ấy.

Với DH-002, chặng gửi vào đã hoàn tất. Chặng đọc ra vẫn đang chờ consumer quay lại.

Trong khoảng chờ đó, mình giữ nguyên Kafka và dữ liệu đang lưu, để tiếp tục theo dõi cùng đơn này.

Nếu xóa dữ liệu giữa chừng rồi bật bếp lên, mình sẽ không còn đang kiểm tra chính lượt vừa gửi nữa.

Câu hỏi còn lại là: khi bếp mở lại, nó có tìm thấy DH-002 hay không? Mình sẽ kiểm tra ngay bước đó.

## 10 · resume

Giờ mình mở lại consumer trong cùng môi trường. Ứng dụng bếp bắt đầu kết nối trở lại.

Mã cần tìm là DH-002, đơn đã gửi trong lúc bên bếp nghỉ.

Và ở kết quả đọc, DH-002 xuất hiện. Consumer đọc được đúng đơn của lượt vừa rồi.

Bạn nối lại thứ tự sẽ thấy điều đáng chú ý: bếp dừng trước, đơn được gửi sau, rồi bếp mở lại và đọc được đơn.

Như vậy, thời điểm gửi và thời điểm đọc đã tách ra. Hai ứng dụng vẫn trao đổi được thông tin qua Kafka.

Bên gửi đã làm xong chặng của nó từ trước. Consumer quay lại tiếp tục phần đọc ở phía mình.

Đơn DH-002 có một khoảng thời gian nằm giữa hai chặng, thay vì phải được giao trực tiếp ngay khi tạo ra.

Đó chính là tác dụng mình muốn quan sát trong lượt thử này: có nơi giữ dữ liệu khi bên đọc tạm vắng.

Khi tự làm, consumer có thể cần một chút thời gian để kết nối và bắt đầu đọc trở lại.

Cứ giữ đúng mã đơn để tìm. Đừng vội gửi thêm nhiều đơn giống nhau, vì như vậy sẽ khó biết mình đang nhìn lượt nào.

## 11 · retained

Vì sao mở lại bếp vẫn đọc được đơn? Vì thông tin đã được Kafka nhận và lưu từ trước.

Consumer tạm nghỉ không làm Kafka nghỉ theo. Hai bên là những phần riêng trong đường đi này.

Bạn có thể liên tưởng tới một cuốn sổ ghi yêu cầu: yêu cầu đã được ghi vào sổ, còn người đọc có thể đến sau.

Điều cần giữ từ hình dung đó là nơi lưu và người đọc có vai trò khác nhau.

Trong lần vừa thử, Kafka còn chạy, dữ liệu được giữ nguyên và consumer quay lại với cách đọc phù hợp.

Nhờ vậy, đơn DH-002 vẫn có để consumer đọc. Các điều kiện đó đi cùng với kết quả mình vừa thấy.

Kafka giữ dữ liệu theo chính sách lưu trữ, chứ không đợi vô hạn tới lúc mọi consumer đều đọc xong.

Nếu bên đọc nghỉ quá lâu và dữ liệu đã hết thời hạn lưu thì tình huống sẽ khác.

Bài này dùng một Kafka local và một lần dừng consumer ngắn; chuyện lưu lâu hay chịu sự cố máy chủ cần được kiểm tra riêng.

Vậy nên khi thiết kế một luồng như thế này, câu hỏi tiếp theo luôn là: bên đọc có thể nghỉ bao lâu, và dữ liệu được giữ bao lâu?

## 12 · broker-stop

Mình thử thay đổi vị trí đang dừng. Lần này bếp có thể còn mở, nhưng Kafka bị dừng.

Nơi producer cần đưa thông tin tới đang không hoạt động. Nó không thể nhờ consumer nhận thay vai trò đó.

Mình dừng container Kafka, rồi khởi chạy một producer mới để gửi đơn mang mã DH-003.

Lượt này phía gửi báo lỗi. Khác với lúc chỉ dừng consumer, chặng đi vào Kafka đã gặp vấn đề.

Cụ thể, producer mới lỗi ngay khi chuẩn bị kết nối: nó không phân giải được tên máy kafka sau khi container dừng.

Vậy lỗi của lượt này xảy ra trước bước chờ kết quả gửi. Đây không phải phép đo Kafka chờ bao lâu rồi thử lại.

Đặt cạnh DH-002, sự khác nhau sẽ rõ hơn: khi bếp nghỉ, nơi nhận và lưu vẫn chạy; khi Kafka nghỉ, nơi đó vắng mặt.

Bởi vậy, hai hành động cùng gọi là tắt một bên lại có ảnh hưởng rất khác lên producer.

Muốn xử lý một lỗi gửi, trước hết cần biết phần nào đang gặp vấn đề và lỗi xuất hiện ở bước nào.

Với DH-003, mình ghi nhận đúng kết quả gửi bị lỗi ở khâu kết nối. Giờ bật lại Kafka để kiểm tra đường đi một lần nữa.

## 13 · recover

Mình bật lại Kafka và đợi nó sẵn sàng, vẫn giữ dữ liệu của môi trường vừa thử.

Tiếp theo, gửi một đơn mới mang mã DH-004. Mã mới giúp nhận ra kết quả của lần kiểm tra này.

Bên gửi ghi nhận thành công. Ứng dụng bếp cũng đọc được DH-004 với thông tin tương ứng.

Vậy đường đi đã hoạt động trở lại: thông tin vào được Kafka và consumer lấy được thông tin đó ra.

Chỉ thấy Kafka đang chạy là một dấu hiệu tốt, nhưng gửi và đọc được một đơn còn cho mình thêm kết quả thực tế.

Đây là cách kiểm tra từ đầu đến cuối mà bạn có thể dùng sau khi khởi động lại một phần của hệ thống.

Chọn một thông tin dễ nhận ra, cho nó đi qua luồng rồi xem kết quả ở nơi mình mong đợi.

Ở đây mình chọn mã đơn mới, thay vì nhìn thấy một dòng cũ rồi tưởng rằng hệ thống vừa xử lý thêm đơn.

Hai ứng dụng tự ghi log, nên mình đối chiếu mã và nội dung; khoảng cách giữa hai dòng không phải số đo thời gian nấu món.

Đến lúc này, mình đã có đủ ba lượt để đặt cạnh nhau: chạy bình thường, bếp nghỉ và Kafka nghỉ.

## 14 · compare

Lượt đầu, cả Kafka và ứng dụng bếp cùng chạy. DH-001 gửi vào được và bên bếp đọc được.

Đường đi khi ấy liền mạch qua cả hai chặng. Nó giúp mình biết môi trường ban đầu đang hoạt động.

Sau đó mình thay đúng một điều: dừng consumer, còn Kafka giữ nguyên.

DH-002 vẫn gửi thành công. Đến lúc mở lại consumer, đúng mã ấy được đọc ra.

Kết quả này cho thấy trong điều kiện vừa thử, bên gửi và bên đọc không cần hoạt động đúng cùng một thời điểm.

Chỗ lưu ở giữa là phần nối hai thời điểm đó với nhau. Bếp nghỉ nhưng thông tin đã có nơi tiếp nhận.

Ở lượt tiếp theo, mình dừng Kafka và khởi chạy producer mới. DH-003 báo lỗi ở bước chuẩn bị kết nối.

Cùng là một lần tạm dừng, nhưng lần này phần bị dừng nằm ngay trên chặng producer đang cần hoàn tất.

Bật lại Kafka và gửi DH-004, hai đầu lại có kết quả tương ứng. Đường đi hoạt động trở lại.

Nếu chỉ nhớ một điều từ ba lượt, hãy nhớ nhìn từng bên theo vai trò của nó: ai gửi, ai giữ, ai đọc.

Cách nhìn đó giúp bạn dự đoán điều sẽ xảy ra trước khi chạy thử, rồi dùng kết quả để kiểm tra dự đoán của mình.

## 15 · tradeoff

Vậy khi nào cách tổ chức này đáng để cân nhắc? Khi bạn có lý do để tách việc gửi thông tin và việc đọc, xử lý nó.

Ví dụ, một phần của hệ thống cần nhận yêu cầu trong khi một phần phía sau có thể tạm nghỉ rồi quay lại.

Có nơi giữ dữ liệu ở giữa giúp hai bên bớt phụ thuộc vào việc phải mở đúng cùng lúc.

Nhưng mình cũng vừa thấy mặt còn lại: thêm Kafka là thêm một phần cần vận hành và theo dõi.

Ứng dụng vẫn phải biết đọc tới đâu, lỗi thì làm gì và một yêu cầu đọc lại có gây tác động lặp hay không.

Những câu hỏi ấy vẫn thuộc về thiết kế của hệ thống, kể cả khi Kafka đã nhận và lưu thông tin giúp mình.

Với một ứng dụng nhỏ chỉ cần xử lý một yêu cầu rồi trả kết quả ngay, trao đổi trực tiếp có thể dễ làm hơn.

Điều nên hỏi trước là mình cần tách hai thời điểm vì lý do gì, và bên đọc có thể chậm tới mức nào.

Rồi mới cân nhắc thời gian lưu dữ liệu, cách theo dõi lỗi và công sức duy trì thêm một thành phần.

Có một nhu cầu rõ ràng thì việc chọn Kafka mới có mục đích. Còn sơ đồ nhiều hộp hơn tự nó chưa làm ứng dụng tốt hơn.

## 16 · investigate

Giả sử bạn tự thử mà chưa thấy đơn xuất hiện ở phía bếp. Bắt đầu tìm ở đâu cho đỡ rối?

Mình đi lại đúng đường của đơn, bắt đầu từ Kafka: nó đã sẵn sàng để nhận kết nối chưa?

Nếu nơi ở giữa chưa hoạt động thì cần xử lý bước đó trước, rồi mới kiểm tra các bên còn lại.

Tiếp theo là producer. Tìm kết quả của mã đơn vừa gửi: đã thành công, đang chờ hay đã báo lỗi?

Một ứng dụng vừa khởi động chưa đủ để nói đơn đã vào Kafka. Mình cần kết quả của thao tác gửi đó.

Sau cùng nhìn sang consumer: nó có đang hoạt động và đọc đúng topic của lượt thử không?

Consumer cũng cần dùng đúng nhóm đọc đã chuẩn bị, để tiếp tục đúng luồng mình đang theo dõi.

Khi mở lại ứng dụng, cho nó thời gian kết nối rồi tìm đúng mã đơn mới, phân biệt với các dòng log cũ.

Mỗi lần chỉ chỉnh một chỗ và thử lại. Làm vậy sẽ dễ biết thay đổi nào giúp đường đi hoạt động trở lại.

Ba câu hỏi đủ để bắt đầu: Kafka sẵn sàng chưa, producer gửi được chưa, consumer đang đọc ở đâu?

Đó cũng là cách dùng ba vai trò để tìm lỗi, thay vì nhìn cả hệ thống rồi đoán ngẫu nhiên một nguyên nhân.

## 17 · exercise

Bây giờ đến lượt bạn dự đoán và kiểm tra. Hãy chọn một mã đơn mới, chẳng hạn DH-TU-LAM.

Bắt đầu khi Kafka đã sẵn sàng. Mình sẽ làm lại lượt chỉ dừng consumer, giữ Kafka và dữ liệu như cũ.

Dừng consumer trước, rồi gửi đúng một đơn bằng mã vừa chọn. Bạn chờ phía gửi ghi nhận kết quả.

Trong lúc bếp còn nghỉ, thử tự nói xem đơn đang ở đâu và phần việc nào vẫn chưa diễn ra.

Sau đó mở lại consumer và tìm đúng mã ấy. Nếu đọc được, bạn đã nối lại được hai thời điểm của lượt thử.

Cần nhớ cả thứ tự: bếp dừng trước khi đơn được gửi, và chỉ mở lại sau khi phía gửi đã có kết quả.

Nhìn thấy một đơn cũ chưa trả lời được câu hỏi này. Vì vậy mã mới là cách đơn giản để tự kiểm tra.

Bạn có thể ghi lại bốn mốc: dừng bếp, gửi đơn, mở bếp, đọc được mã đơn vừa gửi.

Rồi thử giải thích kết quả bằng lời của mình, như đang kể cho một người chưa biết Kafka.

Ai đã nhận thông tin lúc bếp nghỉ? Vì sao producer vẫn hoàn thành chặng gửi? Bếp quay lại thì lấy đơn ở đâu?

Trả lời được ba câu đó là bạn đã nắm được vai trò ở giữa của Kafka qua một tình huống cụ thể.

Khi thử xong và đã lưu kết quả, mới dọn môi trường của bài. Lệnh dọn sẽ xóa cả dữ liệu riêng của lượt thực hành.

## 18 · recap

Producer tạo và gửi thông tin. Broker Kafka nhận và lưu. Consumer kết nối vào để đọc.

Ba vai trò ấy giúp mình nhìn một luồng dữ liệu thành từng chặng rõ ràng.

DH-002 cho thấy bên đọc có thể tạm nghỉ trong lúc bên gửi vẫn đưa được thông tin vào Kafka đang chạy.

Khi consumer quay lại và đơn vẫn còn được giữ, nó đọc được thông tin đã gửi trước đó.

Còn dừng Kafka đã cho kết quả khác: producer mới của lượt DH-003 lỗi ngay khi chuẩn bị kết nối.

Vậy câu hỏi hữu ích không chỉ là hệ thống có chạy hay không, mà là chặng nào đang chạy và chặng nào đang chờ.

Bài tiếp theo, mình sẽ mở kỹ hơn mẩu dữ liệu này: topic, partition và offset giúp Kafka sắp xếp và theo dõi nó ra sao.

Lần sau gặp thông báo thành công, bạn hãy hỏi nó thuộc mốc nào: thông tin đã gửi vào Kafka, consumer đã đọc hay nghiệp vụ phía sau đã hoàn tất?
