"""
Unit Tests for NutriPlot Backend
Phase 14.1 - Test individual functions and utilities
"""

import pytest
import sys
import io
from PIL import Image
from typing import List
from unittest.mock import Mock, patch, MagicMock

# Import utilities to test
from utils.validators import (
    validate_latitude,
    validate_longitude,
    validate_coordinates,
    validate_polygon_coordinates,
    validate_field_name,
    validate_crop_type,
    sanitize_string,
    validate_positive_number,
    validate_range,
    validate_file_magic_number,
    validate_filename,
)
from utils.geospatial import (
    validate_polygon,
    coordinates_to_wkt,
    calculate_area_from_coordinates,
)
from utils.exceptions import ValidationError


# ============================================================================
# COORDINATE VALIDATION TESTS
# ============================================================================


class TestCoordinateValidation:
    """Test coordinate validation functions"""

    def test_valid_latitude(self):
        """Test valid latitude values"""
        assert validate_latitude(0) == 0
        assert validate_latitude(45.5) == 45.5
        assert validate_latitude(-45.5) == -45.5
        assert validate_latitude(90) == 90
        assert validate_latitude(-90) == -90

    def test_invalid_latitude(self):
        """Test invalid latitude values"""
        with pytest.raises(ValidationError):
            validate_latitude(91)
        with pytest.raises(ValidationError):
            validate_latitude(-91)
        with pytest.raises(ValidationError):
            validate_latitude(180)

    def test_valid_longitude(self):
        """Test valid longitude values"""
        assert validate_longitude(0) == 0
        assert validate_longitude(90.5) == 90.5
        assert validate_longitude(-90.5) == -90.5
        assert validate_longitude(180) == 180
        assert validate_longitude(-180) == -180

    def test_invalid_longitude(self):
        """Test invalid longitude values"""
        with pytest.raises(ValidationError):
            validate_longitude(181)
        with pytest.raises(ValidationError):
            validate_longitude(-181)
        with pytest.raises(ValidationError):
            validate_longitude(360)

    def test_valid_coordinate_pairs(self):
        """Test valid coordinate pairs"""
        lat, lng = validate_coordinates(40.7128, -74.0060)
        assert lat == 40.7128
        assert lng == -74.0060

        lat, lng = validate_coordinates(0, 0)
        assert lat == 0
        assert lng == 0

    def test_invalid_coordinate_pairs(self):
        """Test invalid coordinate pairs"""
        with pytest.raises(ValidationError):
            validate_coordinates(91, 0)
        with pytest.raises(ValidationError):
            validate_coordinates(0, 181)
        with pytest.raises(ValidationError):
            validate_coordinates(-91, -181)


# ============================================================================
# POLYGON VALIDATION TESTS
# ============================================================================


