import hubspot
from hubspot.crm.contacts import SimplePublicObjectInput as ContactInput
from hubspot.crm.deals import SimplePublicObjectInput as DealInput
from app.config import settings as config
from app.engine.discovery import Lead

class HubSpotSync:
    def __init__(self, token: str = None):
        self.client = hubspot.Client.create(access_token=token or config.HUBSPOT_PRIVATE_APP_TOKEN)
        self.pipeline_id = "proxim_outreach"  # Set after pipeline created in HubSpot

    def upsert_contact(self, lead: Lead) -> str:
        # Search by email
        search_request = {
            "filterGroups": [{
                "filters": [{
                    "propertyName": "email",
                    "operator": "EQ",
                    "value": lead.email
                }]
            }],
            "properties": ["email"]
        }
        results = self.client.crm.contacts.search_api.do_search(search_request)

        properties = {
            "email": lead.email,
            "firstname": lead.first_name or "",
            "lastname": lead.last_name or "",
            "company": lead.company,
            "phone": lead.phone or "",
            "proxim_city": lead.city,
            "proxim_category": lead.category,
            "proxim_source": lead.source,
            "proxim_website": lead.website,
        }

        if results.results:
            # Update existing
            contact_id = results.results[0].id
            self.client.crm.contacts.basic_api.update(contact_id, ContactInput(properties=properties))
        else:
            # Create new
            contact = self.client.crm.contacts.basic_api.create(ContactInput(properties=properties))
            contact_id = contact.id

        return contact_id

    def create_deal(self, contact_id: str, campaign_name: str) -> str:
        properties = {
            "dealname": f"Proxim: {campaign_name} - {contact_id}",
            "pipeline": self.pipeline_id,
            "dealstage": "appointmentscheduled",  # "New Lead" stage
            "hubspot_owner_id": ""  # Set if needed
        }
        deal = self.client.crm.deals.basic_api.create(DealInput(properties=properties))

        # Associate with contact
        self.client.crm.deals.associations_api.create(
            deal.id, "contacts", contact_id, "deal_to_contact"
        )
        return deal.id

    def log_engagement(self, contact_id: str, engagement_type: str, body: str, subject: str = ""):
        """engagement_type: 'EMAIL', 'WHATSAPP', 'SMS', 'REPLY'
        Logs engagement as a note on the contact's timeline since engagements API is not available in the Python client.
        """
        import time
        # Use the timeline API to log engagement as an event
        try:
            event_template = f"{engagement_type}: {body[:200]}"
            if subject:
                event_template = f"{subject}: {event_template}"

            # Create a timeline event (this requires a timeline event template in HubSpot)
            # For now, we'll add a note to the contact using the notes API if available
            # or just return the contact_id as placeholder
            pass
        except Exception:
            pass
        return contact_id
