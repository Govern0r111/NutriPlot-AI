# NutriPlot AI - Complete Project Documentation Master Index

**Project Name:** NutriPlot AI - Precision Agriculture Platform  
**Project Type:** Web Application with AI/ML Integration  
**Team Size:** 4 Developers  
**Estimated Timeline:** 12-16 weeks (concurrent development)  
**Last Updated:** February 27, 2026

---

## ⚠️ Active Changes (Feb 27, 2026)

Three confirmed UX changes are in active implementation. Full details in `docs/context.md`.

| # | Change | Status |
|---|--------|--------|
| 1 | Post-login redirect to proper sidebar dashboard | Ready to implement |
| 2 | Replace Leaflet map drawing with drone/satellite image upload | Ready to implement |
| 3 | Dual-image scan flow (field image required, leaf image optional) | Ready to implement |

---

## 📋 Document Organization

This master document serves as the central index for all NutriPlot AI project documentation. Each team member has dedicated specification and build list files that comprehensively cover their responsibilities.

---

## 👥 Team Structure and Responsibilities

### Person 0 (You) - Frontend Development Lead
**Primary Focus:** User Interface, User Experience, Client-Side Logic  
**Tech Stack:** React.js, Vite, Tailwind CSS, browser-image-compression  
**Note:** Leaflet / react-leaflet / leaflet-draw removed — replaced by image upload flow.

**📄 Your Documentation:**
- **Technical Specification:** [fd.md](fd.md)
- **Build Checklist:** [build-list-frontend.md](build-list-frontend.md)
- **Active Changes:** [context.md](context.md)

**Key Deliverables:**
- Responsive web application (mobile-first)
- Drone/satellite image upload for field definition (replaces map drawing)
- Dual-image scan wizard (field image required + optional leaf image)
- Sidebar-based dashboard as post-login landing page
- Camera capture and image compression for leaf images
- Diagnostic results visualization
- PDF generation for prescriptions

---

### Person 1 - Backend API Development
**Primary Focus:** Server-Side Logic, API Endpoints, Business Rules  
**Tech Stack:** Python, FastAPI, SQLAlchemy, GeoAlchemy2

**📄 Their Documentation:**
- **Technical Specification:** [person1.md](person1.md)
- **Build Checklist:** [build-list-backend.md](build-list-backend.md)

**Key Deliverables:**
- RESTful API with authentication
- Field management endpoints (CRUD operations)
- Image upload and storage integration
- ML model inference integration
- Prescription calculation engine
- Geospatial query optimization

---

### Person 2 - Database and Storage Infrastructure
**Primary Focus:** Data Architecture, Persistence Layer, Storage Systems  
**Tech Stack:** PostgreSQL, PostGIS, Supabase, Alembic

**📄 Their Documentation:**
- **Technical Specification:** [person2.md](person2.md)
- **Build Checklist:** [build-list-database.md](build-list-database.md)

**Key Deliverables:**
- PostgreSQL database with PostGIS extension
- Complete schema design with geospatial types
- Database migrations using Alembic
- Row-Level Security policies
- Object storage configuration (Supabase Storage)
- Backup and recovery procedures

---

### Person 3 - Machine Learning and Computer Vision
**Primary Focus:** AI Model Development, Training, Inference Pipeline  
**Tech Stack:** Python, TensorFlow, Keras, MobileNetV2, Google Colab

**📄 Their Documentation:**
- **Technical Specification:** [person3.md](person3.md)
- **Build Checklist:** [build-list-ml.md](build-list-ml.md)

**Key Deliverables:**
- Trained CNN model for nutrient deficiency detection
- Three-class classifier (Healthy, Nitrogen, Potassium)
- Model achieving 85%+ validation accuracy
- Inference pipeline for backend integration
- Model documentation and performance metrics

---

## 🔄 Team Collaboration Workflow

**📄 Workflow Documentation:** [workflow.md](workflow.md)

This comprehensive guide covers:
- **Git and GitHub workflow** with feature branches
- **Pull request process** and code review standards
- **Environment standardization** across team
- **Communication protocols** (daily standups, dependency declaration)
- **Integration testing** strategies
- **Conflict resolution** procedures
- **Deployment strategy** (dev, staging, production)

