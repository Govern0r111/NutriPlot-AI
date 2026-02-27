# NutriPlot AI - Development Plan

**Last Updated:** February 24, 2026  
**Current Status:** Backend Deployed ✅ | Frontend 46% Complete

---

## 📊 Current Project Status

### ✅ COMPLETED (Production Ready)

| Component | Status | Completion |
|-----------|--------|------------|
| **Backend API** | ✅ Deployed | 100% (18/18 phases) |
| **Database** | ✅ Connected | 100% (20/20 phases) |
| **ML Model** | ✅ Trained | 100% (18/18 phases) |
| **Frontend** | ⚠️ In Progress | 46% (6/13 phases) |

**Backend Deployment:**
- **URL:** https://nutriplot-ai-tj6g.onrender.com
- **API Docs:** https://nutriplot-ai-tj6g.onrender.com/docs
- **Status:** All endpoints operational
- **Database:** PostgreSQL + PostGIS connected
- **Note:** ML/TensorFlow disabled (see DEPLOYMENT_STATUS.md)

---

## 🎯 Recommended Development Order

### **PHASE 7: Diagnostic Results Display** (IN PROGRESS - Priority: HIGH)
**Goal:** Complete the core user journey (Scan → Analyze → Prescribe)  
**Estimated Time:** 4-6 hours  
**Status:** 🟡 Components Built - Integration Pending

#### 7.1 PrescriptionPanel Component (2-3 hours) ✅ COMPLETE
**File:** `frontend/src/components/PrescriptionPanel.jsx`

**Requirements:**
- [x] Build slide-up modal for mobile view
- [x] Build right sidebar for desktop view  
- [x] Display diagnosis result prominently (Healthy/Nitrogen/Potassium/etc.)
- [x] Show confidence score with visual indicator (progress bar/badge)
- [x] Display calculation breakdown:
  - Field area (acres/hectares)
  - Application rate (lbs/acre)
  - Total fertilizer needed (lbs)
  - Estimated cost ($)
- [x] Show recommended fertilizer product and quantity
- [x] Add "Export PDF" and "Print" buttons
- [x] Responsive design (mobile-first)

**API Endpoint:**
```javascript
GET /api/v1/prescriptions/{field_id}
```

**Expected Response:**
```json
{
  "id": "uuid",
  "field_id": "uuid",
  "deficiency_type": "nitrogen",
  "severity": "moderate",
  "fertilizer_type": "Urea (46-0-0)",
  "application_rate_per_acre": 50.0,
  "total_amount_needed": 250.0,
  "estimated_cost": 125.50,
  "recommendations": "Apply in split doses...",
  "created_at": "2026-02-24T10:00:00Z"
}
```

---

#### 7.2 ScanHistory Component (1-2 hours) ✅ COMPLETE
**File:** `frontend/src/components/ScanHistory.jsx`

**Requirements:**
- [x] Build scan history page for each field
- [x] Display chronological list of all scans (newest first)
- [x] Show thumbnail images with diagnosis badges
  - Green badge: Healthy
  - Yellow badge: Nitrogen deficiency
  - Red badge: Potassium deficiency
- [x] Filter scans by deficiency type (dropdown/tabs)
- [x] Display aggregate field health statistics:
  - Total scans
  - Healthy percentage
  - Most common deficiency
  - Last scan date
- [x] Show deficiency trends over time (line chart)
  - X-axis: Date
  - Y-axis: Percentage of each deficiency type
- [x] Click scan to view full details

**API Endpoint:**
```javascript
GET /api/v1/scans/field/{field_id}
```

**Libraries Installed:** ✅
```bash
npm install recharts jspdf jspdf-autotable
```

---

#### 7.3 PDF Export (1-2 hours) ✅ COMPLETE
**File:** `frontend/src/utils/pdfExport.js`

**Requirements:**
- [x] Install jsPDF library: `npm install jspdf jspdf-autotable`
- [x] Create PDF generation function
- [x] Include in PDF:
  - Field name and location
  - Diagnosis result with confidence
  - Prescription details:
    - Fertilizer type
    - Application rate
    - Total amount needed
    - Cost estimate
  - Calculation breakdown table
  - Recommendations text
  - Generated date
- [x] Implement PDF download functionality
- [x] Add print directly option (window.print())

