# NutriPlot AI — Context & Active Change Log

**Last Updated:** February 27, 2026  
**Status:** Active Development — Major UX Pivot

---

## Current Architecture (What Exists Now)

- **Frontend:** React + Vite + Tailwind CSS, hosted locally
- **Auth:** Supabase email/password + Google OAuth
- **Fields:** Users draw polygon boundaries on a Leaflet map → save as GeoJSON
- **Scans:** User selects a saved field → takes/uploads a leaf photo → ML analysis
- **Dashboard:** Old simple page (`Dashboard.jsx`) without sidebar navigation
- **Sidebar App:** All pages except Dashboard use `Sidebar` + `BottomNav` layout components

---

## Confirmed Changes to Implement (Feb 27, 2026)

### CHANGE 1 — Post-Login Redirect Fix

**Problem:** After login, the user lands on the old `Dashboard.jsx` (image 1) — a bare-bones page with no sidebar that says "Coming Soon" for fields and "0 Scans." This is not the real app UI.

**Solution:** Replace `Dashboard.jsx` with a proper sidebar-based dashboard that matches the rest of the app's layout. After login, navigate to `/dashboard` which now renders the full sidebar layout with live stats, quick-action cards, and recent activity.

**Files to change:**
- `frontend/src/pages/Dashboard.jsx` — full rewrite with `Sidebar` + `BottomNav`
- `frontend/src/pages/Login.jsx` — already navigates to `/dashboard` ✓
- `frontend/src/context/AuthContext.jsx` — Google OAuth already uses `redirectTo: /dashboard` ✓

---

### CHANGE 2 — Replace Map Boundary Drawing with Drone/Satellite Image Upload

**Problem:** The current `Fields` page requires users to draw a polygon on an interactive map to define a field boundary. This is complex, slow, and unnecessary if the user already has a drone or satellite image of their field.

**New Approach:** Users upload a drone shot or satellite image directly.  
- The image **is** the field — no polygon drawing needed.
- Field name, crop type, and notes are added in a simple form alongside the image.
- The uploaded image is stored and used as the base for all future analyses.

**What gets removed:**
- `components/map/FieldMap.jsx` — interactive polygon drawing map (no longer needed)
- `components/map/FieldForm.jsx` — form that required a drawn boundary first
- `components/map/ZoneManager.jsx` — zone management within a drawn field
- `components/map/FieldList.jsx` — can be replaced by image grid
- Leaflet, react-leaflet, leaflet-draw, @turf/turf dependencies (can be removed)

**What gets added:**
- `components/fields/FieldImageUpload.jsx` — drag-and-drop or click-to-upload for drone/satellite image
- `components/fields/FieldCard.jsx` — card showing thumbnail of uploaded image + field name + crop type
- `pages/Fields.jsx` — rewritten: image upload form + image gallery grid instead of map

**Files to change:**
- `frontend/src/pages/Fields.jsx` — full rewrite
- `frontend/src/components/map/` — all map components become deprecated (keep files, just not used)
- `frontend/package.json` — remove leaflet dependencies after migration

---

### CHANGE 3 — New Image Upload Flow for Analysis (Scans Redesign)

**Problem:** The current Scans page requires a saved field first, then captures a leaf image. This is too many steps and fails if fields can't load from API.

**New Flow — 3 Steps:**

```
Step 1: Upload Field Image (Required)
  → User uploads drone shot OR satellite image of their field
  → Image is previewed with field selection or "new field" option

Step 2: Add Leaf Image (Optional)
  → "Add a close-up leaf photo for nutrient prescription?"
  → [Upload Leaf Image] or [Skip — Analysis Only]

Step 3: Analyze
  → System processes both images (or just field image if skipped)
  → Results shown: field health map overlay + leaf diagnosis + fertilizer prescription
```

**Alternative Flows Considered:**

**Option A (Recommended) — Two-Stage Modal:**  
Upload field image → modal appears with "Add leaf image for prescription?" → yes/no → submit.  
Best for: fast single-screen experience.

**Option B — Wizard (Step-by-step):**  
Step 1 of 3 (Field Image) → Step 2 of 3 (Leaf Image optional) → Step 3 of 3 (Review & Submit).  
Best for: first-time users, guided experience.

**Option C — Multi-Image Drop Zone:**  
One drop zone labeled "Drop field image + optional leaf image here." User drops both at once, system auto-detects which is which via filename/EXIF.  
Best for: power users who already have both images ready.

**Option D — Prompted After Analysis:**  
Upload field image → AI detects deficiency zones → "We found potential issues. Add a leaf image to get a fertilizer prescription?" → upload or skip.  
Best for: users who don't know yet if they need a prescription.

**Option E — Field Gallery + Scan History:**  
Each field card (from Change 2) has a "New Scan" button. Clicking opens the two-stage flow (Option A).  
Best for: users managing multiple fields.

**Recommended Implementation: Option A + E combined:**  
- Fields page shows image gallery (from Change 2)  
- Each field card has "Analyze Field" button  
- Clicking opens two-stage modal: upload new drone image OR use existing → optional leaf image → analyze

**Files to change:**
- `frontend/src/pages/Scans.jsx` — major rewrite
- `frontend/src/components/camera/ImageUpload.jsx` — extend for dual-image upload
- New: `frontend/src/components/scans/ScanWizard.jsx` — two-stage upload flow
- New: `frontend/src/components/scans/LeafImageStep.jsx` — optional leaf image upload with skip
- New: `frontend/src/components/scans/FieldImageStep.jsx` — primary field image upload

---

## Implementation Priority Order

1. **CHANGE 1** — Dashboard redirect fix (30 min, unblocks user from seeing real app)
2. **CHANGE 2** — Fields page image upload rewrite (2-3 hours)
3. **CHANGE 3** — Scans flow redesign (3-4 hours)

---

## Files That Will NOT Change

- Auth flow (Login, Register, ForgotPassword)
- Sidebar and BottomNav layout components
- All backend API routes (adapt frontend to existing endpoints)
- ML service integration
- Toast and Modal UI components

---

## Backend Notes (for Person 1)

The field upload endpoint will need to accept an image file instead of GeoJSON geometry. Current `POST /fields` body includes `boundary_geojson` — this should be replaced or made optional in favour of a `field_image` file upload. Coordinate data can be extracted from image EXIF (GPS tags) if available, or omitted.

The scan endpoint should accept two optional images:  
- `field_image` — drone/satellite shot (required)  
- `leaf_image` — close-up leaf photo (optional, for prescription)
