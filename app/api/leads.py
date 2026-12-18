import csv
import uuid
from io import StringIO
from fastapi import APIRouter, HTTPException, BackgroundTasks, UploadFile
from pydantic import BaseModel
from typing import Optional, List
from app.database import get_db_connection
from app.engine.verifier import verify_email_smtp, generate_email_permutations, enrich_person_email
from app.engine.copywriter import generate_cold_email
from app.engine.scraper import scrape_company_website
from app.engine.discovery import Lead
from app.engine.hubspot import HubSpotSync

router = APIRouter(prefix="/api/leads", tags=["leads"])


class VerifyEmailRequest(BaseModel):
    email: str


class ScrapeUrlRequest(BaseModel):
    url: str
    max_depth: Optional[int] = 1


class EnrichEmailRequest(BaseModel):
    first_name: str
    last_name: str
    company_domain: str


class SuppressionCreateRequest(BaseModel):
    entry_type: str = "email"  # 'email' or 'domain'
    value: str
    reason: Optional[str] = "manual"


class GenerateCopyRequest(BaseModel):
    company_name: str
    company_domain: str
    contact_name: str
    job_title: str
    company_summary: Optional[str] = ""
    value_proposition: str


class UpdateLeadRequest(BaseModel):
    email: Optional[str] = None
    contact_name: Optional[str] = None
    personalized_subject: Optional[str] = None
    personalized_body: Optional[str] = None
    status: Optional[str] = None


@router.get("")
async def list_leads(campaign_id: Optional[int] = None, limit: int = 50):
    conn = await get_db_connection()
    if campaign_id:
        cursor = await conn.execute("SELECT * FROM leads WHERE campaign_id = ? ORDER BY id DESC LIMIT ?", (campaign_id, limit))
    else:
        cursor = await conn.execute("SELECT * FROM leads ORDER BY id DESC LIMIT ?", (limit,))
    rows = await cursor.fetchall()
    await conn.close()
    return [dict(r) for r in rows]


@router.post("/verify")
async def verify_email_endpoint(req: VerifyEmailRequest):
    return await verify_email_smtp(req.email)


@router.post("/scrape")
async def scrape_url_endpoint(req: ScrapeUrlRequest):
    """
    Crawls and scrapes any URL using Crawl4AI.
    Extracts clean markdown, metadata, headlines, emails, and subpages.
    """
    if not req.url or not req.url.strip():
        raise HTTPException(status_code=400, detail="URL is required")
    return await scrape_company_website(req.url.strip(), max_depth=req.max_depth or 1)


@router.post("/enrich-email")
async def enrich_email_endpoint(req: EnrichEmailRequest):
    return await enrich_person_email(req.first_name, req.last_name, req.company_domain)


@router.get("/suppression")
async def list_suppression():
    conn = await get_db_connection()
    cur = await conn.execute("SELECT * FROM suppression_list ORDER BY id DESC")
    rows = [dict(r) for r in await cur.fetchall()]
    await conn.close()
    return rows


@router.post("/suppression")
async def add_suppression(req: SuppressionCreateRequest):
    val = req.value.strip().lower().lstrip("@")
    if not val:
        raise HTTPException(status_code=400, detail="Value cannot be empty")
    conn = await get_db_connection()
    await conn.execute(
        "INSERT OR IGNORE INTO suppression_list (entry_type, value, reason) VALUES (?, ?, ?)",
        (req.entry_type, val, req.reason or "manual"),
    )
    await conn.commit()
    await conn.close()
    return {"ok": True, "entry_type": req.entry_type, "value": val}


@router.delete("/suppression/{entry_id}")
async def remove_suppression(entry_id: int):
    conn = await get_db_connection()
    await conn.execute("DELETE FROM suppression_list WHERE id = ?", (entry_id,))
    await conn.commit()
    await conn.close()
    return {"ok": True}


@router.post("/generate-copy")
async def generate_copy_endpoint(req: GenerateCopyRequest):
    return await generate_cold_email(
        company_name=req.company_name,
        company_domain=req.company_domain,
        contact_name=req.contact_name,
        job_title=req.job_title,
        company_summary=req.company_summary or "",
        value_proposition=req.value_proposition
    )


@router.put("/{lead_id}")
async def update_lead(lead_id: int, req: UpdateLeadRequest):
    conn = await get_db_connection()
    cursor = await conn.execute("SELECT id FROM leads WHERE id = ?", (lead_id,))
    if not await cursor.fetchone():
        await conn.close()
        raise HTTPException(status_code=404, detail="Lead not found")

    updates = []
    params = []
    if req.email is not None:
        updates.append("email = ?")
        params.append(req.email)
    if req.contact_name is not None:
        updates.append("contact_name = ?")
        params.append(req.contact_name)
    if req.personalized_subject is not None:
        updates.append("personalized_subject = ?")
        params.append(req.personalized_subject)
    if req.personalized_body is not None:
        updates.append("personalized_body = ?")
        params.append(req.personalized_body)
    if req.status is not None:
        updates.append("status = ?")
        params.append(req.status)

    if updates:
        params.append(lead_id)
        await conn.execute(f"UPDATE leads SET {', '.join(updates)} WHERE id = ?", tuple(params))
        await conn.commit()

    await conn.close()
    return {"ok": True}


@router.delete("/{lead_id}")
async def delete_lead(lead_id: int):
    conn = await get_db_connection()
    await conn.execute("DELETE FROM leads WHERE id = ?", (lead_id,))
    await conn.commit()
    await conn.close()
    return {"ok": True}


@router.post("/import-csv")
async def import_csv(file: UploadFile, background_tasks: BackgroundTasks):
    content = await file.read()
    text = content.decode("utf-8")
    reader = csv.DictReader(StringIO(text))

    required = ["email", "company", "city", "category"]
    leads = []
    for row in reader:
        if not all(row.get(f) for f in required):
            continue
        lead = Lead(
            first_name=row.get("first_name", ""),
            last_name=row.get("last_name", ""),
            email=row["email"],
            phone=row.get("phone", ""),
            company=row["company"],
            city=row["city"],
            category=row["category"],
            website=row.get("website", ""),
            source="csv"
        )
        leads.append(lead)

    # Enqueue for background processing (verification + HubSpot sync)
    job_id = f"import_{uuid.uuid4().hex[:8]}"
    background_tasks.add_task(process_import_job, job_id, leads)

    return {"imported": len(leads), "job_id": job_id}


async def process_import_job(job_id: str, leads: List[Lead]):
    """Verify emails and sync to HubSpot."""
    # Verify emails
    from app.engine.verifier import verify_email_smtp
    for lead in leads:
        result = await verify_email_smtp(lead.email)
        lead.verification_status = result.get("status", "unverified")
        lead.verification_reason = result.get("reason", "")

    # Sync to HubSpot if token is configured
    from app.config import settings
    if settings.HUBSPOT_PRIVATE_APP_TOKEN:
        hubspot = HubSpotSync()
        for lead in leads:
            if lead.verification_status in ("verified", "catch_all"):
                contact_id = hubspot.upsert_contact(lead)
                hubspot.log_engagement(contact_id, "IMPORT", f"Imported via CSV (job: {job_id})")

