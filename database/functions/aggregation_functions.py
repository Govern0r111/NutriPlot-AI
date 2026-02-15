"""
Aggregation Functions for Analytics and Statistics
Functions to calculate field health summaries and scan statistics
"""

# Get field health summary
FIELD_HEALTH_SUMMARY = """
-- Function: Get comprehensive health summary for a field
CREATE OR REPLACE FUNCTION get_field_health_summary(for_field_id UUID)
RETURNS TABLE(
    field_id UUID,
    field_name VARCHAR,
    total_scans BIGINT,
    healthy_scans BIGINT,
    deficiency_scans BIGINT,
    avg_confidence NUMERIC,
    most_common_deficiency VARCHAR,
    last_scan_date TIMESTAMP WITH TIME ZONE
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        f.id,
        f.name,
        COUNT(s.id) AS total_scans,
        COUNT(s.id) FILTER (WHERE s.deficiency_detected = 'healthy') AS healthy_scans,
        COUNT(s.id) FILTER (WHERE s.deficiency_detected != 'healthy') AS deficiency_scans,
        ROUND(AVG(s.confidence_score), 4) AS avg_confidence,
        MODE() WITHIN GROUP (ORDER BY s.deficiency_detected) AS most_common_deficiency,
        MAX(s.created_at) AS last_scan_date
    FROM fields f
    LEFT JOIN scans s ON s.field_id = f.id AND s.deleted_at IS NULL
    WHERE f.id = for_field_id AND f.deleted_at IS NULL
    GROUP BY f.id, f.name;
END;
$$ LANGUAGE plpgsql STABLE;

COMMENT ON FUNCTION get_field_health_summary IS 'Get comprehensive health summary for a specific field';
"""

# Calculate deficiency percentages
CALCULATE_DEFICIENCY_PERCENTAGES = """
-- Function: Calculate percentage of each deficiency type for a field
CREATE OR REPLACE FUNCTION calculate_deficiency_percentages(for_field_id UUID)
RETURNS TABLE(
    deficiency_type VARCHAR,
    scan_count BIGINT,
    percentage NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    WITH scan_counts AS (
        SELECT 
            s.deficiency_detected,
            COUNT(*) AS count
        FROM scans s
        WHERE 
            s.field_id = for_field_id 
            AND s.deleted_at IS NULL
        GROUP BY s.deficiency_detected
    ),
    total_scans AS (
        SELECT SUM(count) AS total FROM scan_counts
    )
    SELECT 
        sc.deficiency_detected,
        sc.count,
        ROUND((sc.count::NUMERIC / NULLIF(ts.total, 0) * 100), 2) AS percentage
    FROM scan_counts sc
    CROSS JOIN total_scans ts
    ORDER BY sc.count DESC;
END;
$$ LANGUAGE plpgsql STABLE;

COMMENT ON FUNCTION calculate_deficiency_percentages IS 'Calculate percentage distribution of deficiency types for a field';
"""

# Get scan statistics by field
GET_SCAN_STATISTICS = """
-- Function: Get detailed scan statistics for a field
CREATE OR REPLACE FUNCTION get_scan_statistics(for_field_id UUID)
RETURNS TABLE(
    total_scans BIGINT,
    scans_last_7_days BIGINT,
    scans_last_30_days BIGINT,
    avg_confidence NUMERIC,
    min_confidence NUMERIC,
    max_confidence NUMERIC,
    deficiency_types_detected BIGINT,
    avg_processing_time_ms NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COUNT(*) AS total_scans,
        COUNT(*) FILTER (WHERE s.created_at >= NOW() - INTERVAL '7 days') AS scans_last_7_days,
        COUNT(*) FILTER (WHERE s.created_at >= NOW() - INTERVAL '30 days') AS scans_last_30_days,
        ROUND(AVG(s.confidence_score), 4) AS avg_confidence,
        ROUND(MIN(s.confidence_score), 4) AS min_confidence,
        ROUND(MAX(s.confidence_score), 4) AS max_confidence,
        COUNT(DISTINCT s.deficiency_detected) AS deficiency_types_detected,
        ROUND(AVG(s.processing_time_ms), 2) AS avg_processing_time_ms
    FROM scans s
    WHERE 
        s.field_id = for_field_id 
        AND s.deleted_at IS NULL;
END;
$$ LANGUAGE plpgsql STABLE;

COMMENT ON FUNCTION get_scan_statistics IS 'Get detailed statistics for scans in a field';
"""

