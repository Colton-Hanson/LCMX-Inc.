"""
Demo seed for the Monthly Report (analysis) page. Iteration 8 / Sprint 10 backend.

Run from the backend folder, on a FRESH database, after:
    alembic upgrade head

Usage:
    python seed_monthly_report.py             # the same data every run (fixed seed 2026); skips if already seeded
    python seed_monthly_report.py --refresh   # wipe the app tables and reseed with fresh dates (demo day)
    SCALE=5 python seed_monthly_report.py     # more expenses (default 6)
    SEED=1234 python seed_monthly_report.py   # same data again (PowerShell: $env:SEED=1234; python seed_monthly_report.py)

What it makes (development use only, never run against real data):
  * 7 users: alice, bob, carol, dave, john, lisa, emma  (password = NamePassword123!, e.g. JohnPassword123!)
    plus a demo SITE admin admin@example.com / AdminPassword123! (log in at /admin/login; it is NOT a customer account); group admins: Alice (Apartment 4B), Bob (Lake Weekend), Dave (The Capstone Family)
  * 3 groups with accepted / pending / declined members, 2 events
  * RANDOM expenses spread over the last ~60 days; EVERY expense has a confirmed receipt (items, tax, tip) so it shows a mini receipt (even, percentage and custom splits,
    random participants, amounts, categories and days), with at least a few 46-60 days old
  * confirmed, receipt-linked expenses (store, items, tax, tip) so the store metrics fill in;
    the amounts go through receipt_amounts.allocate_receipt_amount like the real confirm route
  * monthly rent/internet marked as recurring, monthly budgets with goals (group and personal)
  * activity rows, so the notification bell has something in it
"""

import argparse
import os
import random
from datetime import date, datetime, time, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app.core.security import hash_password
from app.services.activity_persistence import record_activity
from app.services.expense_persistence import update_balances
from app.services.receipt_amounts import allocate_receipt_amount
from app.services.recurrence_rules import next_monthly_occurrence
from app.services.split_calculator import calculate_splits
from models import (
    Activity, Budget, BudgetItem, Event, EventMember, Expense, ExpenseSplit, Group, Item,
    ItemAssignment, Receipt, Receipt_Item, Split, User, UserGroup, Admin_Users,
)

load_dotenv(".env")

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not configured.")

database_name = make_url(DATABASE_URL).database
if database_name not in {"shared_expense_dev", "shared_expense_seed_test"}:
    raise RuntimeError(f"Seeding is not allowed for database: {database_name}")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

CENT = Decimal("0.01")
DAYS_BACK = 60          # oldest expense is about this old
MIN_OLD = 46            # at least a few expenses are at least this old

USERS = [  # (key, display name)
    ("alice", "Alice"), ("bob", "Bob"), ("carol", "Carol"),
    ("dave", "Dave"), ("john", "John"), ("lisa", "Lisa"), ("emma", "Emma"),
]

