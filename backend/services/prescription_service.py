"""
Prescription Service - Field Health Analysis and Fertilizer Recommendations

This service provides:
- Field health analysis from scan data
- Deficiency detection and classification
- Fertilizer recommendation calculations
- Application rate computations
"""

from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import uuid
import logging

from models.scan import Scan
from models.field import Field
from schemas.prescription import (
    DeficiencyAnalysis,
    FertilizerRecommendation,
    ApplicationTiming,
    PrescriptionResponse,
)

logger = logging.getLogger(__name__)


# ============================================================
# FERTILIZER APPLICATION RATES LOOKUP TABLE
# ============================================================

# Application rates in kg per acre based on deficiency and severity
# Format: {nutrient: {severity: {fertilizer_type: rate_per_acre}}}
FERTILIZER_RATES = {
    "Nitrogen": {
        "Mild": {
            "fertilizer_type": "Urea (46-0-0)",
            "rate_per_acre": 30.0,
            "nutrient_content": 0.46,  # 46% N
            "price_per_kg": 6.00,  # ₹/kg (Indian market price)
        },
        "Moderate": {
            "fertilizer_type": "Urea (46-0-0)",
            "rate_per_acre": 50.0,
            "nutrient_content": 0.46,
            "price_per_kg": 6.00,
        },
        "Severe": {
            "fertilizer_type": "Urea (46-0-0)",
            "rate_per_acre": 75.0,
            "nutrient_content": 0.46,
            "price_per_kg": 6.00,
        },
    },
    "Phosphorus": {
        "Mild": {
            "fertilizer_type": "Triple Superphosphate (0-46-0)",
            "rate_per_acre": 25.0,
            "nutrient_content": 0.46,  # 46% P₂O₅
            "price_per_kg": 28.00,  # ₹/kg
        },
        "Moderate": {
            "fertilizer_type": "Triple Superphosphate (0-46-0)",
            "rate_per_acre": 40.0,
            "nutrient_content": 0.46,
            "price_per_kg": 28.00,
        },
        "Severe": {
            "fertilizer_type": "Triple Superphosphate (0-46-0)",
            "rate_per_acre": 60.0,
            "nutrient_content": 0.46,
            "price_per_kg": 28.00,
        },
    },
    "Potassium": {
        "Mild": {
            "fertilizer_type": "Muriate of Potash (0-0-60)",
            "rate_per_acre": 25.0,
            "nutrient_content": 0.60,  # 60% K₂O
            "price_per_kg": 22.00,  # ₹/kg
        },
        "Moderate": {
            "fertilizer_type": "Muriate of Potash (0-0-60)",
            "rate_per_acre": 45.0,
            "nutrient_content": 0.60,
            "price_per_kg": 22.00,
        },
        "Severe": {
            "fertilizer_type": "Muriate of Potash (0-0-60)",
            "rate_per_acre": 65.0,
            "nutrient_content": 0.60,
            "price_per_kg": 22.00,
        },
    },
    "Magnesium": {
        "Mild": {
            "fertilizer_type": "Magnesium Sulfate (Epsom Salt)",
            "rate_per_acre": 20.0,
            "nutrient_content": 0.10,  # 10% Mg
            "price_per_kg": 35.00,  # ₹/kg
        },
        "Moderate": {
            "fertilizer_type": "Magnesium Sulfate (Epsom Salt)",
            "rate_per_acre": 35.0,
            "nutrient_content": 0.10,
            "price_per_kg": 35.00,
        },
        "Severe": {
            "fertilizer_type": "Magnesium Sulfate (Epsom Salt)",
            "rate_per_acre": 50.0,
            "nutrient_content": 0.10,
            "price_per_kg": 35.00,
        },
    },
    "Iron": {
        "Mild": {
            "fertilizer_type": "Iron Chelate (Fe-EDTA)",
            "rate_per_acre": 5.0,
            "nutrient_content": 0.13,  # 13% Fe
            "price_per_kg": 210.00,  # ₹/kg
        },
        "Moderate": {
            "fertilizer_type": "Iron Chelate (Fe-EDTA)",
            "rate_per_acre": 10.0,
            "nutrient_content": 0.13,
            "price_per_kg": 210.00,
        },
        "Severe": {
            "fertilizer_type": "Iron Chelate (Fe-EDTA)",
            "rate_per_acre": 15.0,
            "nutrient_content": 0.13,
            "price_per_kg": 210.00,
        },
    },
    "Calcium": {
        "Mild": {
            "fertilizer_type": "Gypsum (Calcium Sulfate)",
            "rate_per_acre": 30.0,
            "nutrient_content": 0.23,  # 23% Ca
            "price_per_kg": 6.00,  # ₹/kg
        },
        "Moderate": {
            "fertilizer_type": "Gypsum (Calcium Sulfate)",
            "rate_per_acre": 50.0,
            "nutrient_content": 0.23,
            "price_per_kg": 6.00,
        },
        "Severe": {
            "fertilizer_type": "Gypsum (Calcium Sulfate)",
            "rate_per_acre": 75.0,
            "nutrient_content": 0.23,
            "price_per_kg": 6.00,
        },
    },
}


