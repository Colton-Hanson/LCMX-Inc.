"""Run daily from the backend directory: python -m scripts.process_recurring_expenses."""
import json
from app.db.session import SessionLocal
from app.services.recurring_expenses import process_due_expenses

if __name__ == "__main__":
    with SessionLocal() as db:
        print(json.dumps(process_due_expenses(db)))
