# 🆘 Disaster Recovery Plan

**Version:** 1.0  
**Last Updated:** February 13, 2026  
**Owner:** Database Team

## 📋 Table of Contents

1. [Overview](#overview)
2. [Backup Strategy](#backup-strategy)
3. [Recovery Procedures](#recovery-procedures)
4. [Incident Response](#incident-response)
5. [Testing](#testing)
6. [Contact Information](#contact-information)

---

## Overview

### Recovery Objectives

- **RTO (Recovery Time Objective):** 4 hours
- **RPO (Recovery Point Objective):** 24 hours (daily backups)
- **Data Loss Tolerance:** Maximum 24 hours of data

### Disaster Scenarios

1. **Accidental Data Deletion**
   - Severity: Medium
   - Recovery Method: Point-in-time restore
   - Estimated Time: 1-2 hours

2. **Database Corruption**
   - Severity: High
   - Recovery Method: Full restore from backup
   - Estimated Time: 2-4 hours

3. **Security Breach**
   - Severity: Critical
   - Recovery Method: Credential rotation + restore
   - Estimated Time: 1-6 hours

4. **Regional Outage (Supabase)**
   - Severity: Critical
   - Recovery Method: Wait for Supabase recovery
   - Estimated Time: Dependent on Supabase SLA

5. **Complete Data Loss**
   - Severity: Critical
   - Recovery Method: Full restore from backup
   - Estimated Time: 2-4 hours

---

## Backup Strategy

### Supabase Built-in Backups

Supabase provides automatic backups:

#### Free Tier
- **Daily backups:** Retained for 7 days
- **Point-in-time recovery:** Not available
- **Manual backups:** Via dashboard

#### Pro Tier (Recommended for Production)
- **Daily backups:** Retained for 30 days
- **Point-in-time recovery:** Available (up to 7 days)
- **Manual backups:** Via dashboard and CLI

### Accessing Backups

```bash
# Via Supabase Dashboard
1. Go to https://app.supabase.com
2. Select project: oluudlrdyevturvbrhvq
3. Navigate to Database > Backups
4. View available backups and restore options
```

### Manual Backup Script

Use the provided backup script for additional safety:

```bash
# Create backup
python scripts/backup.py --output backups/

# Creates: backup_YYYYMMDD_HHMMSS.sql
```

### Backup Schedule

| Type | Frequency | Retention | Method |
|------|-----------|-----------|--------|
| Automatic | Daily | 7-30 days | Supabase |
| Manual | Weekly | 90 days | Script |
| Pre-deployment | Before each deploy | 30 days | Manual |
| Monthly snapshot | Monthly | 1 year | Manual |

### Backup Storage

- **Primary:** Supabase infrastructure
- **Secondary:** Local backups directory (gitignored)
- **Tertiary (Production):** Cloud storage (S3/GCS) - *To be implemented*

### What Gets Backed Up

✅ **Included:**
- All tables (fields, scans)
- Row-Level Security policies
- Database functions
- Indexes
- Constraints
- Extensions configuration

❌ **Excluded:**
- Supabase Auth users (separate backup system)
- Storage files (separate backup system)
- Edge functions

---

## Recovery Procedures

### 1. Accidental Data Deletion

**Scenario:** User accidentally deletes a field or scan

**Steps:**

1. **Verify soft deletion**
   ```sql
   -- Check if record is soft-deleted
   SELECT * FROM fields WHERE deleted_at IS NOT NULL ORDER BY deleted_at DESC LIMIT 10;
   SELECT * FROM scans WHERE deleted_at IS NOT NULL ORDER BY deleted_at DESC LIMIT 10;
   ```

2. **Restore soft-deleted record**
   ```sql
   -- Restore specific field
   UPDATE fields 
   SET deleted_at = NULL 
   WHERE id = 'FIELD_ID' AND deleted_at IS NOT NULL;
   
   -- Restore specific scan
   UPDATE scans 
   SET deleted_at = NULL 
   WHERE id = 'SCAN_ID' AND deleted_at IS NOT NULL;
   ```

3. **Verify restoration**
   ```sql
   SELECT * FROM fields WHERE id = 'FIELD_ID';
   SELECT * FROM scans WHERE id = 'SCAN_ID';
   ```

**If hard-deleted (requires backup restore):**

4. **Create restore point**
   ```bash
   # Export current state first
   python scripts/backup.py --output backups/pre_restore/
   ```

5. **Restore from Supabase backup**
   - Go to Supabase Dashboard > Database > Backups
   - Select backup from before deletion
   - Click "Restore" (creates new database)
   - Update connection strings to new database

6. **Verify data**
   ```bash
   python scripts/verify_test_data.py
   ```

**Estimated Time:** 1-2 hours  
**Risk Level:** Low (soft-delete), Medium (hard-delete)

---

### 2. Database Corruption

**Scenario:** Database becomes corrupted or tables are damaged

**Steps:**

1. **Assess damage**
   ```sql
   -- Check table integrity
   SELECT COUNT(*) FROM fields;
   SELECT COUNT(*) FROM scans;
   
   -- Check for constraint violations
   SELECT * FROM fields WHERE user_id IS NULL;
   SELECT * FROM scans WHERE field_id IS NULL;
   ```

2. **Create current state backup** (if possible)
   ```bash
   python scripts/backup.py --output backups/corrupted/
   ```

3. **Restore from latest backup**
   - Supabase Dashboard > Database > Backups
   - Select most recent valid backup
   - Restore to new database instance

4. **Update connection credentials**
   ```bash
   # Update .env file with new database URL
   # Update config.py if needed
   ```

5. **Run migrations**
   ```bash
   cd database
   alembic upgrade head
   ```

6. **Verify restoration**
   ```bash
   python scripts/security_audit.py
   python scripts/verify_test_data.py
   ```

7. **Test application**
   - Test authentication
   - Test field creation
   - Test scan uploads
   - Test spatial queries

**Estimated Time:** 2-4 hours  
**Risk Level:** High

---

### 3. Security Breach

**Scenario:** Credentials compromised or unauthorized access detected

**Immediate Actions (First 15 minutes):**

1. **Rotate all credentials** (see [SECURITY.md](SECURITY.md))
   ```bash
   # In Supabase Dashboard:
   # 1. Settings > API > Reset anon key
   # 2. Settings > API > Reset service_role key
   # 3. Settings > Database > Reset database password
   ```

2. **Revoke active sessions**
   ```sql
   -- Kill all active connections (admin access required)
   SELECT pg_terminate_backend(pid) 
   FROM pg_stat_activity 
   WHERE datname = current_database()
   AND pid <> pg_backend_pid();
   ```

3. **Review access logs**
   ```sql
   -- Check recent activity
   SELECT * FROM pg_stat_activity;
   
   -- Check recent changes to tables
   SELECT * FROM fields ORDER BY updated_at DESC LIMIT 20;
   SELECT * FROM scans ORDER BY updated_at DESC LIMIT 20;
   ```

**Full Response (Next 1-6 hours):**

4. **Assess damage**
   - Check for data modifications
   - Check for data exfiltration
   - Review audit logs

5. **Restore if needed**
   - If data modified: Restore from pre-breach backup
   - If only accessed: Continue with hardening

6. **Harden security**
   - Enable additional RLS policies
   - Update IP allowlists (if applicable)
   - Review and update all access controls

7. **Update all credentials everywhere**
   - Backend `.env` files
   - Frontend environment variables
   - CI/CD secrets
   - Developer machines

8. **Verify security**
   ```bash
   python scripts/security_audit.py
   ```

9. **Monitor closely**
   - Watch for unusual patterns
   - Review logs daily for 1 week

**Estimated Time:** 1-6 hours (depending on scope)  
**Risk Level:** Critical

---

### 4. Point-in-Time Recovery (Pro Tier)

**Scenario:** Need to recover to specific point in time

**Prerequisites:** Supabase Pro tier with PITR enabled

**Steps:**

1. **Determine recovery point**
   - Identify exact time before incident
   - Verify available recovery window

2. **Initiate PITR**
   - Supabase Dashboard > Database > Backups
   - Select "Point-in-time recovery"
   - Enter target timestamp
   - Confirm recovery

3. **Update credentials**
   - Update `.env` with new database URL
   - Update all services

4. **Verify data**
   ```bash
   python scripts/verify_test_data.py
   ```

**Estimated Time:** 1-2 hours  
**Risk Level:** Low

---

### 5. Complete Database Restore

**Scenario:** Total database failure requiring full restore

**Steps:**

1. **Create new Supabase project** (if needed)
   ```bash
   # Via Supabase Dashboard
   # Or use Supabase CLI
   supabase projects create nutriplot-recovery --org-id YOUR_ORG
   ```

2. **Restore schema**
   ```bash
   # Using backup script output
   psql "postgresql://postgres:[password]@[new-host]:5432/postgres" < backups/backup_YYYYMMDD.sql
   
   # Or run migrations
   cd database
   alembic upgrade head
   ```

3. **Restore data**
   ```bash
   # If data-only backup available
   psql "postgresql://postgres:[password]@[new-host]:5432/postgres" < backups/data_YYYYMMDD.sql
   ```

4. **Configure security**
   ```bash
   # Verify RLS
   python scripts/security_audit.py
   ```

5. **Update all credentials**
   - Backend services
   - Frontend applications
   - CI/CD pipelines
   - Documentation

6. **Test thoroughly**
   ```bash
   # Run all tests
   cd backend
   pytest tests/
   
   # Verify data
   python scripts/verify_test_data.py
   ```

7. **Update DNS/routing** (if applicable)

8. **Monitor closely**
   - Watch performance metrics
   - Check error logs
   - Verify all features working

**Estimated Time:** 2-4 hours  
**Risk Level:** Critical

---

## Incident Response

### Severity Levels

| Level | Description | Response Time | Escalation |
|-------|-------------|---------------|------------|
| **P0** | Complete outage | Immediate | All hands |
| **P1** | Major functionality down | 15 minutes | Team lead |
| **P2** | Minor functionality impaired | 1 hour | On-call |
| **P3** | Cosmetic issues | 24 hours | Normal process |

### Response Team

| Role | Responsibility | Contact |
|------|---------------|---------|
| **Database Admin** | Primary responder | TBD |
| **Backend Lead** | API coordination | TBD |
| **DevOps Lead** | Infrastructure | TBD |
| **Security Lead** | Security incidents | TBD |

### Incident Checklist

```markdown
- [ ] Incident detected and logged
- [ ] Severity assessed (P0-P3)
- [ ] Team notified
- [ ] Impact assessed (users/data affected)
- [ ] Response initiated
- [ ] Status updates sent (every 30 min for P0/P1)
- [ ] Issue resolved
- [ ] Verification completed
- [ ] Postmortem scheduled
- [ ] Documentation updated
```

### Communication Template

```
🚨 INCIDENT: [Title]

Severity: [P0/P1/P2/P3]
Status: [Investigating/Mitigating/Resolved]
Impact: [Description]
Started: [Time]

Actions Taken:
- [Action 1]
- [Action 2]

Next Steps:
- [Next step]

ETA: [Estimate]
```

---

## Testing

### Regular Testing Schedule

| Test Type | Frequency | Last Tested | Next Test |
|-----------|-----------|-------------|-----------|
| Backup creation | Weekly | TBD | TBD |
| Restore test | Monthly | TBD | TBD |
| Disaster drill | Quarterly | TBD | TBD |
| Security audit | Weekly | 2026-02-13 | 2026-02-20 |

### Backup Test Procedure

```bash
# 1. Create test backup
python scripts/backup.py --output backups/test/

# 2. Create test database
# Via Supabase Dashboard or CLI

# 3. Restore backup
psql "postgresql://postgres:[password]@[test-host]:5432/postgres" < backups/test/backup_*.sql

# 4. Verify data
python scripts/verify_test_data.py --host [test-host]

# 5. Document results
# Record success/failure, time taken, issues encountered

# 6. Cleanup test database
```

### Disaster Drill Procedure

**Quarterly Exercise:**

1. **Schedule drill** (during low-usage period)
2. **Simulate disaster** (e.g., delete test data)
3. **Execute recovery** (follow procedures above)
4. **Time and document** (actual vs. estimated time)
5. **Identify issues** (what went wrong?)
6. **Update procedures** (lessons learned)
7. **Team debrief** (within 48 hours)

---

## Contact Information

### Emergency Contacts

```
Database Team Lead: TBD
  Email: TBD
  Phone: TBD
  On-call: TBD

DevOps On-Call: TBD
  Email: TBD
  Phone: TBD

Security Team: TBD
  Email: TBD
  Phone: TBD
```

### Service Providers

```
Supabase Support:
  Dashboard: https://app.supabase.com/support
  Email: support@supabase.io
  Status: https://status.supabase.com
  
  Priority Support: Pro tier required
  Response Time: 
    - P0: 1 hour
    - P1: 4 hours
    - P2: 1 business day
```

### Internal Resources

- **Documentation:** `database/`
- **Backup Scripts:** `database/scripts/`
- **Security Info:** `database/SECURITY.md`
- **Setup Guide:** `database/SETUP_GUIDE.md`
- **Troubleshooting:** `backend/TROUBLESHOOTING.md`

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-02-13 | Database Team | Initial version |

---

## Appendix

### Pre-Deployment Checklist

```markdown
Before each production deployment:

- [ ] Create manual backup
- [ ] Run security audit
- [ ] Verify backup integrity
- [ ] Document deployment time
- [ ] Notify team of deployment
- [ ] Monitor for 1 hour post-deployment
- [ ] Verify all features working
```

### Post-Incident Review Template

```markdown
# Incident Post-Mortem

**Date:** [Date]
**Incident:** [Title]
**Severity:** [P0/P1/P2/P3]
**Duration:** [Time]
**Impact:** [Description]

## Timeline
- [Time]: Incident detected
- [Time]: Response initiated
- [Time]: [Key action]
- [Time]: Resolved

## Root Cause
[Description]

## Resolution
[What fixed it]

## Preventive Measures
- [ ] [Action 1]
- [ ] [Action 2]

## Lessons Learned
- [Lesson 1]
- [Lesson 2]

## Action Items
- [ ] [Owner] - [Action] - [Deadline]
```

---

## Quick Reference

### Emergency Commands

```bash
# Create immediate backup
python scripts/backup.py --output backups/emergency/

# Check database health
python scripts/security_audit.py

# Verify data integrity
python scripts/verify_test_data.py

# View recent changes
psql -c "SELECT * FROM fields ORDER BY updated_at DESC LIMIT 10;"
psql -c "SELECT * FROM scans ORDER BY updated_at DESC LIMIT 10;"

# Kill all connections (admin only)
psql -c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = current_database() AND pid <> pg_backend_pid();"
```

### Important URLs

- **Supabase Dashboard:** https://app.supabase.com/project/oluudlrdyevturvbrhvq
- **Supabase Status:** https://status.supabase.com
- **Database Host:** db.oluudlrdyevturvbrhvq.supabase.co
- **Backup Directory:** `database/backups/` (local)

---

**Remember:**
- ✅ Stay calm and methodical
- ✅ Document every action
- ✅ Communicate status regularly
- ✅ Verify before and after
- ✅ Learn from every incident
