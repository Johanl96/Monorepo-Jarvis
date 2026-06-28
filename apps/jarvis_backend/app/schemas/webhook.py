from pydantic import BaseModel
from typing import Dict, Any

class WebhookPayload(BaseModel):
    event: str
    data: Dict[str, Any]

class WebhookResponse(BaseModel):
    status: str
    message: str