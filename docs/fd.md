# Frontend Development Specification - NutriPlot AI

---

## ⚠️ REVISION — February 27, 2026 (UX Pivot)

This document has been updated to reflect a major product direction change.

**What changed:**
1. **No more map boundary drawing.** The Leaflet / leaflet-draw / Turf.js map polygon flow for defining field boundaries has been removed. Users now upload drone or satellite images directly to represent their field.
2. **Post-login redirect fixed.** After login, users land on `/dashboard` with the full sidebar layout, not the old placeholder page.
3. **New dual-image scan flow.** Users upload a field (drone/satellite) image first. They are then offered the option to add a close-up leaf photo for nutrient prescription generation — or skip to field-health-only analysis.

**See `docs/context.md` for complete change descriptions, rationale, alternative approaches, and implementation order.**

---

## Your Role: Frontend Architecture Lead

You are responsible for building the entire user-facing interface of NutriPlot AI. This encompasses the visual design, user interactions, image upload components, camera integration, and the complete user experience flow. Your work will be the primary touchpoint between farmers and the advanced technology running behind the scenes.

---

## Technology Stack Overview

### Core Framework Selection

Your primary framework will be React.js, specifically utilizing Vite as the build tool rather than Create React App. The rationale behind this choice is performance-oriented—Vite provides Hot Module Replacement that is significantly faster during development, which is crucial when you're iterating on complex map components that can otherwise slow down the development process substantially.

### Styling and Design System

The styling architecture will be built entirely on Tailwind CSS. This utility-first CSS framework allows for rapid prototyping of responsive grid layouts, which is essential given that your application must function seamlessly across mobile devices (used in the field) and desktop computers (used for farm management and planning). Tailwind's just-in-time compiler will ensure that your production bundle only includes the CSS classes you actually use, keeping the application lightweight.

### ~~Mapping and Geospatial Visualization Engine~~ — REMOVED (Feb 27, 2026)

> **DEPRECATED:** React-Leaflet, leaflet-draw, and Turf.js are no longer used for the primary field-definition workflow. Do not add new code against these libraries. Existing components in `components/map/` are kept for reference but should not be imported in new pages.

**Replacement:** Users upload drone or satellite images directly. The image IS the field definition. No polygon drawing required. See the **FieldImageUpload Component** section below.

### State Management Architecture

Given that your application has moderate state complexity—managing user authentication status, field data, scan results, and UI state—you should avoid over-engineering with Redux. Instead, implement a combination of React Context API for global state like authentication and user preferences, and consider Zustand as a lightweight alternative for more complex state scenarios where Context API's re-render behavior might cause performance issues.

Zustand is particularly well-suited because it allows you to create stores without the boilerplate of Redux while providing excellent TypeScript support and middleware for persistence.

### Progressive Web App Capabilities

This is perhaps the most critical technical requirement that is often overlooked in agricultural technology projects. Farmers do not always have reliable cellular connectivity in remote field locations. Your application MUST function offline after the initial load.

You will implement this using the Vite PWA Plugin, which generates a service worker that caches your application shell—the HTML, CSS, and JavaScript files that make up your interface. This means that even if a farmer loses internet connection while walking to a distant corner of their property, the application will continue to function. They can capture images, which will be queued for upload once connectivity is restored.

---

## Design System and Visual Language

### Color Palette Philosophy

The visual design must reflect the agricultural context while maintaining high readability in challenging outdoor lighting conditions. Many agricultural applications fail because their designers don't consider that farmers will be using these tools in direct sunlight, where low-contrast interfaces become completely illegible.

