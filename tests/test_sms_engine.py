# tests/test_sms_engine.py
from unittest.mock import MagicMock, patch
from app.engine.sms import SMSEngine

def test_sms_engine_send_returns_sid():
    with patch("app.engine.sms.Client") as mock_client:
        mock_msg = MagicMock()
        mock_msg.sid = "SMtest456"
        mock_client.return_value.messages.create.return_value = mock_msg

        engine = SMSEngine(
            account_sid="ACtest",
            auth_token="token",
            from_number="+15551234567"
        )
        sid = engine.send("+2348012345678", "Test message")

        assert sid == "SMtest456"
        mock_client.return_value.messages.create.assert_called_once_with(
            from_="+15551234567",
            to="+2348012345678",
            body="Test message"
        )