# Backend Setup Guide - Google Sign-In with Supabase

## 📋 Overview
This guide walks you through setting up the NutriPlot AI backend with Google OAuth authentication using Supabase.

## ✅ What's Been Configured

The following components have been created:

### 1. **Dependencies** (`requirements.txt`)
- ✅ Supabase Python SDK (`supabase==2.9.0`)
- ✅ GoTrue library for authentication (`gotrue==2.9.1`)
- ✅ All other required packages

### 2. **Configuration** (`config.py`)
- ✅ Supabase URL and keys
- ✅ Google OAuth credentials
- ✅ JWT settings
- ✅ CORS settings

### 3. **Authentication Infrastructure**
- ✅ **Schemas** (`schemas/auth.py`) - Request/response models
- ✅ **Supabase Client** (`utils/supabase_client.py`) - Connection management
- ✅ **Auth Service** (`services/auth_service.py`) - Business logic
- ✅ **Auth Routes** (`routes/auth.py`) - API endpoints
- ✅ **Auth Middleware** (`utils/auth_middleware.py`) - Protected route helpers

### 4. **API Endpoints**
- `POST /api/v1/auth/register` - Email/password registration
- `POST /api/v1/auth/login` - Email/password login
- `POST /api/v1/auth/google` - Google OAuth authentication
- `POST /api/v1/auth/refresh` - Refresh access token
- `POST /api/v1/auth/logout` - Logout user
- `GET /api/v1/auth/me` - Get current user
- `POST /api/v1/auth/password-reset` - Request password reset

---

## 🚀 Setup Steps

### **STEP 1: Install Python Dependencies**

```powershell
cd "NutriPlot-AI-main\backend"
pip install -r requirements.txt
```

Or with virtual environment (recommended):

```powershell
cd "NutriPlot-AI-main\backend"

# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate

# Install dependencies
pip install -r requirements.txt
```

---

### **STEP 2: Configure Supabase**

#### A. Create Supabase Project
1. Go to https://supabase.com and sign in
2. Click "New Project"
3. Fill in:
   - **Name**: NutriPlot-AI
   - **Database Password**: (save securely!)
   - **Region**: Choose closest to you
4. Click "Create new project"

#### B. Get API Credentials
1. In Supabase dashboard → **Settings** → **API**
2. Copy these values:
   - **Project URL**: `https://xxxxx.supabase.co`
   - **anon public** key
   - **service_role** key (DO NOT expose to frontend!)

#### C. Enable Google Provider
1. In Supabase → **Authentication** → **Providers**
2. Toggle **Google** to ON
3. You'll need Google OAuth credentials (next step)

---

### **STEP 3: Configure Google OAuth**

#### A. Create Google Cloud Project
1. Go to https://console.cloud.google.com/
2. Create new project or select existing
3. Enable "Google+ API" (if needed)

#### B. Configure OAuth Consent Screen
1. **APIs & Services** → **OAuth consent screen**
2. Choose **External**
3. Fill in:
   - App name: "NutriPlot AI"
   - User support email: your email
   - Developer contact: your email
4. Save and continue through screens

#### C. Create OAuth Credentials
1. **APIs & Services** → **Credentials**
2. Click **Create Credentials** → **OAuth client ID**
3. Application type: **Web application**
4. Name: "NutriPlot AI Backend"
5. **Authorized redirect URIs**:
   ```
   https://YOUR-PROJECT-REF.supabase.co/auth/v1/callback
   ```
6. Click **Create**
7. Copy **Client ID** and **Client Secret**

#### D. Add to Supabase
1. Go back to Supabase → **Authentication** → **Providers** → **Google**
2. Paste Client ID and Client Secret
3. Click **Save**

---

### **STEP 4: Update Environment Variables**

Edit `backend/.env` file with your credentials:

```env
# Supabase Configuration
SUPABASE_URL=https://YOUR-PROJECT-REF.supabase.co
SUPABASE_KEY=your-anon-public-key-here
SUPABASE_SERVICE_KEY=your-service-role-key-here

# Google OAuth Configuration
GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret

# JWT Configuration (generate secure secret)
JWT_SECRET_KEY=generate-with-openssl-rand-hex-32

# Database (if using Supabase, you can leave default or use Supabase DB)
DATABASE_URL=postgresql://postgres:password@db.project.supabase.co:5432/postgres
```

**Generate secure JWT secret:**
```powershell
# On Windows with PowerShell
-join ((48..57) + (65..90) + (97..122) | Get-Random -Count 32 | % {[char]$_})
```

---

### **STEP 5: Database Setup (Optional)**

If you want user profiles in Supabase, run this SQL in **Supabase SQL Editor**:

