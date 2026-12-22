# Veloce Haus — Full-Stack Luxury Pre-Owned Car Showroom (Python / Flask + SQLite)

A custom-coded full-stack Python web application inspired by Kerala's certified pre-owned luxury car showroom experience — **zero Wix, zero drag-and-drop**. Built with **Flask**, **SQLite**, **Jinja2**, **REST JSON API**, and **INR (`₹`)** lakh/crore pricing.

## Features
- **Public Showroom (`/` & `/inventory`)** — Live SQLite inventory with search, marque, body style, fuel type, max INR price, min year, and sorting.
- **Vehicle Detail Page (`/cars/<slug>`)** — 200-point inspection score, full specs, highlights, inline **INR EMI calculator**, **Book Test Drive**, and **Reserve / Buy Inquiry** forms (both stored in SQLite).
- **Side-by-Side Comparison (`/compare`)** — Compare up to 3 vehicles across price, odometer, engine, transmission, ownership, and inspection score.
- **EMI Finance Calculator (`/finance`)** — Pick any showroom car or enter a custom INR price with sliders for down payment, interest rate, and tenure.
- **Sell / Trade-In Your Car (`/sell`)** — Full valuation intake form saved to SQLite.
- **Protected Admin Dashboard (`/admin`)** — Hashed-password login (`werkzeug.security`) to add/delete cars, change status (`Available` / `Reserved` / `Sold`), and manage test drives, reservations, and sell leads.
  - Default local demo credentials: `admin` / `veloce2026` (change via `ADMIN_PASSWORD` environment variable before deploying publicly!).
- **JSON REST API** — `/api/cars`, `/api/cars/<slug>`, `POST /api/test-drives`, `POST /api/sell-requests`, `/health`.

## Run Locally
```bash
pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:5000` (Admin panel: `http://127.0.0.1:5000/admin`).

## Deploy Free (Public Link — Pure Python Hosting)
1. Push this folder to a public or private GitHub repository.
2. Pick any free Python host from your list:
   - **Render:** New → Web Service → connect repo (auto-detects `render.yaml` / `gunicorn app:app --bind 0.0.0.0:$PORT`). Set `ADMIN_PASSWORD` and `SECRET_KEY`.
   - **Railway:** New Project → Deploy from GitHub Repo (auto-uses `Procfile`).
   - **PythonAnywhere:** Upload files → Web tab → Flask WSGI → point `application` to `app.app`.
   - **Koyeb / Fly.io:** Deploy using `gunicorn app:app --bind 0.0.0.0:$PORT`.

*(Note on SQLite persistence: free ephemeral filesystems on Render/Koyeb reset on redeploy; for long-term persistent data in production, mount a disk volume or swap `db.py` to Postgres.)*
