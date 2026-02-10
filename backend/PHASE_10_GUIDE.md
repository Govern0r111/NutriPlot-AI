# Phase 10: Prescription Engine - Complete Guide

## Overview

**Phase 10** implements the **Prescription Engine** - the intelligent system that analyzes field health from scan data and generates precise fertilizer recommendations with application rates, timing, and cost estimates.

### What Phase 10 Delivers

✅ **10.1 - Field Health Analysis**
- Retrieves and analyzes all scans for a field
- Groups deficiencies by type
- Calculates occurrence percentages
- Determines dominant deficiency
- Computes average confidence scores
- Analyzes severity distribution
- Generates overall health score (0-100)

✅ **10.2 - Fertilizer Calculation**
- Selects appropriate fertilizer based on deficiency
- Determines application rate based on severity
- Calculates total quantity needed
- Estimates total cost
- Provides application timing recommendations

✅ **10.3 - Prescription API**
- GET endpoint for field prescriptions
- POST endpoint for prescription requests
- Fertilizer catalog endpoint
- Complete response formatting

### Architecture

```
Scans → Analysis Engine → Fertilizer Calculator → Prescription
                ↓              ↓                      ↓
         Deficiency Stats  Application Rates    Complete Report
```

**Complete Workflow:**
1. User requests prescription for a field
2. System retrieves all field scans (minimum 3 required)
3. **Analysis Phase (10.1)**:
   - Groups scans by deficiency type
   - Calculates occurrence percentages
   - Determines dominant deficiency
   - Computes health score
4. **Calculation Phase (10.2)**:
   - Selects appropriate fertilizers
   - Calculates application rates
   - Computes total quantities
   - Estimates costs
5. Returns complete prescription with recommendations

---

## Prerequisites

Before using Phase 10, ensure:

### 1. Previous Phases Complete
- ✅ **Phase 6**: Field Management (fields must exist)
- ✅ **Phase 9**: Scan API (scans must be available)

### 2. Minimum Data Requirements
- At least **3 scans** per field (configurable)
- At least one deficiency detected
- Scans with valid confidence scores

### 3. Field Setup
- Field must have valid area calculation
- Field must belong to authenticated user

---

## API Endpoints

### Base URL
```
http://localhost:8000/api/v1
```

### Authentication
All endpoints require authentication:
```bash
Authorization: Bearer YOUR_ACCESS_TOKEN
```

---

## 🔹 10.1 & 10.2 - Generate Field Prescription

### Endpoint (GET)
```
GET /api/v1/prescriptions/{field_id}
```

### Description
Analyze field health and generate fertilizer recommendations based on scan data.

### Parameters

**Path Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `field_id` | string (UUID) | ✅ Yes | Field UUID |

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `include_cost` | boolean | true | Include cost estimates |
| `min_scans` | integer | 3 | Minimum scans required (1-10) |

### Example Request (cURL)

```bash
# Basic prescription
curl -X GET http://localhost:8000/api/v1/prescriptions/550e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer YOUR_TOKEN"

# Without cost estimates
curl -X GET "http://localhost:8000/api/v1/prescriptions/550e8400?include_cost=false" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Custom minimum scans
curl -X GET "http://localhost:8000/api/v1/prescriptions/550e8400?min_scans=5" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Example Request (Python)

```python
import requests

url = "http://localhost:8000/api/v1/prescriptions/550e8400-e29b-41d4-a716-446655440000"
headers = {"Authorization": f"Bearer {access_token}"}
params = {
    "include_cost": True,
    "min_scans": 3
}

response = requests.get(url, headers=headers, params=params)
prescription = response.json()