# Application timing recommendations based on deficiency type
APPLICATION_TIMING = {
    "Nitrogen": {
        "stage": "Vegetative Growth",
        "timing": "Apply immediately, preferably in morning when stomata are open",
        "notes": "Split application recommended: 50% at planting, 50% at mid-season for better uptake",
    },
    "Phosphorus": {
        "stage": "Early Growth / Pre-Planting",
        "timing": "Apply before planting or during early vegetative stage",
        "notes": "Incorporate into soil for better root access. Phosphorus is immobile in soil.",
    },
    "Potassium": {
        "stage": "Reproductive Stage",
        "timing": "Apply during flowering or fruit development stages",
        "notes": "Can be applied in split doses. Important for fruit quality and disease resistance.",
    },
    "Magnesium": {
        "stage": "Mid-Season",
        "timing": "Apply during active growth, when deficiency symptoms appear",
        "notes": "Foliar application more effective for rapid correction. Soil application for long-term.",
    },
    "Iron": {
        "stage": "Early Vegetative",
        "timing": "Apply at first sign of chlorosis (yellowing)",
        "notes": "Foliar spray recommended for faster results. Soil pH should be maintained below 7.0.",
    },
    "Calcium": {
        "stage": "Throughout Season",
        "timing": "Apply before planting or during early growth",
        "notes": "Improves soil structure. Can be applied any time but best before heavy rain season.",
    },
}


# Safety and general notes
SAFETY_NOTES = [
    "Always wear protective equipment (gloves, mask, goggles) during fertilizer application",
    "Avoid application immediately before rain to prevent runoff and nutrient loss",
    "Keep fertilizers away from water sources to prevent contamination",
    "Store fertilizers in cool, dry place away from direct sunlight",
    "Follow local environmental regulations for fertilizer application",
    "Calibrate spreader equipment for accurate application rates",
]


# ============================================================
# PHASE 10.1: FIELD HEALTH ANALYSIS
# ============================================================


