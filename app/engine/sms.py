from twilio.rest import Client
from app.config import settings as config

class SMSEngine:
    def __init__(
        self,
        account_sid: str = None,
        auth_token: str = None,
        from_number: str = None
    ):
        self.client = Client(
            account_sid or config.TWILIO_ACCOUNT_SID,
            auth_token or config.TWILIO_AUTH_TOKEN
        )
        self.from_number = from_number or config.TWILIO_SMS_FROM

    def send(self, to: str, body: str) -> str:
        message = self.client.messages.create(
            from_=self.from_number,
            to=to,
            body=body
        )
        return message.sid

    async def send_async(self, to: str, body: str) -> str:
        import asyncio
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.send, to, body)