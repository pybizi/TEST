"""Celery tasks for orders."""

import logging
import time

from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="process_order")
def process_order(order_id: str) -> None:
    """Process order asynchronously."""
    time.sleep(2)
    logger.info("Order processed: %s", order_id)
