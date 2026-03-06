# GitHub Actions — Setup Guide

Complete guide for setting up and using the NutriPlot AI CI/CD pipelines.

---

## Table of Contents

1. [Workflow Overview](#1-workflow-overview)
2. [Required Secrets](#2-required-secrets)
3. [Required Variables](#3-required-variables)
4. [Branch Protection Rules](#4-branch-protection-rules)
5. [Environments Setup](#5-environments-setup)
6. [Deployment Targets](#6-deployment-targets)
7. [Workflow Descriptions](#7-workflow-descriptions)
8. [Conventional Commits Reference](#8-conventional-commits-reference)
9. [Troubleshooting](#9-troubleshooting)

---

## 1. Workflow Overview

```
.github/workflows/
├── ci-frontend.yml       ← Frontend: lint + Vite build + bundle report
├── ci-backend.yml        ← Backend: black + pylint + pytest (unit + DB)
├── ci-ml.yml             ← ML: pylint + pytest (unit + integration)
├── cd-production.yml     ← Deploy main → Render (backend) + Vercel (frontend)
├── security.yml          ← CodeQL + npm audit + pip-audit + Gitleaks
└── pr-checks.yml         ← PR title, size label, conflict, draft checks
```

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `ci-frontend` | Push/PR to `main`/`develop` (frontend changes) | Lint & build the React app |
| `ci-backend` | Push/PR to `main`/`develop` (backend changes) | Format, lint, test FastAPI |
| `ci-ml` | Push/PR to `main`/`develop` (ml/ changes) | Lint & test ML modules |
| `cd-production` | Push to `main` only | Deploy to Render + Vercel |
| `security` | Push/PR + every Monday 08:00 UTC | SAST + dep audits + secrets |
| `pr-checks` | Every PR opened/updated | Title format, size, conflicts |

---

## 2. Required Secrets

Go to **GitHub → Your Repository → Settings → Secrets and variables → Actions → New repository secret**

### Production Deployment Secrets

| Secret Name | Description | Where to get it |
|-------------|-------------|-----------------|
| `RENDER_DEPLOY_HOOK_URL` | Render deploy hook URL for the backend service | Render Dashboard → Service → Settings → Deploy Hook |
| `VERCEL_TOKEN` | Vercel personal access token | [vercel.com/account/tokens](https://vercel.com/account/tokens) |
| `VERCEL_ORG_ID` | Vercel org/team ID | Run `vercel whoami` or Vercel Dashboard → Settings |
| `VERCEL_PROJECT_ID` | Vercel project ID | `.vercel/project.json` after first `vercel link` run |
| `VITE_API_URL` | Production backend API URL (e.g. `https://api.nutriplot.ai`) | Your Render service public URL |
| `VITE_SUPABASE_URL` | Production Supabase project URL | Supabase Dashboard → Project Settings → API |
| `VITE_SUPABASE_ANON_KEY` | Production Supabase anon key | Supabase Dashboard → Project Settings → API |

### Optional Secrets

| Secret Name | Description |
|-------------|-------------|
| `GITLEAKS_LICENSE` | Gitleaks license key (only needed for private repos with Gitleaks Pro) |

### How to get Vercel IDs

```bash
# 1. Install Vercel CLI
npm install -g vercel

# 2. Link your project (run from frontend/ directory)
cd frontend
vercel link

# 3. Read the generated file
cat .vercel/project.json
# Output: {"orgId": "...", "projectId": "..."}
```

---

## 3. Required Variables

Go to **GitHub → Settings → Secrets and variables → Actions → Variables tab**

| Variable Name | Description | Example |
|---------------|-------------|---------|
| `BACKEND_URL` | Production backend base URL (used for health polling) | `https://nutriplot-api.onrender.com` |
| `FRONTEND_URL` | Production frontend URL (used for smoke tests) | `https://nutriplot.vercel.app` |

---

## 4. Branch Protection Rules

Configure branch protection in **Settings → Branches → Add rule**.

### `main` Branch

```
Branch name pattern: main

✅ Require a pull request before merging
   ✅ Require approvals: 1
   ✅ Dismiss stale pull request approvals when new commits are pushed

✅ Require status checks to pass before merging
   Required checks:
   - "ESLint" (ci-frontend)
   - "Vite Production Build" (ci-frontend)
   - "Black — Formatting Check" (ci-backend)
   - "Backend CI — All Passed" (ci-backend)
   - "pytest — ML Unit Tests" (ci-ml)
   - "PR Title — Conventional Commits" (pr-checks)

✅ Require branches to be up to date before merging
✅ Require conversation resolution before merging
✅ Do not allow bypassing the above settings
```

### `develop` Branch

```
Branch name pattern: develop

✅ Require a pull request before merging
   ✅ Require approvals: 1

✅ Require status checks to pass before merging
   (same required checks as main)
```

---

## 5. Environments Setup

Go to **Settings → Environments → New environment**.

### `production` Environment

```
Environment: production

Deployment branches: main (selected branches only)

✅ Required reviewers: add yourself (abhis)

Environment secrets:
  (all secrets above can also be scoped to this environment instead of repo-level)

Environment variables:
  BACKEND_URL  = https://nutriplot-api.onrender.com
  FRONTEND_URL = https://nutriplot.vercel.app
```

---

## 6. Deployment Targets

### Backend → Render.com

1. Sign in to [render.com](https://render.com)
2. New → Web Service → Connect your GitHub repo
3. Set **Root Directory** to `backend/`
4. Set **Build Command**: `pip install -r requirements.txt`
5. Set **Start Command**: `python start.py`
6. Add all environment variables from your `.env`
7. Copy the **Deploy Hook URL** from Service → Settings → Deploy Hook
8. Add it as the `RENDER_DEPLOY_HOOK_URL` secret in GitHub

### Frontend → Vercel

1. Sign in to [vercel.com](https://vercel.com)
2. New Project → Import your GitHub repo
3. Set **Framework Preset**: Vite
4. Set **Root Directory**: `frontend/`
5. Set **Output Directory**: `dist`
6. Add environment variables: `VITE_API_URL`, `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`
7. After first deployment, run `vercel link` locally to get `orgId` and `projectId`
8. Add `VERCEL_TOKEN`, `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID` secrets to GitHub

---

## 7. Workflow Descriptions

### `ci-frontend.yml`

| Job | What it does |
|-----|-------------|
| `lint` | Runs `npm run lint` (ESLint) |
| `build` | Runs `npm run build` (Vite production build), uploads `dist/` artifact |
| `bundle-size` | Reports JS/CSS bundle file sizes in PR summary (advisory only) |

### `ci-backend.yml`

| Job | What it does |
|-----|-------------|
| `format-check` | `black --check --diff .` — fails if code is not formatted |
| `lint` | `pylint` with minimum score 7.0 |
| `test-unit` | `pytest` unit tests that don't need a real database |
| `test-db` | Spins up a `postgis/postgis:15-3.4` container, runs Alembic migrations, then runs DB integration tests |
| `ci-backend-success` | Gate job — fails if any of the above fail |

### `ci-ml.yml`

| Job | What it does |
|-----|-------------|
| `lint` | `pylint` ML scripts |
| `test-unit` | Runs `pytest -m "unit and not requires_model"` with coverage report |
| `test-integration` | Runs integration tests; uses Actions cache for model files; advisory (continue-on-error) |

### `cd-production.yml`

| Job | What it does |
|-----|-------------|
| `ci-gate` | Logs deployment info |
| `deploy-backend` | POSTs to `RENDER_DEPLOY_HOOK_URL`, then polls `/health` until 200 OK |
| `deploy-frontend` | Runs `npm run build`, then `vercel deploy --prebuilt --prod` |
| `smoke-test` | Checks `/health` on backend and HTTP 200 on frontend |

### `security.yml`

| Job | What it does |
|-----|-------------|
| `codeql` | GitHub CodeQL SAST for Python and JavaScript |
| `npm-audit` | `npm audit --audit-level=high` — fails on critical/high vulns |
| `pip-audit` | `pip-audit` on `backend/requirements.txt` and `ml/requirements.txt` |
| `secret-scan` | Gitleaks full repo scan for committed secrets |

### `pr-checks.yml`

| Job | What it does |
|-----|-------------|
| `title-check` | Validates PR title against Conventional Commits regex |
| `size-label` | Labels PR: `size/XS` `size/S` `size/M` `size/L` `size/XL` |
| `conflict-check` | Dry-run merge to detect conflicts with base branch |
| `changed-files-summary` | Lists all changed files with Add/Modify/Delete icons in step summary |
| `draft-check` | Warns (but doesn't fail) if PR is in draft state |

---

## 8. Conventional Commits Reference

```
type(scope): short description

feat(auth): add Google OAuth login
fix(backend): resolve JWT expiration on refresh
docs: update README with Render setup steps
refactor(ml): extract preprocessing into module
perf(frontend): lazy-load 3D map component
test(backend): add unit tests for scan routes
chore(deps): bump fastapi from 0.115.0 to 0.115.5
ci: add ML integration test job
```

| Type | When to use |
|------|-------------|
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation only |
| `style` | Formatting, whitespace, semicolons (no logic change) |
| `refactor` | Code restructuring (no feature/fix) |
| `perf` | Performance improvement |
| `test` | Adding / updating tests |
| `build` | Build scripts, dependencies, bundler config |
| `ci` | CI/CD configuration |
| `chore` | Maintenance tasks |
| `revert` | Reverting a previous commit |

---

## 9. Troubleshooting

### Black formatting fails

```bash
# Fix all files
cd backend
black .
```

### Pylint score below threshold

```bash
cd backend
pylint main.py config.py routes/ services/ utils/ models/ schemas/
```

### PostGIS service won't start in CI

The `postgis/postgis:15-3.4` image has a `--health-cmd` configured. If it still fails, check that the `libgdal-dev` apt install step completed successfully. The `apt-get update` must run before installing.

### Render deploy doesn't trigger

1. Verify `RENDER_DEPLOY_HOOK_URL` is set: **Settings → Secrets → Actions**
2. The hook URL should look like: `https://api.render.com/deploy/srv-xxx?key=yyy`
3. Test it manually: `curl -X POST "YOUR_HOOK_URL"`

### Vercel deploy fails with auth error

```bash
# Re-authenticate locally and get fresh token
vercel logout
vercel login
vercel whoami   # confirms auth
```

Update `VERCEL_TOKEN` in GitHub secrets with the new token.

### CodeQL takes too long

CodeQL analysis is capped at 30 minutes. If it exceeds that, the job will time out.
This is acceptable — the timeout means CodeQL couldn't find meaningful issues.
Consider excluding large generated files via `.github/codeql/codeql-config.yml`.
