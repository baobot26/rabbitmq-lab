import argparse
import json
from uuid import uuid4

import pika

from .broker import Registration, publish
from .storage import database


def main():
    parser = argparse.ArgumentParser(description="Đăng ký môn và phát thông báo")
    commands = parser.add_subparsers(dest="command", required=True)
    register = commands.add_parser("register", help="Đăng ký môn mới")
    register.add_argument("student_id")
    register.add_argument("course_id")
    register.add_argument("credits", type=int)
    replay = commands.add_parser("replay", help="Gửi lại thông báo đã lưu")
    replay.add_argument("event_id")
    args = parser.parse_args()

    with database("registrations") as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS event (
                event_id TEXT PRIMARY KEY NOT NULL,
                payload TEXT NOT NULL
            )
        """)
        if args.command == "register":
            try:
                event = Registration(str(uuid4()), args.student_id, args.course_id, args.credits)
            except ValueError as error:
                parser.error(str(error))
            db.execute("INSERT INTO event VALUES (?, ?)", (event.event_id, event.json()))
        else:
            row = db.execute("SELECT payload FROM event WHERE event_id = ?", (args.event_id,)).fetchone()
            if row is None:
                parser.error(f"Không tìm thấy thông báo {args.event_id}")
            event = Registration(**json.loads(row[0]))

    try:
        publish(event)
    except pika.exceptions.UnroutableError:
        parser.exit(1, f"Chưa có queue nhận thông báo. Sau khi tạo queue, chạy replay {event.event_id}\n")
    except pika.exceptions.AMQPError as error:
        parser.exit(1, f"Chưa xác nhận gửi: {error}. Có thể chạy replay {event.event_id}\n")
    action = "Đã phát lại" if args.command == "replay" else "Đã phát"
    print(f"[Đăng ký] {action} | {event} | tín chỉ={event.credits}")


if __name__ == "__main__":
    main()
