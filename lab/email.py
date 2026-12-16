from .broker import consume


def send_email(event):
    return f"Đã gửi email cho SV {event.student_id} (mô phỏng)"


if __name__ == "__main__":
    consume("Email", "email", send_email)
