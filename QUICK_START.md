# 🚀 Backend Setup Guide - Quick Start

## Step 1: Install Dependencies ✅ DONE!

All Python packages are now installed except TensorFlow (we're using a mock ML model for now).

---

## Step 2: Get FREE Supabase Account (5 minutes)

### Why Supabase?
- ✅ **100% FREE tier**: 500MB database + 1GB file storage
- ✅ No credit card required
- ✅ PostgreSQL with PostGIS extension
- ✅ Built-in authentication
- ✅ File storage buckets

### Setup Instructions:

1. **Go to https://supabase.com**
   - Click "Start your project"
   - Sign up with GitHub, Google, or email

2. **Create New Project**
   - Project name: `nutriplot-ai`
   - Database password: Choose a strong password (save it!)
   - Region: Choose closest to you
   - Click "Create new project" (takes 2 minutes)

3. **Get Your Credentials**
   
   **A) API Keys:**
   - Left sidebar → ⚙️ Settings → API
   - Copy these values:
     - `Project URL` → This is your `SUPABASE_URL`
     - `anon public` key → This is your `SUPABASE_KEY`
   
   **B) Database Connection:**
   - Left sidebar → ⚙️ Settings → Database
   - Scroll to "Connection string" section
   - Select "URI" tab
   - Copy the connection string
   - Replace `[YOUR-PASSWORD]` with your database password
   - This is your `DATABASE_URL`

4. **Enable PostGIS Extension**
   - Left sidebar → 🗄️ SQL Editor
   - Click "+ New query"
   - Paste: `CREATE EXTENSION IF NOT EXISTS postgis;`
   - Click "Run"

5. **Create Storage Buckets**
   - Left sidebar → 📦 Storage
   - Click "New bucket"
   - Name: `leaf-scans`
   - Public: ✅ Yes
   - Click "Create bucket"
   - Repeat for `leaf-thumbnails`

---

## Step 3: Update Your .env File

Open `backend/.env` and replace these values:

```env
# Replace these with your actual Supabase values:
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@db.YOUR_PROJECT_REF.supabase.co:5432/postgres
SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
SUPABASE_KEY=your_actual_anon_key_here
```

---

## Step 4: Start the Backend

```bash
cd backend
python start.py
```

You should see:
```
✅ Database connection successful!
✅ Supabase client initialized
🚀 Backend running on http://localhost:8000
📚 API docs: http://localhost:8000/docs
```

---

## Step 5: Test Everything

1. Backend: http://localhost:8000/docs
2. Frontend: http://localhost:5174/
3. Click "Add Your First Field" → Map should load!

---

## Troubleshooting

### "Unable to access location"
- **Fixed!** The app now works without location permission
- You can manually pan the map to your location

### "Connection refused" 
- Make sure backend is running: `cd backend && python start.py`
- Check DATABASE_URL is correct in .env

### "Authentication failed"
- Verify SUPABASE_URL and SUPABASE_KEY in .env
- Check you're using the `anon public` key, not service role

---

## 🎉 You're Done!

The frontend is already running on http://localhost:5174/
Start the backend and you're ready to go!