print(f"Field: {prescription['field_name']}")
print(f"Health Score: {prescription['overall_health_score']}/100")
print(f"Dominant Deficiency: {prescription['dominant_deficiency']}")
print(f"Total Cost: ${prescription['total_estimated_cost']}")
```

### Response (200 OK)

```json
{
  "prescription_id": "880e8400-e29b-41d4-a716-446655440000",
  "field_id": "550e8400-e29b-41d4-a716-446655440000",
  "field_name": "North Field",
  "field_area_acres": 25.5,
  "total_scans_analyzed": 25,
  "analysis_date": "2024-01-15T14:30:00Z",
  
  "deficiencies_detected": [
    {
      "deficiency_type": "Nitrogen",
      "occurrence_count": 15,
      "percentage": 60.0,
      "avg_confidence": 0.88,
      "severity_distribution": {
        "Mild": 3,
        "Moderate": 8,
        "Severe": 4
      }
    },
    {
      "deficiency_type": "Phosphorus",
      "occurrence_count": 5,
      "percentage": 20.0,
      "avg_confidence": 0.82,
      "severity_distribution": {
        "Mild": 2,
        "Moderate": 3,
        "Severe": 0
      }
    }
  ],
  
  "dominant_deficiency": "Nitrogen",
  "overall_health_score": 65.0,
  
  "fertilizer_recommendations": [
    {
      "fertilizer_type": "Urea (46-0-0)",
      "nutrient": "Nitrogen",
      "application_rate_per_acre": 50.0,
      "total_quantity_kg": 1275.0,
      "estimated_cost_usd": 637.50
    },
    {
      "fertilizer_type": "Triple Superphosphate (0-46-0)",
      "nutrient": "Phosphorus",
      "application_rate_per_acre": 40.0,
      "total_quantity_kg": 1020.0,
      "estimated_cost_usd": 663.00
    }
  ],
  
  "application_timing": {
    "stage": "Vegetative Growth",
    "timing": "Apply immediately, preferably in morning when stomata are open",
    "notes": "Split application recommended: 50% at planting, 50% at mid-season for better uptake"
  },
  
  "safety_notes": [
    "Always wear protective equipment (gloves, mask, goggles) during fertilizer application",
    "Avoid application immediately before rain to prevent runoff and nutrient loss",
    "Keep fertilizers away from water sources to prevent contamination",
    "Store fertilizers in cool, dry place away from direct sunlight",
    "Follow local environmental regulations for fertilizer application",
    "Calibrate spreader equipment for accurate application rates"
  ],
  
  "follow_up_recommendations": [
    "Re-scan field in 2-3 weeks after application to monitor improvement",
    "Conduct soil test to verify nutrient levels and pH",
    "Monitor irrigation schedule - proper water management enhances nutrient uptake",
    "Document crop response to treatment for future reference"
  ],
  
  "total_estimated_cost": 1300.50
}
```

### Response Fields

**Field Information:**
| Field | Type | Description |
|-------|------|-------------|
| `prescription_id` | UUID | Unique prescription ID |
| `field_id` | UUID | Field UUID |
| `field_name` | string | Field name |
| `field_area_acres` | float | Field area in acres |
| `total_scans_analyzed` | int | Number of scans used |
| `analysis_date` | datetime | When analysis was performed |

**Analysis Results (Phase 10.1):**
| Field | Type | Description |
|-------|------|-------------|
| `deficiencies_detected` | array | List of deficiency analyses |
| `dominant_deficiency` | string | Most prevalent deficiency |
| `overall_health_score` | float | Health score (0-100) |

**Deficiency Analysis Object:**
```json
{
  "deficiency_type": "Nitrogen",
  "occurrence_count": 15,
  "percentage": 60.0,
  "avg_confidence": 0.88,
  "severity_distribution": {
    "Mild": 3,
    "Moderate": 8,
    "Severe": 4
  }
}
```

**Fertilizer Recommendations (Phase 10.2):**
| Field | Type | Description |
|-------|------|-------------|
| `fertilizer_recommendations` | array | List of recommendations |
| `application_timing` | object | When and how to apply |
| `total_estimated_cost` | float | Total cost in USD |

**Fertilizer Recommendation Object:**
```json
{
  "fertilizer_type": "Urea (46-0-0)",
  "nutrient": "Nitrogen",
  "application_rate_per_acre": 50.0,
  "total_quantity_kg": 1275.0,
  "estimated_cost_usd": 637.50
}
```

### Health Score Interpretation

| Score | Status | Action Required |
|-------|--------|-----------------|
| **80-100** | 🟢 Excellent | Continue regular monitoring |
| **60-79** | 🟡 Good | Address minor deficiencies |
| **40-59** | 🟠 Fair | Action recommended |
| **0-39** | 🔴 Poor | Immediate intervention required |

### Error Responses

**400 Bad Request** - Insufficient scans
```json
{
  "detail": "Insufficient scan data for analysis. Found 2 scans, minimum 3 required. Please scan more locations in this field."
}
```

**404 Not Found** - Field doesn't exist
```json
{
  "detail": "Field with ID xxx not found or access denied"
}
```

**500 Internal Server Error** - Analysis failed
```json
{
  "detail": "Failed to generate prescription: Database error"
}
```

---

## 🔹 Alternative POST Endpoint

### Endpoint (POST)
```
POST /api/v1/prescriptions
```

### Description
Alternative endpoint that accepts JSON body instead of query parameters.

### Request Body

```json
{
  "field_id": "550e8400-e29b-41d4-a716-446655440000",
  "include_cost_estimate": true
}
```

### Example Request

```bash
curl -X POST http://localhost:8000/api/v1/prescriptions \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "field_id": "550e8400-e29b-41d4-a716-446655440000",
    "include_cost_estimate": true
  }'
