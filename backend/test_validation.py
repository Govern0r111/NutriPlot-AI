"""
Test Error Handling and Input Validation
Phase 12.1 & 12.2 - Verify exception handlers and validators
"""

import sys
from utils.validators import (
    validate_latitude,
    validate_longitude,
    validate_coordinates,
    validate_polygon_coordinates,
    validate_field_name,
    validate_crop_type,
    validate_image_file,
    validate_filename,
    validate_positive_number,
    validate_range,
    sanitize_string,
)
from utils.exceptions import ValidationError
from colorama import init, Fore, Style
from pathlib import Path
from PIL import Image
import io

init(autoreset=True)


def print_header(text):
    print(f"\n{Fore.CYAN}{'='*70}")
    print(f"{Fore.CYAN}{text}")
    print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}")


def print_success(text):
    print(f"{Fore.GREEN}✓ {text}{Style.RESET_ALL}")


def print_error(text):
    print(f"{Fore.RED}✗ {text}{Style.RESET_ALL}")


def print_info(text):
    print(f"{Fore.YELLOW}→ {text}{Style.RESET_ALL}")


def _check_exception(test_name, test_func, should_fail=True):
    """Helper to test that function raises ValidationError"""
    try:
        result = test_func()
        if should_fail:
            print_error(f"{test_name}: Should have raised ValidationError")
            return False
        else:
            print_success(f"{test_name}: Passed (returned {result})")
            return True
    except ValidationError as e:
        if should_fail:
            print_success(f"{test_name}: Correctly raised ValidationError")
            print(f"    {Fore.CYAN}Message: {e.message}{Style.RESET_ALL}")
            return True
        else:
            print_error(
                f"{test_name}: Unexpectedly raised ValidationError: {e.message}"
            )
            return False
    except Exception as e:
        print_error(f"{test_name}: Raised unexpected exception: {e}")
        return False


def test_coordinate_validation():
    """Test coordinate validators"""
    print_header("TESTING COORDINATE VALIDATION")

    passed = 0
    total = 0

    # Valid coordinates
    total += 1
    if _check_exception(
        "Valid latitude (37.4)", lambda: validate_latitude(37.4), should_fail=False
    ):
        passed += 1

    total += 1
    if _check_exception(
        "Valid longitude (-122.08)",
        lambda: validate_longitude(-122.08),
        should_fail=False,
    ):
        passed += 1

    total += 1
    if _check_exception(
        "Valid coordinates",
        lambda: validate_coordinates(37.4, -122.08),
        should_fail=False,
    ):
        passed += 1

    # Invalid coordinates
    total += 1
    if _check_exception("Invalid latitude (100)", lambda: validate_latitude(100)):
        passed += 1

    total += 1
    if _check_exception("Invalid latitude (-95)", lambda: validate_latitude(-95)):
        passed += 1

    total += 1
    if _check_exception("Invalid longitude (200)", lambda: validate_longitude(200)):
        passed += 1

    total += 1
    if _check_exception("Invalid longitude (-190)", lambda: validate_longitude(-190)):
        passed += 1

    # Polygon validation
    valid_polygon = [[-122.1, 37.4], [-122.1, 37.5], [-122.0, 37.5], [-122.0, 37.4]]
    total += 1
    if _check_exception(
        "Valid polygon",
        lambda: validate_polygon_coordinates(valid_polygon),
        should_fail=False,
    ):
        passed += 1

    total += 1
    if _check_exception(
        "Polygon too small (2 points)",
        lambda: validate_polygon_coordinates([[-122, 37], [-122, 38]]),
    ):
        passed += 1

    invalid_polygon = [[-122, 95], [-122, 38], [-121, 38]]  # Invalid lat
    total += 1
    if _check_exception(
        "Polygon with invalid coordinate",
        lambda: validate_polygon_coordinates(invalid_polygon),
    ):
        passed += 1

    print_info(f"\nPassed {passed}/{total} coordinate validation tests")
    return passed == total


def test_string_validation():
    """Test string validators"""
    print_header("TESTING STRING VALIDATION")

    passed = 0
    total = 0

    # Field name validation
    total += 1
    if _check_exception(
        "Valid field name",
        lambda: validate_field_name("North Field"),
        should_fail=False,
    ):
        passed += 1

    total += 1
    if _check_exception(
        "Valid field name with numbers",
        lambda: validate_field_name("Field 123"),
        should_fail=False,
    ):
        passed += 1

    total += 1
    if _check_exception("Empty field name", lambda: validate_field_name("")):
        passed += 1

    total += 1
    if _check_exception("Field name too long", lambda: validate_field_name("A" * 101)):
        passed += 1

    total += 1
    if _check_exception(
        "Field name with special chars", lambda: validate_field_name("Field@#$%")
    ):
        passed += 1

    # Crop type validation
    total += 1
    if _check_exception(
        "Valid crop type", lambda: validate_crop_type("Corn"), should_fail=False
    ):
        passed += 1

    total += 1
    if _check_exception(
        "Valid crop type with spaces",
        lambda: validate_crop_type("Sweet Corn"),
        should_fail=False,
    ):
        passed += 1

    total += 1
    if _check_exception(
        "Crop type with numbers", lambda: validate_crop_type("Corn123")
    ):
        passed += 1

    total += 1
    if _check_exception("Empty crop type", lambda: validate_crop_type("")):
        passed += 1

    # String sanitization
    print_info("\nTesting string sanitization...")

    dirty_string = "  Hello  <script>alert('xss')</script>  World  "
    cleaned = sanitize_string(dirty_string)

    if "<script>" not in cleaned and "Hello" in cleaned:
        print_success("HTML tags removed from string")
        passed += 1
    else:
        print_error("String sanitization failed")
    total += 1

    print_info(f"\nPassed {passed}/{total} string validation tests")
    return passed == total


