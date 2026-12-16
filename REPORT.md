# Bài tập Publisher–Subscriber với RabbitMQ

Mỗi chương trình chạy trong một cửa sổ Windows Terminal riêng, đánh số theo [hướng dẫn chạy](README.md). Câu 2 dùng bốn cửa sổ mới. Câu 3 quay lại bốn cửa sổ của câu 1. Từ câu 4, terminal 5 chạy thêm chương trình Thống kê sĩ số.

## 1. Đăng ký một môn, cả ba chương trình có nhận được không?

Có. Email, Học phí và Thời khóa biểu cùng nhận một `event_id` của lượt đăng ký `INT2204`. Exchange `fanout` đưa một bản sao vào từng queue đã bind. Email in xác nhận, Học phí cộng 900.000 đồng và Thời khóa biểu thêm `INT2204`.

**Terminal 4 · Đăng ký**

![Câu 1, terminal 4 — Đăng ký](evidence/01-t4.png)

**Terminal 1 · Email**

![Câu 1, terminal 1 — Email](evidence/01-t1.png)

**Terminal 2 · Học phí**

![Câu 1, terminal 2 — Học phí](evidence/01-t2.png)

**Terminal 3 · Thời khóa biểu**

![Câu 1, terminal 3 — Thời khóa biểu](evidence/01-t3.png)

## 2. Nếu cả ba đọc cùng một queue thì sao?

Ba chương trình chia nhau xử lý thông báo trên queue chung (Email nhận `MH01`, `MH04`; Học phí nhận `MH02`, `MH05`; Thời khóa biểu nhận `MH03`, `MH06`). Nguyên nhân là exchange chỉ chép một bản vào queue chung, và RabbitMQ giao mỗi thông báo trong một queue cho đúng một consumer theo cơ chế competing consumers (round-robin) rồi xóa sau khi consumer ACK; hai chương trình còn lại sẽ không nhận được lượt đăng ký đó.

**Terminal 4 · Đăng ký**

![Câu 2, terminal 4 — Đăng ký](evidence/02-t4.png)

**Terminal 1 · Email**

![Câu 2, terminal 1 — Email](evidence/02-t1.png)

**Terminal 2 · Học phí**

![Câu 2, terminal 2 — Học phí](evidence/02-t2.png)

**Terminal 3 · Thời khóa biểu**

![Câu 2, terminal 3 — Thời khóa biểu](evidence/02-t3.png)

## 3. Tắt Học phí, đăng ký năm môn rồi bật lại có nhận đủ không?

Có. Khi Học phí tắt, `rabbitmqctl list_queues` và RabbitMQ Management cho thấy queue `registrations.tuition` giữ đủ 5 thông báo chờ (`Ready = 5`, `Consumers = 0`). Bật lại Học phí, chương trình nhận và xử lý đủ 5 môn của `SV003` với tổng học phí 4.500.000 đồng. Nếu bị mất thông báo, cách sửa gồm: dùng queue có tên cố định và `durable=True` (tránh queue tạm `exclusive`/`auto_delete` bị xóa khi consumer tắt), tạo và bind queue trước khi phát (hoặc dùng `replay` để gửi lại sự kiện đã lưu), đánh dấu message `persistent` để giữ qua lần khởi động lại broker, và dùng ack thủ công (`auto_ack=False`, chỉ `basic_ack` sau khi xử lý xong).

**Terminal 4 · Đăng ký**

![Câu 3, terminal 4 — Đăng ký](evidence/03-t4.png)

**RabbitMQ Management · Khi Học phí tắt**

Queue `registrations.tuition` có 5 thông báo chờ (`Ready = 5`, `Unacked = 0`) và chưa có consumer (`Consumers = 0`), khớp với kết quả ở terminal 4.

![Câu 3 — RabbitMQ Management hiển thị 5 thông báo chờ khi Học phí tắt](evidence/03-management-before.png)

**RabbitMQ Management · Sau khi bật lại Học phí**

Học phí kết nối lại (`Consumers = 1`). Biểu đồ cho thấy số thông báo trong queue giảm từ 5 xuống 0. Không còn thông báo chờ giao hoặc chờ xác nhận (`Ready = 0`, `Unacked = 0`). Terminal 2 ghi nhận đủ 5 môn từ `MH01` đến `MH05` của `SV003`.

