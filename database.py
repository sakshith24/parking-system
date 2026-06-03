"""
SQLite database layer for the Parking Management System.
"""
import sqlite3
import pathlib
from datetime import datetime

DB_PATH = pathlib.Path("parking.db")


def conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init_db(total_slots: int = 20):
    """Create tables and seed slots if not already done."""
    with conn() as c:
        c.executescript("""
            CREATE TABLE IF NOT EXISTS slots (
                id          INTEGER PRIMARY KEY,
                slot_number TEXT    UNIQUE NOT NULL,
                floor       INTEGER NOT NULL DEFAULT 1,
                type        TEXT    NOT NULL DEFAULT 'regular',
                status      TEXT    NOT NULL DEFAULT 'available'
            );

            CREATE TABLE IF NOT EXISTS reservations (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                slot_id      INTEGER NOT NULL REFERENCES slots(id),
                vehicle_no   TEXT    NOT NULL,
                owner_name   TEXT    NOT NULL DEFAULT '',
                vehicle_type TEXT    NOT NULL DEFAULT 'car',
                start_time   TEXT    NOT NULL,
                end_time     TEXT,
                status       TEXT    NOT NULL DEFAULT 'active',
                notes        TEXT    DEFAULT ''
            );
        """)

        # Seed slots only if empty
        existing = c.execute("SELECT COUNT(*) FROM slots").fetchone()[0]
        if existing == 0:
            slots = []
            slot_types = ["disabled", "ev", "compact"] + ["regular"] * (total_slots - 3)
            for i, stype in enumerate(slot_types, 1):
                floor = (i - 1) // 10 + 1
                label = f"{'ABC'[floor-1]}{i:02d}"
                slots.append((label, floor, stype, "available"))
            c.executemany(
                "INSERT INTO slots (slot_number, floor, type, status) VALUES (?,?,?,?)",
                slots,
            )
        c.commit()


# ── Slots ─────────────────────────────────────────────────────────────────────

def get_all_slots() -> list[dict]:
    with conn() as c:
        return [dict(r) for r in c.execute(
            "SELECT * FROM slots ORDER BY floor, slot_number"
        ).fetchall()]


def get_available_slots(vehicle_type: str = "car") -> list[dict]:
    with conn() as c:
        rows = c.execute(
            "SELECT * FROM slots WHERE status='available' ORDER BY floor, slot_number"
        ).fetchall()
    return [dict(r) for r in rows]


def get_slot_by_number(slot_number: str) -> dict | None:
    with conn() as c:
        r = c.execute(
            "SELECT * FROM slots WHERE slot_number=?", (slot_number.upper(),)
        ).fetchone()
    return dict(r) if r else None


def set_slot_status(slot_id: int, status: str):
    with conn() as c:
        c.execute("UPDATE slots SET status=? WHERE id=?", (status, slot_id))
        c.commit()


# ── Reservations ──────────────────────────────────────────────────────────────

def create_reservation(slot_id: int, vehicle_no: str, owner_name: str,
                        vehicle_type: str, notes: str = "") -> int:
    now = datetime.now().isoformat(timespec="seconds")
    with conn() as c:
        cur = c.execute(
            """INSERT INTO reservations
               (slot_id, vehicle_no, owner_name, vehicle_type, start_time, status, notes)
               VALUES (?,?,?,?,?,?,?)""",
            (slot_id, vehicle_no.upper(), owner_name, vehicle_type, now, "active", notes),
        )
        c.execute("UPDATE slots SET status='reserved' WHERE id=?", (slot_id,))
        c.commit()
        return cur.lastrowid


def cancel_reservation(reservation_id: int) -> bool:
    with conn() as c:
        r = c.execute(
            "SELECT slot_id FROM reservations WHERE id=? AND status='active'",
            (reservation_id,)
        ).fetchone()
        if not r:
            return False
        now = datetime.now().isoformat(timespec="seconds")
        c.execute(
            "UPDATE reservations SET status='cancelled', end_time=? WHERE id=?",
            (now, reservation_id)
        )
        c.execute("UPDATE slots SET status='available' WHERE id=?", (r["slot_id"],))
        c.commit()
    return True


def get_active_reservations() -> list[dict]:
    with conn() as c:
        return [dict(r) for r in c.execute("""
            SELECT r.*, s.slot_number, s.floor, s.type AS slot_type
            FROM reservations r
            JOIN slots s ON s.id = r.slot_id
            WHERE r.status = 'active'
            ORDER BY r.start_time DESC
        """).fetchall()]


def get_reservation_by_vehicle(vehicle_no: str) -> list[dict]:
    with conn() as c:
        return [dict(r) for r in c.execute("""
            SELECT r.*, s.slot_number, s.floor
            FROM reservations r
            JOIN slots s ON s.id = r.slot_id
            WHERE r.vehicle_no = ?
            ORDER BY r.start_time DESC
        """, (vehicle_no.upper(),)).fetchall()]


def get_all_reservations(limit: int = 50) -> list[dict]:
    with conn() as c:
        return [dict(r) for r in c.execute("""
            SELECT r.*, s.slot_number, s.floor
            FROM reservations r
            JOIN slots s ON s.id = r.slot_id
            ORDER BY r.start_time DESC
            LIMIT ?
        """, (limit,)).fetchall()]


def summary_stats() -> dict:
    with conn() as c:
        total    = c.execute("SELECT COUNT(*) FROM slots").fetchone()[0]
        avail    = c.execute("SELECT COUNT(*) FROM slots WHERE status='available'").fetchone()[0]
        reserved = c.execute("SELECT COUNT(*) FROM slots WHERE status='reserved'").fetchone()[0]
        active_r = c.execute("SELECT COUNT(*) FROM reservations WHERE status='active'").fetchone()[0]
        today_r  = c.execute(
            "SELECT COUNT(*) FROM reservations WHERE date(start_time)=date('now')"
        ).fetchone()[0]
    return {
        "total": total, "available": avail,
        "reserved": reserved, "active_reservations": active_r,
        "today_reservations": today_r,
    }
