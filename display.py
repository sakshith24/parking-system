"""
Terminal display helpers — colour, tables, slot map.
No third-party deps; uses only ANSI escape codes.
"""
from datetime import datetime

# ── ANSI colours ──────────────────────────────────────────────────────────────
R  = "\033[0m"
B  = "\033[1m"          # bold
DIM= "\033[2m"
UL = "\033[4m"

# foreground
CYAN   = "\033[96m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
RED    = "\033[91m"
BLUE   = "\033[94m"
MAG    = "\033[95m"
WHITE  = "\033[97m"
GREY   = "\033[90m"

# background
BG_GREEN  = "\033[42m"
BG_RED    = "\033[41m"
BG_YELLOW = "\033[43m"
BG_BLUE   = "\033[44m"
BG_GREY   = "\033[100m"
BG_CYAN   = "\033[46m"


def c(text, *codes):
    return "".join(codes) + str(text) + R


def clear():
    print("\033[2J\033[H", end="")


def header(title: str):
    width = 60
    bar = "═" * width
    print(f"\n{CYAN}{B}╔{bar}╗{R}")
    pad = (width - len(title)) // 2
    print(f"{CYAN}{B}║{R}{' ' * pad}{B}{WHITE}{title}{R}{' ' * (width - pad - len(title))}{CYAN}{B}║{R}")
    print(f"{CYAN}{B}╚{bar}╝{R}\n")


def section(title: str):
    print(f"\n{CYAN}{B}▸ {title}{R}")
    print(f"{GREY}{'─' * 50}{R}")


def success(msg): print(f"\n{GREEN}{B}  ✔  {msg}{R}\n")
def error(msg):   print(f"\n{RED}{B}  ✘  {msg}{R}\n")
def warn(msg):    print(f"\n{YELLOW}{B}  ⚠  {msg}{R}\n")
def info(msg):    print(f"\n{CYAN}  ℹ  {msg}{R}\n")


def prompt(label: str, default: str = "") -> str:
    hint = f" [{default}]" if default else ""
    val = input(f"  {CYAN}{B}{label}{hint}:{R} ").strip()
    return val if val else default


def confirm(label: str) -> bool:
    ans = input(f"  {YELLOW}{B}{label} [y/N]:{R} ").strip().lower()
    return ans == "y"


def slot_map(slots: list[dict]):
    """Draw a visual grid of the parking lot by floor."""
    floors: dict[int, list] = {}
    for s in slots:
        floors.setdefault(s["floor"], []).append(s)

    TYPE_ICON = {"disabled": "♿", "ev": "⚡", "compact": "▪", "regular": "▪"}

    for floor_no, floor_slots in sorted(floors.items()):
        print(f"\n  {B}{CYAN}Floor {floor_no}{R}")
        print(f"  {GREY}{'─'*52}{R}")

        # 2-column grid
        for i in range(0, len(floor_slots), 5):
            row = floor_slots[i:i+5]
            cells = []
            for s in row:
                icon = TYPE_ICON.get(s["type"], "▪")
                if s["status"] == "available":
                    cell = f"{BG_GREEN}\033[30m {icon}{s['slot_number']:<4}{R}"
                elif s["status"] == "reserved":
                    cell = f"{BG_RED}\033[30m {icon}{s['slot_number']:<4}{R}"
                else:
                    cell = f"{BG_GREY}\033[30m {icon}{s['slot_number']:<4}{R}"
                cells.append(cell)
            print("  " + "  ".join(cells))

    print(f"\n  {BG_GREEN}\033[30m  {R} Available  "
          f"{BG_RED}\033[30m  {R} Reserved  "
          f"{BG_GREY}\033[30m  {R} Maintenance\n")


def reservations_table(reservations: list[dict], title: str = "Reservations"):
    if not reservations:
        warn("No reservations found.")
        return

    section(title)
    hdr = f"  {'ID':<4}  {'Slot':<6}  {'Vehicle':<12}  {'Owner':<16}  {'Type':<8}  {'Since':<20}  {'Status':<10}"
    print(f"{B}{WHITE}{hdr}{R}")
    print(f"{GREY}  {'─'*4}  {'─'*6}  {'─'*12}  {'─'*16}  {'─'*8}  {'─'*20}  {'─'*10}{R}")

    for r in reservations:
        status_fmt = (
            c(r["status"], GREEN, B) if r["status"] == "active"
            else c(r["status"], RED) if r["status"] == "cancelled"
            else c(r["status"], GREY)
        )
        since = r["start_time"][:16].replace("T", " ")
        print(f"  {c(r['id'], CYAN):<14}  {c(r['slot_number'], YELLOW):<15}  "
              f"{c(r['vehicle_no'], WHITE):<21}  {(r['owner_name'] or '—')[:16]:<16}  "
              f"{r['vehicle_type']:<8}  {since:<20}  {status_fmt}")
    print()


def stats_bar(stats: dict):
    total = stats["total"]
    avail = stats["available"]
    resv  = stats["reserved"]
    pct   = int((avail / total) * 40) if total else 0

    bar = f"{BG_GREEN}{' ' * pct}{R}{BG_RED}{' ' * (40 - pct)}{R}"

    print(f"\n  {B}Slot Availability{R}  {bar}  {GREEN}{avail}{R}/{total} free\n")
    print(f"  {CYAN}Available :{R}  {GREEN}{B}{avail}{R}")
    print(f"  {CYAN}Reserved  :{R}  {RED}{B}{resv}{R}")
    print(f"  {CYAN}Today's Reservations:{R}  {YELLOW}{B}{stats['today_reservations']}{R}\n")