**Additional Features:**
- [x] Professional header with branding
- [x] Color-coded diagnosis status
- [x] Automatic file naming
- [x] Bonus: `generateScanReportPDF()` function

**Implementation:**
```javascript
// frontend/src/utils/pdfExport.js
import jsPDF from 'jspdf';
import 'jspdf-autotable';

export const generatePrescriptionPDF = (prescription, field, scan) => {
  const doc = new jsPDF();
  
  // Add content
  doc.text(`Prescription for ${field.name}`, 20, 20);
  // ... add diagnosis, calculations, recommendations
  
  doc.save(`prescription-${field.name}-${new Date().toISOString()}.pdf`);
};
```

---

### **PHASE 10: Testing & Quality Assurance** (Priority: HIGH)
**Goal:** Validate all functionality works end-to-end  
**Estimated Time:** 4-5 hours  
**Status:** 🔴 Not Started

#### 10.1 Testing Framework Setup (1 hour)

**Requirements:**
- [ ] Install testing dependencies:
```bash
npm install -D vitest @testing-library/react @testing-library/jest-dom @testing-library/user-event jsdom
```

- [ ] Create `vitest.config.js`:
```javascript
import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: './src/test/setup.js',
  },
});
```

- [ ] Create test setup file
- [ ] Add test script to package.json: `"test": "vitest"`

---

#### 10.2 Component Tests (2 hours)

**Files to Create:**
- [ ] `frontend/src/components/__tests__/Button.test.jsx`
- [ ] `frontend/src/components/__tests__/FieldForm.test.jsx`
- [ ] `frontend/src/components/__tests__/FieldMap.test.jsx`
- [ ] `frontend/src/components/__tests__/CameraCapture.test.jsx`
- [ ] `frontend/src/components/__tests__/PrescriptionPanel.test.jsx`

**Test Coverage:**
- [ ] Button component interactions (click, disabled state)
- [ ] Form validation logic
- [ ] Map rendering and drawing
- [ ] File upload handling
- [ ] Modal open/close behaviors
- [ ] API error handling displays

**Target:** Minimum 60% code coverage

---

#### 10.3 Integration Tests (2 hours)

**User Flow Tests:**
- [ ] Test signup → login flow
- [ ] Test field creation with boundary drawing
- [ ] Test image capture → upload → diagnosis workflow
- [ ] Test prescription generation
- [ ] Test PDF export
- [ ] Test offline queue functionality

**API Integration Tests:**
- [ ] Mock API responses for development
- [ ] Test authentication token handling
- [ ] Test API error scenarios (401, 404, 500)
- [ ] Test network failure recovery

---

### **PHASE 8: Offline Functionality** (Priority: MEDIUM)
**Goal:** Enable app to work without internet (PWA)  
**Estimated Time:** 3-4 hours  
**Status:** 🔴 Not Started

#### 8.1 Service Worker Configuration (1 hour)

**Requirements:**
- [ ] Install Vite PWA plugin: `npm install -D vite-plugin-pwa`
- [ ] Configure in `vite.config.js`:
```javascript
import { VitePWA } from 'vite-plugin-pwa';

export default defineConfig({
  plugins: [
    react(),
    VitePWA({
      registerType: 'autoUpdate',
      includeAssets: ['favicon.ico', 'logo.png'],
      manifest: {
        name: 'NutriPlot AI',
        short_name: 'NutriPlot',
        description: 'AI-Powered Crop Nutrient Management',
        theme_color: '#16a34a',
        icons: [
          {
            src: 'logo-192.png',
            sizes: '192x192',
            type: 'image/png'
          },
          {
            src: 'logo-512.png',
            sizes: '512x512',
            type: 'image/png'
          }
        ]
      },
      workbox: {
        globPatterns: ['**/*.{js,css,html,ico,png,svg}'],
        runtimeCaching: [
          {
            urlPattern: /^https:\/\/nutriplot-ai-tj6g\.onrender\.com\/api\//,
            handler: 'NetworkFirst',
            options: {
              cacheName: 'api-cache',
              expiration: {
                maxEntries: 50,
                maxAgeSeconds: 300 // 5 minutes
              }
            }
          }
        ]
      }
    })
  ]
});
```

