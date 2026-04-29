"""
Prescription Routes - API Endpoints for Fertilizer Recommendations

This module provides REST API endpoints for:
- Generating field-specific fertilizer prescriptions
- Analyzing field health from scan data
- Calculating fertilizer application rates
- Cost estimation
"""

from pathlib import Path
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from schemas.prescription import PrescriptionRequest, PrescriptionResponse
from services.prescription_service import (
    generate_prescription,
    list_available_fertilizers,
    FERTILIZER_RATES,
    APPLICATION_TIMING,
    SAFETY_NOTES,
)
from services.ml_engine import (
    InferenceError,
    ModelNotLoadedError,
    ImageProcessingError,
    InvalidSubjectError,
    CorruptedImageError,
    predict_deficiency,
)
from utils.database import get_db
from utils.auth_middleware import get_current_user
from models import User
import logging

logger = logging.getLogger(__name__)


# Create router
router = APIRouter(prefix="/api/v1/prescriptions", tags=["prescriptions"])


# ── Inline calculator schemas ──────────────────────────────────────────────

CROP_MULTIPLIERS: dict = {
    "Wheat": 1.0,
    "Rice": 1.1,
    "Corn": 1.2,
    "Maize": 1.2,
    "Soybean": 0.9,
    "Cotton": 1.0,
    "Potato": 1.1,
    "Tomato": 1.15,
    "Sugarcane": 1.3,
    "Other": 1.0,
}

UNIT_CONVERSIONS_TO_ACRES: dict = {
    "acres": 1.0,
    "hectares": 2.47105,
    "square_meters": 0.000247105,
}

DEFICIENCY_NUTRIENT_MAP: dict = {
    "Nitrogen Deficiency": "Nitrogen",
    "Potassium Deficiency": "Potassium",
    "Phosphorus Deficiency": "Phosphorus",
    "Magnesium Deficiency": "Magnesium",
    "Iron Deficiency": "Iron",
    "Calcium Deficiency": "Calcium",
}


class CalculateRequest(BaseModel):
    deficiency: str = Field(
        ..., description="Detected deficiency label (e.g. 'Nitrogen Deficiency')"
    )
    severity: str = Field("Moderate", description="Severity: Mild | Moderate | Severe")
    crop_type: str = Field(
        "Other", description="Crop type for application-rate multiplier"
    )
    area: float = Field(..., gt=0, description="Field area value")
    unit: str = Field(
        "acres", description="Area unit: acres | hectares | square_meters"
    )


class CalculateResponse(BaseModel):
    deficiency: str
    nutrient: str
    severity: str
    crop_type: str
    area_acres: float
    fertilizer_type: str
    rate_per_acre: float
    total_quantity_kg: float
    estimated_cost_inr: float
    application_timing: dict
    alternative_options: list = []
    safety_notes: list[str]
    summary: str
    ai_insights: Optional[dict] = None


