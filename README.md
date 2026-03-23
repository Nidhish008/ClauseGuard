# Contract Analyser — Backend

AI-powered contract analysis using Gemini Flash.

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Add your Gemini API key
cp .env.example .env
# Edit .env and paste your key

# 3. Test locally (no frontend needed)
python test_local.py

# 4. Run the Flask server
python app.py
```

Get a free Gemini API key at: https://aistudio.google.com/app/apikey

---

## API

### `POST /analyze`

**Form data:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `file` | File | Yes | PDF, DOCX, TXT, PNG, JPG |
| `language` | String | No | Translation language (default: `English`) |

**Response JSON:**
```json
{
  "summary": "...",
  "risk_score": 78,
  "risk_label": "High",
  "risk_explanation": "...",
  "keywords": ["arbitration", "auto-renewal", ...],
  "red_flags": [
    {
      "clause": "...",
      "category": "Privacy",
      "severity": "High",
      "explanation": "..."
    }
  ],
  "flaws": [
    {
      "issue": "...",
      "recommendation": "..."
    }
  ],
  "governing_law": "Delaware, USA",
  "contract_type": "SaaS Terms of Service",
  "translation": {
    "language": "Tamil",
    "summary": "..."
  }
}
```

### `GET /health`
Returns `{"status": "ok"}` — use this to check if server is running.

---

## File structure
```
contract-analyser/
├── app.py          # Flask routes
├── extractor.py    # PDF/DOCX/TXT/Image → text
├── analyzer.py     # Gemini analysis + prompt
├── test_local.py   # Test without frontend
├── requirements.txt
└── .env            # Your API key (don't commit this!)
```
