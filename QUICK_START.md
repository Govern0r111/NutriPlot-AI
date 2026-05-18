# 🚀 NutriPlot AI — Quick Start (Local)

This guide gets the **backend + frontend** running locally.

---

## Prerequisites

- Node.js 18+
- Python 3.11+
- A database with PostGIS:
  - **Recommended:** Supabase (Postgres + PostGIS + Auth + Storage)
  - **Optional:** local Postgres + PostGIS via Docker (DB only)

---

## Step 1: Create a free Supabase project (recommended)

### Why Supabase?

- ✅ Postgres + PostGIS
- ✅ Auth (email/password, OAuth)
- ✅ Storage buckets for images

### Setup

1. Go to https://supabase.com and create a project.
2. Get credentials:
   - Settings → API
     - `Project URL` → `SUPABASE_URL`
     - `anon public` key → `SUPABASE_KEY` (also used by the frontend)
     - `service_role` key → `SUPABASE_SERVICE_KEY` (backend only)
   - Settings → Database
     - Connection string (URI) → `DATABASE_URL`
3. Enable PostGIS:
   - SQL Editor → run `CREATE EXTENSION IF NOT EXISTS postgis;`
4. Create storage buckets:
   - Storage → create `leaf-scans` and `leaf-thumbnails`

---

## Step 2: Create a single root `.env`

Both backend and frontend read environment variables from **one** `.env` file at the **repo root**.

Start from:

- `backend/.env.example`
- `frontend/.env.example`

Minimum config:

```env
# Backend
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@db.YOUR_PROJECT_REF.supabase.co:5432/postgres
JWT_SECRET_KEY=CHANGE_THIS
SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
SUPABASE_KEY=your_anon_public_key_here
SUPABASE_SERVICE_KEY=your_service_role_key_here

# Frontend
VITE_API_URL=http://localhost:8000/api/v1
VITE_SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
VITE_SUPABASE_ANON_KEY=your_anon_public_key_here
```

---

## Step 3 (Optional): Run local PostGIS with Docker

If you prefer a local DB for development:

```bash
docker compose -f docker-compose.local.yml up -d
```

Then set:

```env
DATABASE_URL=postgresql://nutriplot_user:nutriplot_dev_password@localhost:5432/nutriplot
```

---

## Step 4: Start the backend

```bash
cd backend
python -m pip install -r requirements.txt
alembic upgrade head
python start.py
```

You should see the API running at:

- Docs: `http://localhost:8000/docs`
- Health: `http://localhost:8000/api/v1/health`

> If you want to start even with incomplete env vars, you can run `python start.py --no-checks` (some features may not work).

---

## Step 5: Start the frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

---

## Troubleshooting

### Backend starts but auth/storage fails

- Verify `SUPABASE_URL`, `SUPABASE_KEY` (anon public), and `SUPABASE_SERVICE_KEY` (service role) are set in the root `.env`.

### Frontend is calling the hosted backend instead of localhost

- Set `VITE_API_URL=http://localhost:8000/api/v1` in the root `.env`.

### DB errors / migrations mismatch

- Run `cd backend` then `alembic upgrade head`.

---

## 🎉 Done

- Frontend: `http://localhost:5173`
- Backend docs: `http://localhost:8000/docs`