def analyze_field_health(
    db: Session, field_id: str, user_id: str, min_scans: int = 1
) -> Tuple[List[DeficiencyAnalysis], Optional[str], float]:
    """
    Analyze field health based on scan data

    Phase 10.1 Implementation:
    - Retrieves all scans for the field
    - Groups scans by deficiency type
    - Calculates occurrence percentage
    - Determines dominant deficiency
    - Calculates average confidence scores
    - Classifies severity distribution

    Args:
        db: Database session
        field_id: Field UUID to analyze
        user_id: User ID for ownership verification
        min_scans: Minimum scans required for analysis (default: 3)

    Returns:
        Tuple of (deficiency_analyses, dominant_deficiency, health_score)
        - deficiency_analyses: List of DeficiencyAnalysis objects
        - dominant_deficiency: Most prevalent deficiency or None
        - health_score: Overall field health (0-100)

    Raises:
        ValueError: If field not found, insufficient scans, or access denied
    """
    logger.info(f"📊 Analyzing field health: field_id={field_id}")

    # Verify field exists and belongs to user
    field = (
        db.query(Field)
        .filter(
            Field.id == field_id, Field.user_id == user_id, Field.deleted_at.is_(None)
        )
        .first()
    )

    if not field:
        raise ValueError(f"Field with ID {field_id} not found or access denied")

    # Get all scans for the field (exclude deleted)
    scans = (
        db.query(Scan)
        .filter(
            Scan.field_id == field_id,
            Scan.user_id == user_id,
            Scan.deleted_at.is_(None),
        )
        .all()
    )

    total_scans = len(scans)

    if total_scans < min_scans:
        raise ValueError(
            f"Insufficient scan data for analysis. "
            f"Found {total_scans} scans, minimum {min_scans} required. "
            f"Please scan more locations in this field."
        )

    logger.info(f"   - Total scans: {total_scans}")

    # Group scans by deficiency type
    deficiency_groups = {}
    healthy_count = 0

    for scan in scans:
        deficiency = scan.deficiency_detected

        if deficiency == "Healthy" or deficiency is None:
            healthy_count += 1
            continue

        if deficiency not in deficiency_groups:
            deficiency_groups[deficiency] = {
                "scans": [],
                "severities": {"Mild": 0, "Moderate": 0, "Severe": 0},
            }

        deficiency_groups[deficiency]["scans"].append(scan)

        # Count severity distribution
        severity = scan.severity or "Mild"
        if severity in deficiency_groups[deficiency]["severities"]:
            deficiency_groups[deficiency]["severities"][severity] += 1

    logger.info(f"   - Healthy scans: {healthy_count}")
    logger.info(f"   - Deficiencies detected: {len(deficiency_groups)}")

    # Calculate deficiency analyses
    deficiency_analyses = []

    for deficiency_type, data in deficiency_groups.items():
        scan_count = len(data["scans"])
        percentage = (scan_count / total_scans) * 100

        # Calculate average confidence
        confidences = [s.confidence_score for s in data["scans"] if s.confidence_score]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0

        analysis = DeficiencyAnalysis(
            deficiency_type=deficiency_type,
            occurrence_count=scan_count,
            percentage=round(percentage, 2),
            avg_confidence=round(avg_confidence, 3),
            severity_distribution=data["severities"],
        )

        deficiency_analyses.append(analysis)

        logger.info(
            f"   - {deficiency_type}: {scan_count} occurrences "
            f"({percentage:.1f}%), avg confidence: {avg_confidence:.2f}"
        )

    # Sort by occurrence count (most prevalent first)
    deficiency_analyses.sort(key=lambda x: x.occurrence_count, reverse=True)

    # Determine dominant deficiency (most prevalent with significant occurrence)
    dominant_deficiency = None
    if deficiency_analyses:
        # Consider dominant if it appears in > 30% of scans
        if deficiency_analyses[0].percentage >= 30.0:
            dominant_deficiency = deficiency_analyses[0].deficiency_type

    # Calculate overall health score (0-100)
    # Health score based on:
    # - Percentage of healthy scans (40% weight)
    # - Severity of deficiencies (40% weight)
    # - Confidence scores (20% weight)

    healthy_percentage = (healthy_count / total_scans) * 100

    # Calculate severity score (lower is worse)
    severity_score = 100.0
    if deficiency_analyses:
        total_severe = sum(
            a.severity_distribution.get("Severe", 0) for a in deficiency_analyses
        )
        total_moderate = sum(
            a.severity_distribution.get("Moderate", 0) for a in deficiency_analyses
        )

        # Penalize based on severity
        severity_penalty = (total_severe * 3.0 + total_moderate * 1.5) / total_scans
        severity_score = max(0, 100 - (severity_penalty * 10))

    # Calculate confidence score
    all_confidences = [s.confidence_score for s in scans if s.confidence_score]
    avg_confidence_score = (
        (sum(all_confidences) / len(all_confidences) * 100) if all_confidences else 100
    )

    # Weighted health score
    health_score = (
        healthy_percentage * 0.4 + severity_score * 0.4 + avg_confidence_score * 0.2
    )

    health_score = round(max(0, min(100, health_score)), 1)

    logger.info(f"   ✅ Analysis complete:")
    logger.info(f"      - Dominant deficiency: {dominant_deficiency or 'None'}")
    logger.info(f"      - Health score: {health_score}/100")

    return deficiency_analyses, dominant_deficiency, health_score


# ============================================================
# PHASE 10.2: FERTILIZER CALCULATION
# ============================================================


from services.ai_recommendations import generate_ai_recommendation
import re


def parse_dose_to_float(dose_str: str) -> float:
    matches = re.findall(r"[0-9.]+", str(dose_str))
    if matches:
        try:
            return float(matches[0])
        except ValueError:
            return 50.0
    return 50.0


