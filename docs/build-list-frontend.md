# Frontend Development Build List - NutriPlot AI

**Your Name: Person 0 (Frontend Lead)**

**Primary Technologies: React.js, Vite, Tailwind CSS, Leaflet**

---

## Phase 1: Project Setup and Infrastructure

### 1.1 Initialize React Application
- [x] Create Vite React project: `npm create vite@latest frontend -- --template react`
- [x] Navigate to frontend directory and install dependencies
- [x] Configure Vite development server settings
- [x] Test that development server runs successfully on localhost

**✅ Phase 1.1 Complete!** React application initialized with Vite.

### 1.2 Install Core Dependencies
- [x] Install Tailwind CSS: `npm install -D tailwindcss postcss autoprefixer`
- [x] Initialize Tailwind configuration: `npx tailwindcss init -p`
- [x] Configure Tailwind content paths in tailwind.config.js
- [x] Add Tailwind directives to CSS entry file
- [x] Install React Router: `npm install react-router-dom`
- [x] Install Axios for API calls: `npm install axios`

**✅ Phase 1.2 Complete!** Core dependencies installed.

### 1.3 Install Mapping Dependencies
- [x] Install Leaflet: `npm install leaflet`
- [x] Install React-Leaflet: `npm install react-leaflet`
- [x] Install Leaflet Draw plugin: `npm install leaflet-draw`
- [x] Install Turf.js for geospatial calculations: `npm install @turf/turf`
- [x] Import Leaflet CSS in main application file

**✅ Phase 1.3 Complete!** Mapping dependencies installed.

### 1.4 Install Additional Libraries
- [x] Install state management: Context API (built-in React)
- [x] Install Framer Motion for animations: `npm install framer-motion`
- [x] Install React Three Fiber for 3D: `npm install @react-three/fiber @react-three/drei three`
- [x] Install Lucide React for icons: `npm install lucide-react`
- [x] Install shadcn/ui utilities: `npm install class-variance-authority clsx tailwind-merge`
- [x] Install Radix UI components: `npm install @radix-ui/react-slot`
- [x] Install browser-image-compression: `npm install browser-image-compression`
- [x] Install jsPDF for PDF generation: `npm install jspdf`
- [x] Install date-fns for date formatting: `npm install date-fns`

**✅ Phase 1.4 Complete!** Additional libraries installed.

### 1.5 Configure PWA Support
- [ ] Install Vite PWA plugin: `npm install -D vite-plugin-pwa`
- [ ] Configure service worker in vite.config.js
- [ ] Define caching strategies for offline functionality
- [ ] Create manifest.json for PWA metadata
- [ ] Test PWA installation on mobile device

---

## Phase 2: Design System Implementation

### 2.1 Configure Tailwind Theme
- [x] Upgraded Tailwind CSS to v4 with @tailwindcss/postcss
- [x] Define custom colors using CSS variables (green-600 primary, HSL color system)
- [x] Configure custom font families with antialiasing
- [x] Set up responsive breakpoints
- [x] Define custom spacing and sizing utilities

**✅ Phase 2.1 Complete!** Tailwind theme configured with v4.

### 2.2 Create Base Components
- [x] Build Button component with variants (primary, secondary, destructive, outline, ghost, link)
- [x] Build Button component with sizes (default, sm, lg, icon)
- [x] Create shadcn/ui utility functions (cn helper)
- [x] Set up component structure with @/ path alias
- [x] Build Input component with validation states
- [x] Build Card component for content sections
- [x] Build Modal component for dialogs
- [x] Build Loading spinner component
- [x] Build Toast notification component
- [x] Integrate Lucide React icon library

**✅ Phase 2.2 Complete!** Base UI components created.

### 2.3 Layout Components
- [x] Build Header/Navigation component with fixed positioning
- [x] Build responsive navigation with mobile/desktop variants
- [x] Create Landing page (Home) with hero, features, CTA sections
- [x] Build Sidebar component for desktop
- [x] Build Bottom navigation for mobile
- [x] Implement mobile-first responsive layouts

