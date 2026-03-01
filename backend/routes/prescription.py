"""
Prescription Routes - API Endpoints for Fertilizer Recommendations

This module provides REST API endpoints for:
- Generating field-specific fertilizer prescriptions
- Analyzing field health from scan data
- Calculating fertilizer application rates
- Cost estimation
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from schemas.prescription import (
    PrescriptionRequest,
    PrescriptionResponse
)
from services.prescription_service import (
    generate_prescription,
    list_available_fertilizers
)
from utils.database import get_db
from utils.auth_middleware import get_current_user
from models import User
import logging

logger = logging.getLogger(__name__)


# Create router
router = APIRouter(
    prefix="/api/v1/prescriptions",
    tags=["prescriptions"]
)


@router.get(
    "/{field_id}",
    response_model=PrescriptionResponse,
    summary="Generate field prescription",
    description="Analyze field health and generate fertilizer recommendations "
                "based on scan data. Requires minimum 3 scans."
)
async def get_field_prescription(
    field_id: str,
    include_cost: bool = Query(True, description="Include cost estimates"),
    min_scans: int = Query(1, ge=1, le=10, description="Minimum scans required for analysis"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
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
          "estimated_cost_usd": 637.50
        }
      ],
      "total_estimated_cost": 637.50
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
            min_scans=min_scans
        )
        
        return prescription
        
    except ValueError as e:
        # Field not found, insufficient scans, or validation error
        error_message = str(e)
        
        if "not found" in error_message.lower():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_message
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_message
            )
    
    except Exception as e:
        logger.error(f"❌ Prescription generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate prescription: {str(e)}"
        )


@router.get(
    "/fertilizers/list",
    summary="List available fertilizers",
    description="Get list of all available fertilizer types organized by nutrient"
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
        return {
            "fertilizers": fertilizers,
            "total_nutrients": len(fertilizers)
        }
    except Exception as e:
        logger.error(f"❌ Failed to list fertilizers: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve fertilizer list"
        )


@router.post(
    "",
    response_model=PrescriptionResponse,
    summary="Generate prescription (POST)",
    description="Alternative POST endpoint for prescription generation"
)
async def create_prescription(
    request: PrescriptionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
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
            min_scans=1
        )
        
        return prescription
        
    except ValueError as e:
        error_message = str(e)
        
        if "not found" in error_message.lower():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_message
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_message
            )
    
    except Exception as e:
        logger.error(f"❌ Prescription generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate prescription: {str(e)}"
        )