- [ ] Create manifest.json in public/ folder
- [ ] Test PWA installation on mobile device

---

#### 8.2 Offline Data Queue (2 hours)

**Requirements:**
- [ ] Install IndexedDB wrapper: `npm install idb`
- [ ] Create offline queue manager: `frontend/src/utils/offlineQueue.js`
- [ ] Queue image uploads when offline
- [ ] Store scan metadata with queued images
- [ ] Display pending uploads in UI (badge count)
- [ ] Implement background sync when online
- [ ] Show sync status indicators (syncing/synced/failed)
- [ ] Handle sync failures with retry logic

**Implementation:**
```javascript
// frontend/src/utils/offlineQueue.js
import { openDB } from 'idb';

const DB_NAME = 'nutriplot-offline';
const QUEUE_STORE = 'upload-queue';

export const queueUpload = async (scan) => {
  const db = await openDB(DB_NAME, 1, {
    upgrade(db) {
      db.createObjectStore(QUEUE_STORE, { keyPath: 'id', autoIncrement: true });
    },
  });
  
  await db.add(QUEUE_STORE, {
    ...scan,
    timestamp: Date.now(),
    status: 'pending'
  });
};

export const processPendingUploads = async () => {
  // Process queue when online
};
```

---

#### 8.3 Map Tile Caching (1 hour)

**Requirements:**
- [ ] Configure Leaflet tile layer with offline support
- [ ] Cache viewed map tiles in service worker
- [ ] Implement LRU cache eviction policy
- [ ] Set cache size limit (e.g., 50MB)
- [ ] Display offline map availability indicator
- [ ] Show "Limited map data" message when offline

---

### **PHASE 9: Performance Optimization** (Priority: MEDIUM)
**Goal:** Optimize bundle size and loading performance  
**Estimated Time:** 2-3 hours  
**Status:** 🔴 Not Started

#### 9.1 Code Splitting (1 hour)

**Requirements:**
- [ ] Implement React.lazy() for routes:
```javascript
// frontend/src/App.jsx
const Dashboard = lazy(() => import('./pages/Dashboard'));
const FieldManager = lazy(() => import('./pages/FieldManager'));
const ScanHistory = lazy(() => import('./pages/ScanHistory'));
```

- [ ] Lazy load heavy components:
  - Map components (Leaflet)
  - Image processing libraries
  - PDF generation (jsPDF)
  - Chart libraries (Recharts)
- [ ] Create loading fallback components
- [ ] Test lazy loading with network throttling

---

#### 9.2 Image Optimization (1 hour)

**Requirements:**
- [ ] Implement lazy loading for scan thumbnails:
```javascript
<img loading="lazy" src={thumbnail} alt="Scan" />
```

- [ ] Use Intersection Observer for custom lazy loading
- [ ] Implement progressive image loading (blur-up)
- [ ] Optimize image compression settings
- [ ] Generate multiple thumbnail sizes

---

#### 9.3 Bundle Optimization (1 hour)

**Requirements:**
- [ ] Analyze bundle size: `npm run build`
- [ ] Check build output in `dist/` folder
- [ ] Remove unused dependencies from package.json
- [ ] Enable tree shaking (automatic in Vite)
- [ ] Minimize external dependencies
- [ ] Split vendor chunks in vite.config.js:
```javascript
build: {
  rollupOptions: {
    output: {
      manualChunks: {
        'react-vendor': ['react', 'react-dom', 'react-router-dom'],
        'map-vendor': ['leaflet', 'react-leaflet'],
        'ui-vendor': ['lucide-react', 'framer-motion']
      }
    }
  }
}
```

**Target:** Bundle size < 500KB gzipped

---

### **PHASE 11: Accessibility & UX Polish** (Priority: MEDIUM)
**Goal:** Ensure app is accessible and user-friendly  
**Estimated Time:** 2-3 hours  
**Status:** 🔴 Not Started

#### 11.1 Accessibility Audit (1 hour)

**Requirements:**
- [ ] Install accessibility testing: `npm install -D @axe-core/react`
- [ ] Run Lighthouse accessibility audit
- [ ] Add ARIA labels to interactive elements
- [ ] Ensure keyboard navigation works:
  - Tab through forms
  - Escape to close modals
  - Arrow keys for map navigation
