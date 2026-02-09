"""RabbitMQ publisher helpers."""

import json

import aio_pika

from app.core.config import get_settings

settings = get_settings()


async def publish_new_order(order_id: str, user_id: int) -> None:
    """Publish a new_order event to RabbitMQ."""
    connection = await aio_pika.connect_robust(settings.rabbitmq_url)
    async with connection:
        channel = await connection.channel()
        exchange = await channel.declare_exchange("orders", aio_pika.ExchangeType.TOPIC)
        payload = {"order_id": order_id, "user_id": user_id}
        message = aio_pika.Message(body=json.dumps(payload).encode("utf-8"))
        await exchange.publish(message, routing_key="new_order")