# Get user-wide statistics
GET_USER_STATISTICS = """
-- Function: Get overall statistics for a user across all fields
CREATE OR REPLACE FUNCTION get_user_statistics(for_user_id UUID)
RETURNS TABLE(
    total_fields BIGINT,
    total_area_acres NUMERIC,
    total_scans BIGINT,
    scans_this_month BIGINT,
    fields_with_deficiencies BIGINT,
    most_common_deficiency VARCHAR,
    avg_confidence NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COUNT(DISTINCT f.id) AS total_fields,
        ROUND(SUM(f.area_acres), 2) AS total_area_acres,
        COUNT(s.id) AS total_scans,
        COUNT(s.id) FILTER (
            WHERE s.created_at >= DATE_TRUNC('month', CURRENT_DATE)
        ) AS scans_this_month,
        COUNT(DISTINCT f.id) FILTER (
            WHERE s.deficiency_detected != 'healthy'
        ) AS fields_with_deficiencies,
        MODE() WITHIN GROUP (ORDER BY s.deficiency_detected) AS most_common_deficiency,
        ROUND(AVG(s.confidence_score), 4) AS avg_confidence
    FROM fields f
    LEFT JOIN scans s ON s.field_id = f.id AND s.deleted_at IS NULL
    WHERE 
        f.user_id = for_user_id 
        AND f.deleted_at IS NULL;
END;
$$ LANGUAGE plpgsql STABLE;

COMMENT ON FUNCTION get_user_statistics IS 'Get overall statistics for a user across all fields';
"""

# Get deficiency trend over time
GET_DEFICIENCY_TREND = """
-- Function: Get deficiency detection trend over time for a field
CREATE OR REPLACE FUNCTION get_deficiency_trend(
    for_field_id UUID,
    days_back INTEGER DEFAULT 30
)
RETURNS TABLE(
    date DATE,
    healthy_count BIGINT,
    nitrogen_count BIGINT,
    phosphorus_count BIGINT,
    potassium_count BIGINT,
    other_count BIGINT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        s.created_at::DATE AS date,
        COUNT(*) FILTER (WHERE s.deficiency_detected = 'healthy') AS healthy_count,
        COUNT(*) FILTER (WHERE s.deficiency_detected = 'nitrogen') AS nitrogen_count,
        COUNT(*) FILTER (WHERE s.deficiency_detected = 'phosphorus') AS phosphorus_count,
        COUNT(*) FILTER (WHERE s.deficiency_detected = 'potassium') AS potassium_count,
        COUNT(*) FILTER (WHERE s.deficiency_detected = 'other') AS other_count
    FROM scans s
    WHERE 
        s.field_id = for_field_id 
        AND s.deleted_at IS NULL
        AND s.created_at >= NOW() - (days_back || ' days')::INTERVAL
    GROUP BY s.created_at::DATE
    ORDER BY date DESC;
END;
$$ LANGUAGE plpgsql STABLE;

COMMENT ON FUNCTION get_deficiency_trend IS 'Get deficiency detection trend over time for a field';
"""

# Get low confidence scans
GET_LOW_CONFIDENCE_SCANS = """
-- Function: Get scans with confidence below threshold
CREATE OR REPLACE FUNCTION get_low_confidence_scans(
    for_user_id UUID,
    confidence_threshold NUMERIC DEFAULT 0.7
)
RETURNS TABLE(
    scan_id UUID,
    field_name VARCHAR,
    deficiency_detected VARCHAR,
    confidence_score NUMERIC,
    scan_date TIMESTAMP WITH TIME ZONE
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        s.id,
        f.name,
        s.deficiency_detected,
        s.confidence_score,
        s.created_at
    FROM scans s
    JOIN fields f ON f.id = s.field_id
    WHERE 
        s.user_id = for_user_id 
        AND s.deleted_at IS NULL
        AND s.confidence_score < confidence_threshold
    ORDER BY s.confidence_score ASC;
END;
$$ LANGUAGE plpgsql STABLE;

COMMENT ON FUNCTION get_low_confidence_scans IS 'Get scans with confidence score below threshold';
"""