**✅ Phase 2.3 Complete!** Layout components built.
**✅ Phase 2 Complete!** Design system fully implemented.

---

## Phase 3: Authentication and User Management

### 3.1 Authentication Pages
- [x] Build Login page with email/password form
- [x] Build Registration page with validation
- [x] Build Forgot Password page
- [x] Implement form validation with error messages
- [x] Add loading states during authentication

**✅ Phase 3.1 Complete!** Authentication pages created (Login, Register, Forgot Password).

### 3.2 Authentication Logic
- [x] Create authentication context/store for user state
- [x] Implement login API integration
- [x] Implement registration API integration
- [x] Store JWT token in localStorage/sessionStorage
- [x] Create protected route wrapper component
- [x] Implement automatic token refresh logic (Supabase handles this)
- [x] Handle token expiration and logout

**✅ Phase 3.2 Complete!** Authentication logic implemented with Supabase.

### 3.3 User Profile
- [x] Build user profile page
- [x] Display user information and statistics
- [x] Implement profile editing functionality
- [x] Add password change functionality

**✅ Phase 3.3 Complete!** User profile page created.
**✅ Phase 3 Complete!** Authentication and user management ready.

## Phase 3.5: 3D Animations and Visual Effects (NEW)

### 3.5.1 3D Component Setup
- [x] Create 3D leaf animation component (FloatingLeaf.jsx)
- [x] Create background scene with distorted spheres (BackgroundScene.jsx)
- [x] Create interactive 3D card components (Card3D.jsx)
- [x] Create features showcase scene (FeaturesScene.jsx)
- [x] Create main 3D scene wrapper (Scene3D.jsx)

**✅ Phase 3.5.1 Complete!** 3D components created with React Three Fiber.

### 3.5.2 Integration with Landing Page
- [x] Add 3D background to hero section
- [x] Add floating 3D leaf to hero (desktop only)
- [x] Add 3D feature cards showcase
- [x] Add 3D scene to benefits section
- [x] Integrate Framer Motion animations throughout
- [x] Optimize 3D rendering with Suspense fallbacks

**✅ Phase 3.5.2 Complete!** 3D animations integrated into landing page.
**✅ Phase 3.5 Complete!** 3D visual effects fully implemented.

---

## Phase 4: Mapping and Geospatial Interface

### 4.1 Base Map Component
- [x] Create FieldMap component with Leaflet integration
- [x] Configure OpenStreetMap tile layer
- [x] Implement geolocation to center map on user position
- [x] Add zoom controls and map attribution
- [x] Handle geolocation permission denied scenarios
- [ ] Implement map search functionality for locations

**✅ Phase 4.1 Complete!** Base map component with Leaflet and geolocation (search functionality optional).

### 4.2 Drawing Tools Integration
- [x] Integrate Leaflet Draw toolbar
- [x] Enable polygon drawing tool
- [x] Implement draw start/complete event handlers
- [x] Validate minimum polygon vertices (at least 3 points)
- [x] Detect and prevent self-intersecting polygons
- [x] Add visual feedback during drawing

**✅ Phase 4.2 Complete!** Drawing tools integrated with polygon validation.

### 4.3 Area Calculation
- [x] Integrate Turf.js area calculation
- [x] Calculate area immediately when polygon closes
- [x] Convert square meters to acres and hectares
- [x] Display calculated area prominently
- [x] Allow user to select preferred unit system
- [x] Store unit preference in user settings

**✅ Phase 4.3 Complete!** Area calculation with Turf.js and unit conversion.

### 4.4 Field Management Interface
- [x] Build field creation form (name, crop type, boundary)
- [x] Display list of user's existing fields
- [x] Implement field selection to view on map
- [x] Add field editing capability (rename, update boundary)
- [x] Add field deletion with confirmation dialog
- [x] Show field metadata (area, crop type, last scan date)

**✅ Phase 4.4 Complete!** Field management interface with CRUD operations.
**✅ Phase 4 Complete!** Mapping and geospatial interface ready.

---

## Phase 5: Camera and Image Capture