**Critical Workflow Points:**
- ✅ All work happens on feature branches, never directly on main
- ✅ Pull requests require review before merging
- ✅ API contracts documented before implementation
- ✅ Database schema approved by Backend and ML teams
- ✅ Daily progress updates (asynchronous)
- ✅ Integration testing before milestone completion

---

## 📦 Project Repository Structure

```
nutriplot-ai/
├── .github/                    # GitHub workflows and templates
│   └── workflows/
│       └── ci.yml             # Continuous Integration configuration
├── frontend/                   # Person 0's workspace
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── README.md
├── backend/                    # Person 1's workspace
│   ├── routes/
│   ├── models/
│   ├── services/
│   ├── ml_engine.py           # ML integration module
│   ├── requirements.txt
│   └── README.md
├── database/                   # Person 2's workspace
│   ├── migrations/            # Alembic migrations
│   ├── scripts/               # SQL scripts
│   └── README.md
├── ml-model/                   # Person 3's workspace
│   ├── notebooks/             # Training notebooks
│   ├── data/                  # Dataset (not committed)
│   ├── nutriplot_model_v1.h5  # Trained model
│   ├── model_info.json        # Model metadata
│   └── README.md
├── docs/                       # Shared documentation
│   ├── api-contract.md        # API endpoint specifications
│   ├── decisions/             # Technical decision records
│   └── diagrams/              # Architecture diagrams
├── .gitignore                 # Files to exclude from version control
├── .env.example               # Template for environment variables
├── README.md                  # Project overview
├── desc.md                    # Original project description
├── fd.md                      # Frontend specification (Person 0)
├── person1.md                 # Backend specification
├── person2.md                 # Database specification
├── person3.md                 # ML specification
├── build-list-frontend.md     # Frontend checklist (Person 0)
├── build-list-backend.md      # Backend checklist
├── build-list-database.md     # Database checklist
├── build-list-ml.md           # ML checklist
├── workflow.md                # Team collaboration guide
└── PROJECT_MASTER.md          # This file
```

---

## 🎯 Project Phases and Milestones

### Milestone 1: Foundation (Weeks 1-3)
**Goal:** Basic infrastructure and development environment setup

**Person 0 (Frontend):**
- [ ] React + Vite project initialized
- [ ] Tailwind CSS configured
- [ ] Basic routing setup
- [ ] Authentication UI components

**Person 1 (Backend):**
- [ ] FastAPI project initialized
- [ ] Authentication endpoints implemented
- [ ] Database connection configured

**Person 2 (Database):**
- [ ] Supabase project created
- [ ] PostGIS enabled
- [ ] Initial schema migrations created
- [ ] Storage buckets configured

**Person 3 (ML):**
- [ ] Dataset acquired and organized
- [ ] Roboflow project configured
- [ ] Training environment (Colab) setup
- [ ] Data augmentation pipeline ready

**Integration Points:**
- Backend can connect to database
- Frontend can call authentication API
- Team Git workflow established

---

### Milestone 2: Core Features (Weeks 4-8)
**Goal:** Implement main functionality in each component

**Person 0 (Frontend):**
- [ ] Interactive map with drawing tools
- [ ] Field creation workflow complete
- [ ] Camera capture with compression
- [ ] Basic prescription display

**Person 1 (Backend):**
- [ ] Field management API (CRUD)
- [ ] Image upload to storage
- [ ] Scan creation endpoint
- [ ] Geospatial queries working

**Person 2 (Database):**
- [ ] All tables created with indexes
- [ ] Row-Level Security policies active
- [ ] Backup procedures documented
- [ ] Query performance optimized

**Person 3 (ML):**
- [ ] Model training completed
- [ ] Validation accuracy ≥85%
- [ ] Model exported (.h5 file)
- [ ] Inference pipeline implemented

**Integration Points:**
- Frontend can create fields via API
- Backend can store fields in database
- Image upload workflow complete
- ML model integrated with backend

---

### Milestone 3: Integration (Weeks 9-12)
**Goal:** Connect all components into working end-to-end system

**All Team Members:**
- [ ] Complete diagnostic workflow: capture → upload → analyze → prescribe
- [ ] Error handling throughout system
- [ ] Offline functionality (PWA)
- [ ] Performance optimization
- [ ] Security hardening

**Integration Testing:**
- [ ] User can register, login, access protected routes
- [ ] User can draw field and see calculated area
- [ ] User can capture image and receive diagnosis
- [ ] User can view prescription with calculations
- [ ] System works with poor connectivity

