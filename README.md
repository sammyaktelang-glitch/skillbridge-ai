# SkillBridge AI — Resume & Job Skill Gap Analyzer

A full-stack **Python + Flask** web application where candidates paste or upload a job description and their resume (`PDF`, `DOCX`, `TXT`, or `MD`), click **Analyze Match**, and instantly receive:

- **Match Score Gauge (0–100%)** with readiness tier and executive summary
- **Matched vs. Missing Skills** grouped by priority (`High`, `Medium`, `Nice-to-Have`) plus bonus strengths detected
- **Interactive Category Coverage Chart** (`Radar` & `Bar` views via Chart.js) across Technical Skills, Frameworks & Tools, Cloud & Architecture, and Soft Skills & Delivery
- **Adaptive 2–6 Week Learning Roadmap** with interactive task checkboxes, **verified free resource links** (MDN, Python.org, React.dev, freeCodeCamp, Kaggle Learn, SQLBolt, Docker Docs, Kubernetes.io, Roadmap.sh), and 1-click Markdown export

---

## Architecture

```text
Browser (HTML / CSS / JS + Chart.js)
   │  POST /api/analyze (multipart/form-data or JSON)
   ▼
Flask Server (app.py)
   ├── services/parser.py      → Extracts text from PDF (pypdf), DOCX (python-docx), TXT/MD
   ├── services/analyzer.py    → Calls Google Gemini API (when GEMINI_API_KEY is set)
   │                             with automatic deterministic skill-taxonomy fallback
   └── services/resources.py   → Verified free learning resource catalog & sample presets
```

---

## Local Setup

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd skillbridge-ai
   ```

2. **Create a virtual environment & install dependencies**
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate

   pip install -r requirements.txt
   ```

3. **Configure environment variables (optional)**
   ```bash
   cp .env.example .env
   ```
   Add `GEMINI_API_KEY=...` to enable live Google Gemini 2.5 Flash analysis. Without a key, SkillBridge AI automatically runs its built-in deterministic skill engine with zero external dependencies.

4. **Run tests & start the app**
   ```bash
   pytest -v
   python app.py
   ```
   Open `http://localhost:5000` in your browser.

---

## Deploying to Render (Free Public URL)

This repo includes `render.yaml` and `Procfile` for 1-click deployment on [Render](https://render.com):

1. Push this repository to GitHub.
2. In Render, click **New + → Blueprint** (or **Web Service**) and connect your GitHub repository.
3. Render automatically detects `render.yaml`:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 120`
4. Optionally add `GEMINI_API_KEY` under **Environment Variables**.
5. Share your public `https://<your-app>.onrender.com` URL on your resume and GitHub!