Your primary action color is Emerald-600 (hex #059669). This shade was specifically chosen because it psychologically connects to healthy vegetation and growth, creating a subconscious association between using your application and crop health. Use this for all primary action buttons, success indicators, and healthy zone markers on the map.

For text and critical UI elements, use Slate-900 (hex #0f172a). This very dark shade provides maximum contrast against light backgrounds, ensuring readability even when the screen brightness is reduced to conserve battery in field conditions.

Alert conditions, particularly areas of nutrient deficiency, should be marked with Rose-600 (hex #e11d48). This red tone is universally understood as indicating a problem requiring attention, but it's not so saturated that it causes alarm or is difficult to read.

The background should use Stone-50 (hex #fafaf9) rather than pure white. Pure white backgrounds cause excessive glare in bright outdoor conditions and lead to eye fatigue. This slightly warmer tone is significantly more comfortable for extended use.

### Typography System

Your typography needs to serve two distinct purposes: creating hierarchy and trust in the interface, and ensuring absolute clarity when displaying critical numerical data.

For headings, navigation elements, and labels, use either Inter or Montserrat typeface. These geometric sans-serif fonts convey modernity and professionalism. They should be set at weights of 600 (SemiBold) or 700 (Bold) to create clear visual hierarchy.

For displaying data—particularly critical numbers like fertilizer dosages, area measurements, and confidence scores—you must use a monospace font. Implement either JetBrains Mono or Roboto Mono. The reason this is non-negotiable is that proportional fonts (where different numbers have different widths) can cause numbers to "jump" when values update, making it difficult for users to track changes. A farmer who sees "12.5 kg" needs to be absolutely certain those numbers are correct, and monospace presentation reinforces accuracy and precision.

---

## Critical Component Architecture

### ~~The FieldMap Component~~ — REPLACED (Feb 27, 2026)

> **REPLACED BY:** `FieldImageUpload` component below. The FieldMap polygon drawing interface is no longer the primary field-definition method.

---

### The FieldImageUpload Component — Primary Field Definition Interface

This is the entry point for adding a new field. Instead of drawing on a map, the user uploads an aerial image that represents their field.

#### Supported Image Types

Accept `image/jpeg`, `image/png`, `image/webp`, and `image/tiff`. Drone images are often exported as high-resolution JPEGs or GeoTIFFs. Maximum file size: 50 MB (drone images can be large).

#### Upload Interface

Implement a drag-and-drop zone with a clear visual drop target. A click anywhere in the zone opens the native file picker. On mobile, this also allows selecting from camera roll (which may contain drone app exports).

After selection, display:
- Full preview of the image (fit to container, aspect ratio preserved)
- File name, size, and detected resolution
- A form below for: field name, crop type, location label (text, not coordinates), and notes

#### Image Compression

Drone images can be 20–50 MB. Apply the same browser-image-compression pipeline used for leaf images. Target max dimension 2048px for field images (higher than leaf images because spatial detail matters). Compress to ~85% quality JPEG.

#### Interactive Polygon Drawing Tool (DEPRECATED)

> This section kept for historical reference only. Do NOT implement for new fields flow.

For your specific use case, you will primarily enable the polygon tool. The user workflow is: they tap a series of points on the map to define the corners and edges of their field. As they add each point, Leaflet Draw displays a dynamic line showing where the next edge would be drawn. Once they close the polygon (by clicking back to the starting point or using the "Finish" button), the polygon becomes a fixed shape.

You must implement validation on the polygon. Disallow polygons with fewer than three points (which are not valid shapes). You should also detect and prevent self-intersecting polygons—situations where the user has drawn edges that cross each other, creating an invalid geometric shape.

#### Real-Time Area Calculation

The moment a polygon is completed, you need to display its area to the user immediately. This cannot wait for backend processing—it must be instantaneous.

Implement this using the Turf.js library, which is the industry-standard JavaScript library for geospatial calculations. Specifically, you will use the turf.area() function, passing it the polygon's coordinate array.

The critical detail here is coordinate systems. Leaflet gives you coordinates in latitude and longitude (geographic coordinates), but area calculations need to account for the Earth's curvature. Turf.js handles this automatically, calculating the geodesic area and returning it in square meters.

You then need to convert this to units that make sense for your user. If they're in the United States, display acres (1 acre = 4046.86 square meters). For most other regions, display hectares (1 hectare = 10,000 square meters). Implement a user preference setting to allow them to choose their preferred unit.

Display this prominently: "Field Area: 2.5 acres (1.01 hectares)".

#### Handling Map Tiles and Offline Considerations

OpenStreetMap tiles are loaded dynamically as the user pans and zooms. By default, these require an internet connection. However, you can implement limited offline functionality by configuring your service worker to cache tiles as they're loaded. This means if the user views their field while connected, those specific map tiles will be available offline.

Be aware that caching an entire region's worth of tiles would consume massive storage space, so this must be limited to recently viewed areas.

---

### ~~The ZoneManager Component~~ — DEPRECATED (Feb 27, 2026)

> **DEPRECATED:** ZoneManager relied on a drawn polygon boundary to place zones inside. Since polygon drawing has been removed, ZoneManager is no longer used in active pages. Keep the file for reference.

---

### The ScanWizard Component — Dual-Image Upload Flow

This replaces the ZoneManager as the primary analysis trigger. It orchestrates a two-step upload process.

#### Step 1 — Field Image (Required)

User uploads (or selects from previously uploaded fields) a drone or satellite image. This image is the subject of the field health analysis.

- Show large drag-and-drop upload zone
- Allow selecting from existing field library (link to Fields page)
- Display preview with "Looks good, continue →" confirmation

#### Step 2 — Leaf Image (Optional)

Heading: "Want a fertilizer prescription? Add a leaf close-up."

Sub-text explanation: "A close-up photo of an affected leaf helps the AI generate a specific fertilizer recommendation."

Two clearly labelled options:
1. **[Upload Leaf Image]** — opens file picker or camera capture
2. **[Skip — Field Analysis Only]** — proceeds without leaf image

If the user chooses Skip, a subtle note is shown in the results: "Prescription not generated — no leaf image provided."

#### Step Indicators

Show a simple "Step 1 of 2" / "Step 2 of 2" progress indicator. Include a Back button on Step 2. Submit is available on Step 2 regardless of whether a leaf image was added.

#### Zone State Management (Retained Concept)

Scan results still carry a visual health state:
- **Processing** (amber pulsing): backend is analyzing
- **Healthy** (green): no deficiency detected in field image
- **Deficient** (red): deficiency detected; badge shows type (N, P, K)
- **Prescription Available** (blue): leaf image was provided and prescription generated

These states are shown on scan cards in the Scans history list.

---

### The CameraCapture Component - Image Acquisition Interface

This component handles image capture for **leaf images** (close-up, Step 2 of ScanWizard). Drone/satellite images are uploaded from files, not captured with the camera.

#### Mobile-First Camera Integration

On mobile devices, you leverage the HTML5 file input with the capture attribute set to "environment". This specifically requests the rear-facing camera, which is what users will naturally use to photograph plants in front of them.

The implementation is straightforward HTML but requires careful UX consideration. When the user taps the "Capture" button, you trigger the file input's click event, which launches the device's native camera interface. The user takes a photo, and it's returned to your application as a file object.

#### Image Compression Pipeline - Critical Performance Optimization

This is where many agriculture applications fail in real-world deployment. Farmers will be using modern smartphones that default to capturing images at very high resolutions—often 12 megapixels or higher, resulting in file sizes of 5-10 MB per image.

If you attempt to upload these massive files over a rural cellular connection (often 3G or weak 4G signal), uploads will be painfully slow or fail entirely. Users will abandon your application.

The solution is client-side image compression before upload. Integrate the browser-image-compression npm package. Configure it to resize images to a maximum dimension of 1280 pixels (which retains sufficient detail for leaf disease analysis) and compress to approximately 80% quality JPEG.

This typically reduces a 10 MB image to under 1 MB—a 10x reduction—while retaining all medically relevant visual features. The user experiences near-instant uploads instead of waiting 30-60 seconds per image.

#### Image Preview and Retake Workflow

After capturing or selecting an image, display it prominently so the user can verify it's clear, properly focused, and shows the relevant part of the plant. Provide a "Retake" button that allows them to discard and recapture without penalty.

This quality control at capture time prevents wasted backend processing on blurry or irrelevant images.

---

### The PrescriptionPanel Component - Results Presentation

This is the culmination of the entire diagnostic workflow—presenting actionable intelligence to the user.

#### Slide-Up Modal Design Pattern

On mobile devices, implement this as a bottom sheet that slides up over the map, similar to Google Maps result cards. This keeps the field context visible in the background while bringing the results into focus.

On desktop screens where there's more horizontal space, implement this as a persistent right sidebar that appears when results are available.

#### Information Architecture and Content Hierarchy

The information must be presented in order of importance and actionability:

Primary heading: The diagnosis in plain language. "Nitrogen Deficiency Detected" or "Healthy - No Action Required".

Confidence indicator: Display the AI model's confidence score, but translate it into user-friendly language. Don't just show "0.87" which means nothing to most users. Show "High Confidence (87%)" with a visual indicator like a filled bar or checkmarks.

The calculation breakdown: This is critical for user trust. Show your math transparently:
- Field size: 2.5 acres
- Recommended application rate: 40 kg per acre
- Total requirement: 2.5 × 40 = 100 kg of Urea fertilizer

Visual reference: If possible, include a small reference image showing what nitrogen deficiency looks like, helping educate the user for future manual scouting.

Action buttons: Provide immediate next steps—"Download Prescription PDF", "Share with Agronomist", "Save to Field History".

#### PDF Generation for Offline Documentation

Farmers need physical documentation to provide to workers applying fertilizer or to keep in records for compliance purposes.

Implement PDF generation using the jsPDF library directly in the browser. The generated PDF should include:
- Field map with the analyzed zone highlighted
- The diagnosis and confidence score
- The complete fertilizer prescription with calculations shown
- Date and time of analysis
- A QR code that links back to the digital record in your application

This PDF is generated client-side, so it works even offline, and can be printed or shared via any mechanism the user prefers.

---

## Progressive Web App Implementation - Offline Functionality

### Service Worker Strategy

When you configure Vite PWA, you'll define a caching strategy for different types of assets:

App shell (HTML, CSS, JavaScript): Cache-first strategy. These files are cached during the app's first load and served from cache on subsequent visits. They're only updated when a new version is deployed.

Map tiles: Network-first with cache fallback. The app tries to fetch fresh tiles but falls back to cached versions if offline.

API responses: Network-first for data freshness, but implement appropriate error handling for offline scenarios.

### Offline Data Queue

When a user captures an image while offline, you cannot simply fail. Instead, implement an offline queue using IndexedDB.

Store the compressed image and associated metadata (field ID, zone coordinates, timestamp) in IndexedDB. Display a visual indicator that the scan is "pending upload".

When the device regains connectivity, implement a background sync mechanism that automatically processes the queue, uploading pending scans without user intervention.

Provide a "Pending Uploads" section in the UI where users can see queued items and their status.

---

## Responsive Design Considerations

### Mobile-First Breakpoint Strategy

Your design must work flawlessly on mobile devices as small as 375px wide (iPhone SE) up to desktop monitors 1920px or wider.

Implement Tailwind's responsive utilities with these breakpoints:
- Default (mobile): Vertical layout, full-width components, larger touch targets
- Tablet (768px+): Begin introducing two-column layouts where appropriate
- Desktop (1024px+): Three-column layouts, persistent sidebars, hover interactions

### Touch Target Sizing

All interactive elements—buttons, map controls, pins—must be at least 44×44 pixels. This is the minimum size recommended for reliable touch input, especially for users wearing gloves or working with sun glare.

---

## Performance Optimization Requirements

### Code Splitting

Implement React.lazy() to split your application into route-based chunks. The map component and its heavy dependencies (Leaflet, Turf.js) should only load when the user navigates to the field mapping interface, not on the initial app load.

### Image Optimization Beyond Compression

In addition to compressing uploaded images, implement lazy loading for any images displayed in the UI using the loading="lazy" attribute on img tags.

### Monitoring and Performance Budgets

Integrate Lighthouse CI into your development workflow. Set performance budgets:
- First Contentful Paint: under 1.5 seconds
- Largest Contentful Paint: under 2.5 seconds
- Total bundle size: under 500 KB gzipped

---

## Integration Points with Backend Systems

You will be consuming several API endpoints provided by the backend team:

Authentication endpoints: For login, registration, and token refresh.

Field management endpoints: For creating, retrieving, updating, and deleting field polygons.

Diagnostic endpoint: For uploading compressed images and receiving analysis results.

Prescription retrieval endpoint: For fetching historical prescriptions and field scan records.

You must implement proper error handling for each of these. Network requests can fail for many reasons, especially in agricultural settings with poor connectivity. Display meaningful error messages and provide retry mechanisms.

---

## Testing Strategy

You need to test across multiple dimensions:

Unit testing: Test individual components in isolation using React Testing Library. Focus on components with complex logic like area calculations.

Integration testing: Test complete user flows—from drawing a field to receiving a prescription—in a simulated environment.

Cross-browser testing: Ensure compatibility with Safari (iOS), Chrome (Android), and desktop browsers.

Real-world device testing: Before considering your work complete, test on actual devices in outdoor lighting conditions. Colors that look perfect on a monitor often appear washed out or illegible in sunlight.

---

## Accessibility Requirements

Your application must be usable by farmers with various levels of tech literacy and potential disabilities:

Ensure all interactive elements are keyboard accessible for desktop users.

Provide sufficient color contrast (WCAG AA standard minimum).

Include alt text for all informational images.

Ensure the map interface can be controlled by screen readers by providing proper ARIA labels on custom controls.

---

## Deployment Considerations

Your production build must be optimized for:

Fast loading on slow networks: Implement aggressive code splitting and asset optimization.

Reliable caching: Configure service worker caching to allow repeat visits to load instantly.

CDN distribution: Your static assets should be served from a CDN for global performance.

Version management: Implement a mechanism to prompt users to refresh when a new version is deployed, preventing them from using stale cached versions.

---

Your frontend is the critical interface between complex geospatial and AI technology and the farmers who need to use it. Every design decision should prioritize clarity, reliability, and usability in challenging field conditions.