# Stores for receipt-linked expenses: name, address, category, tax rate, tip rate, items (name, low, high)
STORES = [
    ("Trader Joe's", "1415 Main St, Kansas City, MO", "groceries", "0.08475", None,
     [("Bananas", 1, 3), ("Almond milk", 3, 5), ("Frozen dumplings", 3, 6), ("Sourdough loaf", 3, 5),
      ("Hummus", 3, 4), ("Mixed nuts", 6, 10), ("Sparkling water", 4, 7), ("Pasta sauce", 3, 5)]),
    ("Whole Foods Market", "4101 Main St, Kansas City, MO", "groceries", "0.08475", None,
     [("Organic eggs", 5, 8), ("Salmon fillet", 12, 20), ("Avocados", 4, 8), ("Greek yogurt", 4, 7),
      ("Kombucha", 3, 5), ("Rotisserie chicken", 8, 12), ("Cheese board", 12, 22)]),
    ("Costco", "8600 Blue Ridge Blvd, Kansas City, MO", "groceries", "0.08475", None,
     [("Paper towels", 18, 26), ("Rice 25 lb", 14, 22), ("Olive oil", 16, 24), ("Coffee beans", 14, 20),
      ("Toilet paper", 22, 30), ("Frozen berries", 10, 15)]),
    ("Joe's Kansas City Bar-B-Que", "3002 W 47th Ave, Kansas City, KS", "food", "0.0925", "0.18",
     [("Z-Man sandwich", 13, 17), ("Burnt ends", 15, 22), ("Fries", 4, 6), ("Pulled pork plate", 14, 18),
      ("Sweet tea", 2, 4), ("Slaw", 3, 5), ("Beans", 3, 5)]),
    ("Chipotle", "1213 Walnut St, Kansas City, MO", "food", "0.0925", None,
     [("Burrito bowl", 10, 13), ("Chicken burrito", 10, 13), ("Chips and guac", 4, 7), ("Fountain drink", 2, 3)]),
    ("Q39", "1000 W 39th St, Kansas City, MO", "food", "0.0925", "0.20",
     [("Brisket plate", 18, 26), ("Mac and cheese", 5, 8), ("Smoked wings", 12, 16), ("Draft beer", 6, 9),
      ("Banana pudding", 6, 9)]),
    ("Shell", "5555 Troost Ave, Kansas City, MO", "transport", "0.0", None,
     [("Regular unleaded", 28, 55), ("Snacks", 4, 9)]),
    ("Target", "1700 Main St, Kansas City, MO", "household", "0.08475", None,
     [("Cleaning spray", 4, 7), ("Laundry detergent", 11, 16), ("Light bulbs", 6, 10), ("Trash bags", 8, 12),
      ("Shower curtain", 12, 20), ("Dish soap", 3, 5)]),
    ("Cinemark Power & Light", "1100 Main St, Kansas City, MO", "entertainment", "0.0925", None,
     [("Movie ticket", 12, 16), ("Large popcorn", 9, 12), ("Soda", 6, 8), ("Candy", 5, 7)]),
]

