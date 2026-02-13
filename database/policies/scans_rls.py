"""
Row Level Security Policies for Scans Table
Ensures users can only access their own scan data
"""

# Enable RLS on scans table
ENABLE_RLS_SCANS = """
-- Enable Row Level Security on scans table
ALTER TABLE scans ENABLE ROW LEVEL SECURITY;
"""

# Policy: Users can view their own scans
RLS_SCANS_SELECT = """
-- Policy: Users can view only their own scans
CREATE POLICY "Users can view own scans"
ON scans
FOR SELECT
USING (user_id = auth.uid());
"""

# Policy: Users can insert their own scans
RLS_SCANS_INSERT = """
-- Policy: Users can insert scans for themselves
CREATE POLICY "Users can insert own scans"
ON scans
FOR INSERT
WITH CHECK (user_id = auth.uid());
"""

# Policy: Users can update their own scans
RLS_SCANS_UPDATE = """
-- Policy: Users can update only their own scans
CREATE POLICY "Users can update own scans"
ON scans
FOR UPDATE
USING (user_id = auth.uid())
WITH CHECK (user_id = auth.uid());
"""

# Policy: Users can delete their own scans
RLS_SCANS_DELETE = """
-- Policy: Users can delete only their own scans
CREATE POLICY "Users can delete own scans"
ON scans
FOR DELETE
USING (user_id = auth.uid());
"""

# Combined script to apply all policies
APPLY_ALL_SCANS_POLICIES = """
-- Enable RLS on scans table
ALTER TABLE scans ENABLE ROW LEVEL SECURITY;

-- Drop existing policies if they exist
DROP POLICY IF EXISTS "Users can view own scans" ON scans;
DROP POLICY IF EXISTS "Users can insert own scans" ON scans;
DROP POLICY IF EXISTS "Users can update own scans" ON scans;
DROP POLICY IF EXISTS "Users can delete own scans" ON scans;

-- Create SELECT policy
CREATE POLICY "Users can view own scans"
ON scans
FOR SELECT
USING (user_id = auth.uid());

-- Create INSERT policy
CREATE POLICY "Users can insert own scans"
ON scans
FOR INSERT
WITH CHECK (user_id = auth.uid());

-- Create UPDATE policy
CREATE POLICY "Users can update own scans"
ON scans
FOR UPDATE
USING (user_id = auth.uid())
WITH CHECK (user_id = auth.uid());

-- Create DELETE policy
CREATE POLICY "Users can delete own scans"
ON scans
FOR DELETE
USING (user_id = auth.uid());
"""

# Script to disable RLS (for testing only - use with caution)
DISABLE_RLS_SCANS = """
-- WARNING: This disables Row Level Security - use only for testing
ALTER TABLE scans DISABLE ROW LEVEL SECURITY;
"""

# Script to verify policies
VERIFY_SCANS_POLICIES = """
-- Verify RLS is enabled
SELECT tablename, rowsecurity 
FROM pg_tables 
WHERE tablename = 'scans';

-- List all policies on scans table
SELECT 
    schemaname,
    tablename,
    policyname,
    permissive,
    roles,
    cmd,
    qual,
    with_check
FROM pg_policies 
WHERE tablename = 'scans'
ORDER BY policyname;
"""
