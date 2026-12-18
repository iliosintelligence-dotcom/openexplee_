# tests/test_discovery_maps.py
from unittest.mock import patch, MagicMock
from app.engine.discovery import discover_nigerian_smes_via_maps, Lead

async def test_discover_nigerian_smes_via_maps_returns_leads():
    mock_places = [
        {"name": "FitLife Gym", "formatted_address": "Victoria Island, Lagos",
         "website": "https://fitlife.ng", "formatted_phone_number": "+2348012345678",
         "types": ["gym", "health"], "place_id": "ChIJtest123"}
    ]
    with patch("googlemaps.Client") as mock_client:
        mock_client.return_value.places_nearby.return_value = {"results": mock_places}
        mock_client.return_value.place.return_value = {"result": mock_places[0]}
        mock_client.return_value.geocode.return_value = [{"geometry": {"location": {"lat": 6.5244, "lng": 3.3792}}}]

        leads = await discover_nigerian_smes_via_maps("test_key", cities=["Lagos"], categories=["gym"])

        assert len(leads) >= 1
        lead = leads[0]
        assert isinstance(lead, Lead)
        assert lead.company == "FitLife Gym"
        assert lead.city == "Lagos"
        assert lead.category == "gym"
        assert lead.website == "https://fitlife.ng"
        assert lead.phone == "+2348012345678"