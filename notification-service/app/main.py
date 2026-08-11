import asyncio
import nats
import os
import json

from dotenv import load_dotenv

from .consumer import EventConsumer


load_dotenv()


async def main():

    nc = await nats.connect(
        os.getenv(
            "NATS_URL",
            "nats://localhost:4222"
        )
    )

    js = nc.jetstream()

    # Ensure stream exists
    try:
        await js.add_stream(
            name="EVENTS",
            subjects=["events.user.*"],
            storage="file"
        )
    except Exception:
        pass

    consumer = EventConsumer(nc, js)

    # --------------------------------------------------
    # Notification status endpoint through NATS
    # --------------------------------------------------

    async def notification_status_handler(msg):

        response = {
            "service": "notification-service",
            "connected": consumer.connected,
            "subject": "events.user.created",
            "last_event": consumer.last_event,
            "last_email": consumer.last_email,
            "status": consumer.last_status
        }

        await msg.respond(
            json.dumps(response).encode()
        )

    await nc.subscribe(
        "notification.status",
        cb=notification_status_handler
    )

    print("✅ Notification status listener ready")

    # Run the event consumer
    await consumer.start_consuming()


if __name__ == "__main__":

    print("🚀 Starting Notification Service...")

    asyncio.run(main())