import io
import re
from pypdf import PdfReader

def extract_pdf_text(pdf_bytes: bytes) -> str:
    """Extract text from uploaded PDF bytes."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    extracted = []
    for page in reader.pages:
        txt = page.extract_text()
        if txt:
            extracted.append(txt)
    return "\n".join(extracted)

def generate_draft_from_text(text: str, course_id: str = "dfl-101") -> dict:
    """Generates bilingual draft (summary + MCQs) from extracted curriculum text."""
    clean_text = text.strip() or "PACS Digital Operations Curriculum"
    sentences = [s.strip() for s in re.split(r"(?<=[.!?।])\s+|\n+", clean_text) if len(s.split()) >= 3]
    if not sentences:
        sentences = [clean_text]
        
    summary_en = " ".join(sentences[:3])
    summary_hi = f"[hi-mock] {summary_en}"
    
    mcqs = []
    for i in range(5):
        s = sentences[i % len(sentences)]
        mcqs.append({
            "id": f"q{i+1}",
            "question_en": f"Question {i+1} on PACS Curriculum: {s[:60]}",
            "question_hi": f"[hi-mock] Q{i+1}",
            "options_en": ["Option A (Correct)", "Option B", "Option C", "Option D"],
            "options_hi": ["[hi] A", "[hi] B", "[hi] C", "[hi] D"],
            "correct_index": 0
        })
        
    return {
        "course_id": course_id,
        "title_en": f"Course Pack: {course_id.upper()}",
        "title_hi": f"[hi-mock] Course Pack: {course_id.upper()}",
        "summary_en": summary_en,
        "summary_hi": summary_hi,
        "extracted_length_chars": len(clean_text),
        "mcqs": mcqs
    }