### 5.1 Camera Capture Interface
- [x] Build CameraCapture component
- [x] Implement file input with capture="environment" for mobile
- [x] Trigger camera on button click
- [x] Display captured image preview
- [x] Provide retake/confirm options
- [x] Handle camera permission errors gracefully

**✅ Phase 5.1 Complete!** Camera capture interface built.

### 5.2 Image Processing
- [x] Integrate browser-image-compression library
- [x] Compress images to max 1280px dimension
- [x] Compress to ~80% quality JPEG
- [x] Display compression progress indicator
- [x] Validate image file types (JPEG, PNG only)
- [x] Validate image file size limits (max 10MB before compression)

**✅ Phase 5.2 Complete!** Image processing with compression.

### 5.3 Image Upload
- [x] Create upload function to backend API
- [x] Display upload progress bar
- [x] Handle upload success and failure states
- [x] Queue uploads for offline scenarios
- [x] Implement retry logic for failed uploads

**✅ Phase 5.3 Complete!** Image upload with progress and retry logic.
**✅ Phase 5 Complete!** Camera and image capture fully implemented.

---

## Phase 6: Zone Management System

### 6.1 Zone Creation
- [x] Build ZoneManager component
- [x] Implement pin drop functionality within field boundaries
- [x] Validate that pins are within field polygon
- [x] Display zone/pin list for selected field
- [x] Allow zone deletion
- [x] Store zone metadata (coordinates, status)

### 6.2 Zone State Visualization
- [x] Display zone markers on map with state colors
- [x] Gray marker: No image captured
- [x] Yellow marker: Processing/analyzing
- [x] Green marker: Healthy diagnosis
- [x] Red marker: Deficiency detected
- [x] Add tooltips showing zone details on hover

### 6.3 Zone-Scan Integration
- [x] Link camera capture to specific zones
- [x] Update zone status after image upload
- [x] Poll for scan results or use WebSocket updates
- [x] Display diagnosis result on zone marker
- [x] Show confidence score in zone details

---

## Phase 7: Diagnostic Results Display

### 7.1 PrescriptionPanel Component
- [x] Build slide-up modal for mobile view
- [x] Build right sidebar for desktop view
- [x] Display diagnosis result prominently
- [x] Show confidence score with visual indicator
- [x] Display calculation breakdown (area × rate = total)
- [x] Show recommended fertilizer product and quantity

**✅ Phase 7.1 Complete!** PrescriptionPanel built with mobile slide-up + desktop right sidebar, diagnosis badge, confidence bar, calculation table, action buttons.

### 7.2 Results History
- [x] Build scan history page for each field
- [x] Display chronological list of all scans
- [x] Show thumbnail images with diagnosis
- [x] Filter scans by deficiency type
- [x] Display aggregate field health statistics
- [x] Show deficiency trends over time

**✅ Phase 7.2 Complete!** ScanHistory component with stats overview, Recharts trend chart, filter buttons, chronological scan list with thumbnails.

### 7.3 PDF Export
- [x] Integrate jsPDF library
- [x] Generate prescription PDF with field map
- [x] Include diagnosis details and recommendations
- [x] Add calculation breakdown to PDF
- [x] Include QR code linking to digital record
- [x] Implement PDF download functionality
- [x] Add print directly option

**✅ Phase 7.3 Complete!** `pdfExport.js` generates `generatePrescriptionPDF` (jsPDF + jspdf-autotable) and `generateScanReportPDF`. Export + Print buttons in PrescriptionPanel.

**✅ Phase 7 Complete!** `/prescriptions` page live, PrescriptionPanel wired into Scans + Prescriptions pages, ScanHistory integrated, PDF export functional.

### Integration Work Done (Phase 7 wiring)
- [x] Create `pages/Prescriptions.jsx` — field cards grid + history view + PrescriptionPanel
- [x] Route `/prescriptions` → `Prescriptions.jsx` (was incorrectly pointing to Dashboard)
- [x] Wire `ScanHistory` into `Scans.jsx` — replaces basic scan card grid
- [x] Wire `PrescriptionPanel` into `Scans.jsx` — opens on scan click
- [x] Auto-open PrescriptionPanel after non-healthy scan upload completes
- [x] `recharts` and `jspdf-autotable` confirmed in package.json
- [x] Fix Tailwind v4 class renames in PrescriptionPanel