```

### Response
Same as GET endpoint.

---

## 🔹 List Available Fertilizers

### Endpoint
```
GET /api/v1/prescriptions/fertilizers/list
```

### Description
Get list of all available fertilizer types organized by nutrient.

### Example Request

```bash
curl -X GET http://localhost:8000/api/v1/prescriptions/fertilizers/list
```

### Response (200 OK)

```json
{
  "fertilizers": {
    "Nitrogen": ["Urea (46-0-0)"],
    "Phosphorus": ["Triple Superphosphate (0-46-0)"],
    "Potassium": ["Muriate of Potash (0-0-60)"],
    "Magnesium": ["Magnesium Sulfate (Epsom Salt)"],
    "Iron": ["Iron Chelate (Fe-EDTA)"],
    "Calcium": ["Gypsum (Calcium Sulfate)"]
  },
  "total_nutrients": 6
}
```

---

## Fertilizer Lookup Table

### Application Rates by Nutrient and Severity

#### Nitrogen Deficiency
| Severity | Fertilizer | Rate (kg/acre) | Price ($/kg) |
|----------|-----------|----------------|--------------|
| Mild | Urea (46-0-0) | 30 | 0.50 |
| Moderate | Urea (46-0-0) | 50 | 0.50 |
| Severe | Urea (46-0-0) | 75 | 0.50 |

#### Phosphorus Deficiency
| Severity | Fertilizer | Rate (kg/acre) | Price ($/kg) |
|----------|-----------|----------------|--------------|
| Mild | Triple Superphosphate (0-46-0) | 25 | 0.65 |
| Moderate | Triple Superphosphate (0-46-0) | 40 | 0.65 |
| Severe | Triple Superphosphate (0-46-0) | 60 | 0.65 |

#### Potassium Deficiency
| Severity | Fertilizer | Rate (kg/acre) | Price ($/kg) |
|----------|-----------|----------------|--------------|
| Mild | Muriate of Potash (0-0-60) | 25 | 0.55 |
| Moderate | Muriate of Potash (0-0-60) | 45 | 0.55 |
| Severe | Muriate of Potash (0-0-60) | 65 | 0.55 |

#### Magnesium Deficiency
| Severity | Fertilizer | Rate (kg/acre) | Price ($/kg) |
|----------|-----------|----------------|--------------|
| Mild | Magnesium Sulfate | 20 | 0.40 |
| Moderate | Magnesium Sulfate | 35 | 0.40 |
| Severe | Magnesium Sulfate | 50 | 0.40 |

#### Iron Deficiency
| Severity | Fertilizer | Rate (kg/acre) | Price ($/kg) |
|----------|-----------|----------------|--------------|
| Mild | Iron Chelate (Fe-EDTA) | 5 | 2.50 |
| Moderate | Iron Chelate (Fe-EDTA) | 10 | 2.50 |
| Severe | Iron Chelate (Fe-EDTA) | 15 | 2.50 |

#### Calcium Deficiency
| Severity | Fertilizer | Rate (kg/acre) | Price ($/kg) |
|----------|-----------|----------------|--------------|
| Mild | Gypsum (Calcium Sulfate) | 30 | 0.35 |
| Moderate | Gypsum (Calcium Sulfate) | 50 | 0.35 |
| Severe | Gypsum (Calcium Sulfate) | 75 | 0.35 |

---

## Application Timing Guidelines

### Nitrogen
- **Stage**: Vegetative Growth
- **Timing**: Apply immediately, preferably in morning
- **Notes**: Split application recommended (50% planting, 50% mid-season)

### Phosphorus
- **Stage**: Pre-Planting / Early Growth
- **Timing**: Before planting or early vegetative
- **Notes**: Incorporate into soil for better root access

### Potassium
- **Stage**: Reproductive Stage
- **Timing**: During flowering or fruit development
- **Notes**: Can split doses, important for fruit quality

### Magnesium
- **Stage**: Mid-Season
- **Timing**: During active growth when symptoms appear
- **Notes**: Foliar application for rapid correction

### Iron
- **Stage**: Early Vegetative
- **Timing**: At first sign of chlorosis
- **Notes**: Foliar spray recommended, maintain soil pH < 7.0

### Calcium
- **Stage**: Throughout Season
- **Timing**: Before planting or early growth
- **Notes**: Improves soil structure, best before rainy season

---

## Complete Workflow Example

### Scenario: Farmer Gets Fertilizer Recommendation

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"
TOKEN = "your_access_token"
headers = {"Authorization": f"Bearer {TOKEN}"}

# Step 1: List farmer's fields
response = requests.get(f"{BASE_URL}/fields", headers=headers)
fields = response.json()["fields"]
field = fields[0]  # Select first field

print(f"📍 Field: {field['name']}")
print(f"   Area: {field['area_acres']:.1f} acres")

# Step 2: Check scan count
response = requests.get(
    f"{BASE_URL}/scans",
    params={"field_id": field["id"]},
    headers=headers
)
scans = response.json()
print(f"   Scans: {scans['total']}")

if scans["total"] < 3:
    print("⚠️  Need at least 3 scans for prescription")
    exit()

# Step 3: Generate prescription
response = requests.get(
    f"{BASE_URL}/prescriptions/{field['id']}",
    params={"include_cost": True},
    headers=headers
)
prescription = response.json()

print(f"\n📋 PRESCRIPTION GENERATED")
print(f"Prescription ID: {prescription['prescription_id']}")
print(f"\n📊 FIELD ANALYSIS:")
print(f"   Health Score: {prescription['overall_health_score']}/100")
print(f"   Scans Analyzed: {prescription['total_scans_analyzed']}")
print(f"   Dominant Issue: {prescription['dominant_deficiency']}")

print(f"\n🔍 DEFICIENCIES DETECTED:")
for deficiency in prescription["deficiencies_detected"]:
    print(f"   - {deficiency['deficiency_type']}")
    print(f"     Occurrence: {deficiency['occurrence_count']} ({deficiency['percentage']:.1f}%)")
    print(f"     Confidence: {deficiency['avg_confidence']:.2%}")
    print(f"     Severity: {deficiency['severity_distribution']}")

print(f"\n💊 FERTILIZER RECOMMENDATIONS:")
for rec in prescription["fertilizer_recommendations"]:
    print(f"   - {rec['fertilizer_type']}")
    print(f"     Nutrient: {rec['nutrient']}")
    print(f"     Rate: {rec['application_rate_per_acre']} kg/acre")
    print(f"     Total Needed: {rec['total_quantity_kg']} kg")
    print(f"     Cost: ${rec['estimated_cost_usd']:.2f}")

print(f"\n⏰ APPLICATION TIMING:")
timing = prescription["application_timing"]
print(f"   Stage: {timing['stage']}")
print(f"   Timing: {timing['timing']}")
print(f"   Notes: {timing['notes']}")

print(f"\n💰 TOTAL COST: ${prescription['total_estimated_cost']:.2f}")

print(f"\n📌 NEXT STEPS:")
for step in prescription["follow_up_recommendations"]:
    print(f"   • {step}")
```