```sql
-- Create profiles table
CREATE TABLE IF NOT EXISTS profiles (
  id UUID REFERENCES auth.users ON DELETE CASCADE PRIMARY KEY,
  email TEXT,
  full_name TEXT,
  avatar_url TEXT,
  role TEXT DEFAULT 'user',
  created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL,
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- Enable Row Level Security
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;

-- Users can view their own profile
CREATE POLICY "Users can view own profile" 
  ON profiles FOR SELECT 
  USING (auth.uid() = id);

-- Users can update their own profile
CREATE POLICY "Users can update own profile" 
  ON profiles FOR UPDATE 
  USING (auth.uid() = id);

-- Auto-create profile on user signup
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
  INSERT INTO public.profiles (id, email, full_name, avatar_url)
  VALUES (
    NEW.id,
    NEW.email,
    NEW.raw_user_meta_data->>'full_name',
    NEW.raw_user_meta_data->>'avatar_url'
  );
  RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

CREATE TRIGGER on_auth_user_created
  AFTER INSERT ON auth.users
  FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();
```

---

### **STEP 6: Run the Backend**

```powershell
cd "NutriPlot-AI-main\backend"

# Make sure virtual environment is activated
.\venv\Scripts\Activate

# Run the server
python main.py
```

Or with uvicorn:
```powershell
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs (Swagger UI)
- **ReDoc**: http://localhost:8000/redoc

---

## 🧪 Test the API

### Using Swagger UI (Recommended)
1. Open http://localhost:8000/docs
2. Try the `/auth/register` endpoint
3. Try the `/auth/login` endpoint
4. Copy the `access_token` from response
5. Click "Authorize" button, enter: `Bearer YOUR_TOKEN`
6. Try protected `/auth/me` endpoint

### Using cURL

**Register:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123",
    "full_name": "Test User"
  }'
```

**Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'
```

**Get Current User:**
```bash
curl -X GET http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 🔧 How Google Sign-In Works

### Flow Diagram:
```
Frontend                  Backend                     Supabase
   |                         |                            |
   |-- 1. User clicks      --|                            |
   |   "Google Sign-In"      |                            |
   |                         |                            |
   |-- 2. Redirects to ------+--------------------------> |
   |   Google OAuth          |                            |
   |                         |                            |
   |<- 3. Google returns ----|                            |
   |   id_token              |                            |
   |                         |                            |
   |-- 4. POST /auth/google -|                            |
   |   {id_token}            |                            |
   |                         |                            |
   |                         |-- 5. Verify token -------> |
   |                         |                            |
   |                         |<- 6. User + Session  <---- |
   |                         |                            |
   |<- 7. Return tokens  ----|                            |
   |   {access_token}        |                            |
```

### Backend Implementation:
1. Frontend gets Google ID token from OAuth flow
2. Frontend sends token to `/api/v1/auth/google`
3. Backend calls Supabase `sign_in_with_id_token()`
4. Supabase verifies token with Google
5. Supabase creates/updates user
6. Supabase returns session tokens
7. Backend returns tokens to frontend

---

## 🛡️ Protecting Routes

Use the middleware to protect routes:

```python
from fastapi import APIRouter, Depends
from utils.auth_middleware import get_current_user

router = APIRouter()

@router.get("/protected")
async def protected_route(user = Depends(get_current_user)):
    """Only authenticated users can access"""
    return {
        "message": f"Hello {user.email}",
        "user_id": user.id
    }
```

---

## 📝 Environment Variables Reference

| Variable | Description | Required |
|----------|-------------|----------|
| `SUPABASE_URL` | Your Supabase project URL | ✅ Yes |
| `SUPABASE_KEY` | Supabase anon public key | ✅ Yes |
| `SUPABASE_SERVICE_KEY` | Supabase service role key | ⚠️ Backend only |
| `GOOGLE_CLIENT_ID` | Google OAuth client ID | ✅ Yes |
| `GOOGLE_CLIENT_SECRET` | Google OAuth secret | ✅ Yes |
| `JWT_SECRET_KEY` | Secret for signing JWTs | ✅ Yes |
| `DATABASE_URL` | PostgreSQL connection string | Optional |

---

## 🐛 Troubleshooting

### "Supabase client initialization failed"
- Check SUPABASE_URL and SUPABASE_KEY in `.env`
- Verify Supabase project is active

### "Invalid Google token"
- Verify Google OAuth is enabled in Supabase
- Check redirect URIs match exactly
- Ensure Client ID/Secret are correct

### "Authorization header missing"
- Include `Authorization: Bearer <token>` header
- Token from login/register response

### Import errors
- Run `pip install -r requirements.txt`
- Activate virtual environment

---

## ✨ Next Steps

1. ✅ Install dependencies
2. ✅ Configure Supabase credentials
3. ✅ Set up Google OAuth
4. ✅ Update `.env` file
5. ✅ Run backend server
6. ✅ Test endpoints in Swagger UI
7. 🔜 Create additional routes (fields, scans, etc.)
8. 🔜 Connect frontend to backend
9. 🔜 Deploy to production

---

## 📚 Additional Resources

- [Supabase Auth Docs](https://supabase.com/docs/guides/auth)
- [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/)
- [Google OAuth Setup](https://developers.google.com/identity/protocols/oauth2)

---

**Need help?** Check the `/docs` endpoint at http://localhost:8000/docs for interactive API documentation!
