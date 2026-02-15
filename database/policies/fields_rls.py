"""
Row Level Security Policies for Fields Table
Ensures users can only access their own field data
"""

# Enable RLS on fields table
ENABLE_RLS_FIELDS = """
-- Enable Row Level Security on fields table
ALTER TABLE fields ENABLE ROW LEVEL SECURITY;
"""

# Policy: Users can view their own fields
RLS_FIELDS_SELECT = """
-- Policy: Users can view only their own fields
CREATE POLICY "Users can view own fields"
ON fields
FOR SELECT
USING (user_id = auth.uid());
"""

# Policy: Users can insert their own fields
RLS_FIELDS_INSERT = """
-- Policy: Users can insert fields for themselves
CREATE POLICY "Users can insert own fields"
ON fields
FOR INSERT
WITH CHECK (user_id = auth.uid());
"""

# Policy: Users can update their own fields
RLS_FIELDS_UPDATE = """
-- Policy: Users can update only their own fields
CREATE POLICY "Users can update own fields"
ON fields
FOR UPDATE
USING (user_id = auth.uid())
WITH CHECK (user_id = auth.uid());
"""

# Policy: Users can delete their own fields (soft delete)
RLS_FIELDS_DELETE = """
-- Policy: Users can delete only their own fields
CREATE POLICY "Users can delete own fields"
ON fields
FOR DELETE
USING (user_id = auth.uid());
"""

# Combined script to apply all policies
APPLY_ALL_FIELDS_POLICIES = """
-- Enable RLS on fields table
ALTER TABLE fields ENABLE ROW LEVEL SECURITY;

-- Drop existing policies if they exist
DROP POLICY IF EXISTS "Users can view own fields" ON fields;
DROP POLICY IF EXISTS "Users can insert own fields" ON fields;
DROP POLICY IF EXISTS "Users can update own fields" ON fields;
DROP POLICY IF EXISTS "Users can delete own fields" ON fields;

-- Create SELECT policy
CREATE POLICY "Users can view own fields"
ON fields
FOR SELECT
USING (user_id = auth.uid());

-- Create INSERT policy
CREATE POLICY "Users can insert own fields"
ON fields
FOR INSERT
WITH CHECK (user_id = auth.uid());

-- Create UPDATE policy
CREATE POLICY "Users can update own fields"
ON fields
FOR UPDATE
USING (user_id = auth.uid())
WITH CHECK (user_id = auth.uid());

-- Create DELETE policy
CREATE POLICY "Users can delete own fields"
ON fields
FOR DELETE
USING (user_id = auth.uid());
"""

# Script to disable RLS (for testing only - use with caution)
DISABLE_RLS_FIELDS = """
-- WARNING: This disables Row Level Security - use only for testing
ALTER TABLE fields DISABLE ROW LEVEL SECURITY;
"""

# Script to verify policies
VERIFY_FIELDS_POLICIES = """
-- Verify RLS is enabled
SELECT tablename, rowsecurity 
FROM pg_tables 
WHERE tablename = 'fields';

-- List all policies on fields table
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
WHERE tablename = 'fields'
ORDER BY policyname;
"""