Expected Output:
```
📍 Field: North Field
   Area: 25.5 acres
   Scans: 25

📋 PRESCRIPTION GENERATED
Prescription ID: 880e8400-e29b-41d4-a716-446655440000

📊 FIELD ANALYSIS:
   Health Score: 65.0/100
   Scans Analyzed: 25
   Dominant Issue: Nitrogen

🔍 DEFICIENCIES DETECTED:
   - Nitrogen
     Occurrence: 15 (60.0%)
     Confidence: 88.00%
     Severity: {'Mild': 3, 'Moderate': 8, 'Severe': 4}
   - Phosphorus
     Occurrence: 5 (20.0%)
     Confidence: 82.00%
     Severity: {'Mild': 2, 'Moderate': 3, 'Severe': 0}

💊 FERTILIZER RECOMMENDATIONS:
   - Urea (46-0-0)
     Nutrient: Nitrogen
     Rate: 50.0 kg/acre
     Total Needed: 1275.0 kg
     Cost: $637.50
   - Triple Superphosphate (0-46-0)
     Nutrient: Phosphorus
     Rate: 40.0 kg/acre
     Total Needed: 1020.0 kg
     Cost: $663.00

⏰ APPLICATION TIMING:
   Stage: Vegetative Growth
   Timing: Apply immediately, preferably in morning when stomata are open
   Notes: Split application recommended: 50% at planting, 50% at mid-season for better uptake

💰 TOTAL COST: $1300.50

📌 NEXT STEPS:
   • Re-scan field in 2-3 weeks after application to monitor improvement
   • Conduct soil test to verify nutrient levels and pH
   • Monitor irrigation schedule - proper water management enhances nutrient uptake
   • Document crop response to treatment for future reference
```