@router.post(
    "/calculate",
    response_model=CalculateResponse,
    summary="Instant prescription calculator",
    description=(
        "Calculate exact fertilizer quantity from a deficiency label + area. "
        "No field_id required — use directly after a leaf scan result."
    ),
)
async def calculate_prescription(
    body: CalculateRequest,
    current_user: User = Depends(get_current_user),
):
    """
    One-shot prescription calculator that now calls Hugging Face AI.
    """
    from services.ai_recommendations import generate_ai_recommendation
    import re

    nutrient = DEFICIENCY_NUTRIENT_MAP.get(body.deficiency)
    if not nutrient:
        nutrient = body.deficiency.replace(" Deficiency", "").strip()

    severity = body.severity.capitalize()
    if severity not in ("Mild", "Moderate", "Severe"):
        severity = "Moderate"

    # We still get static rate_data and total_kg for fallback maths
    nutrient_rates = FERTILIZER_RATES.get(nutrient, {})
    rate_data = nutrient_rates.get(
        severity,
        {
            "rate_per_acre": 50.0,
            "price_per_kg": 1.0,
            "fertilizer_type": "Custom Fertilizer",
        },
    )

    unit_key = body.unit.lower().replace(" ", "_")
    conversion = UNIT_CONVERSIONS_TO_ACRES.get(unit_key, 1.0)
    area_acres = body.area * conversion

    crop_mult = CROP_MULTIPLIERS.get(body.crop_type, 1.0)
    static_rate_per_acre = rate_data.get("rate_per_acre", 50) * crop_mult

    # Query AI
    try:
        ai_resp = generate_ai_recommendation(
            body.deficiency,
            fallback_data={
                "fertilizer": rate_data.get("fertilizer_type", "Fallback"),
                "dose": f"{static_rate_per_acre} kg/acre",
            },
            crop_type=body.crop_type,
            severity=severity,
            area_acres=area_acres,
        )
    except Exception as e:
        logger.error(f"Error calling AI: {e}")
        ai_resp = {
            "fertilizer": rate_data.get("fertilizer_type"),
            "dose": f"{static_rate_per_acre} kg/acre",
        }

    # Extract AI fertilizer name
    ai_fert = ai_resp.get(
        "fertilizer", rate_data.get("fertilizer_type", "AI Suggested Fertilizer")
    )
    options = ai_resp.get("fertilizer_options", [])
    if isinstance(options, list) and len(options) > 0:
        opts = options[0]
        ai_fert = opts.get("name", ai_fert)
        dose_str = str(
            opts.get(
                "rate",
                opts.get(
                    "dose_per_hectare", ai_resp.get("dose", f"{static_rate_per_acre}")
                ),
            )
        )
    else:
        dose_str = str(ai_resp.get("dose", f"{static_rate_per_acre}"))

    def parse_float(val):
        m = re.findall(r"[0-9.]+", str(val))
        if m:
            return float(m[0])
        return float(static_rate_per_acre)

    ai_rate = parse_float(dose_str)

    if "acre" not in dose_str.lower() and (
        "hect" in dose_str.lower() or "ha" in dose_str.lower()
    ):
        ai_rate = ai_rate / 2.47

    if ai_rate <= 0:
        ai_rate = static_rate_per_acre

    total_kg = round(ai_rate * area_acres, 2)

    # Check if AI estimated cost is available
    ai_cost = parse_float(ai_resp.get("estimated_cost", "0"))
    if ai_cost > 0 and (
        "INR" in str(ai_resp.get("estimated_cost", "")).upper()
        or "₹" in str(ai_resp.get("estimated_cost", ""))
    ):
        cost = round(ai_cost, 2)
    elif ai_cost > 0 and "USD" in str(ai_resp.get("estimated_cost", "")).upper():
        cost = round(ai_cost * 83.0, 2)  # convert USD to INR roughly
    else:
        cost = round(total_kg * rate_data.get("price_per_kg", 20), 2)

    timing = {
        "stage": ai_resp.get(
            "timing", APPLICATION_TIMING.get(nutrient, {}).get("stage", "Immediate")
        ),
        "timing": "AI recommendation",
        "notes": ai_resp.get("notes", "Always follow standard practices."),
    }

    area_display = f"{body.area} {body.unit}"
    summary = (
        f"To treat {body.deficiency} ({severity.lower()} severity) across {area_display} "
        f"of {body.crop_type}, apply {total_kg} kg of {ai_fert} (AI Recommended)."
    )

    safety = ai_resp.get("safety_reminders", SAFETY_NOTES[:4])

    logger.info(
        f"🔍 Prescription calculated via AI: {nutrient} / {severity} / "
        f"{area_acres:.2f} acres → {total_kg} kg (user: {current_user.id})"
    )

    # Extract comprehensive AI insights if available
    ai_insights = ai_resp.get("ai_insights", None)

    return CalculateResponse(
        deficiency=body.deficiency,
        nutrient=nutrient,
        severity=severity,
        crop_type=body.crop_type,
        area_acres=round(area_acres, 4),
        fertilizer_type=ai_fert,
        rate_per_acre=round(ai_rate, 2),
        total_quantity_kg=total_kg,
        estimated_cost_inr=cost,
        application_timing=timing,
        safety_notes=safety if isinstance(safety, list) else SAFETY_NOTES[:4],
        summary=summary,
        ai_insights=ai_insights,
    )