---

## Phase 8: Offline Functionality

### 8.1 Service Worker Configuration
- [ ] Configure app shell caching strategy
- [ ] Cache static assets (HTML, CSS, JS)
- [ ] Implement cache-first strategy for app code
- [ ] Set up network-first with cache fallback for API calls

### 8.2 Offline Data Queue
- [ ] Set up IndexedDB for offline storage
- [ ] Queue image uploads when offline
- [ ] Store scan metadata with queued images
- [ ] Display pending uploads in UI
- [ ] Implement background sync when online
- [ ] Show sync status indicators

### 8.3 Map Tile Caching
- [ ] Cache viewed map tiles
- [ ] Limit cache size to prevent storage overflow
- [ ] Implement cache eviction policy (LRU)
- [ ] Display offline map availability indicator

---

## Phase 9: Performance Optimization

### 9.1 Code Splitting
- [ ] Implement React.lazy() for route-based splitting
- [ ] Lazy load map components only when needed
- [ ] Lazy load image processing libraries
- [ ] Create loading fallback components

### 9.2 Image Optimization
- [ ] Implement lazy loading for scan thumbnails
- [ ] Add loading="lazy" to img tags
- [ ] Use intersection observer for custom lazy loading
- [ ] Implement progressive image loading

### 9.3 Bundle Optimization
- [ ] Analyze bundle size with Vite build tools
- [ ] Remove unused dependencies
- [ ] Enable tree shaking in build config
- [ ] Minimize external dependencies
- [ ] Target bundle size under 500KB gzipped

---

## Phase 10: Testing and Quality Assurance

### 10.1 Unit Testing
- [ ] Set up testing framework (Vitest or Jest)
- [ ] Write tests for utility functions (area calculation, compression)
- [ ] Test form validation logic
- [ ] Test state management functions
- [ ] Achieve minimum 70% code coverage

### 10.2 Component Testing
- [ ] Set up React Testing Library
- [ ] Test Button component interactions
- [ ] Test Form submission flows
- [ ] Test Map component rendering
- [ ] Test Modal open/close behaviors

### 10.3 Integration Testing
- [ ] Test complete user flows (signup to field creation)
- [ ] Test image capture to diagnosis workflow
- [ ] Test offline queue and sync functionality
- [ ] Test API error handling

### 10.4 Cross-Browser Testing
- [ ] Test in Chrome/Edge (Chromium)
- [ ] Test in Firefox
- [ ] Test in Safari (macOS and iOS)
- [ ] Test on Android Chrome
- [ ] Document any browser-specific issues

### 10.5 Outdoor Testing
- [ ] Test UI visibility in direct sunlight
- [ ] Test on low battery/power saving mode
- [ ] Test with weak cellular connection
- [ ] Test geolocation accuracy in field conditions
- [ ] Gather user feedback from test farmers

---

## Phase 11: Accessibility and UX Polish

### 11.1 Accessibility Implementation
- [ ] Add ARIA labels to interactive elements
- [ ] Ensure keyboard navigation works throughout
- [ ] Test with screen reader (NVDA or JAWS)
- [ ] Maintain WCAG AA color contrast ratios
- [ ] Add focus indicators for keyboard users
- [ ] Provide alt text for all meaningful images

### 11.2 Error Handling UX
- [ ] Display clear error messages for all failure scenarios
- [ ] Implement retry buttons for failed operations
- [ ] Show connection status indicator
- [ ] Handle API timeout gracefully
- [ ] Provide helpful guidance for user errors

### 11.3 Loading States
- [ ] Add skeleton screens for data loading
- [ ] Show progress indicators for long operations
- [ ] Disable buttons during processing
- [ ] Prevent double-submission of forms

---

## Phase 12: Documentation

