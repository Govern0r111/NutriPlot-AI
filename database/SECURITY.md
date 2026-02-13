# Security Guidelines - NutriPlot AI Database

**Last Updated**: February 13, 2026  
**Security Level**: Production-Ready  
**Compliance**: OWASP Top 10, CWE Top 25

---

## Table of Contents

1. [Access Control](#access-control)
2. [SQL Injection Prevention](#sql-injection-prevention)
3. [Data Encryption](#data-encryption)
4. [Row Level Security (RLS)](#row-level-security-rls)
5. [API Key Management](#api-key-management)
6. [Security Checklist](#security-checklist)
7. [Incident Response](#incident-response)

---

## Access Control

### Database User Permissions

Supabase provides three types of credentials, each with different permission levels:

#### 1. **postgres** User (Database Owner)
- **Purpose**: Administrative tasks, migrations, schema changes
- **Access Level**: FULL (Superuser)
- **Usage**: 
  - Running migrations with Alembic
  - Creating/modifying tables, indexes, functions
  - Database maintenance tasks
- **⚠️ NEVER expose to client-side**
- **⚠️ Only use in server-side scripts**
- **Storage**: Environment variables on server only

#### 2. **Service Role Key** (Server-Side)
- **Purpose**: Backend API operations, bypassing RLS when needed
- **Access Level**: HIGH (Can bypass RLS policies)
- **Usage**:
  - Backend API authentication
  - Server-side operations requiring full data access
  - Admin operations
- **⚠️ NEVER expose to client-side**
- **⚠️ NEVER commit to Git**
- **Storage**: Environment variables on server only

#### 3. **Anon Key** (Client-Side Safe)
- **Purpose**: Client-side operations with RLS enforcement
- **Access Level**: LIMITED (RLS policies enforced)
- **Usage**:
  - Frontend/mobile app authentication
  - Public API access
  - User-scoped operations
- **✓ Safe for client-side use**
- **✓ Can be in frontend code**
- **Note**: RLS policies automatically restrict access to user's own data

---

### Which Key to Use Where

| Operation | Key to Use | Reasoning |
|-----------|------------|-----------|
| Frontend React app | **Anon Key** | RLS enforces user isolation |
| Backend API routes | **Service Role** | May need admin operations |
| Database migrations | **postgres** | Schema modifications |
| Admin dashboard | **Service Role** | Full data access needed |
| Mobile app | **Anon Key** | RLS enforces user isolation |
| CLI scripts | **postgres** | Direct database access |

---

### Current Permissions Audit

✅ **postgres user**: Used only in `.env` files (never committed)  
✅ **Service Role Key**: Stored in `.env` files (never committed)  
✅ **Anon Key**: Safe for frontend use  
✅ **RLS enabled**: All tables protected  
✅ **No hardcoded credentials**: All from environment variables

---

## SQL Injection Prevention

### The Problem

SQL injection occurs when user input is directly concatenated into SQL queries:

```python
# ❌ VULNERABLE - Never do this!
user_input = request.args.get('field_name')
query = f"SELECT * FROM fields WHERE name = '{user_input}'"
cursor.execute(query)
```

An attacker could input: `'; DROP TABLE fields; --` and destroy your database.

---

### The Solution: Parameterized Queries

**Always use parameterized queries** (also called prepared statements):

```python
# ✓ SAFE - Always do this
user_input = request.args.get('field_name')
cursor.execute(
    "SELECT * FROM fields WHERE name = %s",
    (user_input,)
)
```

The database driver automatically escapes dangerous characters.

---

### Secure Query Patterns

#### 1. **Basic SELECT with Parameters**

```python
# psycopg2 (raw SQL)
cursor.execute(
    "SELECT * FROM fields WHERE user_id = %s AND deleted_at IS NULL",
    (user_id,)
)

# SQLAlchemy (ORM)
fields = session.query(Field).filter(
    Field.user_id == user_id,
    Field.deleted_at == None
).all()
```

#### 2. **INSERT with Parameters**

```python
# psycopg2
cursor.execute(
    """
    INSERT INTO fields (user_id, name, boundary, area_acres)
    VALUES (%s, %s, ST_GeomFromText(%s, 4326), %s)
    """,
    (user_id, name, polygon_wkt, area_acres)
)

# SQLAlchemy
field = Field(
    user_id=user_id,
    name=name,
    boundary=polygon_wkt,
    area_acres=area_acres
)
session.add(field)
session.commit()
```

#### 3. **UPDATE with Parameters**

```python
# psycopg2
cursor.execute(
    """
    UPDATE fields 
    SET name = %s, crop_type = %s, updated_at = NOW()
    WHERE id = %s AND user_id = %s
    """,
    (name, crop_type, field_id, user_id)
)

# SQLAlchemy
field = session.query(Field).filter(
    Field.id == field_id,
    Field.user_id == user_id
).first()
field.name = name
field.crop_type = crop_type
session.commit()
```

#### 4. **Spatial Queries with Parameters**

```python
# Find scans within radius
cursor.execute(
    """
    SELECT * FROM scans
    WHERE user_id = %s
    AND ST_DWithin(
        location::geography,
        ST_GeomFromText(%s, 4326)::geography,
        %s
    )
    """,
    (user_id, point_wkt, radius_meters)
)
```

#### 5. **IN Clause with Parameters**

```python
# Multiple IDs
field_ids = ['uuid1', 'uuid2', 'uuid3']
placeholders = ','.join(['%s'] * len(field_ids))
cursor.execute(
    f"SELECT * FROM fields WHERE id IN ({placeholders})",
    field_ids
)
```

---

### ❌ Common Mistakes to Avoid

#### 1. String Formatting in Queries

```python
# ❌ WRONG
query = f"SELECT * FROM fields WHERE name = '{name}'"

# ✓ RIGHT
cursor.execute("SELECT * FROM fields WHERE name = %s", (name,))
```

#### 2. Dynamic Table Names

```python
# ❌ WRONG - Can't parameterize table names
table_name = request.args.get('table')
cursor.execute("SELECT * FROM %s", (table_name,))

# ✓ RIGHT - Whitelist valid tables
VALID_TABLES = {'fields', 'scans'}
if table_name in VALID_TABLES:
    cursor.execute(f"SELECT * FROM {table_name}")
else:
    raise ValueError("Invalid table")
```

#### 3. Dynamic Column Names

```python
# ❌ WRONG
column = request.args.get('sort_by')
cursor.execute(f"SELECT * FROM fields ORDER BY {column}")

# ✓ RIGHT - Whitelist valid columns
VALID_COLUMNS = {'name', 'created_at', 'area_acres'}
if column in VALID_COLUMNS:
    cursor.execute(f"SELECT * FROM fields ORDER BY {column}")
else:
    raise ValueError("Invalid column")
```

---

## Data Encryption

### Encryption at Rest ✅

**Status**: Automatically enabled by Supabase

- All data stored on disk is encrypted using AES-256
- Encryption keys managed by Supabase infrastructure
- No configuration needed from our side
- Compliant with SOC 2, HIPAA, GDPR requirements

### Encryption in Transit ✅

**Status**: SSL/TLS enforced

All connections to the database use SSL/TLS:

```python
# Connection string automatically uses SSL
conn = psycopg2.connect(
    host="db.oluudlrdyevturvbrhvq.supabase.co",
    port=5432,
    database="postgres",
    user="postgres",
    password=password,
    sslmode='require'  # ← Forces SSL/TLS
)
```

**SSL Modes** (from weakest to strongest):

1. `disable` - No SSL (❌ Never use)
2. `allow` - SSL if available (❌ Not secure)
3. `prefer` - Prefer SSL but allow plain (❌ Not secure)
4. `require` - SSL required (✅ **We use this**)
5. `verify-ca` - SSL + verify certificate authority (✅ Best)
6. `verify-full` - SSL + verify hostname (✅ Best)

Our current setting: **`require`** ✅

---

### Storage Encryption ✅

**Status**: Enabled

- Images in Supabase Storage are encrypted at rest
- All storage access uses HTTPS
- Pre-signed URLs use temporary tokens
- Files cannot be accessed without proper authentication

---

## Row Level Security (RLS)

### Current RLS Status: ✅ ENABLED

RLS is PostgreSQL's built-in security feature that automatically filters data based on the authenticated user.

### How It Works

```sql
-- When a user runs this query:
SELECT * FROM fields;

-- PostgreSQL automatically adds:
SELECT * FROM fields WHERE user_id = auth.uid();
```

This happens at the **database level**, so even if someone bypasses your backend API, they still can't access other users' data.

### Active RLS Policies

#### Fields Table (4 policies)

```sql
-- 1. Users can view own fields
CREATE POLICY "Users can view own fields"
ON fields FOR SELECT
USING (user_id = auth.uid());

-- 2. Users can insert own fields
CREATE POLICY "Users can insert own fields"
ON fields FOR INSERT
WITH CHECK (user_id = auth.uid());

-- 3. Users can update own fields
CREATE POLICY "Users can update own fields"
ON fields FOR UPDATE
USING (user_id = auth.uid())
WITH CHECK (user_id = auth.uid());

-- 4. Users can delete own fields
CREATE POLICY "Users can delete own fields"
ON fields FOR DELETE
USING (user_id = auth.uid());
```

#### Scans Table (4 policies)

```sql
-- Same structure as fields table
-- 1. SELECT policy
-- 2. INSERT policy
-- 3. UPDATE policy
-- 4. DELETE policy
```

#### Storage Buckets (8 policies)

```sql
-- leaf-scans bucket (4 policies)
-- leaf-thumbnails bucket (4 policies)
-- Each enforces /{user_id}/* folder structure
```

---

## API Key Management

### Key Types and Storage

| Key Type | Location | Committed to Git? | Scope |
|----------|----------|-------------------|-------|
| Database Password | `.env` | ❌ NO | Server only |
| Service Role Key | `.env` | ❌ NO | Server only |
| Anon Key | `.env` or frontend | ✅ YES (safe) | Client-side |
| Supabase URL | `.env` or frontend | ✅ YES | Public |

### Environment Variable Management

#### Development

```bash
# .env (local development - never commit)
SUPABASE_DB_PASSWORD=your_password_here
SUPABASE_SERVICE_KEY=your_service_key_here
SUPABASE_ANON_KEY=your_anon_key_here
```

#### Production

Use environment variables from hosting platform:
- **Vercel**: Environment Variables section
- **Heroku**: Config Vars
- **AWS**: Parameter Store or Secrets Manager
- **Docker**: Docker Secrets or env_file

---

## Security Checklist

### ✅ Database Security

- [x] RLS enabled on all tables
- [x] All queries use parameterized statements
- [x] No hardcoded credentials
- [x] SSL/TLS enforced for connections
- [x] Database password stored securely
- [x] Service role key not exposed to clients
- [x] Regular backups enabled
- [x] Audit logging enabled (Supabase default)

### ✅ Application Security

- [x] Input validation on all user data
- [x] Output encoding to prevent XSS
- [x] Authentication required for all operations
- [x] Authorization checked via RLS
- [x] Rate limiting on API endpoints (backend responsibility)
- [x] CORS configured properly (backend responsibility)

### ✅ Storage Security

- [x] Buckets set to private
- [x] RLS policies enforce user isolation
- [x] File size limits configured (10MB)
- [x] File type restrictions configured (JPEG, PNG only)
- [x] Pre-signed URLs expire automatically

---

## Incident Response

### If Credentials are Compromised

1. **Immediately** rotate the compromised key in Supabase Dashboard
2. Update `.env` files on all servers
3. Restart all services to load new credentials
4. Review access logs for suspicious activity
5. Document the incident

### How to Rotate Keys

1. Go to Supabase Dashboard → Settings → API
2. Click **Regenerate** on the compromised key
3. Copy new key
4. Update all `.env` files
5. Redeploy applications
6. Verify connectivity

### Monitoring for Security Issues

```bash
# Check for slow queries (possible attack)
python scripts/monitor_performance.py --slow-queries

# Check for unusual connection patterns
python scripts/monitor_performance.py --connections

# Review Supabase Dashboard → Database → Logs
```

---

## Best Practices Summary

### For Backend Developers

1. ✅ **Always use parameterized queries**
2. ✅ **Never trust user input**
3. ✅ **Validate and sanitize all data**
4. ✅ **Use service role key for backend**
5. ✅ **Test RLS policies thoroughly**
6. ✅ **Log all database operations**
7. ✅ **Keep dependencies updated**

### For Frontend Developers

1. ✅ **Only use anon key in frontend**
2. ✅ **Always pass user JWT with requests**
3. ✅ **Never store sensitive data in localStorage**
4. ✅ **Validate user input client-side too**
5. ✅ **Use HTTPS in production**

### For Database Administrators

1. ✅ **Rotate credentials regularly (every 90 days)**
2. ✅ **Monitor for slow queries and unusual patterns**
3. ✅ **Keep PostgreSQL and PostGIS updated**
4. ✅ **Review RLS policies during code reviews**
5. ✅ **Maintain backup and recovery procedures**
6. ✅ **Document all schema changes**

---

## Security Audit Log

| Date | Action | Description |
|------|--------|-------------|
| 2026-02-13 | Initial Setup | RLS enabled on all tables |
| 2026-02-13 | Access Control | Documented key usage patterns |
| 2026-02-13 | SQL Injection | Verified parameterized queries |
| 2026-02-13 | Encryption | Confirmed SSL/TLS enforcement |

---

## References

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [PostgreSQL RLS Documentation](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
- [Supabase Security Best Practices](https://supabase.com/docs/guides/auth/row-level-security)
- [SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)

---

**Need Help?** Contact the database team or review `database/README.md`

**Security Issue?** Report immediately to the security team
