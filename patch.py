import re

with open('backend/services/prescription_service.py', 'r', encoding='utf-8') as f:
    text = f.read()

new_code = '''from services.ai_recommendations import generate_ai_recommendation
import re

def parse_dose_to_float(dose_str: str) -> float:
    matches = re.findall(r'[0-9.]+', str(dose_str))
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
    prompt_context = {"fertilizer": "Urea", "dose": "50 kg/acre", "estimated_cost": 2500}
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
        ai_fertilizer = ai_raw.get("fertilizer", ai_raw.get("recommendation", "AI Fertilizer Option"))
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
        if base_nutrient in FERTILIZER_RATES and severity in FERTILIZER_RATES[base_nutrient]:
            price_per_kg = FERTILIZER_RATES[base_nutrient][severity]["price_per_kg"]
            total_cost = total_kg * price_per_kg
        else:
            total_cost = total_kg * 1.50 # Assume $1.5 per kg if no static price

    return FertilizerRecommendation(
        fertilizer_type=ai_fertilizer,
        nutrient=base_nutrient,
        application_rate_per_acre=round(rate_per_acre, 2),
        total_quantity_kg=round(total_kg, 2),
        estimated_cost_usd=round(total_cost, 2) if total_cost else None,
    )

'''

start_idx = text.find('def calculate_fertilizer(')
end_idx = text.find('def get_application_timing(')

if start_idx != -1 and end_idx != -1:
    text = text[:start_idx] + new_code + text[end_idx:]
    with open('backend/services/prescription_service.py', 'w', encoding='utf-8') as f:
        f.write(text)
    print('Patched successfully!')
else:
    print('Failed to find markers')
