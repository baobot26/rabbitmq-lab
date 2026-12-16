# RabbitMQ Lab: Đăng ký môn học

Chương trình Đăng ký phát một sự kiện lên exchange `fanout`. RabbitMQ chuyển một bản sao vào mỗi queue đang được bind với exchange. Email, Học phí và Thời khóa biểu mặc định dùng ba queue riêng. Thống kê sĩ số là chương trình nhận bổ sung cho câu 4.

## Khởi động trên Windows

Cần Python 3.12 trở lên và Docker Desktop đang chạy Linux containers. Mở PowerShell tại thư mục repo:

```pwsh
docker compose up -d --wait
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

RabbitMQ Management chạy tại [localhost:15672](http://localhost:15672) với tài khoản lab `guest` / `guest`. Cổng AMQP và cổng quản trị chỉ mở trên máy này.

Sau khi cài đặt, chạy [câu 1](#1-ba-queue-riêng) để khởi động ba subscriber và gửi thông báo đầu tiên.

Một thông báo mang `event_id`, `student_id`, `course_id` và `credits`. Chương trình Đăng ký lưu thông báo trong SQLite trước khi phát, rồi đợi broker xác nhận. Câu 5 minh họa cách gửi lại thông báo bằng `replay`.

Đơn giá demo là 300.000 đồng/tín chỉ. Học phí chỉ ghi một khoản thu cho mỗi `event_id`. Các subscriber ACK sau khi đã xử lý. Dữ liệu SQLite nằm trong `.lab-data/`.

### Các chương trình và biến môi trường

- `lab.registration` ([lab/registration.py](lab/registration.py)): phát sự kiện đăng ký (`register`) và gửi lại sự kiện đã lưu (`replay`).
- `lab.email` ([lab/email.py](lab/email.py)): in xác nhận gửi email mô phỏng.
- `lab.tuition` ([lab/tuition.py](lab/tuition.py)): tính học phí 300.000 đồng/tín chỉ, chống cộng trùng theo `event_id`.
- `lab.timetable` ([lab/timetable.py](lab/timetable.py)): cập nhật và in danh sách môn của từng sinh viên.
- `lab.statistics` ([lab/statistics.py](lab/statistics.py)): đếm sĩ số từng môn cho câu 4.

Biến môi trường tùy chọn: `LAB_EXCHANGE` (mặc định `registrations`), `LAB_AMQP_URL` (mặc định `amqp://guest:guest@127.0.0.1:5672/%2F`), `LAB_DATA_DIR` (mặc định `.lab-data`).

## Tái hiện năm câu hỏi

Mở các terminal PowerShell tại thư mục repo. Chạy từng khối lệnh theo thứ tự trong terminal ghi phía trên. Đợi mỗi subscriber in `Đang nghe queue=...` trước khi gửi thông báo.

### 1. Ba queue riêng

**Terminal 1 · Email**

```pwsh
.\.venv\Scripts\python.exe -m lab.email
```

**Terminal 2 · Học phí**

```pwsh
.\.venv\Scripts\python.exe -m lab.tuition
```

**Terminal 3 · Thời khóa biểu**

```pwsh
.\.venv\Scripts\python.exe -m lab.timetable
```

**Terminal 4 · Đăng ký**

```pwsh
.\.venv\Scripts\python.exe -m lab.registration register SV001 INT2204 3
```

Đối chiếu cùng một `event_id` trong cả ba log. Giữ bốn terminal này cho câu 3 đến câu 5.

### 2. Một queue chung

Mở bốn terminal mới cho riêng câu này. Mỗi khối đặt cùng một exchange để ba subscriber chia nhau xử lý sáu thông báo.

**Terminal 1 · Email**

```pwsh
$env:LAB_EXCHANGE = 'registrations-q2'
.\.venv\Scripts\python.exe -m lab.email --queue registrations-q2.common
```

**Terminal 2 · Học phí**

```pwsh
$env:LAB_EXCHANGE = 'registrations-q2'
.\.venv\Scripts\python.exe -m lab.tuition --queue registrations-q2.common
```

**Terminal 3 · Thời khóa biểu**

```pwsh
$env:LAB_EXCHANGE = 'registrations-q2'
.\.venv\Scripts\python.exe -m lab.timetable --queue registrations-q2.common
```

**Terminal 4 · Đăng ký**

```pwsh
$env:LAB_EXCHANGE = 'registrations-q2'
1..6 | ForEach-Object { .\.venv\Scripts\python.exe -m lab.registration register SV002 "MH0$_" 3 }
```

Đối chiếu xem mỗi chương trình nhận những môn nào rồi đóng bốn terminal của câu 2.

### 3. Học phí tạm dừng

Quay lại các terminal của câu 1. Nhấn `Ctrl+C` ở **terminal 2** để dừng Học phí.

**Terminal 4 · Đăng ký**

```pwsh
1..5 | ForEach-Object { .\.venv\Scripts\python.exe -m lab.registration register SV003 "MH0$_" 3 }
docker compose exec rabbitmq rabbitmqctl list_queues name messages_ready consumers
```

Kiểm tra `registrations.tuition` có 5 thông báo chờ và 0 consumer (tương ứng `Ready = 5` trong RabbitMQ Management). Bật lại Học phí để đối chiếu năm mã thông báo.

**Terminal 2 · Học phí**

```pwsh
.\.venv\Scripts\python.exe -m lab.tuition
```

### 4. Thêm Thống kê sĩ số

Gửi một lượt đăng ký trước khi mở terminal 5 để kiểm chứng queue mới chưa bind sẽ không nhận thông báo cũ, sau đó chạy Thống kê sĩ số.

**Terminal 4 · Đăng ký**

```pwsh
.\.venv\Scripts\python.exe -m lab.registration register SV040 INT2204 3
```

**Terminal 5 · Thống kê sĩ số**

```pwsh
.\.venv\Scripts\python.exe -m lab.statistics
```

Cho hai sinh viên đăng ký cùng môn và quan sát sĩ số tăng từ 1 lên 2 ở terminal 5.

**Terminal 4 · Đăng ký**

```pwsh
.\.venv\Scripts\python.exe -m lab.registration register SV041 INT4040 3
.\.venv\Scripts\python.exe -m lab.registration register SV042 INT4040 3
```

### 5. Gửi trùng thông báo

**Terminal 4 · Đăng ký**

```pwsh
.\.venv\Scripts\python.exe -m lab.registration register SV005 INT2204 3
```

Khi Học phí báo tổng 900.000 đồng, nhấn `Ctrl+C` ở terminal 2 rồi chạy lại chương trình.

**Terminal 2 · Học phí**

```pwsh
.\.venv\Scripts\python.exe -m lab.tuition
```

Thay `<event_id>` bằng mã vừa nhận từ `register`. Kiểm tra tổng tiền ở terminal 2 sau khi gửi lại.

**Terminal 4 · Đăng ký**

```pwsh
.\.venv\Scripts\python.exe -m lab.registration replay '<event_id>'
```

Dùng `Ctrl+C` để dừng từng subscriber và `docker compose down` để dừng broker. Dữ liệu RabbitMQ nằm trong volume của Compose và được giữ lại khi dừng. Để xóa sạch dữ liệu RabbitMQ và SQLite trước khi chạy lại từ câu 1:

```pwsh
docker compose down -v
Remove-Item -Recurse -Force .lab-data
```

Xem [báo cáo và ảnh chạy thử](REPORT.md).
