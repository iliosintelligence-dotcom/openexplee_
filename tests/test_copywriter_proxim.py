# tests/test_copywriter_proxim.py
from unittest.mock import patch
from app.engine.discovery import Lead
from app.engine.copywriter import write_proxim_email, write_proxim_whatsapp

async def test_write_proxim_email_generates_personalized_content():
    lead = Lead(
        company="FitLife Gym",
        city="Lagos",
        category="gym",
        website="https://fitlife.ng",
        phone="+2348012345678",
        address="Victoria Island, Lagos",
        source="maps"
    )

    with patch("app.engine.copywriter.call_llm") as mock_llm:
        mock_llm.return_value = "Hi there, saw FitLife Gym on Lagos Island. Proxim can help with ads in apps. Open to a 10-min call this week?"

        email = await write_proxim_email(lead)

        assert email["subject"] is not None
        assert "FitLife Gym" in email["body"]
        assert "Lagos" in email["body"]
        assert "Proxim" in email["body"]
        assert "call" in email["body"].lower()

async def test_write_proxim_whatsapp_short_and_friendly():
    lead = Lead(
        company="FitLife Gym",
        city="Lagos",
        category="gym",
        website="https://fitlife.ng",
        phone="+2348012345678",
        address="Victoria Island, Lagos",
        source="maps"
    )

    with patch("app.engine.copywriter.call_llm") as mock_llm:
        mock_llm.return_value = "Hi! Proxim puts ads in apps your members use. Open to a quick chat?"

        msg = await write_proxim_whatsapp(lead)

        assert len(msg) <= 160
        assert "Proxim" in msg
        assert "?" in msg