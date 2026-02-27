# NutriPlot AI — Master Build List

**Last Updated:** February 27, 2026  
**Project:** Precision Agriculture AI Platform  
**Stack:** React 19 + Vite (Frontend) · FastAPI + SQLAlchemy (Backend) · PostgreSQL + PostGIS + Supabase (Database) · TensorFlow + MobileNetV2 (ML)

---

## 🗺️ Overall Project Status

| Team | Owner | Phases | Status |
|------|-------|--------|--------|
| **Frontend** | Person 0 | 13 phases | 🔄 Phase 8 in progress |
| **Backend API** | Person 1 | 18 phases | ✅ 100% Complete |
| **Database** | Person 2 | 20 phases | ✅ 100% Complete |
| **ML / Computer Vision** | Person 3 | 18 phases | ✅ 100% Complete |

**Detail files:** `docs/build-list-frontend.md` · `docs/build-list-backend.md` · `docs/build-list-database.md` · `docs/build-list-ml.md`

---

## ⚠️ Active Work (Feb 27, 2026)

### UX Pivot — Image-Based Analysis

The original map polygon–drawing flow has been replaced with direct image upload across all relevant pages. Below is the status per task.

| Task | Owner | Status |
|------|-------|--------|
| Dashboard rewrite (Sidebar + real stats) | Frontend | ✅ Done |
| Fields page — image gallery + upload modal | Frontend | ✅ Done |
| FieldImageUpload component (drag & drop, JPG/PNG/WebP/TIFF) | Frontend | ✅ Done |
| fieldService.createField → FormData / multipart | Frontend | ✅ Done |
| Scans — ScanWizard dual-image flow | Frontend | 🔄 Next |
| Leaflet / Turf dependency removal | Frontend | ⬜ After ScanWizard |
| Backend: accept `field_image` in `POST /fields` | Backend | ⬜ Needed |
| Backend: accept `field_image` + `leaf_image` in `POST /scans` | Backend | ⬜ Needed |
| DB: `field_image_url` column on `fields` table | Database | ⬜ Needed |

---

## 📦 FRONTEND (Person 0)

> Full detail: `docs/build-list-frontend.md`  
> Tech: React 19 · Vite 7 · Tailwind CSS v4 · Supabase Auth · react-router-dom v7

### Phase Summary

| Phase | Description | Status |
|-------|-------------|--------|
| 1 | Project Setup & Infrastructure | ✅ Complete |
| 2 | Design System (Tailwind v4, base components, layout) | ✅ Complete |
| 3 | Authentication (Login, Register, ForgotPassword, Supabase) | ✅ Complete |
| 3.5 | 3D Animations (React Three Fiber, FloatingLeaf, FeaturesScene) | ✅ Complete |
| 4 | Mapping Interface (Leaflet — now deprecated for field creation) | ✅ Complete (deprecated) |
| 5 | Camera & Image Capture (CameraCapture, ImageUpload, compression) | ✅ Complete |
| 6 | Zone Management System (ZoneManager — deprecated) | ✅ Complete (deprecated) |
| 7 | Diagnostic Results (PrescriptionPanel, ScanHistory, PDF export) | ✅ Complete |
| **8** | **UX Pivot — Image-Based Analysis** | **🔄 In Progress** |
| 9 | Performance Optimization | ⬜ Pending |
| 10 | Testing & QA | ⬜ Pending |
| 11 | Accessibility & UX Polish | ⬜ Pending |
| 12 | Documentation | ⬜ Pending |
| 13 | Deployment Preparation | ⬜ Pending |

### Phase 8 Detail — UX Pivot

#### 8.1 Dashboard Rewrite ✅
- [x] Sidebar + BottomNav layout (replaces standalone navbar)
- [x] Stat cards: total fields, recent scans (live data)
- [x] Recent scans list with deficiency badges
- [x] Quick-action buttons: "Upload Field Image", "New Scan"
- [x] Prescriptions accessible via sidebar only (not dashboard)
- [x] Empty state → "Upload Field Image" CTA button
- [x] Old emoji placeholder cards removed

> **File:** `frontend/src/pages/Dashboard.jsx`