---

## Testing Guide

### 1. Prerequisites Check

```bash
# Ensure you have a field
curl -X GET http://localhost:8000/api/v1/fields \
  -H "Authorization: Bearer YOUR_TOKEN"

# Ensure you have at least 3 scans
curl -X GET "http://localhost:8000/api/v1/scans?field_id=FIELD_ID" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 2. Test Prescription Generation

```bash
# Generate prescription
curl -X GET http://localhost:8000/api/v1/prescriptions/FIELD_ID \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 3. Test Without Cost

```bash
curl -X GET "http://localhost:8000/api/v1/prescriptions/FIELD_ID?include_cost=false" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 4. Test With Custom Min Scans

```bash
curl -X GET "http://localhost:8000/api/v1/prescriptions/FIELD_ID?min_scans=5" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 5. Test Fertilizer List

```bash
curl -X GET http://localhost:8000/api/v1/prescriptions/fertilizers/list
```

---

## Troubleshooting

### Issue: "Insufficient scan data"

**Cause:** Less than minimum scans available

**Solution:**
```bash
# Check scan count
curl -X GET "http://localhost:8000/api/v1/scans?field_id=FIELD_ID" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Upload more scans or reduce min_scans parameter
curl -X GET "http://localhost:8000/api/v1/prescriptions/FIELD_ID?min_scans=2" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Issue: "Field not found"

**Cause:** Invalid field_id or no access

**Solution:**
```bash
# List your fields
curl -X GET http://localhost:8000/api/v1/fields \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Issue: No deficiencies detected

**Cause:** All scans show "Healthy"

**Result:** Prescription will show health score but no fertilizer recommendations

---

## Business Logic Details

### Health Score Calculation

```python
health_score = (
    healthy_percentage * 0.4 +     # 40% weight on healthy scans
    severity_score * 0.4 +          # 40% weight on severity
    avg_confidence_score * 0.2      # 20% weight on confidence
)
```

### Severity Score Calculation

```python
severity_penalty = (
    total_severe * 3.0 +            # Severe cases penalized heavily
    total_moderate * 1.5            # Moderate cases penalized moderately
) / total_scans

severity_score = max(0, 100 - (severity_penalty * 10))
```

### Dominant Deficiency Logic

- Deficiency must appear in **≥30%** of scans to be considered dominant
- If no deficiency reaches 30%, dominant_deficiency is `null`
- Sorted by occurrence count (most prevalent first)

### Fertilizer Recommendation Logic

- Only deficiencies with **≥20%** occurrence get recommendations
- Severity determined by highest severity level present
- Total quantity = rate_per_acre × field_area_acres
- Cost = total_quantity_kg × price_per_kg

---

## Next Steps

✅ **Phase 10 Complete!** You now have:
- Field health analysis engine
- Fertilizer recommendation calculator
- Cost estimation
- Application timing guidance
- Complete prescription API

**Coming Next (Phase 11):** Geospatial Queries
- Point-in-polygon queries
- Find field at GPS location
- Nearby scans search
- Spatial analysis endpoints

---

## API Reference Summary

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/prescriptions/{field_id}` | GET | Generate prescription (10.1 & 10.2) |
| `/api/v1/prescriptions` | POST | Generate prescription (JSON body) |
| `/api/v1/prescriptions/fertilizers/list` | GET | List available fertilizers |

---

## Support

For issues or questions:
1. Check minimum scan requirement (default: 3)
2. Verify field has valid area calculation
3. Ensure at least one deficiency detected
4. Review health score interpretation
5. Check fertilizer lookup table for rates

**Phase 10 Status:** ✅ Complete and Ready for Production!
