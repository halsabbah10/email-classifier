from contextlib import asynccontextmanager
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text, select, func, desc, literal_column
from sqlalchemy.orm import Session, aliased

from .db import engine, get_db
from .middleware import TimingMiddleware
from . import models
from .models import Email, Classification
from .schemas import (
    EmailIn, OverrideIn, ClassifyIn,
    EmailOut, ClassificationOut, PaginatedEmails, EmailListItem, EmailDetail,
)
from . import classify as clf

@asynccontextmanager
async def lifespan(app: FastAPI):
    models.Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title="Email Classifier API", version="1.0.0", lifespan=lifespan)

# CORS for the React dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in (",").join([ "http://localhost:5173", "http://127.0.0.1:5173" ]).split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(TimingMiddleware)

@app.get("/health")
def health(): return {"status": "ok"}

@app.get("/db-health")
def db_health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"db": "ok"}

# ----- Create (ingest) -----
@app.post("/ingest", response_model=EmailOut)
def ingest(payload: EmailIn, db: Session = Depends(get_db)):
    email = Email(
        sender=payload.sender,
        subject=payload.subject,
        body=payload.body,
        received_at=payload.received_at,
    )
    db.add(email)
    db.commit()
    db.refresh(email)

    # classify deterministically (subject + body)
    text_block = (payload.subject or "") + "\n" + (payload.body or "")
    try:
        label, confidence = clf.classify_text(text_block)
        db.add(Classification(email_id=email.id, label=label, confidence=confidence, method="ml"))
        db.commit()
    except Exception as e:
        # ML artifacts missing or error; leave email stored; no classification
        print(f"[WARN] classification failed for email {email.id}: {e}")

    return email

# ----- List with latest classification -----
@app.get("/emails", response_model=PaginatedEmails)
def list_emails(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    total = db.scalar(select(func.count(Email.id))) or 0

    latest_sub = (
        select(
            Classification.email_id.label("email_id"),
            func.max(Classification.id).label("max_id"),
        )
        .group_by(Classification.email_id)
        .subquery()
    )
    c_alias = aliased(Classification)
    stmt = (
        select(
            Email,
            c_alias.label.label("latest_label"),
            c_alias.confidence.label("latest_confidence"),
        )
        .select_from(Email)
        .join(latest_sub, latest_sub.c.email_id == Email.id, isouter=True)
        .join(c_alias, c_alias.id == latest_sub.c.max_id, isouter=True)
        .order_by(desc(Email.id))
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    rows = db.execute(stmt).all()
    items = []
    for (email, latest_label, latest_conf) in rows:
        items.append(EmailListItem(
            id=email.id,
            sender=email.sender,
            subject=email.subject,
            received_at=email.received_at,
            created_at=email.created_at,
            latest_label=latest_label,
            latest_confidence=latest_conf,
        ))

    return PaginatedEmails(total=total, page=page, page_size=page_size, items=items)

# ----- Detail + history -----
@app.get("/emails/{email_id}", response_model=EmailDetail)
def get_email(email_id: int, db: Session = Depends(get_db)):
    email = db.get(Email, email_id)
    if not email:
        raise HTTPException(status_code=404, detail="email not found")
    hist = (
        select(Classification)
        .where(Classification.email_id == email_id)
        .order_by(Classification.id.asc())
    )
    history = db.execute(hist).scalars().all()
    return EmailDetail(email=email, classifications=history)

# ----- Manual override -----
@app.post("/emails/{email_id}/override", response_model=ClassificationOut)
def override(email_id: int, payload: OverrideIn, db: Session = Depends(get_db)):
    if payload.label not in ("Billing Issue","Technical Support","Feedback","Other"):
        raise HTTPException(status_code=400, detail="invalid label")
    if not db.get(Email, email_id):
        raise HTTPException(status_code=404, detail="email not found")
    c = Classification(email_id=email_id, label=payload.label, confidence=None, method="manual")
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

# ----- Ad-hoc classify -----
@app.post("/classify")
def classify(payload: ClassifyIn):
    label, confidence = clf.classify_text(payload.text)
    return {"label": label, "confidence": confidence}