#### 8.2 Fields Page — Image Upload Replacement ✅
- [x] Leaflet map removed from Fields page
- [x] `FieldImageUpload` component created (`components/fields/FieldImageUpload.jsx`)
  - Drag-and-drop + click-to-browse
  - Accepts JPG, PNG, WebP, TIFF — up to 50 MB
  - File preview with name/size metadata and remove button
  - Error validation (type + size) displayed inline
- [x] `Fields.jsx` rewritten — image gallery grid (2-col mobile, 3-col desktop)
- [x] "Upload Field Image" button opens bottom-sheet modal with form
  - Image upload, field name (required), crop type dropdown, notes
  - Cancel / Create Field buttons with loading state
- [x] Field cards: thumbnail, crop badge, date, delete with confirmation
- [x] Empty state: "No fields yet. Upload your first drone or satellite image."
- [x] `fieldService.createField` updated — sends `multipart/form-data` when `FormData` passed

> **Files:** `frontend/src/pages/Fields.jsx` · `frontend/src/components/fields/FieldImageUpload.jsx` · `frontend/src/services/fieldService.js`

#### 8.3 Scans Page — Dual-Image ScanWizard ⬜
- [ ] Create `components/scans/FieldImageStep.jsx`
  - Upload drone/satellite image OR select from existing fields list
  - Image preview + "Continue →" button
- [ ] Create `components/scans/LeafImageStep.jsx`
  - "Add leaf close-up for prescription (optional)"
  - `[Upload Leaf Image]` + `[Skip — Field Analysis Only]` options
  - If skipped: note that prescription won't be generated
- [ ] Create `components/scans/ScanWizard.jsx`
  - 2-step wizard: step indicator (1 of 2 → 2 of 2)
  - Back / Next / Submit navigation
  - On submit: `POST /scans` with `field_image` + optional `leaf_image`
- [ ] Update `Scans.jsx`
  - "New Scan" button → opens ScanWizard (full-screen modal)
  - Fields no longer required to access the page
- [ ] Update `scanService.js` — `createScan(formData)` multipart

> **Files to create/modify:** `components/scans/` (new) · `pages/Scans.jsx` · `services/scanService.js`

#### 8.4 Dependency Cleanup ⬜ (after 8.3 is live)
- [ ] Remove `leaflet`, `react-leaflet`, `leaflet-draw`, `@turf/turf` from `package.json`
- [ ] Remove Leaflet CSS import from `main.jsx`
- [ ] Confirm no remaining Leaflet imports in active source files

---

## 🔧 BACKEND API (Person 1)

> Full detail: `docs/build-list-backend.md`  
> Tech: Python 3.11 · FastAPI · SQLAlchemy · GeoAlchemy2 · Supabase · TensorFlow  
> **Status: ✅ ALL 18 PHASES COMPLETE — PRODUCTION READY (Feb 15, 2026)**

### Phase Summary

| Phase | Description | Status |
|-------|-------------|--------|
| 1 | Project Setup (FastAPI, venv, deps) | ✅ |
| 2 | Configuration & DB Connection | ✅ |
| 3 | Database Models (User, Field, Scan) | ✅ |
| 4 | Pydantic Schemas (Auth, Field, Scan, Prescription) | ✅ |
| 5 | Authentication (Supabase JWT, Google OAuth) | ✅ |
| 6 | Field Management API (CRUD + PostGIS) | ✅ |
| 7 | Image Storage (Supabase Storage, thumbnails) | ✅ |
| 8 | ML Integration (inference pipeline, TensorFlow) | ✅ |
| 9 | Scan / Diagnostic Workflow API | ✅ |
| 10 | Prescription Engine | ✅ |
| 11 | Statistics & Analytics Endpoints | ✅ |
| 12 | Rate Limiting & Security | ✅ |
| 13 | Error Handling & Validation | ✅ |
| 14 | API Documentation (OpenAPI/Swagger) | ✅ |
| 15 | Deployment Config (Docker, Render) | ✅ |
| 16 | Logging & Monitoring | ✅ |
| 17 | Performance Optimization | ✅ |
| 18 | Advanced Features (CORS retry, spatial queries) | ✅ |

### System Stats
- **30+ API endpoints** — all functional
- **76+ automated tests** — 100% passing
- **70%+ code coverage**
- **ML:** 99% accuracy on test set
- Quick start: `cd backend && .\venv\Scripts\Activate.ps1 && python start.py`
- Docs: http://localhost:8000/docs · Metrics: http://localhost:8000/api/v1/metrics

