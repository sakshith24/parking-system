# 🅿 Parking Management System

A CLI-based parking management system with slot availability, visual lot map, and reservations — built with pure Python (no third-party deps).

---

## Features

- **Visual slot map** — colour-coded grid (green = free, red = reserved)
- **Reserve a slot** — pick any available slot, enter vehicle & owner details
- **Cancel reservation** — free up a slot instantly
- **Search by vehicle number** — full history for any vehicle
- **View all reservations** — paginated log of all bookings
- **Manage slots** — mark slots as maintenance / available

---

## Quick Start

```bash
python main.py
```

No installation needed — uses only Python's standard library + `sqlite3`.

---

## Slot Layout

The system starts with **20 slots** across **2 floors**:

| Slot | Type     | Description              |
|------|----------|--------------------------|
| A01  | Disabled | Wheelchair accessible    |
| A02  | EV       | Electric vehicle charger |
| A03  | Compact  | Small vehicles only      |
| A04+ | Regular  | Standard parking         |

---

## Project Structure

```
parking-system/
├── main.py       # CLI menus & user interaction
├── database.py   # SQLite layer (slots + reservations)
├── display.py    # ANSI colour helpers & visual tables
└── parking.db    # Auto-created on first run
```

---

## Customising

**Change number of slots** — edit `init_db()` call in `main.py`:
```python
db.init_db(total_slots=50)   # 3 floors of 50 slots
```

**Reset the database:**
```bash
rm parking.db
python main.py
```
