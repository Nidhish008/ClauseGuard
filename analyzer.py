import json
import os
import re
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL_NAME = "gemini-2.5-flash"
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

ANALYSIS_PROMPT = """
You are a legal contract analyst. Analyze the provided contract and return a structured JSON response.

Your response must be ONLY valid JSON - no markdown, no backticks, no extra text.

Return this exact structure:
{{
  "summary": "A clear 3-5 sentence plain English summary of what this contract is about and what the user is agreeing to.",
  "risk_score": <integer from 0 to 100, where 0 is completely safe and 100 is extremely risky>,
  "risk_label": "<one of: Low, Medium, High, Critical>",
  "risk_explanation": "1-2 sentences explaining why you gave this risk score.",
  "keywords": ["list", "of", "10-15", "important", "legal", "terms", "found", "in", "contract"],
  "red_flags": [
    {{
      "clause": "Short quote or description of the problematic clause",
      "category": "<one of: Privacy, Payment, Termination, Liability, Intellectual Property, Arbitration, Data Sharing, Auto-Renewal, Other>",
      "severity": "<one of: Low, Medium, High>",
      "explanation": "Plain English explanation of why this is risky for the user"
    }}
  ],
  "flaws": [
    {{
      "issue": "Description of the flaw or unfair term",
      "recommendation": "What the user should watch out for or negotiate"
    }}
  ],
  "governing_law": "The jurisdiction/governing law mentioned in the contract, or 'Not specified' if absent.",
  "contract_type": "Type of contract e.g. Employment, SaaS Terms of Service, NDA, Rental Agreement, Freelance Contract, etc.",
  "translation": {{
    "language": "{language}",
    "summary": "The plain English summary translated into {language}. If language is English, repeat the English summary."
  }}
}}

{contract_content}
"""


def _strip_code_fences(text: str) -> str:
    text = re.sub(r"^```(?:json)?\s*", "", text.strip())
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def _build_prompt(text: str, language: str) -> str:
    contract_content = (
        "CONTRACT TEXT:\n" + text if text else "Analyze the contract shown in the image."
    )
    return ANALYSIS_PROMPT.format(language=language, contract_content=contract_content)


def analyze_contract(
    text: str = None,
    image_bytes: bytes = None,
    image_mime: str = None,
    language: str = "English",
) -> dict:
    try:
        prompt = _build_prompt(text=text, language=language)

        if image_bytes:
            image_part = types.Part.from_bytes(data=image_bytes, mime_type=image_mime)
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=[prompt, image_part],
            )
        else:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
            )

        raw = _strip_code_fences(response.text or "")
        parsed = json.loads(raw)

        parsed["risk_score"] = max(0, min(100, int(parsed.get("risk_score", 50))))
        return {"success": True, "data": parsed}

    except json.JSONDecodeError as e:
        return {"success": False, "error": f"Gemini returned invalid JSON: {e}"}
    except Exception as e:
        return {"success": False, "error": f"Analysis failed: {e}"}