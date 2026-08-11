import json


class EventConsumer:

    def __init__(self, nc, js):
        self.nc = nc
        self.js = js
        self.subscription = None

        # Notification service status
        self.connected = False
        self.last_event = None
        self.last_email = None
        self.last_status = "Waiting for events"

    async def start_consuming(self):

        # Create/bind a durable JetStream consumer
        self.subscription = await self.js.pull_subscribe(
            "events.user.created",
            durable="notification-service"
        )

        self.connected = True

        print("✅ Notification Service connected to NATS")
        print("✅ Listening for events.user.created")

        while True:
            try:
                messages = await self.subscription.fetch(
                    batch=1,
                    timeout=1
                )

                for msg in messages:

                    try:
                        data = json.loads(msg.data.decode())

                        print("📩 User event received:")
                        print(data)

                        email = data.get("email")

                        # Save latest event information
                        self.last_event = data.get(
                            "event_type",
                            "user.created"
                        )

                        self.last_email = email

                        self.last_status = "Processing notification"

                        print(
                            f"📧 Sending welcome notification "
                            f"to {email}"
                        )

                        # Simulate notification processing
                        if not email:
                            raise ValueError("Email is missing")

                        # Acknowledge only after successful processing
                        await msg.ack()

                        self.last_status = "Message acknowledged"

                        print("✅ Message acknowledged")

                    except Exception as e:

                        self.last_status = "Processing failed"

                        print(
                            f"❌ Error processing message: {e}"
                        )

                        # Do not ACK failed messages.
                        # JetStream can redeliver them.

            except TimeoutError:
                # No message available right now.
                continue