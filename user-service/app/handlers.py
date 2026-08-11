import json
from .service import UserService
from .publisher import EventPublisher

class UserNatsHandler:
    def __init__(self, nc, js):
        self.nc = nc
        self.js = js
        self.user_service = UserService()
        self.publisher = EventPublisher(js)
    
    async def register_subscribers(self):
        await self.nc.subscribe("user.register", cb=self.handle_register)
        print("✅ User Service listening on 'user.register'")
    
    async def handle_register(self, msg):
        try:
            data = json.loads(msg.data.decode())
            email = data.get("email")
            password = data.get("password")
            
            if not email or not password:
                await msg.respond(json.dumps({"error": "Missing fields"}).encode())
                return
            
            # Business logic
            user = await self.user_service.register_user(email, password)
            
            # Publish async event (fire-and-forget)
            await self.publisher.publish_user_created(user.id, user.email)
            
            # Reply success
            response = {"id": user.id, "email": user.email}
            await msg.respond(json.dumps(response).encode())
            
        except ValueError as e:
            await msg.respond(json.dumps({"error": str(e)}).encode())
        except Exception as e:
            await msg.respond(json.dumps({"error": "Internal server error"}).encode())