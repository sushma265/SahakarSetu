import io
import pytest
from pypdf import PdfWriter
from fastapi.testclient import TestClient
from services.pdf_extractor import extract_pdf_text, generate_draft_from_text
from services.hub.main import app as hub_app

def create_sample_pdf_bytes(text: str = "SahakarSetu PACS Digital Literacy PDF Content") -> bytes:
    writer = PdfWriter()
    page = writer.add_blank_page(width=300, height=300)
    # Write a simple PDF with pypdf blank page / annotations
    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()

def test_pdf_extraction_and_draft_generation():
    text = "Primary Agricultural Credit Societies (PACS) training content. Digital financial literacy and bookkeeping for rural youth."
    draft = generate_draft_from_text(text, course_id="dfl-101")
    assert draft["course_id"] == "dfl-101"
    assert "PACS" in draft["summary_en"]
    assert len(draft["mcqs"]) == 5

def test_ai_draft_pdf_endpoint_empty_pdf_validation():
    client = TestClient(hub_app)
    empty_pdf = create_sample_pdf_bytes()
    
    # Upload empty PDF (no text pages)
    response = client.post(
        "/ai/draft/pdf",
        files={"file": ("test.pdf", empty_pdf, "application/pdf")}
    )
    # Empty pdf has no extractable text -> should return 422
    assert response.status_code == 422
    assert "No extractable text" in response.json()["detail"]