def calculate_fertilizer(
    deficiency_analysis: DeficiencyAnalysis,
    field: Field,
    include_cost: bool = True,
) -> FertilizerRecommendation:
    deficiency_type = deficiency_analysis.deficiency_type
    base_nutrient = deficiency_type.replace(" Deficiency", "").strip()

    logger.info(f"🌿 Calculating fertilizer for: {deficiency_type}")

    severity_dist = deficiency_analysis.severity_distribution
    severity = "Moderate"
    if severity_dist:
        severe_count = severity_dist.get("Severe", 0)
        moderate_count = severity_dist.get("Moderate", 0)
        mild_count = severity_dist.get("Mild", 0)
        if severe_count >= moderate_count and severe_count >= mild_count:
            severity = "Severe"
        elif mild_count > moderate_count and mild_count > severe_count:
            severity = "Mild"

    # Query AI for recommendations
    prompt_context = {
        "fertilizer": "Urea",
        "dose": "50 kg/acre",
        "estimated_cost": 2500,
    }
    ai_raw = generate_ai_recommendation(deficiency_type, prompt_context)

    ai_fertilizer = ""
    ai_dose_str = ""

    # AI format parsing logic
    options = ai_raw.get("fertilizer_options", [])
    if isinstance(options, list) and len(options) > 0:
        primary = options[0]
        ai_fertilizer = primary.get("name", "AI Suggested Fertilizer")
        ai_dose_str = str(primary.get("rate", primary.get("dose", "50")))
    else:
        ai_fertilizer = ai_raw.get(
            "fertilizer", ai_raw.get("recommendation", "AI Fertilizer Option")
        )
        ai_dose_str = str(ai_raw.get("dose", "50"))

    ai_fertilizer += " (AI Suggested)"

    dose_val = parse_dose_to_float(ai_dose_str)

    # Try to determine if units are hectare or acre from string, default AI is usually hectare or kg/ha
    if "acre" in ai_dose_str.lower():
        rate_per_acre = dose_val
    else:
        rate_per_acre = dose_val / 2.47  # convert ha to acre

    if rate_per_acre <= 0:
        rate_per_acre = 50.0

    total_kg = rate_per_acre * field.area_acres
    total_cost = None

    if include_cost:
        if (
            base_nutrient in FERTILIZER_RATES
            and severity in FERTILIZER_RATES[base_nutrient]
        ):
            price_per_kg = FERTILIZER_RATES[base_nutrient][severity]["price_per_kg"]
            total_cost = total_kg * price_per_kg
        else:
            total_cost = total_kg * 1.50  # Assume $1.5 per kg if no static price

    return FertilizerRecommendation(
        fertilizer_type=ai_fertilizer,
        nutrient=base_nutrient,
        application_rate_per_acre=round(rate_per_acre, 2),
        total_quantity_kg=round(total_kg, 2),
        estimated_cost_usd=round(total_cost, 2) if total_cost else None,
    )


def get_application_timing(deficiency_type: str) -> ApplicationTiming:
    """
    Get application timing recommendations for a deficiency

    Args:
        deficiency_type: Type of nutrient deficiency

    Returns:
        ApplicationTiming with stage, timing, and notes
    """
    timing_data = APPLICATION_TIMING.get(
        deficiency_type,
        {
            "stage": "As Needed",
            "timing": "Apply when deficiency symptoms appear",
            "notes": "Consult agronomist for specific timing",
        },
    )

    return ApplicationTiming(**timing_data)


# ============================================================
# PRESCRIPTION GENERATION (Combines 10.1 & 10.2)
# ============================================================


