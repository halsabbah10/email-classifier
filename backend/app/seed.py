import argparse, pandas as pd
from sqlalchemy.orm import Session
from .db import SessionLocal
from .models import Email, Classification
from . import classify as clf

def seed(data_path: str):
    df = pd.read_csv(data_path)
    db: Session = SessionLocal()
    try:
        for _, row in df.iterrows():
            email = Email(
                sender=row.get("sender"),
                subject=row["subject"],
                body=row["body"],
                received_at=None,
            )
            db.add(email)
            db.commit()
            db.refresh(email)
            text_block = f"{email.subject}\n{email.body}"
            label, conf = clf.classify_text(text_block)
            db.add(Classification(email_id=email.id, label=label, confidence=conf, method="ml"))
            db.commit()
    finally:
        db.close()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    args = ap.parse_args()
    seed(args.data)