### 12.1 Code Documentation
- [ ] Add JSDoc comments to complex functions
- [ ] Document component props with PropTypes or TypeScript
- [ ] Create inline code comments for complex logic
- [ ] Document environment variables in .env.example

### 12.2 User Documentation
- [ ] Create user guide for field mapping
- [ ] Create guide for capturing diagnostic images
- [ ] Create FAQ document
- [ ] Add tooltips and help text throughout UI

### 12.3 Developer Documentation
- [ ] Write frontend/README.md with setup instructions
- [ ] Document component architecture
- [ ] Document state management patterns
- [ ] Document API integration approach
- [ ] Create troubleshooting guide

---

## Phase 13: Deployment Preparation

### 13.1 Environment Configuration
- [ ] Set up environment variables for production
- [ ] Configure API endpoint URLs for different environments
- [ ] Set up production Supabase connection
- [ ] Configure CDN for static assets if needed

### 13.2 Build Optimization
- [ ] Run production build: `npm run build`
- [ ] Verify build completes without errors
- [ ] Test production build locally
- [ ] Check bundle size and optimize if needed
- [ ] Enable gzip compression on server

### 13.3 Deployment
- [ ] Choose hosting platform (Vercel, Netlify, or custom)
- [ ] Configure deployment settings
- [ ] Set up CI/CD pipeline for automatic deployments
- [ ] Configure custom domain if applicable
- [ ] Test deployed application thoroughly

---

## Ongoing Maintenance Tasks

### Regular Updates
- [ ] Update dependencies monthly for security patches
- [ ] Monitor error tracking service for bugs
- [ ] Review performance metrics and optimize bottlenecks
- [ ] Collect user feedback and prioritize improvements
- [ ] Keep documentation updated with changes

### Monitoring
- [ ] Set up analytics (Google Analytics or privacy-friendly alternative)
- [ ] Monitor bundle size on each build
- [ ] Track performance metrics (Lighthouse scores)
- [ ] Monitor error rates and user complaints

---

---

## Phase 8: UX Pivot — Image-Based Analysis (Feb 27, 2026)

> **Priority:** Implement immediately. See `docs/context.md` for full rationale.

### 8.1 Dashboard Rewrite (CHANGE 1)

**Goal:** Replace the bare-bones `Dashboard.jsx` (old placeholder) with a proper sidebar-based dashboard that matches the rest of the app.

- [x] Rewrite `pages/Dashboard.jsx` — use `Sidebar` + `BottomNav` layout components
- [x] Show quick-stat cards: total fields uploaded, total scans (prescriptions removed — accessible via sidebar only)
- [x] Add recent scans list with deficiency badges
- [x] Add quick-action buttons: "Upload Field Image", "New Scan"
- [x] Remove old emoji-based placeholder cards
- [x] Ensure post-login redirect `/dashboard` lands on this new page (Login already navigates to `/dashboard` ✓)
- [x] Verify Google OAuth `redirectTo` points to `/dashboard` (AuthContext already set ✓)
- [x] Empty state → "Upload Field Image" CTA (was "Go to Fields")

**✅ Phase 8.1 Complete!** Sidebar dashboard live. Old placeholder fully replaced.

---

### 8.2 Fields Page — Image Upload Replacement (CHANGE 2)

**Goal:** Remove map polygon drawing. Users upload drone/satellite images to define their fields.

**Remove (deprecate, do not delete yet):**
- [x] Stop importing `FieldMap`, `FieldForm`, `FieldList`, `ZoneManager` in `Fields.jsx`
- [x] Map components directory (`components/map/`) no longer used in active pages

**Add:**
- [x] Create `components/fields/FieldImageUpload.jsx`
  - Drag-and-drop zone + click-to-browse file input
  - Accept: `image/jpeg`, `image/png`, `image/webp`, `image/tiff` — up to 50 MB
  - Preview with file name + size metadata and remove button
  - Inline error validation (type check + size check)
