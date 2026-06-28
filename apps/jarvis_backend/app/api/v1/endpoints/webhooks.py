"""
Webhook receiver endpoint.

POST /api/v1/webhooks/n8n  — Receives events dispatched by n8n flows.

Authentication: HMAC-SHA256 signature in the X-Jarvis-Signature header.
The signature is computed over the raw request body using the WEBHOOK_SECRET.
"""

import hashlib
import hmac

# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Header, HTTPException, Request, status
from datetime import datetime

from app.core.config import settings
from app.core.logger import get_logger
from app.schemas.webhook import WebhookPayload, WebhookResponse
from app.services.webhook_service import process_webhook_event

logger = get_logger(__name__)

router = APIRouter(tags=["Webhooks"])


async def _validate_signature(request: Request, signature_header: str) -> None:
    """
    Validate the HMAC-SHA256 signature of the incoming request.
    Raises HTTP 401 if the signature is invalid or missing.
    """
    raw_body = await request.body()
    expected = hmac.new(
        settings.WEBHOOK_SECRET.encode("utf-8"),
        raw_body,
        hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(expected, signature_header):
        logger.warning(
            "Invalid webhook signature from %s",
            request.client.host if request.client else "unknown",
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing webhook signature.",
        )


@router.post(
    "/n8n",
    response_model=WebhookResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="n8n event receiver",
    description=(
        "Receives automation events dispatched by n8n flows. "
        "Requires a valid HMAC-SHA256 signature in the `X-Jarvis-Signature` header."
    ),
)
async def receive_n8n_webhook(
    request: Request,
    payload: WebhookPayload,
    x_jarvis_signature: str = Header(
        ...,
        description="HMAC-SHA256(WEBHOOK_SECRET, raw_body) as hex string.",
    ),
) -> WebhookResponse:
    await _validate_signature(request, x_jarvis_signature)

    logger.info(
        "Webhook accepted | event='%s' | source='%s'",
        payload.event,
        payload.source,
    )

    await process_webhook_event(payload)

    return WebhookResponse(
        status="accepted",
        event=payload.event,
        message=f"Event '{payload.event}' queued for processing.",
        received_at=datetime.utcnow(),
    )
