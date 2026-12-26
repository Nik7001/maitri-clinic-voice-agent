import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

DB_PATH = "clinic.db"
SLOTS = [
    "12:00", "12:30", "13:00", "13:30",
    "17:00", "17:30", "18:00", "18:30", "19:00", "19:30",
]

conn = sqlite3.connect(DB_PATH, check_same_thread=False)
conn.execute("""CREATE TABLE IF NOT EXISTS appt(
    date TEXT, time TEXT, name TEXT, phone TEXT, UNIQUE(date, time))""")
conn.execute("""CREATE TABLE IF NOT EXISTS leads(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT,
    name TEXT,
    phone TEXT,
    intent TEXT,
    category TEXT,
    property_type TEXT,
    location TEXT,
    size TEXT,
    budget TEXT,
    site_visit TEXT
)""")
conn.commit()


def now():
    return datetime.now(ZoneInfo("Asia/Kolkata"))


def open_slots(date: str):
    try:
        day = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        return []
    if day < now().date() or day.weekday() == 6:  # beeta din ya Sunday
        return []
    taken = {r[0] for r in conn.execute("SELECT time FROM appt WHERE date=?", (date,))}
    current = now().strftime("%H:%M")
    return [s for s in SLOTS if s not in taken and (day > now().date() or s > current)]


def book_appt(date: str, time: str, name: str, phone: str):
    if time not in open_slots(date):
        return {"ok": False, "reason": "slot khaali nahi hai"}
    with conn:
        conn.execute("INSERT INTO appt VALUES (?,?,?,?)", (date, time, name, phone))
    return {"ok": True}


def save_lead(
    name: str,
    phone: str,
    intent: str = "",
    category: str = "",
    property_type: str = "",
    location: str = "",
    size: str = "",
    budget: str = "",
    site_visit: str = "",
):
    with conn:
        conn.execute(
            """INSERT INTO leads
            (created_at, name, phone, intent, category, property_type, location, size, budget, site_visit)
            VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (now().isoformat(), name, phone, intent, category, property_type, location, size, budget, site_visit),
        )
    return {"ok": True}