---

### Milestone 4: Polish and Deployment (Weeks 13-16)
**Goal:** Production-ready application

**All Team Members:**
- [ ] Comprehensive testing (unit, integration, E2E)
- [ ] Documentation complete
- [ ] Accessibility compliance
- [ ] Performance benchmarking
- [ ] Production deployment
- [ ] Monitoring and logging configured

**Final Deliverables:**
- [ ] Deployed application accessible via URL
- [ ] User documentation / help guide
- [ ] Technical documentation for maintenance
- [ ] Presentation-ready demo

---

## 🔗 Integration Points and Dependencies

### Frontend ⟷ Backend
**Interface:** RESTful API over HTTPS  
**Authentication:** JWT tokens in Authorization header  
**Data Format:** JSON  

**Critical Endpoints:**
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/fields` - Create field
- `GET /api/v1/fields` - List user's fields
- `POST /api/v1/scans` - Upload image and get diagnosis
- `GET /api/v1/prescriptions/{field_id}` - Get fertilizer prescription

**Coordination Required:**
- API contract review before implementation
- Error response format standardization
- CORS configuration for frontend domain

---

### Backend ⟷ Database
**Interface:** SQLAlchemy ORM with GeoAlchemy2 extension  
**Connection:** PostgreSQL connection string with SSL  
**Migrations:** Alembic version control  

**Critical Tables:**
- `fields` - Agricultural field boundaries
- `scans` - Diagnostic image records

**Coordination Required:**
- Schema finalization before backend implementation
- Index strategy for common queries
- Row-Level Security policy testing

---

### Backend ⟷ ML Model
**Interface:** Python function calls in ml_engine.py module  
**Data Flow:** Backend → Image bytes → ML Model → Prediction dictionary  

**Integration Module:** `ml_engine.py`
```python
def predict_deficiency(image_bytes):
    """
    Returns: {
        'class': 'nitrogen' | 'potassium' | 'healthy',
        'confidence': float (0-1)
    }
    """
