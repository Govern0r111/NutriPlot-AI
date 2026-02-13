"""
Supabase Storage Bucket Security Policies
Defines access control for leaf-scans and leaf-thumbnails buckets
"""

# Storage policies are typically managed through Supabase Dashboard or SQL
# These are SQL statements to be executed in Supabase SQL Editor

CREATE_LEAF_SCANS_BUCKET = """
-- Create storage bucket for leaf scans (if not exists)
-- This is typically done through Supabase Dashboard
-- Storage > Create New Bucket > Name: leaf-scans, Public: false

-- Storage policies for leaf-scans bucket
"""

LEAF_SCANS_UPLOAD_POLICY = """
-- Policy: Users can upload to their own folder in leaf-scans bucket
CREATE POLICY "Users can upload own leaf scans"
ON storage.objects
FOR INSERT
WITH CHECK (
    bucket_id = 'leaf-scans' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);
"""

LEAF_SCANS_READ_POLICY = """
-- Policy: Users can read their own files in leaf-scans bucket
CREATE POLICY "Users can view own leaf scans"
ON storage.objects
FOR SELECT
USING (
    bucket_id = 'leaf-scans' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);
"""

LEAF_SCANS_UPDATE_POLICY = """
-- Policy: Users can update their own files in leaf-scans bucket
CREATE POLICY "Users can update own leaf scans"
ON storage.objects
FOR UPDATE
USING (
    bucket_id = 'leaf-scans' 
    AND (storage.foldername(name))[1] = auth.uid()::text
)
WITH CHECK (
    bucket_id = 'leaf-scans' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);
"""

LEAF_SCANS_DELETE_POLICY = """
-- Policy: Users can delete their own files in leaf-scans bucket
CREATE POLICY "Users can delete own leaf scans"
ON storage.objects
FOR DELETE
USING (
    bucket_id = 'leaf-scans' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);
"""

CREATE_LEAF_THUMBNAILS_BUCKET = """
-- Create storage bucket for leaf thumbnails (if not exists)
-- This is typically done through Supabase Dashboard
-- Storage > Create New Bucket > Name: leaf-thumbnails, Public: false
"""

LEAF_THUMBNAILS_UPLOAD_POLICY = """
-- Policy: Users can upload to their own folder in leaf-thumbnails bucket
CREATE POLICY "Users can upload own thumbnails"
ON storage.objects
FOR INSERT
WITH CHECK (
    bucket_id = 'leaf-thumbnails' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);
"""

LEAF_THUMBNAILS_READ_POLICY = """
-- Policy: Users can read their own files in leaf-thumbnails bucket
CREATE POLICY "Users can view own thumbnails"
ON storage.objects
FOR SELECT
USING (
    bucket_id = 'leaf-thumbnails' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);
"""

LEAF_THUMBNAILS_UPDATE_POLICY = """
-- Policy: Users can update their own files in leaf-thumbnails bucket
CREATE POLICY "Users can update own thumbnails"
ON storage.objects
FOR UPDATE
USING (
    bucket_id = 'leaf-thumbnails' 
    AND (storage.foldername(name))[1] = auth.uid()::text
)
WITH CHECK (
    bucket_id = 'leaf-thumbnails' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);
"""

LEAF_THUMBNAILS_DELETE_POLICY = """
-- Policy: Users can delete their own files in leaf-thumbnails bucket
CREATE POLICY "Users can delete own thumbnails"
ON storage.objects
FOR DELETE
USING (
    bucket_id = 'leaf-thumbnails' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);
"""

# Complete setup script for both buckets
COMPLETE_STORAGE_POLICIES = """
-- Complete Storage Policy Setup for NutriPlot AI
-- Run this in Supabase SQL Editor after creating buckets through Dashboard

-- ====================================
-- Leaf Scans Bucket Policies
-- ====================================

-- Upload policy
CREATE POLICY "Users can upload own leaf scans"
ON storage.objects
FOR INSERT
WITH CHECK (
    bucket_id = 'leaf-scans' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);

-- Read policy
CREATE POLICY "Users can view own leaf scans"
ON storage.objects
FOR SELECT
USING (
    bucket_id = 'leaf-scans' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);

-- Update policy
CREATE POLICY "Users can update own leaf scans"
ON storage.objects
FOR UPDATE
USING (
    bucket_id = 'leaf-scans' 
    AND (storage.foldername(name))[1] = auth.uid()::text
)
WITH CHECK (
    bucket_id = 'leaf-scans' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);

-- Delete policy
CREATE POLICY "Users can delete own leaf scans"
ON storage.objects
FOR DELETE
USING (
    bucket_id = 'leaf-scans' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);

-- ====================================
-- Leaf Thumbnails Bucket Policies
-- ====================================

-- Upload policy
CREATE POLICY "Users can upload own thumbnails"
ON storage.objects
FOR INSERT
WITH CHECK (
    bucket_id = 'leaf-thumbnails' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);

-- Read policy
CREATE POLICY "Users can view own thumbnails"
ON storage.objects
FOR SELECT
USING (
    bucket_id = 'leaf-thumbnails' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);

-- Update policy
CREATE POLICY "Users can update own thumbnails"
ON storage.objects
FOR UPDATE
USING (
    bucket_id = 'leaf-thumbnails' 
    AND (storage.foldername(name))[1] = auth.uid()::text
)
WITH CHECK (
    bucket_id = 'leaf-thumbnails' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);

-- Delete policy
CREATE POLICY "Users can delete own thumbnails"
ON storage.objects
FOR DELETE
USING (
    bucket_id = 'leaf-thumbnails' 
    AND (storage.foldername(name))[1] = auth.uid()::text
);
"""

# Verification queries
VERIFY_STORAGE_POLICIES = """
-- Verify storage policies
SELECT 
    policyname,
    tablename,
    cmd,
    roles
FROM pg_policies 
WHERE tablename = 'objects'
ORDER BY policyname;

-- List all storage buckets
SELECT * FROM storage.buckets;
"""
