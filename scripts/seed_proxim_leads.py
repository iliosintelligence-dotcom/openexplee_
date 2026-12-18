#!/usr/bin/env python3
"""Seed Nigerian SME leads via Maps API and launch test campaign."""
import asyncio
import os
import sys

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.engine.discovery import discover_nigerian_smes_via_maps
from app.engine.hubspot import HubSpotSync
from app.api.campaigns import create_campaign

async def main():
    # Check for required environment variables
    maps_api_key = os.getenv("GOOGLE_MAPS_API_KEY")
    if not maps_api_key:
        print("ERROR: GOOGLE_MAPS_API_KEY not set in environment")
        print("Please set it in .env or Railway environment variables")
        return

    hubspot_token = os.getenv("HUBSPOT_PRIVATE_APP_TOKEN")
    if not hubspot_token:
        print("WARNING: HUBSPOT_PRIVATE_APP_TOKEN not set - HubSpot sync will be skipped")

    print("=" * 60)
    print("Proxim Outreach - Seed Nigerian SME Leads")
    print("=" * 60)

    # 1. Discover leads
    print("\n1. Discovering Nigerian SME leads via Google Maps...")
    leads = await discover_nigerian_smes_via_maps(
        maps_api_key,
        cities=["Lagos", "Abuja"],
        categories=["gym", "restaurant"]
    )
    print(f"   Discovered {len(leads)} leads")

    if not leads:
        print("   No leads found. Check API key and categories.")
        return

    # Show first few leads
    for i, lead in enumerate(leads[:3]):
        print(f"   {i+1}. {lead.company} - {lead.city} - {lead.category} - {lead.website}")

    # 2. Sync to HubSpot
    if hubspot_token:
        print("\n2. Syncing leads to HubSpot...")
        hubspot = HubSpotSync()
        for lead in leads[:10]:  # Test with 10
            try:
                contact_id = hubspot.upsert_contact(lead)
                print(f"   Synced {lead.company} → {contact_id}")
            except Exception as e:
                print(f"   Failed to sync {lead.company}: {e}")
    else:
        print("\n2. Skipping HubSpot sync (no token configured)")

    # 3. Create test campaign
    print("\n3. Creating test campaign...")
    try:
        campaign = await create_campaign(
            name="Lagos Gyms & Restaurants Test",
            steps=[
                {"type": "email", "template": "proxim_email"},
                {"type": "wait", "wait_seconds": 86400},  # 1 day
                {"type": "whatsapp", "template": "proxim_whatsapp"},
            ],
            leads=leads[:5]
        )
        print(f"   Created campaign: {campaign.id}")
    except Exception as e:
        print(f"   Failed to create campaign: {e}")
        print("   Note: create_campaign API may need to be implemented")

    print("\n" + "=" * 60)
    print("Seed script completed!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Deploy to Railway (see DEPLOYMENT.md)")
    print("2. Set environment variables in Railway dashboard")
    print("3. Run this script again after deployment to seed leads")
    print("4. Launch campaigns from the Proxim Outreach dashboard")

if __name__ == "__main__":
    asyncio.run(main())