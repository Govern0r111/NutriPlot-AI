# Alembic Migration Guide for Backend Team

## Overview

This guide explains how to use Alembic for database migrations in the NutriPlot AI project. It covers creating, reviewing, applying, and rolling back migrations.

## Quick Start

```bash
# Check current migration status
alembic current

# View migration history
alembic history

# Create new migration (auto-generate from model changes)
alembic revision --autogenerate -m "Add new field to scans table"

# Review the generated migration file
# File location: migrations/versions/XXXXX_add_new_field_to_scans_table.py

# Apply migration to database
alembic upgrade head

# Rollback last migration
alembic downgrade -1

# Rollback to specific revision
alembic downgrade <revision_id>
```

## Migration Workflow

### 1. Make Model Changes

Edit your SQLAlchemy models first:

```python
# models/scan.py
class Scan(Base):
    # ... existing fields ...
    
    # New field added
    recommended_action = Column(String(200), nullable=True)
```

### 2. Generate Migration

```bash
# Auto-generate migration from model diff
alembic revision --autogenerate -m "Add recommended_action to scans"
```

This creates a new file in `migrations/versions/` like:
```
migrations/versions/abc123def456_add_recommended_action_to_scans.py
```

### 3. Review Migration File

**ALWAYS review the generated migration before applying!**

```python
"""Add recommended_action to scans

Revision ID: abc123def456
Revises: previous_revision
Create Date: 2026-02-13 15:30:00.123456

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers
revision = 'abc123def456'
down_revision = 'previous_revision'
branch_labels = None
depends_on = None

def upgrade():
    # Auto-generated - REVIEW THIS
    op.add_column('scans', sa.Column('recommended_action', sa.String(length=200), nullable=True))

def downgrade():
    # Auto-generated - REVIEW THIS
    op.drop_column('scans', 'recommended_action')
```

### 4. Test Locally

```bash
# Apply migration to local database
alembic upgrade head

# Test your application

# If issues found, rollback
alembic downgrade -1

# Fix migration file and re-apply
alembic upgrade head
```

### 5. Commit Migration

```bash
git add migrations/versions/abc123def456_add_recommended_action_to_scans.py
git commit -m "Add recommended_action field to scans table"
```

## Common Migration Patterns

### Adding a Column

```python
def upgrade():
    op.add_column('scans', 
        sa.Column('new_field', sa.String(100), nullable=True)
    )

def downgrade():
    op.drop_column('scans', 'new_field')
```

### Adding a NOT NULL Column with Default

```python
def upgrade():
    # Step 1: Add column as nullable
    op.add_column('scans',
        sa.Column('status', sa.String(20), nullable=True)
    )
    
    # Step 2: Set default value for existing rows
    op.execute("UPDATE scans SET status = 'active' WHERE status IS NULL")
    
    # Step 3: Make column NOT NULL
    op.alter_column('scans', 'status', nullable=False)

def downgrade():
    op.drop_column('scans', 'status')
```

### Renaming a Column

```python
def upgrade():
    op.alter_column('fields', 'old_name', new_column_name='new_name')

def downgrade():
    op.alter_column('fields', 'new_name', new_column_name='old_name')
```

### Adding an Index

```python
def upgrade():
    op.create_index('idx_scans_status', 'scans', ['status'])

def downgrade():
    op.drop_index('idx_scans_status', table_name='scans')
```

### Adding a Foreign Key

```python
def upgrade():
    op.add_column('scans',
        sa.Column('prescription_id', sa.UUID(), nullable=True)
    )
    op.create_foreign_key(
        'fk_scans_prescription',
        'scans', 'prescriptions',
        ['prescription_id'], ['id'],
        ondelete='SET NULL'
    )

def downgrade():
    op.drop_constraint('fk_scans_prescription', 'scans', type_='foreignkey')
    op.drop_column('scans', 'prescription_id')
```

### Adding a Check Constraint

```python
def upgrade():
    op.create_check_constraint(
        'valid_priority',
        'scans',
        "priority IN ('low', 'medium', 'high')"
    )

def downgrade():
    op.drop_constraint('valid_priority', 'scans', type_='check')
```

### Data Migration

```python
def upgrade():
    # Add new column
    op.add_column('scans',
        sa.Column('severity_level', sa.Integer(), nullable=True)
    )
    
    # Migrate data from old format
    connection = op.get_bind()
    connection.execute("""
        UPDATE scans
        SET severity_level = CASE severity
            WHEN 'low' THEN 1
            WHEN 'medium' THEN 2
            WHEN 'high' THEN 3
            ELSE 0
        END
    """)

def downgrade():
    op.drop_column('scans', 'severity_level')
```

