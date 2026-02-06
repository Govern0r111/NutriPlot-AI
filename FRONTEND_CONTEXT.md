# NutriPlot AI - Frontend Development Context

## Latest Update: February 6, 2026

### What's Been Built

**Landing Page (Home.jsx)**
- Modern landing page with hero section, features, how-it-works, benefits, CTA, and footer
- Fully responsive design with mobile-first approach
- shadcn/ui component system with Tailwind CSS v4

**3D Animations**
- React Three Fiber integration for interactive 3D elements
- Floating leaf animations in hero and benefits sections
- Background ambient 3D spheres with particle effects
- Interactive 3D feature cards with hover effects
- Optimized for desktop (hidden on mobile for performance)

**Authentication System**
- Login and registration pages with form validation
- Auth context for global state management
- Protected routes for authenticated pages
- JWT token handling and API interceptors
- Dashboard page with feature cards

**UI Components**
- Button component with multiple variants (primary, secondary, destructive, outline, ghost, link)
- Sizes: default, sm, lg, icon
- Lucide React icons integrated throughout
- Framer Motion animations for smooth transitions

**Technical Setup**
- Vite 7.3.1 with React 19
- Tailwind CSS v4 with @tailwindcss/postcss
- Path aliases configured (@/ points to src/)
- React Router v7 for navigation
- Axios for API calls

### Project Structure
```
frontend/
├── src/
│   ├── components/
│   │   ├── 3d/              # 3D animation components
│   │   ├── ui/              # shadcn/ui components
│   │   └── ProtectedRoute.jsx
│   ├── context/
│   │   └── AuthContext.jsx
│   ├── lib/
│   │   └── utils.js         # Helper functions
│   ├── pages/
│   │   ├── Home.jsx         # Landing page
│   │   ├── Login.jsx
│   │   ├── Register.jsx
│   │   └── Dashboard.jsx
│   ├── services/
│   │   ├── api.js           # Axios instance
│   │   └── authService.js
│   ├── App.jsx
│   ├── index.css            # Tailwind + CSS variables
│   └── main.jsx
├── package.json
├── vite.config.js
└── tailwind.config.js
```

### Next Steps
- Field mapping with Leaflet
- Leaf scanning camera integration
- Prescription generation UI
- Backend API integration
