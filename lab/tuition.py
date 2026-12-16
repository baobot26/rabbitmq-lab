from .broker import consume
from .storage import database

PRICE_PER_CREDIT = 300_000


def charge(event):
    amount = event.credits * PRICE_PER_CREDIT
    with database("tuition") as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS charge (
                event_id TEXT PRIMARY KEY NOT NULL,
                student_id TEXT NOT NULL,
                amount INTEGER NOT NULL
            )
        """)
        inserted = db.execute(
            "INSERT INTO charge VALUES (?, ?, ?) ON CONFLICT (event_id) DO NOTHING",
            (event.event_id, event.student_id, amount),
        ).rowcount
        total, = db.execute(
            "SELECT SUM(amount) FROM charge WHERE student_id = ?", (event.student_id,),
        ).fetchone()

    if not inserted:
        return f"Thông báo trùng | tổng={total:,} đ"
    return f"Cộng {amount:,} đ | tổng={total:,} đ"


if __name__ == "__main__":
    consume("Học phí", "tuition", charge)
