from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

# ---- Requests ----
class EmailIn(BaseModel):
    sender: Optional[str] = Field(default=None, max_length=255)
    subject: str = Field(min_length=1)
    body: str = Field(min_length=1)
    received_at: Optional[datetime] = None

class OverrideIn(BaseModel):
    label: str  # must be one of the 4 labels

class ClassifyIn(BaseModel):
    text: str

# ---- Responses ----
class EmailOut(BaseModel):
    id: int
    sender: Optional[str]
    subject: str
    body: str
    received_at: Optional[datetime]
    created_at: datetime
    class Config: from_attributes = True

class ClassificationOut(BaseModel):
    id: int
    email_id: int
    label: str
    confidence: Optional[float]
    method: str
    created_at: datetime
    class Config: from_attributes = True

class EmailListItem(BaseModel):
    id: int
    sender: Optional[str]
    subject: str
    received_at: Optional[datetime]
    created_at: datetime
    latest_label: Optional[str] = None
    latest_confidence: Optional[float] = None

class PaginatedEmails(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[EmailListItem]

class EmailDetail(BaseModel):
    email: EmailOut
    classifications: List[ClassificationOut]
