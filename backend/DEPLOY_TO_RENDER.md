# 🚀 Deploy NutriPlot AI Backend to Render.com

**Estimated Time:** 10-15 minutes  
**Cost:** $0 (Free tier)  
**Requirements:** GitHub account

---

## 📋 Pre-Deployment Checklist

Before deploying, ensure these files exist in your `backend/` folder:

- ✅ `requirements.txt` - Python dependencies
- ✅ `main.py` - FastAPI application entry point
- ✅ `.env` - Environment variables (DO NOT COMMIT THIS!)
- ✅ `start.py` - Startup script
- ✅ All backend code in `backend/` folder

---

## 🔧 Step 1: Prepare Your Repository

### 1.1 Create `.gitignore` (if not exists)

Create `backend/.gitignore`:

```gitignore
# Environment variables - NEVER commit this!
.env
.env.local
.env.production

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
*.egg-info/
dist/
build/

# Virtual environment
venv/
.venv/
env/

# IDE
.vscode/
.idea/
*.swp
*.swo

# Database
*.db
*.sqlite

# Logs
*.log

# OS
.DS_Store
Thumbs.db
```

### 1.2 Push to GitHub

```bash
git add .
git commit -m "Prepare backend for Render deployment"
git push origin main
```

---

## 🌐 Step 2: Deploy to Render.com

### 2.1 Sign Up / Log In

1. Go to **https://render.com**
2. Click **"Get Started for Free"**
3. Sign up with your GitHub account (easiest option)
4. Authorize Render to access your repositories

### 2.2 Create New Web Service

1. Click **"New +"** (top right)
2. Select **"Web Service"**
3. Connect your GitHub repository:
   - Search for your repository name: `NurtiPlot AI` or similar
   - Click **"Connect"**

### 2.3 Configure the Web Service

Fill in these settings:

| Setting | Value |
|---------|-------|
| **Name** | `nutriplot-backend` (or any name you want) |
| **Region** | Choose closest to you (or leave default) |
| **Branch** | `main` (or your default branch) |
| **Root Directory** | `backend` (IMPORTANT: This points to the backend folder) |
| **Runtime** | `Python 3` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `uvicorn main:app --host 0.0.0.0 --port $PORT` |
| **Plan** | Select **"Free"** |

