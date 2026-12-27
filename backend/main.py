import io
import re
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pypdf import PdfReader
from docx import Document

app = FastAPI(title="ATS Match Checker API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Deploy ke baad apna Netlify URL daal dena
    allow_methods=["*"],
    allow_headers=["*"],
)

STOP_WORDS = {
    "and", "the", "for", "with", "from", "that", "this",
    "are", "you", "your", "will", "have", "job", "role",
}
MAX_FILE_BYTES = 5 * 1024 * 1024  # 5 MB


class MatchRequest(BaseModel):
    resume_text: str
    jd_text: str


def extract_words(text: str) -> set[str]:
    words = set(re.findall(r"[a-zA-Z0-9+#.-]{2,}", text.lower()))
    return words - STOP_WORDS


def build_result(resume_text: str, jd_text: str) -> dict:
    resume_words = extract_words(resume_text)
    jd_words = extract_words(jd_text)

    if not jd_words:
        return {"score": 0, "matched": [], "missing": []}

    matched = sorted(resume_words & jd_words)
    missing = sorted(jd_words - resume_words)
    score = round((len(matched) / len(jd_words)) * 100)

    return {
        "score": score,
        "matched": matched[:20],
        "missing": missing[:20],
    }


def read_resume_file(filename: str, content: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if name.endswith(".docx"):
        doc = Document(io.BytesIO(content))
        return "\n".join(p.text for p in doc.paragraphs)
    if name.endswith(".txt"):
        return content.decode("utf-8", errors="ignore")
    raise HTTPException(status_code=400, detail="Sirf PDF, DOCX, ya TXT file allowed hai.")


@app.get("/")
def health():
    return {"status": "ok"}


@app.post("/api/match")
def check_match(payload: MatchRequest):
    return build_result(payload.resume_text, payload.jd_text)


@app.post("/api/match-file")
async def check_match_file(
    resume_file: UploadFile = File(...),
    jd_text: str = Form(...),
):
    content = await resume_file.read()
    if len(content) > MAX_FILE_BYTES:
        raise HTTPException(status_code=400, detail="File 5 MB se chhoti honi chahiye.")

    resume_text = read_resume_file(resume_file.filename or "", content)
    if not resume_text.strip():
        raise HTTPException(status_code=400, detail="File se text extract nahi ho paya.")

    return build_result(resume_text, jd_text)