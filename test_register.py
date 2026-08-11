import asyncio
import json
import nats


async def main():
    nc = await nats.connect(
        "nats://microservice:MicroService2026@localhost:4222"
    )

    payload = {
        "email": "finaltest@example.com",
        "password": "TestPassword123"
    }

    response = await nc.request(
        "user.register",
        json.dumps(payload).encode(),
        timeout=5
    )

    print("Response from User Service:")
    print(response.data.decode())

    await nc.close()


asyncio.run(main())