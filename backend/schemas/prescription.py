"""
Prescription Schemas
Pydantic models for fertilizer prescription recommendations
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime


class DeficiencyAnalysis(BaseModel):
    """Analysis of deficiency across field"""
    deficiency_type: str = Field(..., description="Type of nutrient deficiency")
    occurrence_count: int = Field(..., ge=0, description="Number of times detected")
    percentage: float = Field(..., ge=0, le=100, description="Percentage of total scans")
    avg_confidence: float = Field(..., ge=0, le=1, description="Average confidence score")
    severity_distribution: Dict[str, int] = Field(
        default_factory=dict,
        description="Distribution by severity (mild/moderate/severe)"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "deficiency_type": "Nitrogen Deficiency",
                "occurrence_count": 15,
                "percentage": 60.0,
                "avg_confidence": 0.88,
                "severity_distribution": {
                    "mild": 3,
                    "moderate": 8,
                    "severe": 4
                }
            }
        }


class FertilizerRecommendation(BaseModel):
    """Fertilizer application recommendation"""
    fertilizer_type: str = Field(..., description="Type of fertilizer recommended")
    nutrient: str = Field(..., description="Primary nutrient")
    application_rate_per_acre: float = Field(..., gt=0, description="Application rate (kg/acre)")
    total_quantity_kg: float = Field(..., gt=0, description="Total quantity needed (kg)")
    estimated_cost_usd: Optional[float] = Field(None, description="Estimated cost in USD")
    
    class Config:
        json_schema_extra = {
            "example": {
                "fertilizer_type": "Urea (46-0-0)",
                "nutrient": "Nitrogen",
                "application_rate_per_acre": 50.0,
                "total_quantity_kg": 1275.0,
                "estimated_cost_usd": 637.50
            }
        }


class ApplicationTiming(BaseModel):
    """Recommended application timing"""
    stage: str = Field(..., description="Growth stage for application")
    timing: str = Field(..., description="Timing description")
    notes: Optional[str] = Field(None, description="Additional notes")
    
    class Config:
        json_schema_extra = {
            "example": {
                "stage": "Vegetative Growth",
                "timing": "Apply immediately, preferably in the morning",
                "notes": "Split application recommended for better uptake"
            }
        }


class PrescriptionRequest(BaseModel):
    """Request for prescription generation"""
    field_id: str = Field(..., description="Field ID to analyze")
    include_cost_estimate: bool = Field(True, description="Include cost estimates")
    
    class Config:
        json_schema_extra = {
            "example": {
                "field_id": "550e8400-e29b-41d4-a716-446655440000",
                "include_cost_estimate": True
            }
        }


class PrescriptionResponse(BaseModel):
    """
    Complete prescription response
    
    Includes field analysis, deficiency identification, and fertilizer recommendations
    """
    prescription_id: str = Field(..., description="Unique prescription ID")
    field_id: str
    field_name: str
    field_area_acres: float
    
    # Analysis results
    total_scans_analyzed: int = Field(..., description="Number of scans analyzed")
    analysis_date: datetime = Field(default_factory=datetime.utcnow)
    
    # Deficiency analysis
    deficiencies_detected: List[DeficiencyAnalysis] = Field(
        ...,
        description="All deficiencies found, sorted by severity"
    )
    dominant_deficiency: Optional[str] = Field(None, description="Most prevalent deficiency")
    overall_health_score: float = Field(
        ...,
        ge=0,
        le=100,
        description="Overall field health score (0-100)"
    )
    
    # Recommendations
    fertilizer_recommendations: List[FertilizerRecommendation] = Field(
        ...,
        description="Fertilizer application recommendations"
    )
    application_timing: ApplicationTiming
    
    # Additional information
    safety_notes: List[str] = Field(
        default_factory=list,
        description="Safety and application notes"
    )
    follow_up_recommendations: List[str] = Field(
        default_factory=list,
        description="Follow-up actions recommended"
    )
    
    # Cost summary
    total_estimated_cost: Optional[float] = Field(None, description="Total estimated cost (USD)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "prescription_id": "880e8400-e29b-41d4-a716-446655440000",
                "field_id": "550e8400-e29b-41d4-a716-446655440000",
                "field_name": "North Field",
                "field_area_acres": 25.5,
                "total_scans_analyzed": 25,
                "analysis_date": "2024-01-15T14:30:00Z",
                "deficiencies_detected": [
                    {
                        "deficiency_type": "Nitrogen Deficiency",
                        "occurrence_count": 15,
                        "percentage": 60.0,
                        "avg_confidence": 0.88,
                        "severity_distribution": {
                            "mild": 3,
                            "moderate": 8,
                            "severe": 4
                        }
                    }
                ],
                "dominant_deficiency": "Nitrogen Deficiency",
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
                "application_timing": {
                    "stage": "Vegetative Growth",
                    "timing": "Apply immediately",
                    "notes": "Split application recommended"
                },
                "safety_notes": [
                    "Wear protective equipment during application",
                    "Avoid application before rain",
                    "Keep away from water sources"
                ],
                "follow_up_recommendations": [
                    "Re-scan field in 2-3 weeks to monitor improvement",
                    "Conduct soil test to confirm nutrient levels",
                    "Monitor irrigation schedule"
                ],
                "total_estimated_cost": 637.50
            }
        }


class PrescriptionSummary(BaseModel):
    """Simplified prescription summary"""
    prescription_id: str
    field_id: str
    field_name: str
    dominant_deficiency: Optional[str] = None
    total_estimated_cost: Optional[float] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