### Creating a New Table

```python
def upgrade():
    op.create_table(
        'prescriptions',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('field_id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('nutrient', sa.String(50), nullable=False),
        sa.Column('amount_kg', sa.Numeric(10, 2), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('NOW()')),
        sa.ForeignKeyConstraint(['field_id'], ['fields.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['auth.users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    op.create_index('idx_prescriptions_field_id', 'prescriptions', ['field_id'])
    op.create_index('idx_prescriptions_user_id', 'prescriptions', ['user_id'])

def downgrade():
    op.drop_table('prescriptions')
```

## PostGIS/Spatial Migrations

### Adding a Geometry Column

```python
from geoalchemy2 import Geometry

def upgrade():
    # GeoAlchemy2 handles the PostGIS geometry type
    op.add_column('new_table',
        sa.Column('location', Geometry('POINT', srid=4326), nullable=True)
    )
    
    # Add spatial index
    op.execute('CREATE INDEX idx_new_table_location ON new_table USING GIST(location)')

def downgrade():
    op.drop_column('new_table', 'location')
```

### Converting Between Geometry Types

```python
def upgrade():
    # Add new column
    op.add_column('fields',
        sa.Column('centroid', Geometry('POINT', srid=4326), nullable=True)
    )
    
    # Calculate centroids
    op.execute("""
        UPDATE fields
        SET centroid = ST_Centroid(boundary)
    """)

def downgrade():
    op.drop_column('fields', 'centroid')
```

## Migration Best Practices

### 1. Always Review Auto-Generated Migrations

Alembic's autogenerate is smart but not perfect:
- Check for unintended changes
- Verify data type conversions
- Ensure indexes are created correctly
- Review constraints

### 2. Test Migrations Thoroughly

```bash
# On local database
alembic upgrade head    # Apply
alembic downgrade -1    # Rollback
alembic upgrade head    # Re-apply

# Verify application still works
pytest tests/

# Check database state
psql -h localhost -U user -d database -c "\d table_name"
```

### 3. Keep Migrations Small and Focused

✅ **Good**: One migration per logical change
```
- abc123_add_status_to_scans.py
- def456_add_priority_to_scans.py
```

❌ **Bad**: One migration with multiple unrelated changes
```
- xyz789_add_multiple_fields_and_refactor_everything.py
```

### 4. Write Reversible Migrations

Always implement both `upgrade()` and `downgrade()`:

```python
def upgrade():
    op.add_column('scans', sa.Column('status', sa.String(20)))

def downgrade():
    op.drop_column('scans', 'status')
```

### 5. Handle Data Carefully

When modifying existing data:
- Backup production data first
- Test with realistic data volumes
- Consider performance impact
- Use batch processing for large tables

```python
def upgrade():
    # Good: Batch processing for large updates
    connection = op.get_bind()
    
    batch_size = 1000
    offset = 0
    
    while True:
        result = connection.execute(f"""
            UPDATE scans
            SET processed = true
            WHERE id IN (
                SELECT id FROM scans
                WHERE processed IS NULL
                LIMIT {batch_size}
            )
        """)
        
        if result.rowcount == 0:
            break
```

### 6. Coordinate with Team

Before running migrations:
- Notify the database team
- Check for conflicting migrations
- Schedule during maintenance window if needed
- Have rollback plan ready

### 7. Document Complex Migrations

```python
"""Add user preferences table

This migration creates a new table for storing user preferences
including notification settings and display options.

Related to: JIRA-123
Author: Backend Team
Date: 2026-02-13
"""

def upgrade():
    # Implementation...
```

## Common Issues and Solutions

### Issue: "Target database is not up to date"

```
alembic.util.exc.CommandError: Target database is not up to date.
```

**Solution**: Someone else applied migrations. Pull latest and upgrade:
```bash
git pull origin main
alembic upgrade head
```

### Issue: "Can't locate revision identified by 'xyz'"

```
alembic.util.exc.CommandError: Can't locate revision identified by 'xyz'
```

**Solution**: Migration file is missing. Check if committed:
```bash
git pull origin main
ls migrations/versions/
```

### Issue: Migration fails mid-way

```
sqlalchemy.exc.ProgrammingError: column "field" already exists
```

**Solution**: Database is in inconsistent state. Manual intervention needed:
```bash
# Check current state
alembic current

# Manually fix database to match expected state
psql -h host -U user -d database

# Mark migration as applied without running it
alembic stamp head

# Or rollback and fix migration
alembic downgrade -1
# Edit migration file
alembic upgrade head
```

