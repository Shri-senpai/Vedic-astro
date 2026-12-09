# Integrated Vedic Astrology Monthly Report Web Application

Full-stack Vedic Astrology Monthly Report application connected to Google Drive, built with **FastAPI + Swiss Ephemeris (`pyswisseph`)** on the backend and **Next.js + React + Tailwind CSS** on the frontend.

## Project Structure

- `backend/` — FastAPI server, deterministic astronomy & module engine (`engine/`), Google Drive sync & OpenRouter AI synthesizer (`services/`), and unit tests (`tests/`).
- `frontend/` — Next.js App Router UI, North Indian diamond SVG charts, Shadbala/Bhavabala graphs, Daily Navatara tables, and Rulebook & Drive Explorer.
- `data/` — `deva_keralam_150.json` (exact 150-row Deva Keralam Nadi Amsha table with `Mangalaa` Fixed = 59) and `rulebook_seed.json` (17-part Master Prompt fallback seed).
- `.env.example` — Environment variable template.

## 1. Google Drive Read-Only Setup (`drive.readonly`)

1. Go to [Google Cloud Console](https://console.cloud.google.com/) and create/select a project.
2. Enable the **Google Drive API**.
3. Create a **Service Account** (or OAuth2 client) and download its JSON key file.
4. Share `jyotish prompt data file.docx` (or its parent Drive folder) with the Service Account's `client_email` with **Viewer** (read-only) access.
5. Copy `.env.example` to `.env` in the project root and set:
   - `GOOGLE_DRIVE_SERVICE_ACCOUNT_FILE` (path to the JSON key) or `GOOGLE_DRIVE_SERVICE_ACCOUNT_JSON`
   - `GOOGLE_DRIVE_FILE_ID` (or `GOOGLE_DRIVE_FOLDER_ID`)
   - `OPENROUTER_API_KEY` (optional; if omitted, the app uses the deterministic Hindi report fallback)

> **Note:** The app includes `data/rulebook_seed.json` so it runs immediately even without Google Drive or OpenRouter keys.

## 2. Local Startup

### Backend (FastAPI)
```powershell
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn main:app --reload --port 8000
```

### Frontend (Next.js)
```powershell
cd frontend
npm run dev
```

Open `http://localhost:3000` in your browser.

## 3. Deploying Frontend to Netlify

1. Deploy `backend/` to a Python host (e.g., Render, Railway, or Fly.io) and set `CORS_ORIGINS=https://your-site.netlify.app`.
2. Connect the repository to **Netlify** (configured via `netlify.toml` with `base = "frontend"`).
3. In Netlify **Site configuration → Environment variables**, set:
   - `NEXT_PUBLIC_API_URL=https://your-backend-url.com`
4. Trigger a deploy.