def generate_prescription(
    db: Session,
    field_id: str,
    user_id: str,
    include_cost: bool = True,
    min_scans: int = 1,
) -> PrescriptionResponse:
    """
    Generate complete prescription for a field

    Combines Phase 10.1 and 10.2:
    1. Analyze field health (10.1)
    2. Calculate fertilizer recommendations (10.2)
    3. Generate application timing
    4. Compile complete prescription

    Args:
        db: Database session
        field_id: Field UUID
        user_id: User ID for ownership verification
        include_cost: Include cost estimates (default: True)
        min_scans: Minimum scans required (default: 3)

    Returns:
        Complete PrescriptionResponse

    Raises:
        ValueError: If field not found or insufficient data
    """
    logger.info(f"📋 Generating prescription for field: {field_id}")

    # Get field details
    field = (
        db.query(Field)
        .filter(
            Field.id == field_id, Field.user_id == user_id, Field.deleted_at.is_(None)
        )
        .first()
    )

    if not field:
        raise ValueError(f"Field with ID {field_id} not found or access denied")

    # Count total scans
    total_scans = (
        db.query(func.count(Scan.id))
        .filter(
            Scan.field_id == field_id,
            Scan.user_id == user_id,
            Scan.deleted_at.is_(None),
        )
        .scalar()
    )

    # Phase 10.1: Analyze field health
    deficiency_analyses, dominant_deficiency, health_score = analyze_field_health(
        db=db, field_id=field_id, user_id=user_id, min_scans=min_scans
    )

    # Phase 10.2: Calculate fertilizer recommendations
    fertilizer_recommendations = []

    for analysis in deficiency_analyses:
        # Only recommend for significant deficiencies (>20% occurrence)
        if analysis.percentage >= 20.0:
            recommendation = calculate_fertilizer(
                deficiency_analysis=analysis,
                field=field,
                include_cost=include_cost,
            )
            fertilizer_recommendations.append(recommendation)

    # Get application timing for dominant deficiency
    if dominant_deficiency:
        application_timing = get_application_timing(dominant_deficiency)
    else:
        application_timing = ApplicationTiming(
            stage="Monitoring",
            timing="Field appears healthy - continue regular monitoring",
            notes="Re-scan in 2-4 weeks or when symptoms appear",
        )

    # Calculate total cost
    total_cost = None
    if include_cost:
        costs = [
            r.estimated_cost_usd
            for r in fertilizer_recommendations
            if r.estimated_cost_usd
        ]
        if costs:
            total_cost = round(sum(costs), 2)

    # Generate follow-up recommendations
    follow_up = [
        "Re-scan field in 2-3 weeks after application to monitor improvement",
        "Conduct soil test to verify nutrient levels and pH",
        "Monitor irrigation schedule - proper water management enhances nutrient uptake",
        "Document crop response to treatment for future reference",
    ]

    if health_score < 60:
        follow_up.append(
            "Consider consulting an agronomist for comprehensive soil health assessment"
        )

    # Create prescription response
    prescription = PrescriptionResponse(
        prescription_id=str(uuid.uuid4()),
        field_id=field.id,
        field_name=field.name,
        field=field,
        total_scans_analyzed=total_scans,
        analysis_date=datetime.utcnow(),
        deficiencies_detected=deficiency_analyses,
        dominant_deficiency=dominant_deficiency,
        overall_health_score=health_score,
        fertilizer_recommendations=fertilizer_recommendations,
        application_timing=application_timing,
        safety_notes=SAFETY_NOTES,
        follow_up_recommendations=follow_up,
        total_estimated_cost=total_cost,
    )

    logger.info(f"   ✅ Prescription generated successfully")
    logger.info(f"      - Prescription ID: {prescription.prescription_id}")
    logger.info(f"      - Recommendations: {len(fertilizer_recommendations)}")
    logger.info(f"      - Total cost: ${total_cost or 0:.2f}")

    return prescription


# ============================================================
# HELPER FUNCTIONS
# ============================================================


def get_fertilizer_info(deficiency_type: str, severity: str = "Moderate") -> Dict:
    """
    Get fertilizer information for a deficiency

    Args:
        deficiency_type: Nutrient deficiency type
        severity: Severity level (Mild/Moderate/Severe)

    Returns:
        Dictionary with fertilizer details
    """
    if deficiency_type not in FERTILIZER_RATES:
        return None

    if severity not in FERTILIZER_RATES[deficiency_type]:
        severity = "Moderate"

    return FERTILIZER_RATES[deficiency_type][severity]


def list_available_fertilizers() -> Dict[str, List[str]]:
    """
    List all available fertilizer types by nutrient

    Returns:
        Dictionary mapping nutrients to fertilizer types
    """
    fertilizers = {}

    for nutrient, severity_data in FERTILIZER_RATES.items():
        # Get unique fertilizer types across severities
        types = set()
        for severity, data in severity_data.items():
            types.add(data["fertilizer_type"])

        fertilizers[nutrient] = list(types)

    return fertilizers
