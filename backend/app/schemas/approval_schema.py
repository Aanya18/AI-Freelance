from pydantic import BaseModel
from typing import Optional

class OutreachApproveRequest(BaseModel):
    subject: Optional[str] = None
    body: Optional[str] = None