- [ ] Add focus indicators (visible outlines)
- [ ] Ensure color contrast meets WCAG AA standards
- [ ] Add alt text to all images
- [ ] Support screen readers

---

#### 11.2 Loading States (30 min)

**Requirements:**
- [ ] Add skeleton loaders for:
  - Field list
  - Scan history
  - Map loading
  - Image processing
- [ ] Show progress indicators for:
  - File uploads (percentage)
  - Image compression
  - API requests
- [ ] Disable submit buttons during loading
- [ ] Show loading spinner in buttons

---

#### 11.3 Error Handling UX (1 hour)

**Requirements:**
- [ ] Create user-friendly error messages:
  - "Unable to connect. Please check your internet."
  - "Image upload failed. Tap to retry."
  - "Field boundary must have at least 3 points."
- [ ] Add retry buttons for failed operations
- [ ] Show validation errors inline (red text below input)
- [ ] Toast notifications for success/error
- [ ] Handle API errors gracefully:
  - 401: Redirect to login
  - 404: "Resource not found"
  - 500: "Something went wrong. Please try again."

---

### **PHASE 12: Documentation** (Priority: LOW)
**Goal:** Document frontend setup and usage  
**Estimated Time:** 1-2 hours  
**Status:** 🔴 Not Started

#### 12.1 Frontend README (1 hour)

**File:** `frontend/README.md`

**Contents:**
- [ ] Project overview
- [ ] Prerequisites (Node.js version)
- [ ] Installation instructions
- [ ] Development server setup
- [ ] Available scripts (dev, build, test)
- [ ] Environment variables
- [ ] Project structure
- [ ] API integration guide
- [ ] Troubleshooting common issues

---

#### 12.2 Component Documentation (30 min)

**Requirements:**
- [ ] Add JSDoc comments to components
- [ ] Document component props
- [ ] Add usage examples
- [ ] Create component catalog (optional: Storybook)

---

#### 12.3 User Guide (30 min)

**File:** `docs/USER_GUIDE.md`

**Contents:**
- [ ] How to create an account
- [ ] How to add a field
- [ ] How to capture a scan
- [ ] How to view prescriptions
- [ ] How to export PDF reports
- [ ] Offline mode usage

---

### **PHASE 13: Deployment Preparation** (Priority: HIGH)
**Goal:** Deploy frontend to production  
**Estimated Time:** 2-3 hours  
**Status:** 🔴 Not Started

#### 13.1 Environment Configuration (30 min)

**Requirements:**
- [ ] Create `.env.production` file:
```bash
VITE_API_URL=https://nutriplot-ai-tj6g.onrender.com
VITE_SUPABASE_URL=your_supabase_url
VITE_SUPABASE_ANON_KEY=your_anon_key
```

- [ ] Update API base URL in frontend code
- [ ] Configure CORS on backend for frontend domain
- [ ] Test API integration with production backend

---

#### 13.2 Build Optimization (30 min)

**Requirements:**
- [ ] Run production build: `npm run build`
- [ ] Check build output size
- [ ] Test built app locally: `npm run preview`
- [ ] Verify all routes work
- [ ] Check for console errors
- [ ] Test on mobile devices

---

#### 13.3 Deploy to Vercel/Netlify (1 hour)

**Option A: Vercel (Recommended)**
```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
cd frontend
vercel

# Follow prompts:
# - Link to project
# - Set environment variables
# - Deploy
```

**Option B: Netlify**
```bash
# Install Netlify CLI
npm install -g netlify-cli

# Deploy
cd frontend
netlify deploy --prod

# Follow prompts
```

**Requirements:**
- [ ] Connect GitHub repository
- [ ] Configure build settings:
  - Build command: `npm run build`
  - Publish directory: `dist`
- [ ] Set environment variables in dashboard
- [ ] Configure custom domain (optional)
- [ ] Enable HTTPS (automatic)
- [ ] Test deployed app

---

#### 13.4 Post-Deployment (1 hour)

**Requirements:**
- [ ] Update CORS on backend to include frontend URL
- [ ] Test complete user journey on production:
  - Sign up
  - Create field
  - Capture scan
  - View prescription
  - Export PDF
- [ ] Monitor for errors (browser console, Sentry)
- [ ] Update documentation with deployment URLs
- [ ] Share app with stakeholders for testing

