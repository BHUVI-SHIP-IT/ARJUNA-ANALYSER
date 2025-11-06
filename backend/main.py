from fastapi import FastAPI, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
import fitz
import os
import json
from services.llm_service import analyze_resume_with_llm

app = FastAPI()

# ✅ Allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/analyze")
async def analyze_resume(resume: UploadFile = File(...), job_desc: str = Form("")):
    """
    Upload resume + job description, analyze using OpenRouter LLM.
    """
    temp_path = f"temp_{resume.filename}"
    with open(temp_path, "wb") as f:
        f.write(await resume.read())

    # ✅ Extract text from PDF
    text = ""
    with fitz.open(temp_path) as pdf:
        for page in pdf:
            text += page.get_text()
    os.remove(temp_path)

    try:
        # ✅ Call the LLM analysis
        ai_output = analyze_resume_with_llm(text[:3000], job_desc[:1500])

        # ✅ Try parsing JSON safely
        try:
            result = json.loads(ai_output)
            return result
        except json.JSONDecodeError:
            return {"analysis": ai_output.strip()}

    except Exception as e:
        return {"error": str(e)}

