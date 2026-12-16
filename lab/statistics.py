from .broker import consume
from .storage import database, record_course


def count_students(event):
    with database("statistics") as db:
        record_course(db, event)
        count, = db.execute(
            "SELECT COUNT(*) FROM enrollment WHERE course_id = ?", (event.course_id,),
        ).fetchone()
    return f"Sĩ số môn {event.course_id}: {count} sinh viên"


if __name__ == "__main__":
    consume("Thống kê", "statistics", count_students)
