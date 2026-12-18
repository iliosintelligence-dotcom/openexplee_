# Proxim Outreach - Railway Deployment Guide

This guide walks you through deploying the Proxim Outreach fork to Railway.

## Prerequisites

1. **GitHub account** - Fork this repo to your GitHub
2. **Railway account** - Sign up at https://railway.app
3. **Google Cloud account** - For Google Maps Places API
4. **Twilio account** - For WhatsApp/SMS (optional - can use sandbox for testing)
5. **HubSpot account** - For CRM sync

## Step 1: Fork the Repository

1. Go to https://github.com/vikasvardhanv/openexplee
2. Click "Fork" and select your GitHub account
3. Clone your fork locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/openexplee.git proxim-outreach
   cd proxim-outreach
   ```

## Step 2: Set Up API Keys

### Google Maps Places API
1. Go to https://console.cloud.google.com
2. Create a new project or select existing
3. Enable "Places API" and "Geocoding API"
4. Create an API key (Credentials → Create Credentials → API Key)
5. Restrict the key to Places API and Geocoding API
6. Add billing if needed (free tier: $200/month credit)

### Twilio (Optional - for WhatsApp/SMS)
1. Sign up at https://www.twilio.com
2. Get Account SID and Auth Token from Console
3. For WhatsApp: Request Business Profile approval (takes days)
   - Use sandbox for testing: `whatsapp:+14155238886`
4. For SMS: Buy a phone number capable of sending to Nigeria
   - Or use Twilio's trial number

### HubSpot Private App
1. In HubSpot: Settings → Integrations → Private Apps
2. Create Private App:
   - Name: "Proxim Outreach"
   - Scopes:
     - `crm.objects.contacts.read` / `write`
     - `crm.objects.deals.read` / `write`
     - `crm.objects.engagements.read` / `write`
3. Copy the token

### Email (Gmail)
1. Use your personal Gmail: `ilios.proxim@gmail.com`
2. Generate App Password: Google Account → Security → App Passwords
3. Use the 16-char app password in `SENDER_PASSWORD`

## Step 3: Configure Environment Variables

Copy `.env.example` to `.env` and fill in:

```bash
# Core
HOST=0.0.0.0
PORT=8000
DATABASE_PATH=data/openexplee.db

# LLM (use existing config)
DEFAULT_LLM_PROVIDER=gemini
DEFAULT_LLM_MODEL=gemini-2.5-flash
GEMINI_API_KEY=your_gemini_key

# Proxim Outreach
HUBSPOT_PRIVATE_APP_TOKEN=pat-na1-xxxxx
TWILIO_ACCOUNT_SID=ACxxxxxx
TWILIO_AUTH_TOKEN=xxxxxx
TWILIO_WHATSAPP_FROM=whatsapp:+14155238886
TWILIO_SMS_FROM=+15551234567
GOOGLE_MAPS_API_KEY=AIzaSyxxxxxx
SENDER_EMAIL=ilios.proxim@gmail.com
SENDER_PASSWORD=your_app_password
SEND_DELAY_SECONDS=300
```

## Step 4: Deploy to Railway

### Option A: Via Railway Dashboard (Recommended)

1. Go to https://railway.app/dashboard
2. Click "New Project" → "Deploy from GitHub repo"
3. Select your forked repo
4. Railway will auto-detect Python and use `railway.toml`

### Add Services
1. In project dashboard, click "Add Service" → "Database" → "PostgreSQL"
2. Click "Add Service" → "Database" → "Redis"

### Set Environment Variables
In Railway project settings → Variables, add all variables from `.env`:
- `HUBSPOT_PRIVATE_APP_TOKEN`
- `TWILIO_ACCOUNT_SID`
- `TWILIO_AUTH_TOKEN`
- `TWILIO_WHATSAPP_FROM`
- `TWILIO_SMS_FROM`
- `GOOGLE_MAPS_API_KEY`
- `SENDER_EMAIL`
- `SENDER_PASSWORD`
- `SEND_DELAY_SECONDS`
- `DATABASE_URL` (auto-set by PostgreSQL service)
- `REDIS_URL` (auto-set by Redis service)

### Deploy
1. Push your changes:
   ```bash
   git add .
   git commit -m "Configure for Railway deployment"
   git push origin main
   ```
2. Railway will auto-deploy on push

3. Check deployment logs for any errors

## Step 5: Verify Deployment

1. Wait for deployment to complete (green checkmark)
2. Visit your Railway app URL (e.g., `https://proxim-outreach-production.up.railway.app`)
3. Test health endpoint:
   ```bash
   curl https://your-app.up.railway.app/health
   # Should return: {"ok": true, "app": "openexplee", "version": "1.0.0"}
   ```

## Step 6: Seed Leads & Launch Campaign

1. In Railway, open a shell: Project → Settings → Shell
3. Run the seed script:
   ```bash
   python scripts/seed_proxim_leads.py
   ```

4. Check HubSpot for new contacts with `proxim_*` custom properties
5. Go to your Railway app URL to access the Proxim Outreach dashboard
5. Create and launch your first campaign!

## Step 7: Set Up HubSpot Pipeline

Before running campaigns, create the pipeline in HubSpot:

1. Settings → Objects → Deals → Pipelines
2. Create pipeline: "Proxim Outreach"
3. Stages:
   - New Lead
   - Contacted
   - Replied
   - Meeting Booked
   - Closed Won
   - Closed Lost
4. Note the pipeline ID (e.g., `proxim_outreach`)
5. Update `HUBSPOT_PIPELINE_ID` in environment if different

## Step 8: Custom Properties in HubSpot

Create these custom contact properties in HubSpot:
- `proxim_city` (Single-line text)
- `proxim_category` (Single-line text)
- `proxim_source` (Dropdown: maps, crawl, csv)
- `proxim_website` (URL)

## Troubleshooting

### Deployment fails
- Check Railway logs for Python/pip errors
- Ensure `requirements.txt` has all dependencies
- Check `railway.toml` build/start commands

### Google Maps API errors
- Verify API key has Places API + Geocoding API enabled
- Check billing is set up on Google Cloud
- Ensure API key restrictions allow Railway IPs

### HubSpot sync fails
- Verify Private App token has correct scopes
- Check custom properties exist in HubSpot
- Verify pipeline ID matches `proxim_outreach`

### Email sending fails
- Verify Gmail app password is correct
- Check inbox is configured in Proxim Outreach dashboard
- Ensure sender domain is not suppressed

### WhatsApp/SMS not sending
- Verify Twilio credentials
- For WhatsApp: ensure Business Profile is approved (or use sandbox)
- Check Twilio logs for delivery status

## Manual Verification Checklist

After deployment, verify:
- [ ] Railway deploy succeeds (green build)
- [ ] GET /health returns 200
- [ ] Maps discovery returns ≥10 Nigerian SMEs
- [ ] Email send test (to self) shows in logs with 5-min spacing
- [ ] WhatsApp test delivers to own number (if Twilio configured)
- [ ] HubSpot shows contacts with `proxim_*` properties
- [ ] Deal created in "Proxim Outreach" pipeline
- [ ] CSV import works via API
- [ ] Campaign launches without errors

## Support

For issues:
1. Check Railway logs first
2. Check Proxim Outreach dashboard for campaign status
3. Review HubSpot for synced contacts/deals
4. Check Twilio console for WhatsApp/SMS delivery

---

**Note**: This deployment uses your personal Gmail with 5-minute send spacing. For production volume, consider setting up dedicated domains and warmup.