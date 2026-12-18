# tests/test_config.py
def test_proxim_config_values():
    from app.config import settings
    assert "Proxim places your business" in settings.PROXIM_VALUE_PROP
    assert "Lagos" in settings.TARGET_CITIES
    assert settings.SEND_DELAY_SECONDS == 300
    assert hasattr(settings, "HUBSPOT_PRIVATE_APP_TOKEN")
    assert hasattr(settings, "TWILIO_ACCOUNT_SID")
    assert hasattr(settings, "GOOGLE_MAPS_API_KEY")