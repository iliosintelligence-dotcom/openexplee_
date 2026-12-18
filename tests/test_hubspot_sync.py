# tests/test_hubspot_sync.py
from unittest.mock import MagicMock, patch
from app.engine.discovery import Lead
from app.engine.hubspot import HubSpotSync

def test_hubspot_upsert_contact_creates_with_proxim_props():
    lead = Lead(
        company="FitLife Gym",
        first_name="Ade",
        last_name="Bello",
        email="ade@fitlife.ng",
        phone="+2348012345678",
        city="Lagos",
        category="gym",
        website="https://fitlife.ng",
        source="maps",
        address="Victoria Island, Lagos"
    )

    with patch("hubspot.Client.create") as mock_create:
        mock_client = MagicMock()
        mock_create.return_value = mock_client

        mock_contact = MagicMock()
        mock_contact.id = "contact_123"
        mock_client.crm.contacts.basic_api.create.return_value = mock_contact
        mock_client.crm.contacts.search_api.do_search.return_value = MagicMock(results=[])

        sync = HubSpotSync(token="test_token")
        contact_id = sync.upsert_contact(lead)

        assert contact_id == "contact_123"
        # Verify custom properties passed
        call_args = mock_client.crm.contacts.basic_api.create.call_args
        # create is called with positional argument: create(ContactInput(properties=...))
        contact_input = call_args[0][0]  # First positional argument
        props = contact_input.properties
        assert props["proxim_city"] == "Lagos"
        assert props["proxim_category"] == "gym"
        assert props["proxim_source"] == "maps"
        assert props["proxim_website"] == "https://fitlife.ng"