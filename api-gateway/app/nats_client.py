import json
import nats
import os
from dotenv import load_dotenv

load_dotenv()


class NATSClient:

    def __init__(self):
        self.nc = None

    async def connect(self):
        if self.nc is None or self.nc.is_closed:
            self.nc = await nats.connect(
                os.getenv("NATS_URL", "nats://localhost:4222")
            )

        return self.nc

    async def request(
        self,
        subject: str,
        payload: dict,
        timeout: int = 5
    ):
        if self.nc is None or self.nc.is_closed:
            await self.connect()

        data = json.dumps(payload).encode()

        resp = await self.nc.request(
            subject,
            data,
            timeout=timeout
        )

        return json.loads(resp.data.decode())

    async def close(self):
        if self.nc and not self.nc.is_closed:
            await self.nc.close()


# Create the shared NATS client
nats_client = NATSClient()