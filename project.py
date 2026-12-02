import csv
import json
import os
import random
import numpy as np
import pandas as pd


# ==========================================
# UNIT 3: CUSTOM EXCEPTION, OOP & POLYMORPHISM
# ==========================================

class InvalidStatusError(Exception):
    """Custom exception raised when a status change is not allowed."""
    pass


class Room:
    def __init__(self, room_no, block, capacity):
        self.room_no = room_no
        self.block = block
        self.capacity = capacity
        self.__occupants = []  # Encapsulation: private list (_)

    @property
    def occupants(self):
        # Safe way to read the private occupants list
        return list(self.__occupants)

    def add_student(self, roll_no):
        if roll_no in self.__occupants or len(self.__occupants) >= self.capacity:
            return False
        self.__occupants.append(roll_no)
        return True


class Student:
    def __init__(self, roll_no, name, room_no="Unassigned"):
        self.roll_no = roll_no
        self.name = name
        self.room_no = room_no


class Complaint:
    VALID_STATUSES = ("Open", "In-progress", "Resolved")  # Tuple of allowed states

    def __init__(self, cid, roll_no, block, category, priority, days_open=1, status="Open"):
        self.cid = cid
        self.roll_no = roll_no
        self.block = block
        self.category = category
        self.priority = priority  # 1 = Low, 2 = Medium, 3 = High
        self.days_open = days_open
        self.__status = "Open"
        self.set_status(status)

    @property
    def status(self):
        return self.__status

    def set_status(self, new_status):
        if new_status not in self.VALID_STATUSES:
            raise InvalidStatusError(f"'{new_status}' is not a valid status.")
        # Prevent moving backward (e.g., Resolved -> Open)
        rank = {s: i for i, s in enumerate(self.VALID_STATUSES)}
        if rank[new_status] < rank[self.__status]:
            raise InvalidStatusError(f"Cannot move from {self.__status} back to {new_status}.")
        self.__status = new_status

    def show_details(self):
        return (
            f"ID #{self.cid} | Block {self.block} | {self.category} | "
            f"Priority {self.priority} | {self.__status} | {self.days_open} day(s)"
        )


class UrgentComplaint(Complaint):
    """Inheritance + Polymorphism: overrides show_details() for urgent issues."""
    def __init__(self, cid, roll_no, block, category, priority=3, days_open=1, status="Open"):
        super().__init__(cid, roll_no, block, category, max(priority, 3), days_open, status)

    def show_details(self):
        # Calls parent method and adds urgent tag
        return "[URGENT] " + super().show_details()


def complaint_stream(complaints):
    """Generator: yields one complaint text at a time instead of building a huge list."""
    for c in complaints:
        yield c.show_details()


# ==========================================
# UNIT 2: FUNCTIONS, RECURSION & PATTERNS
# ==========================================

def count_down_steps(n):
    """Recursion: function calls itself until base case n <= 0."""
    if n <= 0:
        return
    count_down_steps(n - 1)


def count_categories(complaints):
    """Frequency count pattern using a dictionary."""
    counts = {}
    for c in complaints:
        counts[c.category] = counts.get(c.category, 0) + 1
    return counts


# ==========================================
# UNIT 3: FILE STORAGE (CSV & JSON)
# ==========================================

CSV_FILE = "complaints.csv"
JSON_FILE = "rooms.json"


def save_data(rooms, complaints):
    # Save rooms to JSON
    room_dict = {
        r_no: {
            "room_no": r.room_no,
            "block": r.block,
            "capacity": r.capacity,
            "occupants": r.occupants,
        }
        for r_no, r in rooms.items()
    }
    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(room_dict, f, indent=2)

    # Save complaints to CSV
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["cid", "roll_no", "block", "category", "priority", "days_open", "status", "urgent"]
        )
        writer.writeheader()
        for c in complaints:
            writer.writerow({
                "cid": c.cid,
                "roll_no": c.roll_no,
                "block": c.block,
                "category": c.category,
                "priority": c.priority,
                "days_open": c.days_open,
                "status": c.status,
                "urgent": isinstance(c, UrgentComplaint),
            })


