"""
Parking Management System — Main CLI
Run:  python main.py
"""
import sys
import database as db
import display as ui


# ── Menu helpers ──────────────────────────────────────────────────────────────

MENU = {
    "1": ("View Slot Map",          "slot_map"),
    "2": ("Reserve a Slot",         "reserve"),
    "3": ("Cancel Reservation",     "cancel"),
    "4": ("Search by Vehicle No.",  "search"),
    "5": ("View All Reservations",  "all_reservations"),
    "6": ("Manage Slots",           "manage_slots"),
    "0": ("Exit",                   "exit"),
}


def print_menu(stats: dict):
    ui.header("🅿  PARKING MANAGEMENT SYSTEM")
    ui.stats_bar(stats)

    print(f"  {ui.B}{ui.WHITE}MENU{ui.R}\n")
    for key, (label, _) in MENU.items():
        colour = ui.RED if key == "0" else ui.CYAN
        print(f"  {colour}{ui.B}[{key}]{ui.R}  {label}")
    print()


# ── Actions ───────────────────────────────────────────────────────────────────

def action_slot_map():
    ui.header("Parking Lot — Slot Map")
    slots = db.get_all_slots()
    ui.slot_map(slots)


def action_reserve():
    ui.header("Reserve a Slot")

    # Show available slots
    available = db.get_available_slots()
    if not available:
        ui.error("No slots available right now.")
        return

    ui.slot_map(available)

    # Pick a slot
    slot_no = ui.prompt("Slot number (e.g. A01)").upper()
    slot = db.get_slot_by_number(slot_no)
    if not slot:
        ui.error(f"Slot '{slot_no}' does not exist.")
        return
    if slot["status"] != "available":
        ui.error(f"Slot {slot_no} is {slot['status']}. Choose another.")
        return

    # Collect details
    vehicle_no   = ui.prompt("Vehicle number (e.g. MH01AB1234)").upper()
    if not vehicle_no:
        ui.error("Vehicle number is required.")
        return
    owner_name   = ui.prompt("Owner name", "")
    vehicle_type = ui.prompt("Vehicle type [car/bike/truck]", "car").lower()
    if vehicle_type not in ("car", "bike", "truck"):
        vehicle_type = "car"
    notes = ui.prompt("Notes (optional)", "")

    # Confirm
    print(f"""
  {ui.B}Confirm reservation:{ui.R}
    Slot    : {ui.YELLOW}{slot_no}{ui.R}  ({slot['type']}, Floor {slot['floor']})
    Vehicle : {ui.WHITE}{vehicle_no}{ui.R}
    Owner   : {owner_name or '—'}
    Type    : {vehicle_type}
    """)

    if not ui.confirm("Confirm reservation?"):
        ui.warn("Reservation cancelled.")
        return

    rid = db.create_reservation(slot["id"], vehicle_no, owner_name, vehicle_type, notes)
    ui.success(f"Slot {slot_no} reserved! Reservation ID: {ui.CYAN}{rid}{ui.R}")


def action_cancel():
    ui.header("Cancel Reservation")

    active = db.get_active_reservations()
    if not active:
        ui.warn("No active reservations.")
        return

    ui.reservations_table(active, "Active Reservations")

    try:
        rid = int(ui.prompt("Reservation ID to cancel"))
    except ValueError:
        ui.error("Invalid ID.")
        return

    match = [r for r in active if r["id"] == rid]
    if not match:
        ui.error(f"Reservation #{rid} not found or not active.")
        return

    r = match[0]
    print(f"\n  Slot {ui.YELLOW}{r['slot_number']}{ui.R}  |  Vehicle {ui.WHITE}{r['vehicle_no']}{ui.R}  |  Owner: {r['owner_name'] or '—'}\n")

    if not ui.confirm(f"Cancel reservation #{rid}?"):
        ui.warn("Aborted.")
        return

    if db.cancel_reservation(rid):
        ui.success(f"Reservation #{rid} cancelled. Slot {r['slot_number']} is now free.")
    else:
        ui.error("Could not cancel reservation.")


def action_search():
    ui.header("Search by Vehicle Number")
    vehicle_no = ui.prompt("Vehicle number").upper()
    if not vehicle_no:
        ui.error("Enter a vehicle number.")
        return

    results = db.get_reservation_by_vehicle(vehicle_no)
    if not results:
        ui.warn(f"No reservations found for {vehicle_no}.")
        return

    ui.reservations_table(results, f"Reservations for {vehicle_no}")


def action_all_reservations():
    ui.header("All Reservations (last 50)")
    reservations = db.get_all_reservations()
    ui.reservations_table(reservations, "All Reservations")


def action_manage_slots():
    """Sub-menu to change slot status (e.g. mark maintenance)."""
    ui.header("Manage Slots")
    slots = db.get_all_slots()
    ui.slot_map(slots)

    slot_no = ui.prompt("Slot number to update").upper()
    slot = db.get_slot_by_number(slot_no)
    if not slot:
        ui.error(f"Slot '{slot_no}' not found.")
        return

    print(f"\n  Current status: {ui.YELLOW}{slot['status']}{ui.R}  |  Type: {slot['type']}\n")
    new_status = ui.prompt("New status [available/reserved/maintenance]", slot["status"]).lower()

    if new_status not in ("available", "reserved", "maintenance"):
        ui.error("Invalid status.")
        return

    if new_status == "reserved":
        ui.warn("Use 'Reserve a Slot' to create a proper reservation.")
        return

    db.set_slot_status(slot["id"], new_status)
    ui.success(f"Slot {slot_no} updated to '{new_status}'.")


# ── Main loop ─────────────────────────────────────────────────────────────────

ACTIONS = {
    "slot_map":        action_slot_map,
    "reserve":         action_reserve,
    "cancel":          action_cancel,
    "search":          action_search,
    "all_reservations":action_all_reservations,
    "manage_slots":    action_manage_slots,
}


def main():
    db.init_db(total_slots=20)

    while True:
        stats = db.summary_stats()
        print_menu(stats)

        choice = input(f"  {ui.CYAN}{ui.B}Enter choice:{ui.R} ").strip()

        if choice not in MENU:
            ui.error("Invalid choice. Try again.")
            input(f"  {ui.GREY}Press Enter to continue...{ui.R}")
            continue

        _, action_key = MENU[choice]

        if action_key == "exit":
            print(f"\n  {ui.CYAN}Goodbye! 🅿{ui.R}\n")
            sys.exit(0)

        ACTIONS[action_key]()
        input(f"\n  {ui.GREY}Press Enter to return to menu...{ui.R}")


if __name__ == "__main__":
    main()
