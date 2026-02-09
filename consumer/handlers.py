"""Event handlers for consumer."""

import json
import logging

from app.tasks.order_tasks import process_order

logger = logging.getLogger(__name__)


async def handle_new_order(message_body: bytes) -> None:
    """Handle new_order events from RabbitMQ."""
    payload = json.loads(message_body.decode("utf-8"))
    order_id = payload.get("order_id")
    if not order_id:
        logger.warning("Received event without order_id")
        return
    process_order.delay(order_id)