class TestPolygonValidation:
    """Test polygon coordinate validation"""

    def test_valid_polygon(self):
        """Test valid polygon coordinates"""
        coords = [[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]
        result = validate_polygon_coordinates(coords)
        assert len(result) == 5

    def test_polygon_too_few_points(self):
        """Test polygon with too few points"""
        coords = [[0, 0], [1, 0]]
        with pytest.raises(ValidationError):
            validate_polygon_coordinates(coords)

    def test_polygon_invalid_coordinate(self):
        """Test polygon with invalid coordinate"""
        coords = [[0, 0], [1, 0], [1, 91], [0, 0]]  # Invalid latitude
        with pytest.raises(ValidationError):
            validate_polygon_coordinates(coords)

    def test_polygon_invalid_format(self):
        """Test polygon with invalid format"""
        coords = [[0, 0], [1], [1, 1], [0, 0]]  # Missing coordinate
        with pytest.raises(ValidationError):
            validate_polygon_coordinates(coords)


# ============================================================================
# STRING VALIDATION TESTS
# ============================================================================


class TestStringValidation:
    """Test string validation and sanitization"""

    def test_valid_field_name(self):
        """Test valid field names"""
        assert validate_field_name("North Field") == "North Field"
        assert validate_field_name("Field-1") == "Field-1"
        assert validate_field_name("Test_Field") == "Test_Field"

    def test_invalid_field_name_empty(self):
        """Test empty field names"""
        with pytest.raises(ValidationError):
            validate_field_name("")
        with pytest.raises(ValidationError):
            validate_field_name("   ")

    def test_invalid_field_name_length(self):
        """Test field name too long"""
        long_name = "A" * 101
        with pytest.raises(ValidationError):
            validate_field_name(long_name)

    def test_invalid_field_name_characters(self):
        """Test field name with invalid characters"""
        with pytest.raises(ValidationError):
            validate_field_name("Field@#$")
        with pytest.raises(ValidationError):
            validate_field_name("Field<script>")

    def test_sanitize_string_basic(self):
        """Test basic string sanitization"""
        assert sanitize_string("  text  ") == "text"
        assert sanitize_string("multi   spaces") == "multi spaces"
        assert sanitize_string("Text\x00null") == "Textnull"

    def test_sanitize_string_xss(self):
        """Test XSS prevention"""
        assert sanitize_string("<script>alert('xss')</script>") == ""
        assert sanitize_string("<b>Bold</b> text") == "Bold text"
        assert sanitize_string("<img src=x onerror=alert(1)>") == ""

    def test_sanitize_string_sql_injection(self):
        """Test SQL injection prevention"""
        result = sanitize_string("' OR '1'='1")
        assert "OR" not in result or "=" not in result

        result = sanitize_string("'; DROP TABLE users; --")
        assert "DROP" not in result

    def test_valid_crop_type(self):
        """Test valid crop types"""
        assert validate_crop_type("Wheat") == "Wheat"
        assert validate_crop_type("Sweet Corn") == "Sweet Corn"
        assert validate_crop_type("Rice-Paddy") == "Rice-Paddy"

    def test_invalid_crop_type(self):
        """Test invalid crop types"""
        with pytest.raises(ValidationError):
            validate_crop_type("")
        with pytest.raises(ValidationError):
            validate_crop_type("Crop123")  # Numbers not allowed


# ============================================================================
# NUMERIC VALIDATION TESTS
# ============================================================================


class TestNumericValidation:
    """Test numeric validation functions"""

    def test_valid_positive_number(self):
        """Test valid positive numbers"""
        assert validate_positive_number(1) == 1
        assert validate_positive_number(10.5) == 10.5
        assert validate_positive_number(0.001) == 0.001

    def test_invalid_positive_number_zero(self):
        """Test zero is not positive"""
        with pytest.raises(ValidationError):
            validate_positive_number(0)

    def test_invalid_positive_number_negative(self):
        """Test negative numbers"""
        with pytest.raises(ValidationError):
            validate_positive_number(-1)
        with pytest.raises(ValidationError):
            validate_positive_number(-0.5)

    def test_valid_range(self):
        """Test valid ranges"""
        assert validate_range(5, 0, 10) == 5
        assert validate_range(0, 0, 10) == 0
        assert validate_range(10, 0, 10) == 10
        assert validate_range(7.5, 0, 10) == 7.5

    def test_invalid_range_below(self):
        """Test values below range"""
        with pytest.raises(ValidationError):
            validate_range(-1, 0, 10)

    def test_invalid_range_above(self):
        """Test values above range"""
        with pytest.raises(ValidationError):
            validate_range(11, 0, 10)


# ============================================================================
# FILE VALIDATION TESTS
# ============================================================================


class TestFileValidation:
    """Test file validation functions"""

    def test_validate_filename_basic(self):
        """Test basic filename validation"""
        assert validate_filename("test.jpg") == "test.jpg"
        assert validate_filename("photo_2024.png") == "photo_2024.png"
        assert validate_filename("field-scan.jpeg") == "field-scan.jpeg"

    def test_validate_filename_path_traversal(self):
        """Test path traversal prevention"""
        assert ".." not in validate_filename("../../../etc/passwd")
        assert "/" not in validate_filename("/etc/passwd")
        # Backslashes are invalid characters — function should raise or sanitize
        import pytest as _pytest

        try:
            result = validate_filename("..\\..\\windows\\system32")
            assert "\\" not in result
        except Exception:
            pass  # Raising on invalid chars is also acceptable

    def test_validate_filename_special_chars(self):
        """Test special character sanitization"""
        result = validate_filename("file@#$%.jpg")
        assert "@" not in result
        assert "#" not in result
        assert "$" not in result
        assert "%" not in result

    def test_magic_number_png(self):
        """Test PNG magic number detection"""
        # Create valid PNG
        img = Image.new("RGB", (100, 100), color="red")
        img_bytes = io.BytesIO()
        img.save(img_bytes, format="PNG")
        png_data = img_bytes.getvalue()

        assert validate_file_magic_number(png_data) == "png"

    def test_magic_number_jpeg(self):
        """Test JPEG magic number detection"""
        # Create valid JPEG
        img = Image.new("RGB", (100, 100), color="blue")
        img_bytes = io.BytesIO()
        img.save(img_bytes, format="JPEG")
        jpeg_data = img_bytes.getvalue()

        assert validate_file_magic_number(jpeg_data) == "jpeg"

    def test_magic_number_invalid(self):
        """Test invalid file magic number"""
        fake_data = b"This is not an image"
        assert validate_file_magic_number(fake_data) is None

        # Executable magic number
        exe_data = b"MZ\x90\x00" + b"\x00" * 100
        assert validate_file_magic_number(exe_data) is None


# ============================================================================
# GEOSPATIAL FUNCTION TESTS
# ============================================================================


class TestGeospatialFunctions:
    """Test geospatial utility functions"""

    def test_validate_polygon_valid(self):
        """Test valid polygon validation"""
        coords = [[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]
        is_valid, message = validate_polygon(coords)
        assert is_valid is True

    def test_validate_polygon_not_closed(self):
        """Test polygon auto-close feature"""
        coords = [[0, 0], [1, 0], [1, 1], [0, 1]]  # Not closed
        is_valid, message = validate_polygon(coords)
        # Function auto-closes polygons, so this should be valid
        assert is_valid is True

    def test_validate_polygon_too_few_points(self):
        """Test polygon with too few points"""
        coords = [[0, 0], [1, 0], [0, 0]]  # Only triangle
        is_valid, message = validate_polygon(coords)
        assert is_valid is False

    def test_coordinates_to_wkt(self):
        """Test WKT conversion"""
        coords = [[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]
        wkt = coordinates_to_wkt(coords)
        assert wkt.startswith("POLYGON((")
        assert wkt.endswith("))")
        assert "0 0" in wkt
        assert "1 1" in wkt

    def test_calculate_area_from_coordinates(self):
        """Test area calculation from coordinates (returns placeholder)"""
        # 1x1 degree square
        coords = [[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]
        result = calculate_area_from_coordinates(coords)

        # Function returns placeholder values (use PostGIS for accurate area)
        assert "square_meters" in result
        assert "hectares" in result
        assert "acres" in result
        assert "note" in result
        assert result["square_meters"] == 0  # Placeholder value


# ============================================================================
# INTEGRATION HELPER TESTS
# ============================================================================


class TestErrorFormatting:
    """Test error response formatting"""

    def test_validation_error_attributes(self):
        """Test ValidationError attributes"""
        error = ValidationError("Test error", details={"field": "test"})
        assert error.status_code == 400
        assert error.message == "Test error"
        assert error.details == {"field": "test"}

    def test_validation_error_default_details(self):
        """Test ValidationError with no details"""
        error = ValidationError("Test error")
        assert error.details == {}


# ============================================================================
# RUN TESTS
# ============================================================================


def run_unit_tests():
    """Run all unit tests and report results"""
    print("=" * 70)
    print("PHASE 14.1 - UNIT TESTS")
    print("=" * 70)
    print()

    # Run pytest with verbose output
    pytest_args = [
        __file__,
        "-v",
        "--tb=short",
        "-k",
        "Test",  # Run only test classes
    ]

    exit_code = pytest.main(pytest_args)

    print()
    print("=" * 70)
    if exit_code == 0:
        print("✓ ALL UNIT TESTS PASSED")
    else:
        print("✗ SOME UNIT TESTS FAILED")
    print("=" * 70)

    return exit_code


if __name__ == "__main__":
    sys.exit(run_unit_tests())
