import json
from datetime import datetime

class EventPublisher:
    def __init__(self, js):
        self.js = js
    
    async def publish_user_created(self, user_id: str, email: str):
        event = {
            "event_type": "user.created",
            "user_id": user_id,
            "email": email,
            "timestamp": datetime.utcnow().isoformat()
        }
        # JetStream persistence: survives restarts
        await self.js.publish(
            subject="events.user.created",
            payload=json.dumps(event).encode()
        )
        print(f"📤 Published event for {email}")