### ⚠️ Pending Backend Changes (UX Pivot)

The frontend now sends `multipart/form-data` for field and scan creation. The backend needs to handle the new payloads:

- [ ] `POST /api/v1/fields` — accept `field_image` file in multipart form; store to Supabase bucket; return `field_image_url` in response
- [ ] `POST /api/v1/scans` — accept `field_image` (required) + `leaf_image` (optional) files; `field_id` becomes optional (create field inline if not provided)
- [ ] `GET /api/v1/fields` — include `field_image_url` in each field response object

---

## 🗄️ DATABASE (Person 2)

> Full detail: `docs/build-list-database.md`  
> Tech: PostgreSQL 14+ · PostGIS 3.3 · Supabase · Alembic  
> **Status: ✅ ALL 20 PHASES COMPLETE — PRODUCTION READY (Feb 13, 2026)**

### Phase Summary

| Phase | Description | Status |
|-------|-------------|--------|
| 1 | Supabase project, PostgreSQL, PostGIS | ✅ |
| 2 | Local development environment + Alembic | ✅ |
| 3 | Schema Design (fields, scans tables) | ✅ |
| 4 | Migrations (tables, indexes, triggers) | ✅ |
| 5 | Row Level Security (RLS, 8 policies) | ✅ |
| 6 | Storage Buckets (leaf-scans, leaf-thumbnails) | ✅ |
| 7 | DB Functions (area calculation, spatial queries) | ✅ |
| 8 | Index Optimization (GIST, composite) | ✅ |
| 9 | Data Validation & Constraints | ✅ |
| 10 | Backup & Recovery (daily, PITR) | ✅ |
| 11 | Monitoring (pg_stat_statements, alerts) | ✅ |
| 12 | Data Seeding & Test Data | ✅ |
| 13 | Schema Documentation & ERD | ✅ |
| 14 | Security Hardening | ✅ |
| 15 | Data Migration & Import Scripts | ✅ |
| 16 | Maintenance Procedures | ✅ |
| 17 | Disaster Recovery Plan (RTO: 4h, RPO: 24h) | ✅ |
| 18 | Performance Benchmarking | ✅ |
| 19 | Backend Team Coordination | ✅ |
| 20 | Production Deployment Ready | ✅ |

### Database Stats
- **3 tables** (fields, scans, alembic_version)
- **12 indexes** (including spatial GIST)
- **8 RLS policies**
- **3 stored functions**
- **DB size:** 19 MB · Test data: 3 fields, 41 scans
- **Security:** 14/15 checks passing

### ⚠️ Pending DB Changes (UX Pivot)

- [ ] Add `field_image_url TEXT` column to `fields` table (Alembic migration)
- [ ] Expand storage bucket `field-scans` to also store drone/satellite field images (not just leaf scans)
- [ ] Update Supabase storage RLS policy to allow uploads to `field-images/` prefix

---

## 🤖 MACHINE LEARNING (Person 3)

> Full detail: `docs/build-list-ml.md`  
> Tech: Python · TensorFlow · Keras · MobileNetV2 · Google Colab (T4 GPU)  
> **Status: ✅ ALL 18 PHASES COMPLETE (Feb 15, 2026)**

### Phase Summary

| Phase | Description | Status |
|-------|-------------|--------|
| 1 | Environment Setup (Colab T4, local Python) | ✅ |
| 2 | Dataset Acquisition (11,336 images, PlantVillage) | ✅ |
| 3 | Data Preprocessing (224×224, augmentation, 70/20/10 split) | ✅ |
| 4 | Training Environment (ImageDataGenerator, callbacks) | ✅ |
| 5 | Model Architecture (MobileNetV2 + custom dense head) | ✅ |
| 6 | Model Training (20 epochs, ~30 min on T4) | ✅ |
| 7 | Evaluation (confusion matrix, classification report) | ✅ |
| 8 | Skipped — target accuracy exceeded before phase needed | ✅ |
| 9 | Model Export (.h5 + .keras, Google Drive + downloaded) | ✅ |
| 10 | Skipped — TFLite optional | ✅ |
| 11 | Inference Pipeline (standalone script integrated) | ✅ |
| 12 | Backend Integration (ml_engine.py, API ready) | ✅ |
| 13 | Model Versioning (Git LFS tags) | ✅ |
| 14 | Documentation (model card, training log) | ✅ |
| 15 | Performance Benchmarking | ✅ |
| 16 | Production Readiness (error handling, monitoring) | ✅ |
| 17 | Continuous Improvement Plan | ✅ |
| 18 | Advanced Features (Explainable AI, severity scoring) | ✅ |

