# tests/test_csv_import.py
from fastapi.testclient import TestClient
from io import BytesIO
from app.main import app

def test_csv_import_creates_leads():
    client = TestClient(app)
    csv_content = """first_name,last_name,email,phone,company,city,category,website
Ade,Bello,ade@fitlife.ng,+2348012345678,FitLife Gym,Lagos,gym,https://fitlife.ng
Chioma,Okafor,chioma@styleng.com,+2348087654321,Style NG,Abuja,retail,https://styleng.com"""

    files = {"file": ("leads.csv", BytesIO(csv_content.encode()), "text/csv")}
    response = client.post("/api/leads/import-csv", files=files)

    assert response.status_code == 200
    data = response.json()
    assert data["imported"] == 2
    assert "job_id" in data