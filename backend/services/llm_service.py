import os
from dotenv import load_dotenv
from openai import OpenAI

# ✅ Load .env
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
env_path = os.path.join(BASE_DIR, ".env")
print(f"🔍 Looking for .env at: {env_path}")
load_dotenv(env_path)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
if not OPENROUTER_API_KEY:
    raise ValueError("❌ OPENROUTER_API_KEY not found in .env")

print("✅ Loaded OPENROUTER_API_KEY successfully!")

# ✅ Initialize client for OpenRouter
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)

def analyze_resume_with_llm(resume_text: str, job_desc: str) -> str:
    """
    Analyze resume against the job description using OpenRouter LLM.
    Returns structured JSON text.
    """
    prompt = f"""
    You are an expert ATS evaluator and tech recruiter.
    Compare the following resume and job description.

    === RESUME ===
    {resume_text}

    === JOB DESCRIPTION ===
    {job_desc}

    Provide a JSON output in this format:
    {{
      "match_score": <integer 0–100>,
      "missing_skills": [list of 3–5 skills],
      "summary": "short professional summary (1–2 lines)",
      "recommendations": [3 brief actionable suggestions]
    }}
    """

    response = client.chat.completions.create(
        model="deepseek/deepseek-r1-0528",
        messages=[
            {"role": "system", "content": "You are a precise and structured resume evaluator."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.7,
    )

    return response.choices[0].message.content.strip()