![Câu 3 — RabbitMQ Management hiển thị queue trống sau khi Học phí xử lý đủ 5 thông báo](evidence/03-management-after.png)

**Terminal 2 · Học phí**

![Câu 3, terminal 2 — Học phí](evidence/03-t2.png)

<details>
<summary>Xem thêm các cửa sổ 1 (Email), 3 (Thời khóa biểu)</summary>

**Terminal 1 · Email**

![Câu 3, terminal 1 — Email](evidence/03-t1.png)

**Terminal 3 · Thời khóa biểu**

![Câu 3, terminal 3 — Thời khóa biểu](evidence/03-t3.png)

</details>

## 4. Thêm Thống kê sĩ số có phải sửa chương trình Đăng ký không?

Không. Chương trình Đăng ký chỉ phát sự kiện lên exchange `fanout` và không phụ thuộc vào danh sách subscriber, nên vẫn dùng lệnh `register` như cũ. Chương trình Thống kê tự tạo queue `registrations.statistics` và bind vào exchange sẵn có. Lượt `SV040` đăng ký `INT2204` trước lúc bật Thống kê không xuất hiện ở terminal 5 vì queue chưa bind tại thời điểm phát; các lượt sau đó của `SV041` và `SV042` với `INT4040` được Thống kê nhận đủ, in sĩ số lần lượt là 1 và 2.

**Terminal 4 · Đăng ký**

![Câu 4, terminal 4 — Đăng ký](evidence/04-t4.png)

**Terminal 5 · Thống kê sĩ số**

![Câu 4, terminal 5 — Thống kê sĩ số](evidence/04-t5.png)

<details>
<summary>Xem thêm các cửa sổ 1 (Email), 2 (Học phí), 3 (Thời khóa biểu)</summary>

**Terminal 1 · Email**

![Câu 4, terminal 1 — Email](evidence/04-t1.png)

**Terminal 2 · Học phí**

![Câu 4, terminal 2 — Học phí](evidence/04-t2.png)

**Terminal 3 · Thời khóa biểu**

![Câu 4, terminal 3 — Thời khóa biểu](evidence/04-t3.png)

</details>

## 5. Gửi cùng thông báo hai lần có bị cộng học phí hai lần không?

Nếu không xử lý chống trùng, học phí **sẽ bị cộng 2 lần** vì RabbitMQ giao theo cơ chế ít nhất một lần (*at-least-once*) và không tự khử trùng theo nghiệp vụ. Cách sửa là thiết kế subscriber **idempotent**: dùng `event_id` làm khóa chính (`PRIMARY KEY`) trong SQLite và ghi bằng `INSERT ... ON CONFLICT (event_id) DO NOTHING`, đồng thời chỉ `basic_ack` sau khi ghi xong. Trong bản chạy thử, Học phí cộng 900.000 đồng cho `SV005` ở lần đầu; sau khi khởi động lại Học phí và dùng `replay` gửi lại đúng `event_id` đó, chương trình báo `Thông báo trùng` và tổng vẫn giữ 900.000 đồng (chứng minh trạng thái chống trùng được lưu bền vững trên đĩa, không mất khi restart). Các subscriber khác vẫn nhận bản trùng: Email mô phỏng in thêm một dòng, còn Thời khóa biểu và Thống kê cũng giữ nguyên trạng thái nhờ khóa `(student_id, course_id)`.

**Terminal 4 · Đăng ký**

![Câu 5, terminal 4 — Đăng ký](evidence/05-t4.png)

**Terminal 2 · Học phí**

![Câu 5, terminal 2 — Học phí](evidence/05-t2.png)

<details>
<summary>Xem thêm các cửa sổ 1 (Email), 3 (Thời khóa biểu), 5 (Thống kê sĩ số)</summary>

**Terminal 1 · Email**

![Câu 5, terminal 1 — Email](evidence/05-t1.png)

**Terminal 3 · Thời khóa biểu**

![Câu 5, terminal 3 — Thời khóa biểu](evidence/05-t3.png)

**Terminal 5 · Thống kê sĩ số**

![Câu 5, terminal 5 — Thống kê sĩ số](evidence/05-t5.png)

</details>
