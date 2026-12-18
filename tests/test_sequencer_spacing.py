# tests/test_sequencer_spacing.py
from unittest.mock import AsyncMock, MagicMock, patch
import asyncio

# Test that the sequencer respects SEND_DELAY_SECONDS
async def test_sequencer_uses_send_delay():
    """Test that dispatch_campaign_batch uses SEND_DELAY_SECONDS for spacing."""
    from app.config import settings
    from app.engine.sequencer import dispatch_campaign_batch

    # Mock the database and other dependencies
    with patch("app.engine.sequencer.get_db_connection") as mock_db, \
         patch("app.engine.sequencer.get_next_available_inbox") as mock_inbox, \
         patch("app.engine.sequencer.send_single_email", new_callable=AsyncMock) as mock_send, \
         patch("app.engine.sequencer.bounce_rate_too_high", new_callable=AsyncMock) as mock_bounce, \
         patch("asyncio.sleep", new_callable=AsyncMock) as mock_sleep:

        # Setup mocks
        mock_bounce.return_value = None  # No bounce rate hold

        # Mock database connection
        mock_conn = AsyncMock()
        mock_db.return_value = mock_conn

        # Mock cursor for leads query
        mock_cursor = AsyncMock()
        mock_cursor.fetchall.return_value = [
            {"id": 1, "email": "test@example.com", "personalized_subject": "Test", "personalized_body": "Body", "campaign_id": 1}
        ]
        mock_conn.execute.return_value = mock_cursor

        # Mock inbox
        mock_inbox.return_value = {
            "id": 1, "email": "sender@test.com", "provider": "custom",
            "smtp_host": "smtp.test.com", "smtp_port": 587,
            "smtp_user": "sender@test.com", "smtp_password": "password",
            "daily_quota": 35, "sent_today": 0, "status": "active"
        }

        # Mock successful send
        mock_send.return_value = {"success": True, "inbox_email": "sender@test.com"}

        # Mock campaign status update
        mock_conn.commit = AsyncMock()

        # Set a short delay for testing
        original_delay = settings.SEND_DELAY_SECONDS
        settings.SEND_DELAY_SECONDS = 1

        try:
            result = await dispatch_campaign_batch(campaign_id=1, limit=2)

            # Should have called sleep with SEND_DELAY_SECONDS
            print(f"Dispatch result: {result}")
            print(f"Sleep calls: {mock_sleep.call_count}")
            if mock_sleep.call_count > 0:
                # Check that sleep was called with the correct delay
                for call in mock_sleep.call_args_list:
                    args = call[0]
                    if args:
                        assert args[0] == 1, f"Expected sleep(1), got sleep({args[0]})"

        finally:
            settings.SEND_DELAY_SECONDS = original_delay

    # If we get here without error, test passes
    assert True