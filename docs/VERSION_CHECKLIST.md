# NutriPlot AI - Team Version Checklist

**Purpose:** Ensure all 4 team members have identical development environment versions to avoid compatibility issues.

**Last Updated:** February 6, 2026

---

## ✅ Required Software Versions

### Core Tools (All Team Members)

| Tool | Required Version | Check Command | Download Link |
|------|------------------|---------------|---------------|
| **Git** | `2.47.0` or higher | `git --version` | https://git-scm.com/downloads |
| **VS Code** | Latest Stable | N/A | https://code.visualstudio.com/ |

---

## 👨‍💻 Person 0: Frontend Developer

### Node.js & Package Manager
| Tool | Required Version | Check Command | Download Link |
|------|------------------|---------------|---------------|
| **Node.js** | `22.22.0` (Required for Vite 7.x) | `node --version` | https://nodejs.org/ |
| **npm** | `10.9.0` or higher | `npm --version` | Included with Node.js |

**⚠️ Important:** Vite 7.x requires Node.js 20.19+ or 22.12+. Version 22.22.0 is recommended.

### Frontend Dependencies (Install after project setup)
```bash
cd frontend
npm install
```

**Key Package Versions (will be in package.json):**
- React: `^18.3.0` or latest
- Vite: `^7.3.1` (requires Node.js 22.22.0+)
- Tailwind CSS: `^4.1.0` or latest
- @tailwindcss/postcss: `^4.1.0` (required for Tailwind v4+)
- Leaflet: `^1.9.4` or latest
- React-Leaflet: `^4.2.1` or latest
- React Router DOM: `^7.5.0` or latest
- Axios: `^1.7.0` or latest

### Browser Requirements
- Chrome/Edge: Latest version
- Firefox: Latest version (for testing)
- Mobile browsers: iOS Safari, Chrome Mobile

---

## 🔧 Person 1: Backend Developer

### Python Environment
| Tool | Required Version | Check Command | Installation |
|------|------------------|---------------|--------------|
| **Python** | `3.13.3` | `python --version` | https://www.python.org/downloads/ |
| **pip** | `25.1.1` or higher | `python -m pip --version` | Included with Python |

### Python Virtual Environment Setup
```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### Backend Dependencies (Install in virtual environment)
```bash
pip install -r requirements.txt
```

**Key Package Versions (will be in requirements.txt):**
- FastAPI: `^0.115.0` or latest
- Uvicorn: `^0.32.0` or latest
- SQLAlchemy: `^2.0.0` or latest
- GeoAlchemy2: `^0.15.0` or latest
- Psycopg2-binary: `^2.9.9` or latest
- Pydantic: `^2.10.0` or latest
- PyJWT: `^2.9.0` or latest
- Passlib: `^1.7.4` or latest
- Shapely: `^2.0.6` or latest
- Pillow: `^11.0.0` or latest

### API Testing Tools
- Postman or Thunder Client (VS Code extension)
- HTTPie: `pip install httpie` (optional)

---

## 🗄️ Person 2: Database Engineer

### Database System
| Tool | Required Version | Check Command | Download Link |
|------|------------------|---------------|---------------|
| **PostgreSQL** | `15.x` or `16.x` | `psql --version` | https://www.postgresql.org/download/ |
| **PostGIS Extension** | `3.4.x` or latest | `SELECT PostGIS_Version();` in psql | Included with PostgreSQL installer |

### Database Tools
- **pgAdmin 4**: Latest version (GUI tool)
- **DBeaver**: Latest version (alternative GUI)

### Python for Migrations
| Tool | Required Version | Check Command |
|------|------------------|---------------|
| **Python** | `3.13.3` | `python --version` |
| **pip** | `25.1.1` or higher | `python -m pip --version` |

### Database-Related Python Packages
```bash
pip install psycopg2-binary sqlalchemy alembic geoalchemy2
```

### Supabase Account
- Sign up at: https://supabase.com
- Project should be created by admin (Person 0)
- Connection details shared via team communication

---

## 🤖 Person 3: ML Engineer

### Python & ML Environment
| Tool | Required Version | Check Command | Installation |
|------|------------------|---------------|--------------|
| **Python** | `3.13.3` or `3.11.x` | `python --version` | https://www.python.org/downloads/ |
| **pip** | `25.1.1` or higher | `python -m pip --version` | Included with Python |

**Note:** TensorFlow may have specific Python version requirements. Python 3.11.x is recommended if 3.13.3 has compatibility issues.

### ML Dependencies (Install in virtual environment)
```bash
cd ml-model
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