@router.post(
    "/diagnose",
    summary="Diagnose leaf image (no field required)",
    description=(
        "Run ML deficiency detection on a leaf image without creating a scan record. "
        "Returns deficiency label + confidence for use in the prescription calculator."
    ),
)
async def diagnose_leaf(
    image: UploadFile = File(..., description="Leaf image (JPEG/PNG)"),
    current_user: User = Depends(get_current_user),
):
    """Run ML on uploaded image, return deficiency result without saving to DB."""
    content_type = image.content_type or ""
    file_extension = Path(image.filename or "").suffix.lower()
    allowed_extensions = {".jpg", ".jpeg", ".png", ".webp"}
    is_image_content_type = content_type.startswith("image/")
    is_allowed_extension = file_extension in allowed_extensions

    if not is_image_content_type and not is_allowed_extension:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must be an image (JPEG, PNG, or WEBP).",
        )

    image_data = await image.read()
    if not image_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Image file is empty.",
        )

    try:
        result = predict_deficiency(image_data)

    except InvalidSubjectError as exc:
        logger.warning(f"OOD detection triggered in /diagnose: {exc}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid image detected. Please make sure the photo clearly shows a plant leaf, not a person or object.",
        )
    except CorruptedImageError as exc:
        logger.warning(f"Corrupted image in /diagnose: {exc}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File is corrupted, empty, or not a valid format. Try uploading a different JPG or PNG.",
        )
    except ImageProcessingError as exc:
        logger.warning(f"Invalid image in /diagnose: {exc}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unable to process image: {exc}",
        )
    except ModelNotLoadedError as exc:
        logger.error(f"ML model unavailable in /diagnose: {exc}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Diagnosis service is temporarily unavailable. Please try again shortly.",
        )
    except InferenceError as exc:
        logger.error(f"ML inference failed in /diagnose: {exc}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="ML inference failed. Please try a different image.",
        )
    except Exception as exc:
        logger.error(f"ML prediction failed in /diagnose: {exc}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Diagnosis failed due to a server error. Please try again.",
        )

    class_name = result.get("deficiency", "Unknown")
    confidence = result.get("confidence", 0)  # already 0-1 float
    is_healthy = class_name.lower() == "healthy"

    # Derive severity from confidence level
    conf_pct = confidence * 100
    if conf_pct >= 85:
        severity = "Severe"
    elif conf_pct >= 60:
        severity = "Moderate"
    else:
        severity = "Mild"

    logger.info(
        f"🔬 Diagnose: {class_name} " f"({conf_pct:.1f}%) (user: {current_user.id})"
    )

    return {
        "deficiency": class_name,
        "confidence": round(conf_pct, 1),
        "is_healthy": is_healthy,
        "severity": severity,
        "all_predictions": result.get("all_predictions", {}),
    }