- [x] `FieldCard` built inline inside `Fields.jsx` (grid cards with thumbnail, crop badge, date, delete button)
- [x] Rewrite `pages/Fields.jsx`
  - Image gallery grid (2-col mobile, 3-col desktop)
  - "Upload Field Image" button opens bottom-sheet modal
  - Modal: FieldImageUpload + field name (required) + crop type dropdown + notes
  - Delete confirmation dialog
  - Empty state: "No fields yet. Upload your first drone or satellite image."

**API changes:**
- [x] Update `services/fieldService.js` → `createField` detects `FormData` and sends `multipart/form-data`
- [ ] Backend: `POST /fields` — accept `field_image` file, store to bucket, return `field_image_url` *(Person 1)*
- [ ] Database: add `field_image_url TEXT` column to `fields` table *(Person 2)*

**✅ Phase 8.2 Frontend Complete!** Fields page fully image-based. Backend + DB columns pending.

---

### 8.3 Scans Page — Dual-Image Upload Flow (CHANGE 3)

**Goal:** Replace field-selection-then-leaf-capture flow with a two-stage image upload: field image (required) + leaf image (optional).

**Recommended implementation: Two-Stage Modal (Option A) + Field Gallery trigger (Option E)**

- [x] Create `components/scans/FieldImageStep.jsx`
  - Upload drone/satellite image OR select from existing fields
  - Same drag-and-drop component as `FieldImageUpload`
  - Image preview with "Looks good, continue →" button

- [x] Create `components/scans/LeafImageStep.jsx`
  - Heading: "Add a leaf close-up for nutrient prescription (optional)"
  - Sub-text: "A close-up photo of an affected leaf helps generate a fertilizer recommendation."
  - Two action options:
    1. `[Upload Leaf Image]` — opens file picker / camera
    2. `[Skip — Field Analysis Only]` — proceeds without leaf image
  - If image uploaded: show preview + "Continue" button
  - If skipped: note "Prescription will not be generated, only field health map"

- [x] Create `components/scans/ScanWizard.jsx`
  - Two-step wizard container that orchestrates `FieldImageStep` and `LeafImageStep`
  - Step indicator (1 of 2 → 2 of 2)
  - Back / Next / Submit navigation
  - On submit: calls scan API with `field_image` + optional `leaf_image`

- [x] Rewrite `pages/Scans.jsx`
  - Remove `ZoneManager`, field-selector dropdown, and map view toggle
  - Show scan history list (existing logic, keep)
  - "New Scan" button triggers `ScanWizard` in a full-screen modal or slide-over
  - Failed-to-load-fields error should no longer block the page (fields are now optional context, not required)
  - Each scan card shows: thumbnail of field image used, status, date, leaf image indicator (yes/no)

- [x] Update `services/scanService.js`
  - `createScan(formData)` — sends `multipart/form-data` with `field_image`, optional `leaf_image`, optional `field_id`

**✅ Phase 8.3 Complete!** ScanWizard dual-image flow live. Old CameraCapture + ZoneManager + field-gate removed.

---

### 8.4 Dependency Cleanup (After Phase 8.2 + 8.3 are live)

- [x] Remove `leaflet`, `react-leaflet`, `leaflet-draw`, `@turf/turf` from `package.json`
- [x] Run `npm install` to update lockfile
- [x] Verify no remaining imports of Leaflet in active files
- [x] Remove Leaflet CSS import from `main.jsx`

**✅ Phase 8.4 Complete!** 157 packages removed. Bundle significantly lighter.

---

## Updated Success Criteria

## Success Criteria

Your frontend is complete when:
- ✅ Users can register, login, and manage their account
- ✅ Users can upload drone/satellite images to create fields (no map drawing needed)
- ✅ Users can run a scan: upload field image + optional leaf image + get analysis
- ✅ Users can see diagnostic results with prescriptions
- ✅ After login, user lands directly on the sidebar-based dashboard
- ✅ Application works offline for core functionality
- ✅ Application is responsive on mobile and desktop
- ✅ Application loads in under 3 seconds on 3G connection
- ✅ All critical user flows have been tested
- ✅ Accessibility standards are met
- ✅ Documentation is complete and accurate

**Total Estimated Time: 4-6 weeks for one developer**