**Key ML Package Versions:**
- TensorFlow: `^2.17.0` or latest stable
- NumPy: `^1.26.0` or latest compatible with TensorFlow
- Pillow: `^11.0.0` or latest
- Matplotlib: `^3.9.0` or latest
- Scikit-learn: `^1.5.0` or latest
- OpenCV (cv2): `^4.10.0` or latest

### GPU Support (Optional but Recommended)
- CUDA Toolkit: `12.x` (for NVIDIA GPUs)
- cuDNN: Compatible version with CUDA
- TensorFlow-GPU: Will be installed if GPU detected

### Development Tools
- Jupyter Notebook: `pip install jupyter`
- VS Code Python extension

---

## 📋 Verification Checklist

### Step 1: Core Tools (Everyone)
- [ ] Git installed and version verified
- [ ] VS Code installed
- [ ] GitHub account created and added to repository
- [ ] Repository cloned locally: `git clone https://github.com/Govern0r111/NutriPlot-AI.git`

### Step 2: Role-Specific Setup

#### Person 0 (Frontend) - Additional Checks:
- [ ] Node.js `20.18.0` installed
- [ ] npm `10.9.0` or higher installed
- [ ] Can run: `npm --version` successfully
- [ ] Browser DevTools accessible

#### Person 1 (Backend) - Additional Checks:
- [ ] Python `3.13.3` installed
- [ ] pip `25.1.1` or higher installed
- [ ] Virtual environment created successfully
- [ ] Can activate virtual environment
- [ ] Postman or API testing tool installed

#### Person 2 (Database) - Additional Checks:
- [ ] PostgreSQL `15.x` or `16.x` installed
- [ ] PostGIS extension enabled
- [ ] pgAdmin or DBeaver installed
- [ ] Can connect to local PostgreSQL
- [ ] Python `3.13.3` installed (for migrations)
- [ ] Supabase account created

#### Person 3 (ML) - Additional Checks:
- [ ] Python `3.13.3` or `3.11.x` installed
- [ ] pip working correctly
- [ ] Virtual environment created
- [ ] Can import tensorflow successfully
- [ ] GPU detected (if available): `python -c "import tensorflow as tf; print(tf.config.list_physical_devices('GPU'))"`
- [ ] Jupyter installed and working

---

## 🔄 Version Synchronization Process

### When Starting Work (Daily)
```bash
# 1. Pull latest changes
git checkout main
git pull origin main

# 2. Create your feature branch
git checkout -b feature/your-feature-name

# 3. Activate environment (if applicable)
# Frontend:
cd frontend && npm install

# Backend/ML:
cd backend  # or ml-model
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

### Before Submitting Pull Request
- [ ] All dependencies installed from latest requirements files
- [ ] Code runs on your machine without errors
- [ ] Tests pass (if applicable)
- [ ] No hardcoded paths or environment-specific code

---

## 🆘 Troubleshooting

### Python Version Issues
**Problem:** `pip` not working or wrong Python version
```bash
# Solution: Use Python module directly
python -m pip --version
python -m pip install <package>
```

### Node.js Version Issues
**Problem:** Need different Node.js version or Vite compatibility error
```bash
# Solution 1: Use winget (Windows)
winget install --id OpenJS.NodeJS.22