@router.get(
    "/{field_id}",
    response_model=PrescriptionResponse,
    summary="Generate field prescription",
    description="Analyze field health and generate fertilizer recommendations "
    "based on scan data. Requires minimum 3 scans.",
)
async def get_field_prescription(
    field_id: str,
    include_cost: bool = Query(True, description="Include cost estimates"),
    min_scans: int = Query(
        1, ge=1, le=10, description="Minimum scans required for analysis"
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Generate comprehensive fertilizer prescription for a field

    **Phase 10.1 - Field Health Analysis:**
    - Retrieves all scans for the field
    - Groups by deficiency type
    - Calculates occurrence percentages
    - Determines dominant deficiency
    - Computes average confidence scores
    - Analyzes severity distribution
    - Generates overall health score (0-100)

    **Phase 10.2 - Fertilizer Calculation:**
    - Selects appropriate fertilizer based on deficiency
    - Calculates application rate per acre
    - Computes total quantity needed
    - Estimates total cost (optional)
    - Determines application timing

    **Parameters:**
    - **field_id**: UUID of field to analyze
    - **include_cost**: Include cost estimates (default: true)
    - **min_scans**: Minimum scans required (default: 3, range: 1-10)

    **Returns:**
    - Complete prescription with:
      - Deficiency analysis results
      - Fertilizer recommendations
      - Application timing
      - Cost breakdown
      - Safety notes
      - Follow-up recommendations

    **Requirements:**
    - Field must exist and belong to user
    - Minimum number of scans must be met
    - At least one deficiency must be detected

    **Errors:**
    - 400: Insufficient scans or invalid field
    - 404: Field not found
    - 500: Analysis or calculation failure

    **Example Response:**
    ```json
    {
      "prescription_id": "880e8400-...",
      "field_name": "North Field",
      "field_area_acres": 25.5,
      "total_scans_analyzed": 25,
      "dominant_deficiency": "Nitrogen",
      "overall_health_score": 65.0,
      "fertilizer_recommendations": [
        {
          "fertilizer_type": "Urea (46-0-0)",
          "nutrient": "Nitrogen",
          "application_rate_per_acre": 50.0,
          "total_quantity_kg": 1275.0,
          "estimated_cost_inr": 7650.0
        }
      ],
      "total_estimated_cost": 7650.0
    }
    ```

    **Health Score Interpretation:**
    - 80-100: Excellent - Minimal intervention needed
    - 60-79: Good - Monitor and address minor deficiencies
    - 40-59: Fair - Action recommended
    - 0-39: Poor - Immediate intervention required

    **Application Process:**
    1. Review deficiency analysis and dominant issues
    2. Check fertilizer recommendations and quantities
    3. Review application timing for optimal results
    4. Follow safety notes during application
    5. Schedule follow-up scans to monitor improvement
    """
    try:
        # Generate prescription using service
        prescription = generate_prescription(
            db=db,
            field_id=field_id,
            user_id=current_user.id,
            include_cost=include_cost,
            min_scans=min_scans,
        )

        return prescription

    except ValueError as e:
        # Field not found, insufficient scans, or validation error
        error_message = str(e)

        if "not found" in error_message.lower():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail=error_message
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=error_message
            )

    except Exception as e:
        logger.error(f"❌ Prescription generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate prescription: {str(e)}",
        )


@router.get(
    "/fertilizers/list",
    summary="List available fertilizers",
    description="Get list of all available fertilizer types organized by nutrient",
)
async def list_fertilizers():
    """
    List all available fertilizer types

    Returns a dictionary mapping each nutrient deficiency to the
    fertilizer products available for treatment.

    **Returns:**
    ```json
    {
      "Nitrogen": ["Urea (46-0-0)"],
      "Phosphorus": ["Triple Superphosphate (0-46-0)"],
      "Potassium": ["Muriate of Potash (0-0-60)"],
      "Magnesium": ["Magnesium Sulfate (Epsom Salt)"],
      "Iron": ["Iron Chelate (Fe-EDTA)"],
      "Calcium": ["Gypsum (Calcium Sulfate)"]
    }
    ```

    **Use Case:**
    - Reference for understanding prescription recommendations
    - Planning fertilizer procurement
    - Comparing alternative treatments
    """
    try:
        fertilizers = list_available_fertilizers()
        return {"fertilizers": fertilizers, "total_nutrients": len(fertilizers)}
    except Exception as e:
        logger.error(f"❌ Failed to list fertilizers: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve fertilizer list",
        )


@router.post(
    "",
    response_model=PrescriptionResponse,
    summary="Generate prescription (POST)",
    description="Alternative POST endpoint for prescription generation",
)
async def create_prescription(
    request: PrescriptionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Generate prescription using POST request

    Alternative to GET endpoint, accepts JSON body instead of query parameters.

    **Request Body:**
    ```json
    {
      "field_id": "550e8400-e29b-41d4-a716-446655440000",
      "include_cost_estimate": true
    }
    ```

    Returns same response as GET /prescriptions/{field_id}
    """
    try:
        prescription = generate_prescription(
            db=db,
            field_id=request.field_id,
            user_id=current_user.id,
            include_cost=request.include_cost_estimate,
            min_scans=1,
        )

        return prescription

    except ValueError as e:
        error_message = str(e)

        if "not found" in error_message.lower():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail=error_message
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=error_message
            )

    except Exception as e:
        logger.error(f"❌ Prescription generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate prescription: {str(e)}",
        )