### Issue: Autogenerate detects no changes

**Causes**:
1. Models not imported in `env.py`
2. Database already has the changes
3. Models haven't changed

**Solution**: Check `migrations/env.py`:
```python
# Ensure all models are imported
from models import Base
# Base should include all your models
target_metadata = Base.metadata
```

### Issue: Geometry types not detected

**Solution**: Ensure GeoAlchemy2 is installed and imported:
```python
# In migrations/env.py
from geoalchemy2 import Geometry
```

## Collaboration Workflow

### Workflow for Multiple Developers

1. **Before Creating Migration**
   ```bash
   git pull origin main
   alembic upgrade head  # Sync to latest
   ```

2. **Create Your Migration**
   ```bash
   alembic revision --autogenerate -m "Your change"
   ```

3. **Test Locally**
   ```bash
   alembic upgrade head
   # Test application
   alembic downgrade -1
   alembic upgrade head
   ```

4. **Commit and Push**
   ```bash
   git add migrations/versions/xxx_your_change.py
   git commit -m "Add migration: Your change"
   git push origin feature-branch
   ```

5. **Code Review**
   - Have database team review migration
   - Verify upgrade and downgrade paths
   - Check for data migration issues

6. **Merge and Deploy**
   ```bash
   git merge feature-branch
   
   # On server
   alembic upgrade head
   ```

### Handling Merge Conflicts

If two developers create migrations simultaneously:

```bash
# You have: abc123_add_field_a.py (revises: previous)
# They have: def456_add_field_b.py (revises: previous)

# After merge, you'll have conflict in revision chain
```

**Solution**: Create a merge migration:
```bash
alembic merge -m "Merge migrations" abc123 def456
```

This creates a new migration that references both:
```python
revision = 'xyz789'
down_revision = ('abc123', 'def456')
branch_labels = None
depends_on = None
```

## Production Deployment

### Pre-Deployment Checklist

- [ ] All migrations tested on development database
- [ ] Upgrade and downgrade tested
- [ ] Performance impact assessed
- [ ] Rollback plan documented
- [ ] Database team notified
- [ ] Backup created
- [ ] Migration reviewed by team

### Deployment Steps

```bash
# 1. Backup production database
python database/scripts/backup.py --output backups/pre-migration/

# 2. Check current state
alembic current

# 3. Preview migrations to be applied
alembic history

# 4. Apply migrations
alembic upgrade head

# 5. Verify application works
# Run smoke tests

# 6. If issues, rollback
alembic downgrade <previous_revision>
```

### Emergency Rollback

If migration causes production issues:

```bash
# 1. Immediate rollback
alembic downgrade -1

# 2. Restore from backup if needed
python database/scripts/restore_backup.py backups/pre-migration/backup.sql

# 3. Investigate issue
# Fix migration file

# 4. Test fix on staging
alembic upgrade head

# 5. Re-deploy when ready
```

## Migration Testing

### Unit Tests for Migrations

```python
# tests/test_migrations.py
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine

@pytest.fixture
def alembic_config():
    """Create Alembic config for testing"""
    config = Config("alembic.ini")
    config.set_main_option("sqlalchemy.url", "postgresql://test@localhost/test_db")
    return config

def test_upgrade_downgrade(alembic_config):
    """Test that migrations are reversible"""
    # Upgrade to head
    command.upgrade(alembic_config, "head")
    
    # Downgrade one step
    command.downgrade(alembic_config, "-1")
    
    # Upgrade again
    command.upgrade(alembic_config, "head")
```

## Resources

### Alembic Documentation
- [Alembic Tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html)
- [Auto Generating Migrations](https://alembic.sqlalchemy.org/en/latest/autogenerate.html)
- [Operation Reference](https://alembic.sqlalchemy.org/en/latest/ops.html)

### Project Resources
- [Database Setup Guide](SETUP_GUIDE.md)
- [Backend Integration Guide](BACKEND_INTEGRATION_GUIDE.md)
- [Maintenance Guide](MAINTENANCE.md)

## Support

For migration issues:
1. Check this guide for common patterns
2. Review existing migrations in `migrations/versions/`
3. Contact database team for complex migrations
4. Test thoroughly on development before production

## Summary

✅ **Migration system is fully configured**
✅ **All existing migrations applied**
✅ **Auto-generate works correctly**
✅ **Rollback tested and working**
✅ **Documentation complete**

Follow the workflows in this guide for safe and reliable database migrations. Always test locally before deploying to production, and keep the database team informed of schema changes.