# "Typed" style expenses (bills, rides, one-off costs). Every one of them ALSO gets a confirmed receipt with
# its own items, so every expense shows a mini receipt. Each entry: (expense name, store tuple, (min, max items)).
# A store tuple is the same shape as STORES: (store, address, category, tax rate, tip rate, [(item, low, high)]).
BILLS = {
    "apartment": [
        ("Electric bill", ("Evergy", "1200 Main St, Kansas City, MO", "utilities", "0.0", None,
                           [("Electric usage", 55, 110), ("Service charge", 10, 18), ("Energy efficiency fee", 3, 8)]), (2, 3)),
        ("Water bill", ("Kansas City Water", "414 E 12th St, Kansas City, MO", "utilities", "0.0", None,
                        [("Water usage", 25, 45), ("Sewer charge", 12, 22), ("Stormwater fee", 4, 9)]), (2, 3)),
        ("Pizza night", ("Pizza Shoppe", "4140 Broadway, Kansas City, MO", "food", "0.0925", "0.15",
                         [("Large pepperoni", 16, 22), ("Large veggie", 16, 22), ("Garlic knots", 5, 8), ("Soda pitcher", 5, 8)]), (2, 4)),
        ("Cleaning supplies", ("Dollar General", "3320 Troost Ave, Kansas City, MO", "household", "0.08475", None,
                               [("Mop refill", 6, 10), ("Bleach", 3, 5), ("Sponges", 3, 5), ("Glass cleaner", 3, 5)]), (2, 4)),
        ("Uber home", ("Uber", "Online", "transport", "0.0", None,
                       [("Ride fare", 12, 30), ("Booking fee", 2, 4), ("Tip", 2, 6)]), (2, 3)),
        ("Streaming subscription", ("StreamBox", "Online", "entertainment", "0.0", None,
                                    [("Monthly plan", 14, 20), ("Extra member", 4, 6)]), (1, 2)),
        ("Takeout sushi", ("Sushi House", "310 W 47th St, Kansas City, MO", "food", "0.0925", "0.18",
                           [("Dragon roll", 12, 16), ("Spicy tuna roll", 8, 12), ("Miso soup", 3, 5), ("Edamame", 4, 6), ("Gyoza", 6, 9)]), (3, 5)),
        ("Fixed the sink", ("Home Depot", "6200 Troost Ave, Kansas City, MO", "household", "0.08475", None,
                            [("Faucet cartridge", 18, 32), ("Plumber's tape", 2, 4), ("P-trap kit", 9, 16), ("Silicone sealant", 6, 10)]), (2, 4)),
        ("Board game", ("Target", "1700 Main St, Kansas City, MO", "entertainment", "0.08475", None,
                        [("Board game", 22, 45), ("Card sleeves", 5, 9)]), (1, 2)),
        ("Parking permit", ("City Parking Office", "414 E 12th St, Kansas City, MO", "transport", "0.0", None,
                            [("Monthly permit", 20, 40), ("Processing fee", 3, 6)]), (1, 2)),
    ],
    "lake": [
        ("Boat rental", ("Lakeside Marina", "1 Marina Dr, Lake Ozark, MO", "entertainment", "0.0725", None,
                         [("Pontoon boat, 4 hours", 90, 160), ("Fuel surcharge", 12, 25), ("Life jacket rental", 8, 16)]), (2, 3)),
        ("Firewood and ice", ("Lake General Store", "88 Lake Rd, Lake Ozark, MO", "household", "0.0725", None,
                              [("Firewood bundle", 7, 10), ("Bag of ice", 3, 5), ("Lighter fluid", 4, 6), ("Marshmallows", 3, 5)]), (2, 4)),
        ("Campsite fee", ("Lake State Park", "3 Park Entrance, Lake Ozark, MO", "other", "0.0", None,
                          [("Campsite, 2 nights", 40, 90), ("Firewood permit", 5, 12)]), (1, 2)),
        ("Gas for the trip", ("Shell", "5555 Troost Ave, Kansas City, MO", "transport", "0.0", None,
                              [("Regular unleaded", 40, 70), ("Road snacks", 4, 12)]), (1, 2)),
        ("Breakfast burritos", ("Cafe Aurora", "12 Lakeview Plaza, Lake Ozark, MO", "food", "0.0725", "0.15",
                                [("Breakfast burrito", 8, 11), ("Coffee", 3, 4), ("Orange juice", 3, 5), ("Hash browns", 3, 5)]), (3, 4)),
        ("Fishing licenses", ("Missouri Dept. of Conservation", "Online", "other", "0.0", None,
                              [("Fishing permit", 12, 24), ("Trout stamp", 8, 14)]), (1, 2)),
    ],
    "capstone": [
        ("Poster printing", ("FedEx Office", "4700 Main St, Kansas City, MO", "other", "0.08475", None,
                             [("Poster print 24x36", 14, 24), ("Foam board mount", 6, 12), ("Rush fee", 4, 8)]), (2, 3)),
        ("Team lunch", ("Panera Bread", "1820 McGee St, Kansas City, MO", "food", "0.0925", "0.1",
                        [("Broccoli cheddar soup", 7, 10), ("Turkey sandwich", 10, 14), ("Caesar salad", 9, 13), ("Baguette", 2, 4), ("Iced tea", 3, 4)]), (3, 5)),
        ("Presentation snacks", ("Walmart", "1700 Prospect Ave, Kansas City, MO", "food", "0.08475", None,
                                 [("Chips", 3, 5), ("Cookies", 4, 6), ("Fruit tray", 9, 14), ("Bottled water 24pk", 4, 6)]), (2, 4)),
        ("Domain name", ("Namecheap", "Online", "other", "0.0", None,
                         [("Domain registration", 10, 16)]), (1, 1)),
        ("Study room coffee run", ("Starbucks", "5000 Holmes St, Kansas City, MO", "food", "0.0925", "0.15",
                                   [("Latte", 5, 6), ("Cold brew", 4, 5), ("Croissant", 3, 5), ("Cake pop", 3, 4)]), (2, 4)),
        ("Whiteboard markers", ("Staples", "4200 Pennsylvania Ave, Kansas City, MO", "household", "0.08475", None,
                                [("Dry-erase markers 12pk", 8, 14), ("Eraser", 3, 5)]), (1, 2)),
    ],
}