Click **"Advanced"** to expand more options (we'll add environment variables next).

---

## 🔐 Step 3: Add Environment Variables

In the **Advanced** section, click **"Add Environment Variable"** and add ALL of these:

### Required Variables:

```env
# Database
DATABASE_URL = postgresql://postgres:YOUR_PASSWORD@db.oluudlrdyevturvbrhvq.supabase.co:5432/postgres

# JWT
JWT_SECRET_KEY = 9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c3b2a1f0e9d8c7b6a5f4e3d2c1b0a9f8e
JWT_ALGORITHM = HS256
JWT_EXPIRATION_HOURS = 24

# Supabase
SUPABASE_URL = https://oluudlrdyevturvbrhvq.supabase.co
SUPABASE_KEY = eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im9sdXVkbHJkeWV2dHVydmJyaHZxIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzA3MjkxMjAsImV4cCI6MjA4NjMwNTEyMH0.grmyjqOTpxN2s6ZI0_I4xj1Z6an60nCbjiHDyq92Obo
SUPABASE_SERVICE_KEY = your-service-role-key-here

# CORS (IMPORTANT: Add your Render URL after deployment)
CORS_ORIGINS = http://localhost:5173,http://localhost:5174,https://your-frontend.vercel.app
CORS_ORIGIN_REGEX = ^https://([a-zA-Z0-9-]+\.)*vercel\.app$

# App Config
APP_NAME = NutriPlot AI API
DEBUG = False

# Storage
STORAGE_BUCKET_SCANS = leaf-scans
STORAGE_BUCKET_THUMBNAILS = leaf-thumbnails

# ML Model
MODEL_PATH = ../ml/models/nutriplot_model_v1.h5
REQUIRE_REAL_MODEL = true
MODEL_VERSION = 1.0.0
CONFIDENCE_THRESHOLD = 0.7

# File Upload
MAX_UPLOAD_SIZE = 10485760
ALLOWED_EXTENSIONS = .jpg,.jpeg,.png,.webp
```

**⚠️ IMPORTANT:**
- Get `DATABASE_URL` password from Supabase: Settings → Database → Password
- Get `SUPABASE_SERVICE_KEY` from Supabase: Settings → API → service_role key
- Set `DEBUG = False` for production!
- Ensure `ml/models/nutriplot_model_v1.h5` exists in the repository (tracked in Git LFS)
- Set Render **Health Check Path** to `/api/v1/health`
- Ensure your real frontend origin is in `CORS_ORIGINS` (or use `CORS_ORIGIN_REGEX` for Vercel previews)

### 3.1 Render Health Check Path

In Render dashboard for your web service:
1. Go to **Settings**
2. Find **Health Check Path**
3. Set it to: `/api/v1/health`
4. Save changes

This avoids noisy `HEAD /` 405 logs and checks real API readiness.

---

## 🚀 Step 4: Deploy!

1. Review all settings
2. Click **"Create Web Service"**
3. Wait 5-10 minutes for initial build and deploy
4. Watch the logs for any errors

### Expected Log Output:

```
==> Downloading dependencies
==> Installing dependencies
==> Building application
==> Starting service
INFO: Started server process
INFO: Uvicorn running on http://0.0.0.0:10000
```

---

## ✅ Step 5: Verify Deployment

### 5.1 Get Your Backend URL

After deployment, you'll see:
- Your app URL: `https://nutriplot-backend.onrender.com`

### 5.2 Test the API

1. Open your backend URL in browser: `https://nutriplot-backend.onrender.com`
2. You should see: `{"message": "Welcome to NutriPlot AI API"}`
3. Test API docs: `https://nutriplot-backend.onrender.com/docs`

### 5.3 Update CORS

Go back to Render dashboard:
1. Click on your service
2. Environment tab
3. Edit `CORS_ORIGINS`
4. Add your backend URL: `https://nutriplot-backend.onrender.com`
5. Add your frontend URL when deployed
6. Click "Save Changes"

---

## 🔄 Step 6: Update Frontend

The frontend team needs to update `frontend/.env`:

```env
# OLD (local):
VITE_API_URL=http://localhost:8000/api/v1

# NEW (production):
VITE_API_URL=https://nutriplot-backend.onrender.com/api/v1
```

**OR** use environment-aware config:

```javascript
// frontend/src/config.js
const API_URL = import.meta.env.VITE_API_URL || 
  (import.meta.env.DEV 
    ? 'http://localhost:8000/api/v1' 
    : 'https://nutriplot-backend.onrender.com/api/v1');

export { API_URL };
```

---

## 🐛 Troubleshooting

### Issue: "Build Failed"

**Check:**
- Root directory is set to `backend`
- `requirements.txt` exists in backend folder
- All dependencies are valid

**Solution:**
```bash
# Test locally first:
cd backend
pip install -r requirements.txt
python start.py
```

### Issue: "Application Failed to Start"

**Check Logs:**
1. Render dashboard → Your service → "Logs"
2. Look for error messages

**Common causes:**
- Missing environment variables
- Wrong start command
- Database connection failed

**Solution:**
- Verify all environment variables are set
- Check DATABASE_URL has correct password
- Ensure Supabase database is accessible

### Issue: "CORS Error" from Frontend

**Solution:**
1. Add both frontend AND backend URLs to `CORS_ORIGINS`
2. Format: `https://frontend.vercel.app,https://backend.onrender.com`
3. Separate with commas, NO spaces

### Issue: "Service is Slow / Times Out"

**Reason:** Free tier sleeps after 15 minutes of inactivity

**Solutions:**
- First request after sleep takes ~30 seconds (cold start)
- Use a "ping service" to keep it awake (optional)
- Upgrade to paid tier ($7/month) for always-on

---

## ⚡ Step 7: Continuous Deployment (Auto-Deploy)

**Already configured!** 🎉

Every time you push to GitHub:
1. `git push origin main`
2. Render automatically:
   - Detects the push
   - Rebuilds the app
   - Deploys new version
   - Takes ~5 minutes

**Check deployment status:**
- Render dashboard → Your service → "Events" tab

---

## 📊 Monitoring & Maintenance

### View Logs
```
Render Dashboard → Your Service → "Logs" tab
```

### Check Metrics
```
Render Dashboard → Your Service → "Metrics" tab
```

### Restart Service
```
Render Dashboard → Your Service → "Manual Deploy" → "Deploy latest commit"
```

---

## 🎁 Free Tier Limits

| Resource | Limit |
|----------|-------|
| **RAM** | 512 MB |
| **CPU** | Shared |
| **Build Minutes** | 500 minutes/month |
| **Bandwidth** | 100 GB/month |
| **Sleep** | After 15 min inactivity |
| **Cold Start** | ~30 seconds |

**Enough for:** Small to medium projects with moderate traffic

---

## 🔒 Security Checklist

- ✅ Never commit `.env` file to GitHub
- ✅ Use environment variables for all secrets
- ✅ Set `DEBUG = False` in production
- ✅ Keep `JWT_SECRET_KEY` secret and random
- ✅ Restrict CORS to your frontend domains only
- ✅ Use HTTPS URLs only (Render provides this automatically)

---

## 📝 Summary

After deployment, you'll have:

✅ **Backend API**: `https://nutriplot-backend.onrender.com`  
✅ **API Docs**: `https://nutriplot-backend.onrender.com/docs`  
✅ **Auto-deploy**: Push to GitHub → Auto deploy  
✅ **Free hosting**: No credit card required  
✅ **SSL/HTTPS**: Automatic  

---

## 🆘 Need Help?

**Render Support:**
- Docs: https://render.com/docs
- Community: https://community.render.com

**Team Questions:**
- Check deployment logs first
- Share error messages with team
- Test locally before deploying

---

## ✅ Deployment Checklist

Use this checklist to verify everything:

- [ ] GitHub repository is up to date
- [ ] `.env` is in `.gitignore` (not committed)
- [ ] `requirements.txt` is complete
- [ ] Signed up on Render.com with GitHub
- [ ] Created new Web Service
- [ ] Set root directory to `backend`
- [ ] Added all environment variables
- [ ] Got Supabase database password
- [ ] Set `DEBUG = False`
- [ ] Deployed successfully
- [ ] Verified API at `/docs`
- [ ] Updated CORS origins
- [ ] Frontend team has new API URL
- [ ] Tested API calls from frontend

---

**Good luck with deployment! 🚀**

If you encounter issues, share the error logs with the team.
