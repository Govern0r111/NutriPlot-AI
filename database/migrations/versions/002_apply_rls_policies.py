"""apply_rls_policies

Revision ID: 002
Revises: 001
Create Date: 2026-02-12

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Apply Row Level Security policies to fields and scans tables
    """
    
    # ==========================================
    # Enable RLS on both tables
    # ==========================================
    op.execute('ALTER TABLE fields ENABLE ROW LEVEL SECURITY;')
    op.execute('ALTER TABLE scans ENABLE ROW LEVEL SECURITY;')
    
    # ==========================================
    # Fields Table RLS Policies
    # ==========================================
    
    # SELECT policy for fields
    op.execute("""
        CREATE POLICY "Users can view own fields"
        ON fields
        FOR SELECT
        USING (user_id = auth.uid());
    """)
    
    # INSERT policy for fields
    op.execute("""
        CREATE POLICY "Users can insert own fields"
        ON fields
        FOR INSERT
        WITH CHECK (user_id = auth.uid());
    """)
    
    # UPDATE policy for fields
    op.execute("""
        CREATE POLICY "Users can update own fields"
        ON fields
        FOR UPDATE
        USING (user_id = auth.uid())
        WITH CHECK (user_id = auth.uid());
    """)
    
    # DELETE policy for fields
    op.execute("""
        CREATE POLICY "Users can delete own fields"
        ON fields
        FOR DELETE
        USING (user_id = auth.uid());
    """)
    
    # ==========================================
    # Scans Table RLS Policies
    # ==========================================
    
    # SELECT policy for scans
    op.execute("""
        CREATE POLICY "Users can view own scans"
        ON scans
        FOR SELECT
        USING (user_id = auth.uid());
    """)
    
    # INSERT policy for scans
    op.execute("""
        CREATE POLICY "Users can insert own scans"
        ON scans
        FOR INSERT
        WITH CHECK (user_id = auth.uid());
    """)
    
    # UPDATE policy for scans
    op.execute("""
        CREATE POLICY "Users can update own scans"
        ON scans
        FOR UPDATE
        USING (user_id = auth.uid())
        WITH CHECK (user_id = auth.uid());
    """)
    
    # DELETE policy for scans
    op.execute("""
        CREATE POLICY "Users can delete own scans"
        ON scans
        FOR DELETE
        USING (user_id = auth.uid());
    """)


def downgrade() -> None:
    """
    Remove Row Level Security policies from fields and scans tables
    """
    
    # Drop fields policies
    op.execute('DROP POLICY IF EXISTS "Users can view own fields" ON fields;')
    op.execute('DROP POLICY IF EXISTS "Users can insert own fields" ON fields;')
    op.execute('DROP POLICY IF EXISTS "Users can update own fields" ON fields;')
    op.execute('DROP POLICY IF EXISTS "Users can delete own fields" ON fields;')
    
    # Drop scans policies
    op.execute('DROP POLICY IF EXISTS "Users can view own scans" ON scans;')
    op.execute('DROP POLICY IF EXISTS "Users can insert own scans" ON scans;')
    op.execute('DROP POLICY IF EXISTS "Users can update own scans" ON scans;')
    op.execute('DROP POLICY IF EXISTS "Users can delete own scans" ON scans;')
    
    # Disable RLS
    op.execute('ALTER TABLE fields DISABLE ROW LEVEL SECURITY;')
    op.execute('ALTER TABLE scans DISABLE ROW LEVEL SECURITY;')
