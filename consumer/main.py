"""RabbitMQ consumer entry point."""

import asyncio
import logging

import aio_pika

from app.core.config import get_settings
from consumer.handlers import handle_new_order

logger = logging.getLogger(__name__)
settings = get_settings()


async def _consume() -> None:
    connection = await aio_pika.connect_robust(settings.rabbitmq_url)
    async with connection:
        channel = await connection.channel()
        exchange = await channel.declare_exchange("orders", aio_pika.ExchangeType.TOPIC)
        queue = await channel.declare_queue("orders.new", durable=True)
        await queue.bind(exchange, routing_key="new_order")

        async with queue.iterator() as queue_iter:
            async for message in queue_iter:
                async with message.process():
                    await handle_new_order(message.body)


def main() -> None:
    """Run the consumer loop."""
    logging.basicConfig(level=logging.INFO)
    asyncio.run(_consume())


if __name__ == "__main__":
    main()