# Complete aggregation functions setup
COMPLETE_AGGREGATION_FUNCTIONS = """
-- Complete Aggregation Functions Setup for NutriPlot AI

-- Field health summary
CREATE OR REPLACE FUNCTION get_field_health_summary(for_field_id UUID)
RETURNS TABLE(
    field_id UUID, field_name VARCHAR, total_scans BIGINT,
    healthy_scans BIGINT, deficiency_scans BIGINT, avg_confidence NUMERIC,
    most_common_deficiency VARCHAR, last_scan_date TIMESTAMP WITH TIME ZONE
) AS $$
BEGIN
    RETURN QUERY
    SELECT f.id, f.name,
        COUNT(s.id),
        COUNT(s.id) FILTER (WHERE s.deficiency_detected = 'healthy'),
        COUNT(s.id) FILTER (WHERE s.deficiency_detected != 'healthy'),
        ROUND(AVG(s.confidence_score), 4),
        MODE() WITHIN GROUP (ORDER BY s.deficiency_detected),
        MAX(s.created_at)
    FROM fields f
    LEFT JOIN scans s ON s.field_id = f.id AND s.deleted_at IS NULL
    WHERE f.id = for_field_id AND f.deleted_at IS NULL
    GROUP BY f.id, f.name;
END;
$$ LANGUAGE plpgsql STABLE;

-- Deficiency percentages
CREATE OR REPLACE FUNCTION calculate_deficiency_percentages(for_field_id UUID)
RETURNS TABLE(deficiency_type VARCHAR, scan_count BIGINT, percentage NUMERIC) AS $$
BEGIN
    RETURN QUERY
    WITH scan_counts AS (
        SELECT s.deficiency_detected, COUNT(*) AS count
        FROM scans s
        WHERE s.field_id = for_field_id AND s.deleted_at IS NULL
        GROUP BY s.deficiency_detected
    ),
    total_scans AS (SELECT SUM(count) AS total FROM scan_counts)
    SELECT sc.deficiency_detected, sc.count,
        ROUND((sc.count::NUMERIC / NULLIF(ts.total, 0) * 100), 2)
    FROM scan_counts sc CROSS JOIN total_scans ts
    ORDER BY sc.count DESC;
END;
$$ LANGUAGE plpgsql STABLE;

-- Scan statistics
CREATE OR REPLACE FUNCTION get_scan_statistics(for_field_id UUID)
RETURNS TABLE(
    total_scans BIGINT, scans_last_7_days BIGINT, scans_last_30_days BIGINT,
    avg_confidence NUMERIC, min_confidence NUMERIC, max_confidence NUMERIC,
    deficiency_types_detected BIGINT, avg_processing_time_ms NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT COUNT(*),
        COUNT(*) FILTER (WHERE s.created_at >= NOW() - INTERVAL '7 days'),
        COUNT(*) FILTER (WHERE s.created_at >= NOW() - INTERVAL '30 days'),
        ROUND(AVG(s.confidence_score), 4),
        ROUND(MIN(s.confidence_score), 4),
        ROUND(MAX(s.confidence_score), 4),
        COUNT(DISTINCT s.deficiency_detected),
        ROUND(AVG(s.processing_time_ms), 2)
    FROM scans s
    WHERE s.field_id = for_field_id AND s.deleted_at IS NULL;
END;
$$ LANGUAGE plpgsql STABLE;

-- User statistics
CREATE OR REPLACE FUNCTION get_user_statistics(for_user_id UUID)
RETURNS TABLE(
    total_fields BIGINT, total_area_acres NUMERIC, total_scans BIGINT,
    scans_this_month BIGINT, fields_with_deficiencies BIGINT,
    most_common_deficiency VARCHAR, avg_confidence NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT COUNT(DISTINCT f.id),
        ROUND(SUM(f.area_acres), 2),
        COUNT(s.id),
        COUNT(s.id) FILTER (WHERE s.created_at >= DATE_TRUNC('month', CURRENT_DATE)),
        COUNT(DISTINCT f.id) FILTER (WHERE s.deficiency_detected != 'healthy'),
        MODE() WITHIN GROUP (ORDER BY s.deficiency_detected),
        ROUND(AVG(s.confidence_score), 4)
    FROM fields f
    LEFT JOIN scans s ON s.field_id = f.id AND s.deleted_at IS NULL
    WHERE f.user_id = for_user_id AND f.deleted_at IS NULL;
END;
$$ LANGUAGE plpgsql STABLE;
"""