def money(value):
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def random_cents(rng, low, high):
    return money(Decimal(rng.randint(int(low * 100), int(high * 100))) / 100)


def stamp(rng, days_ago, today):
    """A random moment `days_ago` days back, never in the future."""
    moment = datetime.combine((today - timedelta(days=days_ago)).date(), time(rng.randint(8, 21), rng.randint(0, 59)),
                              tzinfo=timezone.utc)
    return min(moment, today - timedelta(minutes=5))


def pick_store(rng, weights=None):
    """A random store; the apartment leans toward groceries so the budgets show real numbers."""
    if not weights:
        return rng.choice(STORES)
    return rng.choices(STORES, weights=[weights.get(s[2], 1) for s in STORES])[0]


def pick_participants(rng, member_ids, payer_id):
    size = rng.randint(2, len(member_ids))
    chosen = set(rng.sample(member_ids, size))
    if rng.random() < 0.85:
        chosen.add(payer_id)
    return sorted(chosen)


def typed_shares(rng, amount, participants):
    """Even, percentage or custom split between the participants (random type)."""
    kind = rng.choice(["even", "even", "percentage", "custom"])
    n = len(participants)
    if kind == "even":
        return calculate_splits(amount, participants)["shares"]
    if kind == "percentage":
        percents = [5] * n
        for _ in range(100 - 5 * n):
            percents[rng.randrange(n)] += 1
        return calculate_splits(amount, participants, method="percentage",
                                values={uid: Decimal(p) for uid, p in zip(participants, percents)})["shares"]
    weights = [rng.randint(1, 9) for _ in participants]
    cents = int(amount * 100)
    parts = [cents * w // sum(weights) for w in weights]
    parts[0] += cents - sum(parts)
    return calculate_splits(amount, participants, method="custom",
                            values={uid: Decimal(c) / 100 for uid, c in zip(participants, parts)})["shares"]


def add_expense(db, *, group_id, name, amount, paid_by, category, when, shares, event_id=None,
                receipt=None, recurring=False):
    expense = Expense(group_id=group_id, name=name, amount=amount, paid_by=paid_by, created_by=paid_by,
                      paid=False, category=category, created_at=when, event_id=event_id)
    if recurring:
        expense.due_date = when.date()
        expense.repeats_monthly = True
        expense.next_due_date = next_monthly_occurrence(expense.due_date, due_day=expense.due_date.day)
    db.add(expense)
    db.flush()
    for user_id, share in shares.items():
        split = Split(user_id=user_id, amount=share)
        db.add(split)
        db.flush()
        db.add(ExpenseSplit(expense_id=expense.id, split_id=split.id))
    if receipt is not None:
        receipt.expense_id = expense.id
        expense.receipt_id = receipt.id
    update_balances(group_id, paid_by, shares, db)
    event_type = "receipt_confirmed" if receipt is not None else "expense_created"
    record_activity(db, event_type=event_type, actor_id=paid_by, group_id=group_id,
                    involved_ids=set(shares) | {paid_by}, resource_id=expense.id, title=name, amount=amount)
    db.flush()
    db.query(Activity).filter(Activity.group_id == group_id, Activity.resource_id == expense.id,
                              Activity.event_type == event_type).update({"created_at": when})
    return expense


def add_receipt_expense(db, rng, *, group_id, payer_id, participants, when, store, event_id=None,
                        item_range=(3, 7), lines=None, mode="random", percent=None, label=None, recurring=False):
    """One confirmed receipt + its expense, so the expense shows a mini receipt.

    lines:   optional fixed [(item name, quantity, unit price)]; otherwise random items from the store's catalog.
    mode:    "random" = each item shared evenly by a random subset (receipt style)
             "typed"  = each item split even / percentage / custom at random between all participants
             "even"   = each item split evenly between all participants
             "percent"= each item split by `percent` {user_id: Decimal} (e.g. the rent split)
    """
    name, address, category, tax_rate, tip_rate, catalog = store
    if lines is None:
        lines = []
        count = rng.randint(min(item_range[0], len(catalog)), min(item_range[1], len(catalog)))
        for item_name, low, high in rng.sample(catalog, count):
            lines.append((item_name, rng.choice([1, 1, 1, 2]) if mode == "random" else 1, random_cents(rng, low, high)))
    lines = [(item_name, quantity, unit, money(unit * quantity)) for item_name, quantity, unit in lines]
    subtotal = sum((line[3] for line in lines), Decimal("0.00"))
    tax = money(subtotal * Decimal(tax_rate))
    tip = money(subtotal * Decimal(tip_rate)) if tip_rate else None
    total = subtotal + tax + (tip or Decimal("0.00"))

    receipt = Receipt(group_id=group_id, uploader=payer_id, file_type="jpg", size=rng.randint(180_000, 2_400_000),
                      status="confirmed", store=name, store_location=address, receipt_date=when.date(),
                      subtotal=subtotal, tax=tax, tip=tip, total=total)
    db.add(receipt)
    db.flush()

    item_shares = {}
    for position, (item_name, quantity, unit, line_total) in enumerate(lines):
        item = Item(name=item_name, quantity=quantity, unit_price=unit, line_total=line_total, position=position)
        db.add(item)
        db.flush()
        db.add(Receipt_Item(receipt_id=receipt.id, item_id=item.id))
        if mode == "percent":
            item_split = calculate_splits(line_total, list(percent), method="percentage", values=percent)["shares"]
        elif mode == "typed":
            item_split = typed_shares(rng, line_total, participants)
        elif mode == "even":
            item_split = calculate_splits(line_total, participants)["shares"]
        else:
            eaters = sorted(rng.sample(participants, rng.randint(1, len(participants))))
            item_split = calculate_splits(line_total, eaters)["shares"]
        for user_id, share in item_split.items():
            if share <= 0:  # an item share must be positive
                continue
            db.add(ItemAssignment(user_id=user_id, receipt_item_id=item.id, share=share))
            item_shares[user_id] = item_shares.get(user_id, Decimal("0.00")) + share
    db.flush()

    full_total, amount, shares = allocate_receipt_amount(receipt, subtotal, item_shares, payer_id)
    label = label or (f"{name} run" if category in {"groceries", "household"} else name)
    add_expense(db, group_id=group_id, name=label, amount=amount, paid_by=payer_id, category=category,
                when=when, shares=shares, event_id=event_id, receipt=receipt, recurring=recurring)
    return amount


def seed_database():
    # Not random any more: the same seed every run gives the same people, amounts and splits (only the dates move with
    # today). Set SEED=n to get a different but still repeatable set.
    seed = os.getenv("SEED") or "2026"
    rng = random.Random(seed)
    today = datetime.now(timezone.utc)
    print(f"Seed: {seed}  (the same every run; SEED=n gives a different, still repeatable, set)")

    with SessionLocal.begin() as db:
        # A demo SITE admin (Commerce staff; counts-only dashboard at /admin/login). Created even if the users already exist.
        if not db.query(Admin_Users).filter(Admin_Users.email == "admin@example.com").first():
            db.add(Admin_Users(email="admin@example.com", name="Site Admin", is_active=True,
                               password_hash=hash_password("AdminPassword123!")))
            db.flush()
            print("Created demo site admin: admin@example.com / AdminPassword123!  (log in at /admin/login)")
        emails = [f"{key}@example.com" for key, _ in USERS]
        if db.query(User).filter(User.email.in_(emails)).count():
            print("Sample accounts already exist, so nothing was added (running twice never doubles the data).")
            print("To start over with fresh dates, run: python seed_monthly_report.py --refresh")
            return

        people = {}
        for key, display in USERS:
            people[key] = User(email=f"{key}@example.com", name=display, email_verified=True,
                               password_hash=hash_password(f"{display}Password123!"))
        db.add_all(people.values())
        db.flush()
        uid = {key: person.id for key, person in people.items()}

        apartment = Group(name="Apartment 4B", group_type="roommate", created_by=uid["alice"])
        lake = Group(name="Lake Weekend", group_type="outing", created_by=uid["bob"])
        capstone = Group(name="The Capstone Family", group_type="family", created_by=uid["dave"])
        db.add_all([apartment, lake, capstone])
        db.flush()

        def member(user, group, status="accepted", admin=False, percent=None):
            return UserGroup(user_id=uid[user], group_id=group.id, is_admin=admin, invite_status=status,
                             split_percentage=None if percent is None else Decimal(percent))

        db.add_all([
            member("alice", apartment, admin=True, percent="30.00"), member("bob", apartment, percent="20.00"), member("emma", apartment, percent="15.00"),
            member("carol", apartment, percent="20.00"), member("john", apartment, percent="15.00"),
            member("dave", apartment, status="pending"),
            member("bob", lake, admin=True), member("alice", lake), member("carol", lake), member("emma", lake),
            member("lisa", lake), member("dave", lake),
            member("dave", capstone, admin=True), member("alice", capstone), member("bob", capstone), member("emma", capstone),
            member("carol", capstone), member("john", capstone), member("lisa", capstone),
        ])
        db.flush()

        cabin = Event(group_id=lake.id, name="Lake Cabin")
        dinner = Event(group_id=capstone.id, name="Final Presentation Dinner")
        db.add_all([cabin, dinner])
        db.flush()
        db.add_all([EventMember(event_id=cabin.id, user_id=uid[k]) for k in ("bob", "carol", "lisa", "emma")])
        db.add_all([EventMember(event_id=dinner.id, user_id=uid[k]) for k in ("dave", "alice", "bob", "john", "emma")])
        db.flush()

        groups = {
            "apartment": (apartment, [uid[k] for k in ("alice", "bob", "carol", "john", "emma")], None),
            "lake": (lake, [uid[k] for k in ("bob", "alice", "carol", "lisa", "emma", "dave")], cabin.id),
            "capstone": (capstone, [uid[k] for k in ("dave", "alice", "bob", "carol", "john", "lisa", "emma")], dinner.id),
        }
        scale = max(1, int(os.getenv("SCALE", "6")))  # more data: SCALE=8 python seed_monthly_report.py
        plan = {k: (a * scale, b * scale) for k, (a, b) in {"apartment": (12, 10), "lake": (7, 3), "capstone": (8, 3)}.items()}  # (typed, receipts)
        store_weights = {"apartment": {"groceries": 5, "food": 3, "household": 2, "transport": 1, "entertainment": 1}}
        rent_percent = {uid["alice"]: Decimal(30), uid["bob"]: Decimal(20), uid["carol"]: Decimal(20), uid["john"]: Decimal(15), uid["emma"]: Decimal(15)}
        counts = {"typed": 0, "receipts": 0, "recurring": 0}

        # Rent and internet in the apartment, on the first of each month inside the window (monthly, recurring).
        first_day = (today - timedelta(days=DAYS_BACK)).date()
        month_starts = [date(y, m, 1) for y, m in sorted({(d.year, d.month) for d in
                        (first_day + timedelta(days=i) for i in range(DAYS_BACK + 1))})]
        month_starts = [d for d in month_starts if first_day <= d <= today.date()]
        for index, due in enumerate(month_starts):
            when = datetime.combine(due, time(9, 0), tzinfo=timezone.utc)
            latest = index == len(month_starts) - 1
            four = [uid[k] for k in ("alice", "bob", "carol", "john", "emma")]  # the five apartment members
            add_receipt_expense(db, rng, group_id=apartment.id, payer_id=uid["alice"], participants=four, when=when,
                                store=("Maple Property Management", "2200 Grand Blvd, Kansas City, MO", "rent", "0.0", None, []),
                                lines=[("Monthly rent, Apt 4B", 1, Decimal("1850.00"))], mode="percent",
                                percent=rent_percent, label="Rent", recurring=latest)
            internet_when = when.replace(day=5)
            if internet_when <= today:
                add_receipt_expense(db, rng, group_id=apartment.id, payer_id=uid["bob"], participants=four,
                                    when=internet_when, mode="even", label="Internet", recurring=latest,
                                    store=("Spectrum", "Online", "utilities", "0.0", None, []),
                                    lines=[("Internet 500 Mbps", 1, Decimal("65.00"))])
            counts["receipts"] += 2 if internet_when <= today else 1
            counts["recurring"] += 2 if latest else 0

        for key, (group, member_ids, event_id) in groups.items():
            typed, receipts = plan[key]
            offsets = [rng.randint(MIN_OLD, DAYS_BACK) for _ in range(3)]  # a few old ones for sure
            offsets += [rng.randint(0, DAYS_BACK) for _ in range(typed + receipts - 3)]
            kinds = ["typed"] * typed + ["receipt"] * receipts
            rng.shuffle(kinds)
            for turn, (kind, days_ago) in enumerate(zip(kinds, sorted(offsets, reverse=True))):
                when = stamp(rng, days_ago, today)
                payer = member_ids[turn % len(member_ids)]  # everyone takes turns paying, so every person has plenty of expenses
                participants = pick_participants(rng, member_ids, payer)
                use_event = event_id if key != "apartment" and rng.random() < 0.4 else None
                if use_event:  # event expenses are between the event's people
                    event_people = [uid[k] for k in (("bob", "carol", "lisa", "emma") if key == "lake" else ("dave", "alice", "bob", "john", "emma"))]
                    payer = event_people[turn % len(event_people)]
                    participants = sorted(set(rng.sample(event_people, rng.randint(2, len(event_people)))) | {payer})
                if kind == "typed":  # a bill or one-off cost: its own receipt, items split even/percentage/custom
                    bill_name, bill_store, bill_items = rng.choice(BILLS[key])
                    add_receipt_expense(db, rng, group_id=group.id, payer_id=payer, participants=participants,
                                        when=when, store=bill_store, event_id=use_event, item_range=bill_items,
                                        mode="typed", label=bill_name)
                    counts["typed"] += 1
                else:
                    add_receipt_expense(db, rng, group_id=group.id, payer_id=payer, participants=participants,
                                        when=when, store=pick_store(rng, store_weights.get(key)), event_id=use_event)
                    counts["receipts"] += 1

        # Monthly budgets with goals, this month and last: every group gets its own, and EVERY person gets a personal one
        # (each with a few categories). Group goals are set by the group's admin, personal ones by their owner.
        group_goals = {
            apartment.id: (("groceries", 450), ("food", 250), ("utilities", 300), ("entertainment", 120), ("rent", 1900)),
            lake.id: (("food", 300), ("transport", 150), ("entertainment", 250), ("household", 120)),
            capstone.id: (("food", 200), ("household", 100), ("other", 150), ("transport", 80)),
        }
        group_admin = {apartment.id: uid["alice"], lake.id: uid["bob"], capstone.id: uid["dave"]}
        personal_goals = {
            "alice": (("groceries", 200), ("food", 150), ("transport", 80), ("entertainment", 100)),
            "bob": (("food", 220), ("groceries", 180), ("entertainment", 90)),
            "carol": (("groceries", 160), ("food", 120), ("household", 70)),
            "dave": (("food", 200), ("transport", 120), ("other", 100)),
            "john": (("food", 140), ("groceries", 150), ("entertainment", 80)),
            "lisa": (("food", 130), ("household", 90), ("transport", 60)),
            "emma": (("groceries", 170), ("food", 160), ("entertainment", 110)),
        }
        budget_rows = [({"group_id": gid}, group_admin[gid], goals) for gid, goals in group_goals.items()]
        budget_rows += [({"user_id": uid[key]}, uid[key], goals) for key, goals in personal_goals.items()]
        # A few goals are "for each person" (per_person): the group's goal applies to every member separately.
        each_person = {apartment.id: ("food", 120), lake.id: ("entertainment", 80), capstone.id: ("household", 40)}
        for offset in (1, 0):
            year, month = divmod(today.year * 12 + today.month - 1 - offset, 12)
            period, start = f"{year:04d}-{month + 1:02d}", date(year, month + 1, 1)
            for owner, actor, goals in budget_rows:
                budget = Budget(period=period, created_by=actor, **owner)
                db.add(budget)
                db.flush()
                for category, limit in goals:
                    db.add(BudgetItem(budget_id=budget.id, category=category, per_person=False,
                                      limit_amount=Decimal(limit), effective_on=start, changed_by=actor))
                if "group_id" in owner and owner["group_id"] in each_person:
                    category, limit = each_person[owner["group_id"]]
                    # the same category as a shared goal would clash, so the per-person goal uses its own category name
                    db.add(BudgetItem(budget_id=budget.id, category=f"{category} each", per_person=True,
                                      limit_amount=Decimal(limit), effective_on=start, changed_by=actor))
        db.flush()

        # Payments already recorded between people, so Balances and its Settlement history have something in them.
        # Each pair with an open debt may get one or two random payments, between 15% and 90% of what was owed (the rest
        # stays open). Some were recorded by the person who paid ("Received (manual)"), some by the person who got the
        # money ("marked your payment as received"), spread over the last weeks.
        from models import Balance, Settlement  # local import: only the seed needs them
        settled = 0
        paid_up_person = uid["emma"]  # the ONE person who is fully paid up: everything Emma owed has been paid back
        for balance in db.query(Balance).filter(Balance.debt > 0).order_by(Balance.group_id, Balance.user_1_id, Balance.user_2_id).all():
            payer = balance.indebted_party
            if payer is None:
                continue
            recipient = balance.user_2_id if payer == balance.user_1_id else balance.user_1_id
            owed = balance.debt
            if payer == paid_up_person:
                parts = [owed]  # one payment that clears it
            elif owed < Decimal("5.00"):
                continue  # too small to bother recording
            else:
                # 2 or 3 part payments (10% to 40% each) that leave at least a quarter of the debt still owed
                parts = [money(owed * Decimal(rng.randint(10, 40)) / 100) for _ in range(rng.randint(2, 3))]
                while sum(parts) > owed * Decimal("0.75"):
                    parts.pop()
                if not parts:
                    continue
            for amount in parts:
                when = stamp(rng, rng.randint(0, 25), today)
                balance.debt -= amount
                if balance.debt <= 0:
                    balance.indebted_party = None  # the table requires no debtor once nothing is owed
                db.add(Settlement(group_id=balance.group_id, paid_by=payer, recipient=recipient, amount=amount,
                                  recorded_by=rng.choice([payer, recipient]), settlement_time=when.replace(tzinfo=None)))
                db.flush()
                recorded = db.query(Settlement).order_by(Settlement.id.desc()).first()
                record_activity(db, event_type="settlement_recorded", actor_id=recorded.recorded_by, group_id=balance.group_id,
                                involved_ids={payer, recipient}, resource_id=recorded.id, title="Payment", amount=amount)
                settled += 1
        db.flush()
        print(f"Recorded {settled} payments between people (they show in Balances > Settlement history).")

        print("Development seed completed.")
        print(f"Created {len(USERS)} users, 3 groups, 2 events, {counts['typed'] + counts['receipts']} expenses, "
              f"EVERY one with a confirmed receipt and mini receipt ({counts['recurring']} recurring), {2 * len(budget_rows)} budgets.")
        print("Logins: alice@example.com / AlicePassword123!, bob@..., carol@..., dave@..., "
              "john@example.com / JohnPassword123!, lisa@example.com / LisaPassword123!, emma@example.com / EmmaPassword123!")
        print("No login sessions were created.")


def refresh_database():
    # Empties every app table (keeps the migration version), so the seed starts clean with today's dates.
    with engine.begin() as conn:
        tables = conn.execute(text(
            "SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND tablename <> 'alembic_version'"
        )).scalars().all()
        if tables:
            names = ", ".join(f'"{t}"' for t in tables)
            conn.execute(text(f"TRUNCATE TABLE {names} RESTART IDENTITY CASCADE"))
    print(f"Cleared {len(tables)} tables in {database_name}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed demo data for the Monthly Report.")
    parser.add_argument("--refresh", action="store_true",
                        help="wipe the app tables first, then reseed with fresh dates")
    args = parser.parse_args()
    if args.refresh:
        refresh_database()
    seed_database()