def load_data():
    rooms = {}
    if os.path.exists(JSON_FILE):
        with open(JSON_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
        for r_no, info in raw.items():
            room = Room(info["room_no"], info["block"], int(info["capacity"]))
            for stu in info.get("occupants", []):
                room.add_student(stu)
            rooms[r_no] = room

    complaints = []
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, "r", newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                args = (
                    int(row["cid"]),
                    row["roll_no"],
                    row["block"],
                    row["category"],
                    int(row["priority"]),
                    int(row["days_open"]),
                    row["status"],
                )
                if row.get("urgent") == "True":
                    complaints.append(UrgentComplaint(*args))
                else:
                    complaints.append(Complaint(*args))

    return rooms, complaints


def make_sample_records(total=60):
    """Creates sample rooms and 60 complaints for quick testing."""
    blocks = ["A", "B", "C"]
    categories = ["Plumbing", "Electrical", "Wi-Fi", "Cleanliness", "Furniture"]
    statuses = ["Open", "In-progress", "Resolved"]

    rooms = {}
    for b in blocks:
        for i in range(1, 5):
            r_no = f"{b}-{100 + i}"
            r = Room(r_no, b, 3)
            for _ in range(random.randint(1, 3)):
                r.add_student(f"S{random.randint(10, 99)}")
            rooms[r_no] = r

    complaints = []
    for cid in range(1, total + 1):
        b = random.choice(blocks)
        cat = random.choice(categories)
        prio = random.randint(1, 3)
        days = random.randint(1, 14)
        st = random.choice(statuses)
        roll = f"S{random.randint(10, 99)}"
        if prio == 3 and random.random() < 0.4:
            complaints.append(UrgentComplaint(cid, roll, b, cat, prio, days, st))
        else:
            complaints.append(Complaint(cid, roll, b, cat, prio, days, st))

    save_data(rooms, complaints)
    return rooms, complaints


# ==========================================
# UNIT 4: PANDAS, NUMPY & INSIGHTS SUMMARY
# ==========================================

def analyze_complaints(csv_file=CSV_FILE, out_file="summary.txt"):
    if not os.path.exists(csv_file):
        print("No CSV file found. Log complaints or generate sample data first.")
        return

    df = pd.read_csv(csv_file)
    if df.empty:
        print("Complaints CSV is empty.")
        return

    # Clean data: remove duplicate IDs and fill missing values
    df = df.drop_duplicates(subset=["cid"]).copy()
    df["category"] = df["category"].fillna("General")
    df["block"] = df["block"].fillna("Unknown")
    df["days_open"] = pd.to_numeric(df["days_open"], errors="coerce").fillna(1)

    # Group by category and block
    by_category = df.groupby("category")["cid"].count()
    by_block = df.groupby("block")["cid"].count()
    avg_days_cat = df.groupby("category")["days_open"].mean().round(2)

    # NumPy statistics
    arr = df["days_open"].to_numpy(dtype=float)
    mean_d = float(np.mean(arr))
    median_d = float(np.median(arr))
    std_d = float(np.std(arr))

    unresolved_count = int((df["status"] != "Resolved").sum())

    lines = [
        "HOSTEL COMPLAINT REPORT",
        "-----------------------",
        f"Total Complaints : {len(df)}",
        f"Unresolved       : {unresolved_count}",
        f"Avg Days (NumPy) : {mean_d:.2f}",
        f"Median Days      : {median_d:.2f}",
        f"Std Dev Days     : {std_d:.2f}",
        "",
        "By Category (count & avg days):",
    ]
    for cat, cnt in by_category.items():
        lines.append(f"  - {cat}: {cnt} (avg {avg_days_cat[cat]} days)")

    lines.append("\nBy Block:")
    for blk, cnt in by_block.items():
        lines.append(f"  - Block {blk}: {cnt}")

    report = "\n".join(lines)
    print("\n" + report)

    with open(out_file, "w", encoding="utf-8") as f:
        f.write(report + "\n")
    print(f"\nInsights saved to '{out_file}'.")


# ==========================================
# UNIT 1: MENU LOOP, INPUTS & F-STRINGS
# ==========================================

def main():
    rooms, complaints = load_data()

    while True:
        print("\n=== HOSTEL ROOM & COMPLAINT TRACKER ===")
        print("1. Add Room")
        print("2. Allocate Room to Student")
        print("3. Log Complaint")
        print("4. Update Complaint Status")
        print("5. View Sorted Complaints")
        print("6. Analyze Data (Pandas & NumPy)")
        print("7. Generate 60 Sample Records")
        print("8. Exit")

        choice = input("Enter choice (1-8): ").strip()

        if choice == "1":
            r_no = input("Room number (e.g., A-101): ").strip().upper()
            blk = input("Block (A/B/C): ").strip().upper()
            try:
                cap = int(input("Capacity: "))
                if cap <= 0:
                    print("Capacity must be greater than 0.")
                    continue
            except ValueError:
                print("Please enter a valid integer.")
                continue

            if r_no in rooms:
                print("Room already exists.")
            else:
                rooms[r_no] = Room(r_no, blk, cap)
                save_data(rooms, complaints)
                print(f"Added room {r_no} in Block {blk}.")

        elif choice == "2":
            roll = input("Student roll no: ").strip().upper()
            name = input("Student name: ").strip()
            r_no = input("Room number: ").strip().upper()
            room = rooms.get(r_no)
            if not room:
                print("Room not found.")
                continue
            stu = Student(roll, name, r_no)
            if room.add_student(stu.roll_no):
                save_data(rooms, complaints)
                print(f"Allocated {stu.name} ({stu.roll_no}) to {r_no}.")
            else:
                print("Room full or student already in room.")

        elif choice == "3":
            roll = input("Student roll no: ").strip().upper()
            blk = input("Block (A/B/C): ").strip().upper()
            cat = input("Category (Plumbing/Electrical/Wi-Fi/Cleanliness/Furniture): ").strip().title()
            try:
                prio = int(input("Priority (1=Low, 2=Medium, 3=High): "))
                if prio not in (1, 2, 3):
                    print("Choose 1, 2, or 3.")
                    continue
            except ValueError:
                print("Invalid priority.")
                continue

            cid = max([c.cid for c in complaints], default=0) + 1
            urgent = input("Urgent? (y/n): ").strip().lower() == "y"
            item = UrgentComplaint(cid, roll, blk, cat, prio) if urgent else Complaint(cid, roll, blk, cat, prio)
            complaints.append(item)
            save_data(rooms, complaints)
            print(f"Complaint #{cid} saved.")

        elif choice == "4":
            try:
                cid = int(input("Complaint ID: "))
            except ValueError:
                print("Invalid ID.")
                continue

            found = next((c for c in complaints if c.cid == cid), None)
            if not found:
                print("Complaint not found.")
                continue

            print(f"Current status: {found.status}")
            new_st = input("New status (Open / In-progress / Resolved): ").strip().title()
            try:
                found.set_status(new_st)
                save_data(rooms, complaints)
                print("Status updated.")
            except InvalidStatusError as e:
                print("Error:", e)

        elif choice == "5":
            if not complaints:
                print("No complaints found.")
                continue

            # Lambda sort: high priority first, then longer days open
            ordered = sorted(complaints, key=lambda c: (-c.priority, -c.days_open))

            # List comprehension & set for unique blocks
            open_ids = [c.cid for c in ordered if c.status != "Resolved"]
            blocks_seen = {c.block for c in ordered}

            print(f"\nBlocks: {', '.join(sorted(blocks_seen))} | Open IDs: {open_ids}")
            for line in complaint_stream(ordered):
                print(" ", line)
            print("Category Frequency:", count_categories(ordered))

        elif choice == "6":
            analyze_complaints()

        elif choice == "7":
            count_down_steps(2)
            rooms, complaints = make_sample_records(60)
            print("Generated 60 sample complaints and room records.")

        elif choice == "8":
            save_data(rooms, complaints)
            print("Saved and exited. Bye!")
            break

        else:
            print("Invalid option. Pick 1-8.")


if __name__ == "__main__":
    main()