# MediIntel Confirmed PRD Decisions

- **D-01 Dataset:** UCI Diabetes 130-US Hospitals dataset (1999–2008) for analytics & ML; fictional/public-domain hospital policies for RAG.
- **D-02 Prediction Point:** Estimate 30-day readmission risk (`<30` vs others) using permitted historical/encounter features without post-outcome target leakage; split train/test by `patient_nbr`.
- **D-03 Prediction Output:** Return probability (0.0–1.0) plus risk band (`Low` < 0.30, `Medium` 0.30–0.60, `High` > 0.60) and model version.
- **D-04 Users/Login:** Simple demo login with basic `Admin` and `Staff` role distinction for MVP.
- **D-05 Documents:** PDF only (`.pdf`), max 10 MB, text-based extraction via `pypdf` (no OCR in MVP).
- **D-06 RAG Retrieval:** Use Databricks Vector Search if enabled in workspace; otherwise fallback to PostgreSQL (`pgvector`) or local vector index.
- **D-07 LLM Provider:** Google Gemini API via server-side key in `.env`.
- **D-08 Deployment:** Local Docker Compose first; deploy backend to Google Cloud Run (or Render) and frontend to Vercel.
- **D-09 Database:** PostgreSQL (local Docker container in dev; managed PostgreSQL in deployment).
- **D-10 Monitoring:** Track request latency, HTTP status/errors, model/prompt version, token usage (when available), and user thumbs up/down feedback.
- **D-11 UI Design:** Clean clinical-operations dashboard using React + Tailwind CSS + Recharts.
- **D-12 Timeline:** 8-week iterative milestone plan (can compress optional `Should`/`Could` items if targeting 4–6 weeks).
- **D-13 Source Control:** Git with `main` (protected) + `feature/*` branches and pull-request reviews.
- **D-14 Additional Scope:** Stick strictly to `Must` requirements first; defer optional export (`FR-16`) unless time permits.