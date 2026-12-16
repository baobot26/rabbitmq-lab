from .broker import consume
from .storage import database, record_course


def update_timetable(event):
    with database("timetable") as db:
        record_course(db, event)
        courses = db.execute(
            "SELECT course_id FROM enrollment WHERE student_id = ? ORDER BY course_id",
            (event.student_id,),
        ).fetchall()
    return "Danh sách môn: " + ", ".join(course for (course,) in courses)


if __name__ == "__main__":
    consume("Thời khóa biểu", "timetable", update_timetable)