def test_file_validation():
    """Test file validators"""
    print_header("TESTING FILE VALIDATION")

    passed = 0
    total = 0

    # Filename validation
    total += 1
    if _check_exception(
        "Valid filename", lambda: validate_filename("image.jpg"), should_fail=False
    ):
        passed += 1

    # Path traversal - filename sanitizer removes path components (safe behavior)
    print_info("\nTesting path traversal protection...")
    result1 = validate_filename("../../../etc/passwd")
    if result1 == "passwd":  # Path stripped, only filename remains
        print_success("Path traversal blocked: ../../../etc/passwd → passwd")
        passed += 1
    else:
        print_error(f"Path traversal not handled correctly: got {result1}")
    total += 1

    result2 = validate_filename("path/to/file.jpg")
    if result2 == "file.jpg":  # Path stripped
        print_success("Path stripped: path/to/file.jpg → file.jpg")
        passed += 1
    else:
        print_error(f"Path not stripped correctly: got {result2}")
    total += 1

    # Image file validation
    print_info("\nTesting image file validation...")

    # Create a valid test image
    img = Image.new("RGB", (200, 200), color="red")
    img_bytes = io.BytesIO()
    img.save(img_bytes, format="JPEG")
    valid_image_data = img_bytes.getvalue()

    total += 1
    if _check_exception(
        "Valid JPEG image",
        lambda: validate_image_file(valid_image_data, "test.jpg"),
        should_fail=False,
    ):
        passed += 1

    # Empty file
    total += 1
    if _check_exception(
        "Empty image file", lambda: validate_image_file(b"", "test.jpg")
    ):
        passed += 1

    # Wrong extension
    total += 1
    if _check_exception(
        "Invalid extension (.exe)",
        lambda: validate_image_file(valid_image_data, "file.exe"),
    ):
        passed += 1

    # Invalid image content
    total += 1
    if _check_exception(
        "Invalid image content",
        lambda: validate_image_file(b"not an image", "test.jpg"),
    ):
        passed += 1

    # Too small image
    tiny_img = Image.new("RGB", (50, 50), color="blue")
    tiny_bytes = io.BytesIO()
    tiny_img.save(tiny_bytes, format="JPEG")

    total += 1
    if _check_exception(
        "Image too small (50x50)",
        lambda: validate_image_file(tiny_bytes.getvalue(), "tiny.jpg"),
    ):
        passed += 1

    print_info(f"\nPassed {passed}/{total} file validation tests")
    return passed == total


def test_numeric_validation():
    """Test numeric validators"""
    print_header("TESTING NUMERIC VALIDATION")

    passed = 0
    total = 0

    # Positive number validation
    total += 1
    if _check_exception(
        "Valid positive number", lambda: validate_positive_number(42), should_fail=False
    ):
        passed += 1

    total += 1
    if _check_exception("Zero (not positive)", lambda: validate_positive_number(0)):
        passed += 1

    total += 1
    if _check_exception("Negative number", lambda: validate_positive_number(-5)):
        passed += 1

    # Range validation
    total += 1
    if _check_exception(
        "Valid range (50 in 0-100)",
        lambda: validate_range(50, 0, 100),
        should_fail=False,
    ):
        passed += 1

    total += 1
    if _check_exception(
        "Below range (-1 in 0-100)", lambda: validate_range(-1, 0, 100)
    ):
        passed += 1

    total += 1
    if _check_exception(
        "Above range (101 in 0-100)", lambda: validate_range(101, 0, 100)
    ):
        passed += 1

    print_info(f"\nPassed {passed}/{total} numeric validation tests")
    return passed == total


def test_error_response_format():
    """Test that exceptions have correct structure"""
    print_header("TESTING ERROR RESPONSE FORMAT")

    try:
        validate_latitude(100)
    except ValidationError as e:
        print_info("ValidationError structure:")
        print(f"  Message: {e.message}")
        print(f"  Status Code: {e.status_code}")
        print(f"  Details: {e.details}")

        if e.status_code == 400 and e.message and isinstance(e.details, dict):
            print_success("Error structure is correct")
            return True
        else:
            print_error("Error structure is incorrect")
            return False

    print_error("No exception raised")
    return False


def main():
    """Run all validation tests"""
    print(f"{Fore.MAGENTA}")
    print("=" * 70)
    print("    PHASE 12.1 & 12.2 - ERROR HANDLING & VALIDATION TESTING")
    print("=" * 70)
    print(f"{Style.RESET_ALL}")

    results = []

    # Run test suites
    results.append(("Coordinate Validation", test_coordinate_validation()))
    results.append(("String Validation", test_string_validation()))
    results.append(("File Validation", test_file_validation()))
    results.append(("Numeric Validation", test_numeric_validation()))
    results.append(("Error Response Format", test_error_response_format()))

    # Summary
    print_header("TEST SUMMARY")

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = f"{Fore.GREEN}✓ PASS" if result else f"{Fore.RED}✗ FAIL"
        print(f"{status} - {name}{Style.RESET_ALL}")

    print(f"\n{Fore.CYAN}Overall: {passed}/{total} test suites passed{Style.RESET_ALL}")

    if passed == total:
        print_success("\n🎉 All Phase 12.1 & 12.2 tests passed!")
        print_info("\nNext steps:")
        print("  1. ✓ Exception handlers registered in main.py")
        print("  2. ✓ Input validators created and working")
        print("  3. → Start the server: python backend/start.py")
        print("  4. → Test API endpoints with invalid data")
        print("  5. → Check error responses at /docs")
        return 0
    else:
        print_error(f"\n❌ {total - passed} test suite(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
