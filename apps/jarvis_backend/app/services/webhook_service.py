"""
Webhook Service — business logic layer for processing inbound events.

This service is the single point where event routing decisions are made.
New event handlers should be registered in the _HANDLERS dispatch table.
"""

from typing import Any, Callable, Coroutine, Dict

from app.core.logger import get_logger
from app.schemas.webhook import WebhookPayload

logger = get_logger(__name__)

# Type alias for event handler coroutines
EventHandler = Callable[[WebhookPayload], Coroutine[Any, Any, None]]

# ---------------------------------------------------------------------------
# Event Handlers
# ---------------------------------------------------------------------------

async def _handle_task_created(payload: WebhookPayload) -> None:
    """Handle 'task.created' events from n8n."""
    logger.info("[task.created] Received task payload: %s", payload.data)
    # TODO(phase-2): Persist to PostgreSQL and trigger memory indexing.


async def _handle_message_received(payload: WebhookPayload) -> None:
    """Handle 'message.received' events (Telegram / WhatsApp via n8n)."""
    logger.info(
        "[message.received] Source: %s | Data: %s",
        payload.source,
        payload.data,
    )
    # TODO(phase-2): Route to LLM pipeline and respond via n8n callback.


async def _handle_system_alert(payload: WebhookPayload) -> None:
    """Handle 'system.alert' events from infrastructure monitoring."""
    logger.warning("[system.alert] Infrastructure alert received: %s", payload.data)
    # TODO(phase-3): Trigger notification dispatch (Telegram/email).


async def _handle_unknown(payload: WebhookPayload) -> None:
    """Fallback handler for unregistered event types."""
    logger.warning(
        "Unregistered event type received: '%s' from source '%s'",
        payload.event,
        payload.source,
    )


# ---------------------------------------------------------------------------
# Dispatch Table
# ---------------------------------------------------------------------------

_HANDLERS: Dict[str, EventHandler] = {
    "task.created": _handle_task_created,
    "message.received": _handle_message_received,
    "system.alert": _handle_system_alert,
}


# ---------------------------------------------------------------------------
# Public Interface
# ---------------------------------------------------------------------------

async def process_webhook_event(payload: WebhookPayload) -> None:
    """
    Route an inbound webhook event to its registered handler.
    Unknown events are logged and gracefully ignored.
    """
    handler = _HANDLERS.get(payload.event, _handle_unknown)
    await handler(payload)
