import re

with open('backend/routes/prescription.py', 'r', encoding='utf-8') as f:
    text = f.read()

new_code = '''async def calculate_prescription(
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
    rate_data = nutrient_rates.get(severity, {
        "rate_per_acre": 50.0,
        "price_per_kg": 1.0,
        "fertilizer_type": "Custom Fertilizer"
    })
    
    unit_key = body.unit.lower().replace(" ", "_")
    conversion = UNIT_CONVERSIONS_TO_ACRES.get(unit_key, 1.0)
    area_acres = body.area * conversion

    crop_mult = CROP_MULTIPLIERS.get(body.crop_type, 1.0)
    static_rate_per_acre = rate_data.get("rate_per_acre", 50) * crop_mult
    
    # Query AI
    try:
        ai_resp = generate_ai_recommendation(
            body.deficiency, 
            fallback_data={"fertilizer": rate_data.get("fertilizer_type", "Fallback"), "dose": f"{static_rate_per_acre} kg/acre"}
        )
    except Exception as e:
        logger.error(f"Error calling AI: {e}")
        ai_resp = {"fertilizer": rate_data.get("fertilizer_type"), "dose": f"{static_rate_per_acre} kg/acre"}
    
    # Extract AI fertilizer name
    ai_fert = ai_resp.get("fertilizer", rate_data.get("fertilizer_type", "AI Suggested Fertilizer"))
    options = ai_resp.get("fertilizer_options", [])
    if isinstance(options, list) and len(options) > 0:
        opts = options[0]
        ai_fert = opts.get("name", ai_fert)
        dose_str = str(opts.get("rate", opts.get("dose_per_hectare", ai_resp.get("dose", f"{static_rate_per_acre}"))))
    else:
        dose_str = str(ai_resp.get("dose", f"{static_rate_per_acre}"))
        
    def parse_float(val):
        m = re.findall(r'[0-9.]+', str(val))
        if m: return float(m[0])
        return float(static_rate_per_acre)
        
    ai_rate = parse_float(dose_str)
    
    if "acre" not in dose_str.lower() and ("hect" in dose_str.lower() or "ha" in dose_str.lower()):
        ai_rate = ai_rate / 2.47
        
    if ai_rate <= 0: ai_rate = static_rate_per_acre
    
    total_kg = round(ai_rate * area_acres, 2)
    
    # Check if AI estimated cost is available
    ai_cost = parse_float(ai_resp.get("estimated_cost", "0"))
    if ai_cost > 0 and ("INR" in str(ai_resp.get("estimated_cost", "")).upper() or "₹" in str(ai_resp.get("estimated_cost", ""))):
        cost = round(ai_cost, 2)
    elif ai_cost > 0 and "USD" in str(ai_resp.get("estimated_cost", "")).upper():
        cost = round(ai_cost * 83.0, 2) # convert USD to INR roughly
    else:
        cost = round(total_kg * rate_data.get("price_per_kg", 20), 2)
        
    timing = {
        "stage": ai_resp.get("timing", APPLICATION_TIMING.get(nutrient, {}).get("stage", "Immediate")),
        "timing": "AI recommendation",
        "notes": ai_resp.get("notes", "Always follow standard practices.")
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
    )'''

start_idx = text.find('async def calculate_prescription(')
end = text.find('summary=summary,\n    )')
end_idx = end + len('summary=summary,\n    )')

if start_idx != -1 and end != -1:
    text = text[:start_idx] + new_code + text[end_idx:]
    with open('backend/routes/prescription.py', 'w', encoding='utf-8') as f:
        f.write(text)
    print("Patched route!")
else:
    print("Failed to patch route.")