---

## 📝 Quick Reference

### API Documentation
- **Base URL:** https://nutriplot-ai-tj6g.onrender.com
- **Docs:** https://nutriplot-ai-tj6g.onrender.com/docs
- **Health:** https://nutriplot-ai-tj6g.onrender.com/api/v1/health

### Frontend Development
```bash
cd frontend
npm run dev          # Start dev server
npm run build        # Production build
npm run preview      # Test build locally
npm run test         # Run tests
```

### Key Endpoints for Frontend

**Authentication:**
- `POST /api/v1/auth/register` - Register user
- `POST /api/v1/auth/login` - Login user
- `GET /api/v1/auth/me` - Get current user

**Fields:**
- `POST /api/v1/fields` - Create field
- `GET /api/v1/fields` - List user's fields
- `GET /api/v1/fields/{id}` - Get field details

**Scans:**
- `POST /api/v1/scans` - Upload scan (multipart/form-data)
- `GET /api/v1/scans/field/{field_id}` - Get field scans
- `GET /api/v1/scans/{id}` - Get scan details

**Prescriptions:**
- `GET /api/v1/prescriptions/{field_id}` - Generate prescription

---

## 🎯 Total Estimated Time

| Phase | Time | Priority |
|-------|------|----------|
| Phase 7: Diagnostic Results | 4-6 hours | HIGH ⭐ |
| Phase 10: Testing | 4-5 hours | HIGH ⭐ |
| Phase 8: Offline Functionality | 3-4 hours | MEDIUM |
| Phase 9: Performance | 2-3 hours | MEDIUM |
| Phase 11: Accessibility | 2-3 hours | MEDIUM |
| Phase 12: Documentation | 1-2 hours | LOW |
| Phase 13: Deployment | 2-3 hours | HIGH ⭐ |
| **TOTAL** | **18-26 hours** | |

---

## ✅ Success Criteria

**Phase 7 Complete When:**
- [ ] User can view diagnosis results with confidence score
- [ ] User can see prescription calculations
- [ ] User can view scan history with trends
- [ ] User can export prescription as PDF

**Phase 10 Complete When:**
- [ ] 60%+ test coverage achieved
- [ ] All critical user flows tested
- [ ] No console errors in production build

**Phase 13 Complete When:**
- [ ] Frontend deployed to production
- [ ] Backend CORS configured for frontend
- [ ] Complete user journey works end-to-end
- [ ] App tested on desktop and mobile

---

## 🚀 Getting Started

**Current Status:** Phase 7 components built ✅ - Now ready for integration

**Next Action:** Integrate Phase 7 components into existing pages

### Step 1: Integration (30-60 min)
Integrate the newly created components:
- `PrescriptionPanel.jsx` → Add to `frontend/src/pages/Scans.jsx`
- `ScanHistory.jsx` → Add to Scans page or create dedicated history view

**Example Integration:**
```jsx
// In Scans.jsx
import PrescriptionPanel from '../components/PrescriptionPanel';
import ScanHistory from '../components/ScanHistory';

const [selectedField, setSelectedField] = useState(null);
const [isPanelOpen, setIsPanelOpen] = useState(false);

// Add "View Prescription" button to each scan/field
<button onClick={() => {
  setSelectedField(fieldId);
  setIsPanelOpen(true);
}}>
  View Prescription
</button>

// Add the panel component
<PrescriptionPanel
  fieldId={selectedField}
  isOpen={isPanelOpen}
  onClose={() => setIsPanelOpen(false)}
/>
```

### Step 2: Test with Backend (30 min)
```bash
cd frontend
npm run dev
```

Then test:
1. Create a field with boundary
2. Upload scan images
3. View prescription (should trigger API call)
4. Export PDF
5. Check scan history with trend chart

### Step 3: Review & Fix Issues
- Check browser console for errors
- Verify API responses match expected format
- Test mobile responsiveness
- Complete checklist in [PHASE_7_SUMMARY.md](./PHASE_7_SUMMARY.md)

Need help? Check:
- Backend API docs: https://nutriplot-ai-tj6g.onrender.com/docs
- Phase 7 Summary: PHASE_7_SUMMARY.md
- Frontend context: FRONTEND_CONTEXT.md