# Solution 2: Use nvm (Node Version Manager)
# Windows: Install nvm-windows from GitHub
# Mac/Linux: Install nvm
nvm install 22.22.0
nvm use 22.22.0

# After updating, refresh PATH in current terminal:
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
node --version  # Should show v22.22.0
```

### PostgreSQL Not Found
**Problem:** `psql` command not recognized
```bash
# Solution: Add to PATH or use full path
# Windows: C:\Program Files\PostgreSQL\15\bin\psql
# Or reinstall PostgreSQL and check "Add to PATH" option
```

### TensorFlow Installation Issues
**Problem:** TensorFlow fails to install on Python 3.13.3
```bash
# Solution: Use Python 3.11.x instead
# Download Python 3.11.10 from python.org
# Create virtual environment with 3.11
py -3.11 -m venv venv
```

### Virtual Environment Not Activating
**Problem:** PowerShell execution policy blocks activation
```powershell
# Solution: Change execution policy (run as Administrator)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

## 📝 Updating This Checklist

**When to update:**
- Major version upgrades decided by team
- New dependencies added to project
- Security patches required

**How to update:**
1. Create branch: `git checkout -b update/version-checklist`
2. Edit this file: `VERSION_CHECKLIST.md`
3. Update version numbers and add notes
4. Commit and create Pull Request
5. Notify all team members after merge

---

## 🔐 Environment Variables

**Each person needs these files (NOT in Git):**

### Person 0 (Frontend) - `.env.local`
```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_SUPABASE_URL=<from admin>
VITE_SUPABASE_ANON_KEY=<from admin>
```

### Person 1 (Backend) - `.env`
```env
DATABASE_URL=postgresql://user:password@localhost:5432/nutriplot
JWT_SECRET_KEY=<generate-strong-secret>
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24
SUPABASE_URL=<from admin>
SUPABASE_KEY=<from admin>
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

### Person 2 (Database) - `.env`
```env
DATABASE_URL=postgresql://user:password@localhost:5432/nutriplot
SUPABASE_URL=<from admin>
SUPABASE_SERVICE_KEY=<from admin>
```

### Person 3 (ML) - `.env`
```env
MODEL_PATH=./models/nutriplot_model.h5
DATASET_PATH=./datasets/training_data
```

**⚠️ NEVER commit .env files to Git! They are in .gitignore**

---

## 📞 Team Communication

**For version conflicts or issues:**
1. Post in team chat/Slack/Discord
2. Tag relevant person (admin = Person 0)
3. Include error message and output of version check commands
4. Wait for team decision before making changes

**Weekly sync:** Check if everyone is on same versions during standup

---

## ✅ Quick Start Commands

### Person 0 (Frontend)
```bash
node --version          # Should show: v22.22.0
npm --version           # Should show: 10.9.0 or higher
cd frontend
npm install
npm run dev             # Server at http://localhost:5173/
```

### Person 1 (Backend)
```bash
python --version        # Should show: Python 3.13.3
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

### Person 2 (Database)
```bash
psql --version          # Should show: PostgreSQL 15.x or 16.x
python --version        # Should show: Python 3.13.3
# Connect to database
psql -U postgres -d nutriplot
```

### Person 3 (ML)
```bash
python --version        # Should show: Python 3.13.3 or 3.11.x
cd ml-model
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
jupyter notebook        # For development
python -c "import tensorflow; print(tensorflow.__version__)"
```

---

## 📊 Version History

| Date | Updated By | Changes | Reason |
|------|------------|---------|--------|
| 2026-02-06 | Person 0 (Admin) | Initial version | Project setup |
| 2026-02-06 | Person 0 (Admin) | Updated Node.js to 22.22.0, Vite to 7.3.1, Tailwind to v4 | Vite 7.x compatibility |

---

**Need help?** Contact admin (Person 0) or post in team channel.
