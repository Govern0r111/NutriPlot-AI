# Phase 1: Supabase Setup - Step by Step Guide

**Current Status:** Ready to begin Phase 1  
**Prerequisites:** All code is ready in the `database/` folder

---

## What We're Going to Do

In Phase 1, we'll:
1. Create a Supabase account
2. Set up a new project
3. Get database credentials
4. Enable PostGIS extension
5. Test the connection

---

## Step 1: Create Supabase Account

### 1.1 Sign Up
1. Open your browser and go to: https://supabase.com
2. Click **"Start your project"** or **"Sign Up"**
3. Sign up using:
   - GitHub account (recommended), OR
   - Email and password

### 1.2 Verify Email
- Check your email inbox
- Click the verification link
- You'll be redirected to Supabase dashboard

---

## Step 2: Create New Project

### 2.1 Create Organization (if first time)
1. You'll be prompted to create an organization
2. Enter organization name: `nutriplot-ai` (or your preference)
3. Click **Create organization**

### 2.2 Create New Project
1. Click **"New Project"** button
2. Fill in project details:
   - **Name:** `nutriplot-dev` (for development)
   - **Database Password:** Create a strong password
     - **IMPORTANT:** Save this password securely!
     - Example: `NutriPlot2026!Dev#Secure`
   - **Region:** Select closest to you (e.g., US East, Europe West)
   - **Pricing Plan:** Free (sufficient for development)

3. Click **"Create new project"**

### 2.3 Wait for Setup
- Project initialization takes ~2 minutes
- You'll see a progress indicator
- Don't close the browser tab!

---

## Step 3: Get Database Credentials

Once project is ready:

### 3.1 Get Database Connection Info
1. In your Supabase dashboard, click **Settings** (gear icon)
2. Click **Database** in the left sidebar
3. Scroll to **"Connection info"** section
4. Note down these values:

```
Host: db.xxxxxxxxxxxxxx.supabase.co
Database name: postgres
Port: 5432
User: postgres
Password: [the password you set earlier]
```

### 3.2 Get API Credentials
1. Still in **Settings**, click **API** in left sidebar
2. Find the **"Project API keys"** section
3. Note down these values:

```
Project URL: https://xxxxxxxxxxxxxx.supabase.co
anon public: eyJh... (long string)
service_role: eyJh... (long string - KEEP SECRET!)
```

### 3.3 Copy Your Connection String
In the Database settings, find **"Connection string"** section:
- Select **URI** tab
- Copy the connection string
- It looks like: `postgresql://postgres:[YOUR-PASSWORD]@db.xxx.supabase.co:5432/postgres`

---

## Step 4: Configure Environment Variables

### 4.1 Create .env File
1. Open terminal in your project
2. Navigate to database folder:
   ```powershell
   cd database
   ```

3. Create .env file from example:
   ```powershell
   Copy-Item .env.example .env
   ```

4. Open `.env` in your editor:
   ```powershell
   notepad .env
   ```

### 4.2 Fill in Your Credentials
Replace the placeholder values with your actual credentials:

```env
# Supabase Database Connection
SUPABASE_DB_HOST=db.xxxxxxxxxxxxxx.supabase.co
SUPABASE_DB_PORT=5432
SUPABASE_DB_NAME=postgres
SUPABASE_DB_USER=postgres
SUPABASE_DB_PASSWORD=YourActualPasswordHere

# Supabase API
SUPABASE_URL=https://xxxxxxxxxxxxxx.supabase.co
SUPABASE_ANON_KEY=eyJhbGc...your-anon-key-here
SUPABASE_SERVICE_KEY=eyJhbGc...your-service-key-here

# Database Pool Configuration (keep defaults)
DATABASE_POOL_SIZE=5
DATABASE_MAX_OVERFLOW=10
DATABASE_POOL_TIMEOUT=30
DATABASE_POOL_RECYCLE=3600

# Development Settings (keep defaults)
DATABASE_ECHO=false
DATABASE_QUERY_TIMEOUT=30000
```

Save and close the file.

---

## Step 5: Enable PostGIS Extension

### 5.1 Open SQL Editor
1. In Supabase dashboard, click **SQL Editor** in left sidebar
2. Click **"New query"**

### 5.2 Run PostGIS Setup
Copy and paste this SQL:

```sql
-- Enable PostGIS extension for spatial data
CREATE EXTENSION IF NOT EXISTS postgis;

-- Verify installation
SELECT PostGIS_Version();
```

3. Click **"Run"** or press `Ctrl+Enter`
4. You should see output showing PostGIS version (e.g., "3.3.3")

---

## Step 6: Test Database Connection

### 6.1 Install Python Dependencies
In your terminal (from database folder):

```powershell
pip install -r requirements.txt
```

This installs:
- alembic
- psycopg2-binary
- SQLAlchemy
- GeoAlchemy2
- python-dotenv

### 6.2 Test Connection
Run the health check script:

```powershell
python scripts\health_check.py
```

**Expected output:**
```
============================================================
NutriPlot AI - Database Health Check
============================================================
✓ Configuration validated

1. Checking database connection...
   ✓ Database connection successful

2. Checking PostGIS extension...
   ✓ PostGIS is installed: 3.3.3

3. Checking required tables...
   ✗ Table 'fields' missing
   ✗ Table 'scans' missing

... (tables not created yet - that's OK!)
```

Don't worry if tables are missing - we'll create them in Phase 2!

---

## Step 7: Verify Configuration

### 7.1 Check Connection String
Test Python can load your config:

```powershell
python -c "from config import DatabaseConfig; print('Host:', DatabaseConfig.SUPABASE_DB_HOST); print('Config OK!')"
```

Should print your host and "Config OK!"

### 7.2 Security Check
Make sure .env is in .gitignore:

```powershell
# Check if .env is ignored
git status
```

You should NOT see `.env` in the list. If you do:
```powershell
echo ".env" >> .gitignore
```

---

## ✅ Phase 1 Checklist

Mark these off as you complete them:

- [ ] Created Supabase account
- [ ] Created new project (nutriplot-dev)
- [ ] Saved database password securely
- [ ] Copied database connection details
- [ ] Copied API credentials (anon & service keys)
- [ ] Created database/.env file
- [ ] Filled in all credentials in .env
- [ ] Enabled PostGIS extension
- [ ] Ran SQL to verify PostGIS
- [ ] Installed Python dependencies
- [ ] Tested database connection successfully
- [ ] Verified .env is in .gitignore

---

## 🎉 Success Criteria

Phase 1 is complete when:
- ✅ Supabase project is running
- ✅ PostGIS extension enabled
- ✅ Environment variables configured
- ✅ Python can connect to database
- ✅ Health check shows connection successful

---

## Next Steps

Once Phase 1 is complete, we'll move to Phase 2:
- Run database migrations
- Create tables and indexes
- Apply security policies
- Set up storage buckets

---

## Troubleshooting

### Can't connect to database?
- Double-check password in .env (no quotes, no extra spaces)
- Verify host matches exactly from Supabase dashboard
- Make sure project is fully initialized (not still setting up)

### PostGIS not found?
- Run the CREATE EXTENSION command again in SQL Editor
- Wait a minute and try again
- Contact Supabase support if issue persists

### Python import errors?
- Make sure you're in the database folder
- Run: `pip install -r requirements.txt` again
- Check Python version: `python --version` (should be 3.8+)

---

## 📞 Need Help?

- Check [database/SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed instructions
- Review [database/README.md](README.md) for comprehensive documentation
- Supabase docs: https://supabase.com/docs

---

**Let me know when Phase 1 is complete, and we'll move to Phase 2!** 🚀