```

**Coordination Required:**
- Model file placement in backend repository
- Error handling for model loading failures
- Performance testing (inference time < 1 second)

---

### Backend ⟷ Storage
**Interface:** Supabase Storage API  
**Authentication:** Service role key (server-side only)  
**Buckets:** leaf-scans, leaf-thumbnails  

**Coordination Required:**
- Storage bucket creation and policy setup
- URL generation for uploaded files
- Cleanup procedures for deleted scans

---

## 🧪 Testing Strategy

### Unit Testing
Each team member tests their own components:
- **Frontend:** React Testing Library, Vitest
- **Backend:** Pytest
- **Database:** SQL test scripts
- **ML:** Pytest for inference pipeline

**Target:** 70%+ code coverage

---

### Integration Testing
Cross-component testing:
- Frontend → Backend API calls
- Backend → Database queries
- Backend → ML inference
- Complete user workflows

**Tools:** Pytest for backend integration, Cypress/Playwright for E2E

---

### Performance Testing
- API response time: < 500ms (90th percentile)
- ML inference: < 1 second
- Frontend load time: < 3 seconds on 3G
- Database queries: < 100ms for common operations

**Tools:** Lighthouse, Apache Bench, EXPLAIN ANALYZE

---

## 🚀 Deployment Architecture

### Frontend Deployment
**Platform:** Vercel, Netlify, or similar  
**Build Command:** `npm run build`  
**Environment Variables:** API endpoint URL, Supabase anon key  

### Backend Deployment
**Platform:** Railway, Render, or AWS/GCP  
**Runtime:** Python 3.10+ with Uvicorn  
**Environment Variables:** Database URL, JWT secret, Supabase service key  

### Database
**Platform:** Supabase (managed PostgreSQL)  
**Backups:** Automated daily backups  
**Scaling:** Vertical scaling as needed  

### Storage
**Platform:** Supabase Storage  
**CDN:** Optional CloudFlare for global distribution  

---

## 📊 Success Metrics

### Technical Metrics
- ✅ System uptime: 99%+
- ✅ API response time: < 500ms (p90)
- ✅ ML model accuracy: 85%+
- ✅ Frontend Lighthouse score: 90+
- ✅ Zero critical security vulnerabilities

### User Experience Metrics
- ✅ Field creation: < 2 minutes
- ✅ Image analysis: < 5 seconds end-to-end
- ✅ Offline functionality works reliably
- ✅ Mobile experience is smooth (no jank)

### Project Metrics
- ✅ All milestones completed on schedule
- ✅ Documentation complete and up-to-date
- ✅ No blocking bugs in production
- ✅ Team velocity maintained throughout project

---

## 🛠️ Development Tools and Accounts Needed

### Required Accounts
- [ ] GitHub account (all team members)
- [ ] Supabase account (Person 2, share with team)
- [ ] Google account for Colab (Person 3)
- [ ] Kaggle account (Person 3)
- [ ] Roboflow account (Person 3)
- [ ] Deployment platform account (Person 0 or designated deployer)

### Recommended Tools
- **Code Editor:** VS Code (with extensions for your language)
- **API Testing:** Postman or Thunder Client
- **Database Client:** pgAdmin or DBeaver
- **Git GUI:** GitHub Desktop, GitKraken, or command line
- **Communication:** Slack, Discord, or Microsoft Teams
- **Project Management:** GitHub Projects, Trello, or Notion

---

## 📚 Learning Resources

### For Frontend Development
- React Documentation: https://react.dev
- Leaflet Documentation: https://leafletjs.com
- Tailwind CSS: https://tailwindcss.com
- PWA Guide: https://web.dev/progressive-web-apps/

### For Backend Development
- FastAPI Documentation: https://fastapi.tiangolo.com
- SQLAlchemy Documentation: https://docs.sqlalchemy.org
- PostGIS Guide: https://postgis.net/docs/

### For Database Work
- PostgreSQL Tutorial: https://www.postgresqltutorial.com
- Supabase Documentation: https://supabase.com/docs
- PostGIS Introduction: https://postgis.net/workshops/

### For Machine Learning
- TensorFlow Tutorials: https://www.tensorflow.org/tutorials
- MobileNet Guide: https://ai.googleblog.com/2018/04/mobilenetv2-next-generation-of-on.html
- Keras Documentation: https://keras.io

---

## 🐛 Troubleshooting and Support

### When Things Go Wrong

**Git Conflicts:**
1. Don't panic
2. Read the conflict markers carefully
3. Ask the person who wrote the conflicting code
4. Test after resolving
5. See [workflow.md](workflow.md) for detailed resolution steps

**Integration Failures:**
1. Check API contract documentation
2. Verify environment variables are set correctly
3. Check CORS configuration
4. Review server logs for errors
5. Test with Postman before blaming frontend/backend

**Database Connection Issues:**
1. Verify connection string format
2. Check SSL mode is set correctly
3. Verify IP allowlist (Supabase may restrict access)
4. Test connection with psql command line

**ML Model Issues:**
1. Verify model file exists and is not corrupted
2. Check TensorFlow version matches training version
3. Verify image preprocessing matches training
4. Check for out-of-memory errors

---

## 📝 Change Log and Version History

### v1.0 - Initial Documentation (February 6, 2026)
- Created all specification documents
- Created all build checklists
- Created workflow guide
- Created master index document

*(Future versions will be documented here)*

---

## 🎓 Project Philosophy

**Agile and Iterative:** We build incrementally, testing frequently, and adjusting based on learnings.

**Communication First:** When in doubt, ask. No question is too small. Waiting days to clarify something is always worse than asking immediately.

**Documentation Matters:** Future you (and your teammates) will thank present you for clear documentation.

**Quality Over Speed:** A well-tested feature delivered a day late is better than a buggy feature delivered on time.

**Learning Together:** This is a complex project. We will all learn. Share what you learn with the team.

---

## 🎉 Project Vision

NutriPlot AI aims to make precision agriculture accessible to farmers of all scales by combining cutting-edge computer vision with intuitive geospatial interfaces. By the end of this project, we will have built a complete, production-ready application that can genuinely help farmers optimize fertilizer application, reduce costs, and improve crop yields.

This is not just a portfolio project—this is software that could have real impact.

Let's build something great. 🚀🌱

---

**Next Steps:**
1. Read your assigned specification file ([fd.md](fd.md) for you)
2. Review your build checklist ([build-list-frontend.md](build-list-frontend.md))
3. Read the [workflow.md](workflow.md) for collaboration procedures
4. Set up your development environment (Phase 1 of your build list)
5. Attend kickoff meeting to align on timeline and dependencies
6. Start building! 🔨
