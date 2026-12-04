# ScamField PK

**Don't get scammed. Let AI investigate first.**

AI-powered scam detection and investigation platform built for Pakistan — created for the **DevFest Pakistan 2026 Buildathon**.

Instead of giving a blind `"Scam"` or `"Safe"` label, ScamField PK runs a tool-using **Google Gemini** investigation agent that extracts entities, checks Pakistan-specific scam tactics (English, Urdu, and Roman Urdu), safely inspects links without visiting them, analyzes uploaded screenshots with multimodal vision, and generates a structured, evidence-backed report.

---

## Architecture & Agent Flow

```text
Next.js Frontend (App Router + Tailwind CSS)
        │
        ▼  REST API (no API keys in frontend)
FastAPI Backend (Python)
        │
        ▼
Gemini Tool-Calling Investigation Agent (google-genai)
  ├── extract_entities_from_text     (URLs, 03XX phones, 8171 shortcodes, Rs./PKR/AED)
  ├── analyze_pakistan_scam_patterns (BISP/Ehsaas, JazzCash/Easypaisa OTP, fake jobs, Urdu/Roman Urdu)
  ├── inspect_url_safety             (static URL/domain checks + Google Safe Browsing API v4, never visits URL)
  └── inspect_domain_dns             (passive DNS check without connecting to target site)
        │
        ▼
Structured InvestigationReport (Risk Level, 0-100 AI Assessment Score, Red Flags, Evidence, Next Steps)
```

---

## Project Structure

```text
scamfield-pk/
├── backend/
│   ├── app/
│   │   ├── agent/
│   │   │   ├── investigator.py      # Gemini function-calling + structured report agent
│   │   │   └── tools.py             # Deterministic scam, entity, URL, and DNS tools
│   │   ├── services/
│   │   │   ├── gemini_client.py     # Resilient Gemini client & connection diagnostics
│   │   │   └── image_validation.py  # In-memory PNG/JPG/WEBP size & magic-byte checks
│   │   ├── config.py                # Backend environment configuration
│   │   ├── main.py                  # FastAPI endpoints & CORS
│   │   └── schemas.py               # Pydantic request/response contracts
│   ├── tests/
│   │   └── test_tools_and_validation.py
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/                     # Next.js App Router pages & layout
│   │   ├── components/              # Header, ScannerPanel, InvestigationReportCard, DisclaimerBanner
│   │   ├── lib/api.ts               # Typed REST client
│   │   └── types/investigation.ts   # Shared TypeScript interfaces
│   ├── .env.example
│   └── package.json
└── README.md
```

---

## Local Development (Windows PowerShell)

### 1. Backend Setup
```powershell
cd D:\scamfield-pk\backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```
Add your `GEMINI_API_KEY` inside `backend/.env` (and optionally `GOOGLE_SAFE_BROWSING_API_KEY`).

Run the backend:
```powershell
cd D:\scamfield-pk\backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```
API docs: `http://127.0.0.1:8000/docs`

### 2. Frontend Setup
```powershell
cd D:\scamfield-pk\frontend
npm.cmd install
npm.cmd run dev
```
Open `http://localhost:3000`.

### 3. Run Automated Checks
```powershell
# Backend unit tests
cd D:\scamfield-pk\backend
.\.venv\Scripts\python.exe -m unittest discover -s tests -v

# Frontend lint & production build
cd D:\scamfield-pk\frontend
npm.cmd run lint
npm.cmd run build
```

---

## Deployment Checklist

1. **Backend (Render / Railway / Google Cloud Run)**
   - Root directory: `backend`
   - Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Environment variables:
     - `GEMINI_API_KEY` (required)
     - `GEMINI_MODEL=gemini-3.5-flash-lite`
     - `FRONTEND_ORIGIN=https://your-frontend-domain.vercel.app`
     - `GOOGLE_SAFE_BROWSING_API_KEY` (optional)
2. **Frontend (Vercel)**
   - Root directory: `frontend`
   - Environment variable:
     - `NEXT_PUBLIC_API_URL=https://your-backend-url.onrender.com`

---

## Security & Privacy Commitments

- API keys live strictly in backend environment variables (never exposed to the browser).
- Suspicious URLs are inspected statically and via passive DNS / Safe Browsing API — the server never visits or renders them.
- Uploaded screenshots are validated in memory (PNG/JPG/WEBP, max 5 MB, magic-byte verified) and are never stored on disk.
- Reports explicitly label scores as AI assessments (decision support, never a guarantee of safety) and label insufficient evidence as `Unverified`.

---

## DevFest Pakistan 2026 — 2-Minute Demo Script

1. **Problem (15s):** Introduce Pakistani SMS/WhatsApp scams (fake BISP grants, JazzCash OTP theft, overseas job advance-fee traps) and explain why a binary "Safe/Scam" label isn't trustworthy.
2. **Message Agent Demo (40s):** Click the **BISP / Cash Grant SMS** sample in the **Message** tab and hit **Analyze Input**. Show judges the `Agent tools executed` pills (`extract_entities_from_text`, `analyze_pakistan_scam_patterns`), extracted phone number/amount evidence, and Roman Urdu explanation.
3. **Safe Link Demo (30s):** Switch to **Link**, test the **Suspicious Bank Lookalike** (`http://hbl-verify-pk-secure.xyz/login`), then test **Unknown Portal** to show how ScamField PK labels unknown domains `Unverified` instead of guessing "Safe".
4. **Screenshot Multimodal Demo (25s):** Upload a WhatsApp/payment scam screenshot in **Screenshot** to show Gemini extracting visible text and calling tools on the extracted link/numbers.
5. **Architecture Close (10s):** Highlight security (in-memory upload checks, no URL visiting, backend-only keys).