### Model Stats
- **Classes:** Healthy / Nitrogen Deficiency / Potassium Deficiency
- **Architecture:** MobileNetV2 + custom classification head
- **Test Accuracy:** 99% 🏆
- **Inference time:** 64.86 ms (single image, 97% faster than 2s target)
- **Batch throughput:** 59.5 images/sec (batch=16)
- **Memory:** 751 MB peak
- **Files:** `nutriplot_model_v1.h5` + `nutriplot_model_v1.keras` + `model_info.json`

### ⚠️ Pending ML Considerations (UX Pivot)

- [ ] Field image (drone/satellite) analysis: current model classifies **leaf** images. If frontend sends a drone/satellite field image, the backend should either:
  - Route it through a different analysis pipeline, OR
  - Clearly separate "field overview image" (stored for reference only) from "leaf scan image" (runs through ML)
  - **Coordinate with Backend (Person 1) on routing logic**

---

## 🔗 Cross-Team Dependencies

```
Frontend (P0) ──── POST /fields multipart ──────► Backend (P1) ──► DB field_image_url column
     │                                                  │
     └────── POST /scans multipart ────────────────► Backend (P1) ──► Storage bucket for field images
                                                        │
                                                   ML Engine (P3)
                                                   leaf_image only → inference
                                                   field_image → store reference, skip inference
```

**Critical path for ScanWizard (Phase 8.3):**
1. DB: Add `field_image_url` column to `fields` (migration) — **Person 2**
2. Backend: Update `POST /fields` to accept + store `field_image` — **Person 1**
3. Backend: Update `POST /scans` to accept `field_image` + optional `leaf_image` — **Person 1**
4. Frontend: Build ScanWizard components + wire to updated API — **Person 0**

---

## 📋 Remaining Work Summary

### Must-Do (blocks core functionality)

| # | Task | Owner | Depends On |
|---|------|-------|------------|
| 1 | Phase 8.3: ScanWizard dual-image flow | Frontend | Backend API update |
| 2 | `POST /fields` accept `field_image` file | Backend | — |
| 3 | `POST /scans` accept `field_image` + `leaf_image` | Backend | — |
| 4 | `fields` table: add `field_image_url` column | Database | — |
| 5 | Storage: `field-images` bucket + RLS | Database | — |

### Should-Do (quality / production readiness)

| # | Task | Owner |
|---|------|-------|
| 6 | Phase 8.4: Remove Leaflet/Turf from package.json | Frontend |
| 7 | Phase 9: Code splitting, lazy loading | Frontend |
| 8 | Phase 10: Unit + integration tests (Vitest) | Frontend |
| 9 | Phase 11: Accessibility (ARIA, keyboard nav) | Frontend |
| 10 | Phase 13: Deployment (Vercel/Netlify) | Frontend |
| 11 | ML routing: separate field image vs leaf image analysis | Backend + ML |

### Optional / Future

| # | Task |
|---|------|
| 12 | PWA / Service Worker (Phase 1.5, 8.1-8.3) |
| 13 | Offline scan queue (IndexedDB) |
| 14 | Phosphorus deficiency class (extend ML training) |
| 15 | Multi-language support |

---

## ✅ Success Criteria (All Teams)

- [ ] Users can register, login, land on sidebar dashboard
- [ ] Users can upload drone/satellite images to create fields
- [ ] Users can run a scan: field image + optional leaf image → analysis result
- [ ] Leaf image triggers ML inference → deficiency diagnosis + confidence
- [ ] Users can view prescription on Prescriptions tab
- [ ] PDF export of prescription works
- [ ] All API endpoints respond under 500ms (except ML inference)
- [ ] 76+ backend tests passing
- [ ] ML model 99% accuracy maintained
- [ ] Database RLS blocks cross-user data access
- [ ] App loads under 3s on 3G
- [ ] Responsive on mobile + desktop

---

*Backend Owner: Person 1 | Database Owner: Person 2 | ML Owner: Person 3 | Frontend Owner: Person 0*
