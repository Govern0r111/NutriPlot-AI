<div align="center">

# NutriPlot AI 🌱

Precision agriculture platform for **field mapping**, **leaf nutrient diagnosis**, and **fertilizer prescriptions**.

[Quick Start](QUICK_START.md) • [Backend](backend/README.md) • [Database](database/README.md) • [ML](ml/README.md)

</div>

---

## What is NutriPlot AI?

NutriPlot AI helps farmers and agronomists:

- 🗺️ Manage fields with geospatial boundaries (PostGIS)
- 📸 Analyze leaf images for nutrient deficiency signals (TensorFlow)
- 💊 Generate actionable fertilizer prescriptions (rules + optional AI assist)
- 🔐 Authenticate users and store images using Supabase

---

## Choose your starting point

| Goal | Best entry point |
| --- | --- |
| Run locally (frontend + backend) | [QUICK_START.md](QUICK_START.md) |
| Explore the REST API | Start backend → open `http://localhost:8000/docs` |
| Work on a module | [frontend/](frontend/) • [backend/](backend/) • [database/](database/) • [ml/](ml/) |
| Deploy backend to Render | [backend/DEPLOY_TO_RENDER.md](backend/DEPLOY_TO_RENDER.md) |

---

## Quickstart (local)

### Prerequisites

- **Node.js** 18+
- **Python** 3.11+
- **Database**: Supabase Postgres (recommended) or local Postgres + PostGIS
- **Supabase project** (recommended for auth + storage)

### 1) Create a single root `.env`

Both the backend and frontend read environment variables from a **single** `.env` file at the repo root.

Start with the templates:

- `backend/.env.example` (backend vars)
- `frontend/.env.example` (frontend `VITE_*` vars)

Minimum variables for local development:

```env
# Backend
DATABASE_URL=postgresql://...  # Supabase or local PostGIS
JWT_SECRET_KEY=CHANGE_THIS
SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
SUPABASE_KEY=YOUR_SUPABASE_ANON_PUBLIC_KEY
SUPABASE_SERVICE_KEY=YOUR_SUPABASE_SERVICE_ROLE_KEY

# Frontend
VITE_API_URL=http://localhost:8000/api/v1
VITE_SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
VITE_SUPABASE_ANON_KEY=YOUR_SUPABASE_ANON_PUBLIC_KEY
```

> Tip: the backend ignores unknown keys like `VITE_*`, so keeping everything in one root `.env` is intentional.

### 2) (Optional) Run local PostGIS with Docker

If you want a local Postgres + PostGIS database:

```bash
docker compose -f docker-compose.local.yml up -d
```

Then set:

```env
DATABASE_URL=postgresql://nutriplot_user:nutriplot_dev_password@localhost:5432/nutriplot
```

### 3) Start the backend

```bash
cd backend
python -m pip install -r requirements.txt
alembic upgrade head
python start.py
```

- API docs: `http://localhost:8000/docs`
- Health: `http://localhost:8000/api/v1/health`

### 4) Start the frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

---

## Repository layout

```text
frontend/   React + Vite UI (Supabase auth client)
backend/    FastAPI + SQLAlchemy API
database/   Database ops, migrations, RLS, and utilities
ml/         Model training, evaluation, and ML documentation
```

---

## Documentation

- [QUICK_START.md](QUICK_START.md) — quickest local setup
- [backend/README.md](backend/README.md) — backend architecture + API details
- [backend/ENVIRONMENT_VARIABLES.md](backend/ENVIRONMENT_VARIABLES.md) — backend env var reference
- [database/README.md](database/README.md) — database setup + operations
- [ml/README.md](ml/README.md) — model details, training, evaluation

---

## Testing

```bash
# Backend tests
cd backend
pytest
```

```bash
# ML tests
cd ml
pytest
```

---

## Status

- ✅ Backend + Database: production-ready
- ✅ ML inference integrated in backend (current model supports Healthy / Nitrogen / Potassium)
- 🚧 Frontend: active development (mapping + scan workflows in progress)

---

## Contributing

- Use feature branches (`feature/...`) and open PRs
- Keep changes scoped and run tests where applicable
- Never commit secrets (anything in `.env`, keys, tokens)

---

## License

Educational / portfolio project.
