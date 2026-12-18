# tests/test_whatsapp_engine.py
from unittest.mock import MagicMock, patch
from app.engine.whatsapp import WhatsAppEngine

def test_whatsapp_engine_send_returns_sid():
    with patch("app.engine.whatsapp.Client") as mock_client:
        mock_msg = MagicMock()
        mock_msg.sid = "SMtest123"
        mock_client.return_value.messages.create.return_value = mock_msg

        engine = WhatsAppEngine(
            account_sid="ACtest",
            auth_token="token",
            from_number="whatsapp:+14155238886"
        )
        sid = engine.send("+2348012345678", "Test message")

        assert sid == "SMtest123"
        mock_client.return_value.messages.create.assert_called_once_with(
            from_="whatsapp:+14155238886",
            to="whatsapp:+2348012345678",
            body="Test message"
        )