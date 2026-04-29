import requests
import logging
import json
from config import settings
from typing import Dict, Any

logger = logging.getLogger(__name__)

# Real Indian market prices (INR per kg) for cost validation
REAL_PRICES_INR = {
    "urea": 6.0,
    "dap": 27.0,
    "mop": 22.0,
    "ssp": 8.0,
    "ammonium sulphate": 12.0,
    "npk": 28.0,
    "tsp": 28.0,
    "calcium nitrate": 35.0,
    "iron chelate": 210.0,
    "magnesium sulphate": 35.0,
    "gypsum": 6.0,
    "bone meal": 18.0,
    "neem cake": 20.0,
    "vermicompost": 8.0,
    "cow dung compost": 3.0,
}


def generate_ai_recommendation(
    deficiency: str,
    fallback_data: Dict[str, Any],
    crop_type: str = "crops",
    severity: str = "moderate",
    area_acres: float = None,
) -> Dict[str, Any]:
    """
    Generate dynamic fertilizer recommendations using Hugging Face Inference API.
    When area_acres is provided, generates comprehensive agronomist-level insights
    including split application plans, multiple options, and monitoring guidance.
    Falls back to dictionary data if API fails or is not configured.
    """
    api_key = getattr(settings, "HUGGINGFACE_API_KEY", None)
    if not api_key or not api_key.strip():
        logger.warning(
            "HUGGINGFACE_API_KEY not configured or empty. Falling back to static recommendations."
        )
        return fallback_data

    # Log masked key for debugging (first 4 + last 4 chars)
    masked = f"{api_key[:4]}...{api_key[-4:]}" if len(api_key) > 8 else "***"
    logger.info(f"AI recommendation requested — API key present ({masked}), model={settings.HUGGINGFACE_MODEL}")

    # Use the official Hugging Face Inference API
    api_url = "https://router.huggingface.co/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key.strip()}",
        "Content-Type": "application/json",
    }

    area_context = (
        f" across {area_acres:.2f} acres" if area_acres else ""
    )

    prompt = (
        f"You are an expert agronomist specializing in crop nutrition and fertilizer management in India. "
        f"A farmer's '{crop_type}' crop has been diagnosed with '{deficiency}' "
        f"(Severity: {severity.lower()}){area_context}.\n\n"
        "Generate a COMPREHENSIVE, REALISTIC fertilizer prescription. "
        "Return ONLY valid JSON, no markdown. Must parse as valid JSON.\n\n"
        "STRICT RULES — VIOLATIONS WILL MAKE THIS USELESS:\n"
        "1. Evaluate nutrient requirement first (typically 20-60 kg/acre for major nutrients).\n"
        "2. FERTILIZER TARGET DOSE = (Nutrient Requirement) / (Nutrient Percentage in Fertilizer).\n"
        "   Example: If requiring 50 kg N/acre, Urea (46% N) dose = 50 / 0.46 = 108.7 kg/acre.\n"
        "   If requiring 50 kg N/acre, Ammonium Sulphate (21% N) dose = 50 / 0.21 = 238 kg/acre.\n"
        "3. ALWAYS split application across 2-3 growth stages (Basal, Vegetative, Flowering).\n"
        "4. USE THESE REAL INDIAN MARKET PRICES (INR/kg):\n"
        "   - Urea (46-0-0): ₹6/kg\n"
        "   - DAP (18-46-0): ₹27/kg\n"
        "   - MOP (0-0-60): ₹22/kg\n"
        "   - SSP (0-16-0): ₹8/kg\n"
        "   - Ammonium Sulphate (21-0-0): ₹12/kg\n"
        "   - Vermicompost: ₹8/kg\n"
        "   - Neem Cake: ₹20/kg\n"
        "   - Cow Dung Compost: ₹3/kg\n"
        "5. COST = fertilizer_dose_per_acre × area × price_per_kg. DOUBLE-CHECK YOUR MATH.\n"
        "6. Organic options dose is much higher: typically 500-2000 kg/acre depending on crop.\n"
        "7. All doses are PER ACRE (not hectare)\n\n"
        "Required JSON structure:\n"
        "{\n"
        '  "summary": "2-3 sentence treatment strategy for this specific case",\n'
        '  "nutrient_requirement": {\n'
        '    "nutrient": "Nitrogen/Phosphorus/Potassium/etc",\n'
        '    "required_per_acre_kg": <realistic number, typically 20-60>,\n'
        '    "description": "Why this amount is needed"\n'
        "  },\n"
        '  "split_application": [\n'
        '    {"stage": "Basal", "percentage": <num>, "kg_per_acre": <num>, "timing": "At sowing"},\n'
        '    {"stage": "Vegetative", "percentage": <num>, "kg_per_acre": <num>, "timing": "25-30 DAS"},\n'
        '    {"stage": "Flowering", "percentage": <num>, "kg_per_acre": <num>, "timing": "55-60 DAS"}\n'
        "  ],\n"
        '  "fertilizer_options": [\n'
        "    {\n"
        '      "name": "Fertilizer Name (NPK ratio)",\n'
        '      "tag": "Most Efficient",\n'
        '      "composition": "e.g. 46% N",\n'
        '      "dose_per_acre": "XX kg/acre",\n'
        '      "total_for_area": "XX kg",\n'
        '      "price_per_kg_inr": <number from list above>,\n'
        '      "cost_per_acre_inr": <dose × price>,\n'
        '      "application_method": "broadcast/band/fertigation details",\n'
        '      "pros": ["Advantage 1", "Advantage 2"],\n'
        '      "cons": ["Disadvantage 1"]\n'
        "    },\n"
        "    {\n"
        '      "name": "Cost-effective option (NPK)",\n'
        '      "tag": "Cost-Effective",\n'
        '      "composition": "...", "dose_per_acre": "...",\n'
        '      "total_for_area": "...", "price_per_kg_inr": <num>,\n'
        '      "cost_per_acre_inr": <num>,\n'
        '      "application_method": "...",\n'
        '      "pros": ["..."], "cons": ["..."]\n'
        "    },\n"
        "    {\n"
        '      "name": "Organic option",\n'
        '      "tag": "Eco-Friendly",\n'
        '      "composition": "...", "dose_per_acre": "...",\n'
        '      "total_for_area": "...", "price_per_kg_inr": <num>,\n'
        '      "cost_per_acre_inr": <num>,\n'
        '      "application_method": "...",\n'
        '      "pros": ["..."], "cons": ["..."]\n'
        "    }\n"
        "  ],\n"
        '  "cost_estimate": {\n'
        '    "per_acre_inr": <number — use BEST PICK option cost>,\n'
        '    "total_inr": <per_acre × area>,\n'
        '    "breakdown": "Brief cost breakdown showing math"\n'
        "  },\n"
        '  "warnings": ["3-4 practical warnings"],\n'
        '  "monitoring": {\n'
        '    "visual_signs": "What improvement to look for and when",\n'
        '    "reapply_after": "When to reassess",\n'
        '    "success_indicator": "What successful treatment looks like"\n'
        "  },\n"
        '  "urgency": "low/medium/high",\n'
        '  "timing": "Overall timing strategy summary",\n'
        '  "estimated_cost_per_hectare": "Total cost with INR symbol",\n'
        '  "safety_reminders": ["3 safety precautions"],\n'
        '  "notes": "Practical monitoring advice"\n'
        "}"
    )

    payload = {
        "model": settings.HUGGINGFACE_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 1200,
        "temperature": 0.15,
    }

    logger.info(f"Sending AI request to {api_url} with model={settings.HUGGINGFACE_MODEL}")

    try:
        response = requests.post(api_url, headers=headers, json=payload, timeout=60.0)
        logger.info(f"HuggingFace API response: status={response.status_code}")

        if response.status_code != 200:
            logger.error(
                f"HuggingFace API error: status={response.status_code}, "
                f"body={response.text[:500]}"
            )
            return fallback_data

        response.raise_for_status()

        result = response.json()
        if "choices" in result and len(result["choices"]) > 0:
            generated_text = result["choices"][0]["message"]["content"].strip()

            # Clean up markdown blocks if present
            if generated_text.startswith("```json"):
                generated_text = generated_text[7:]
            if generated_text.startswith("```"):
                generated_text = generated_text[3:]
            if generated_text.endswith("```"):
                generated_text = generated_text[:-3]

            generated_text = generated_text.strip()

            try:
                ai_data = json.loads(generated_text)
            except json.JSONDecodeError:
                try:
                    start_idx = generated_text.find("{")
                    end_idx = generated_text.rfind("}") + 1
                    if start_idx != -1 and end_idx != 0:
                        ai_data = json.loads(generated_text[start_idx:end_idx])
                    else:
                        raise ValueError("No JSON object found.")
                except Exception:
                    logger.warning(
                        f"Failed to parse AI response: {generated_text[:200]}"
                    )
                    return fallback_data

            # Validate and fix costs using real prices
            ai_options = ai_data.get("fertilizer_options", [])
            
            # Extract nutrient requirement to calculate scientifically correct doses
            import re
            nutr_req_raw = str(ai_data.get("nutrient_requirement", {}).get("required_per_acre_kg", ""))
            m_req = re.findall(r"[0-9.]+", nutr_req_raw)
            nutr_req = float(m_req[0]) if m_req else None

            for opt in ai_options:
                _validate_option_cost(opt, area_acres, nutr_req)

            primary_opt = ai_options[0] if ai_options else {}

            # Parse primary dose for splits alignment
            import re
            dose_str = str(primary_opt.get("dose_per_acre", "0"))
            m = re.findall(r"[0-9.]+", dose_str)
            primary_dose_val = float(m[0]) if m else 0.0

            # Fix split_application math
            splits = ai_data.get("split_application", [])
            if splits and primary_dose_val > 0:
                total_pct = sum([float(s.get("percentage", 0)) for s in splits])
                for s in splits:
                    pct = float(s.get("percentage", 0))
                    if total_pct > 0:
                        correct_kg = round((pct / total_pct) * primary_dose_val, 1)
                        s["kg_per_acre"] = correct_kg

            # Recalculate cost_estimate from the primary option
            cost_est = ai_data.get("cost_estimate", {})
            if ai_options:
                primary_cost = ai_options[0].get("cost_per_acre_inr", 0)
                if primary_cost and area_acres:
                    cost_est["per_acre_inr"] = round(primary_cost, 2)
                    cost_est["total_inr"] = round(
                        primary_cost * area_acres, 2
                    )

            primary_opt = ai_options[0] if ai_options else {}

            ai_insights = {
                "summary": ai_data.get("summary", ""),
                "nutrient_requirement": ai_data.get(
                    "nutrient_requirement", {}
                ),
                "split_application": ai_data.get(
                    "split_application", []
                ),
                "fertilizer_options": ai_options,
                "cost_estimate": cost_est,
                "warnings": ai_data.get("warnings", []),
                "monitoring": ai_data.get("monitoring", {}),
                "urgency": ai_data.get("urgency", "medium"),
            }

            return {
                "fertilizer": primary_opt.get(
                    "name", fallback_data.get("fertilizer")
                ),
                "dose": primary_opt.get(
                    "dose_per_acre",
                    primary_opt.get(
                        "dose_per_hectare",
                        fallback_data.get("dose"),
                    ),
                ),
                "application_method": primary_opt.get(
                    "application_method",
                    fallback_data.get("application_method"),
                ),
                "fertilizer_options": ai_options,
                "alternative_options": (
                    ai_options[1:] if len(ai_options) > 1 else []
                ),
                "timing": ai_data.get(
                    "timing", fallback_data.get("timing")
                ),
                "estimated_cost": ai_data.get(
                    "estimated_cost_per_hectare", "N/A"
                ),
                "urgency": ai_data.get(
                    "urgency", fallback_data.get("urgency")
                ),
                "safety_reminders": ai_data.get(
                    "safety_reminders",
                    [
                        "Wear protective gear during handling",
                        "Wash hands after application",
                        "Store away from intense heat",
                    ],
                ),
                "notes": ai_data.get(
                    "notes", fallback_data.get("notes")
                ),
                "source": "Hugging Face AI",
                "ai_insights": ai_insights,
            }

    except requests.exceptions.Timeout:
        logger.error("HuggingFace API timed out after 60s — falling back to static")
    except requests.exceptions.ConnectionError as e:
        logger.error(f"HuggingFace API connection error: {e}")
    except Exception as e:
        logger.error(
            f"Failed to generate AI recommendation "
            f"(falling back to static): {type(e).__name__}: {str(e)}",
            exc_info=True,
        )

    return fallback_data


def _validate_option_cost(opt: dict, area_acres: float = None, nutrient_req: float = None):
    """Validate and fix cost data for a fertilizer option using real prices and correct math."""
    import re

    name_lower = opt.get("name", "").lower()
    composition = opt.get("composition", "").lower()

    # Attempt to extract composition percentage (e.g. "46-0-0" or "46% N")
    comp_pct = None
    m_pct = re.findall(r"([0-9.]+)\s*%", composition)
    if m_pct:
        comp_pct = float(m_pct[0]) / 100.0
    else:
        # try checking name like (46-0-0)
        m_dash = re.findall(r"\((\d+)-(\d+)-(\d+)\)", name_lower)
        if m_dash:
            comp_vals = [float(v) for v in m_dash[0]]
            comp_pct = max(comp_vals) / 100.0

    # Find matching real price
    matched_price = None
    for key, price in REAL_PRICES_INR.items():
        if key in name_lower:
            matched_price = price
            break

    if matched_price is None:
        # Guess from type
        if "organic" in name_lower or "compost" in name_lower:
            matched_price = 5.0
        elif "chelate" in name_lower:
            matched_price = 200.0
        else:
            matched_price = 15.0

    opt["price_per_kg_inr"] = matched_price

    # Get parsed LLM dose
    dose_str = str(opt.get("dose_per_acre", "0"))
    dose_nums = re.findall(r"[0-9.]+", dose_str)
    dose_val = float(dose_nums[0]) if dose_nums else 50.0

    # Ensure realistic doses for primary chemical fertilizers
    # (exclude organic/compost/micronutrients which have different application schemes)
    if nutrient_req and comp_pct and 0.05 < comp_pct < 1.0:
        if "organic" not in name_lower and "compost" not in name_lower and "chelate" not in name_lower and "cake" not in name_lower:
            correct_dose = nutrient_req / comp_pct
            
            # If the LLM dose is scientifically inaccurate (off by >30%)
            if dose_val < (correct_dose * 0.7) or dose_val > (correct_dose * 1.3):
                dose_val = round(correct_dose, 1)
                opt["dose_per_acre"] = f"{dose_val} kg/acre"

    # Calculate correct cost
    opt["cost_per_acre_inr"] = round(dose_val * matched_price, 2)

    if area_acres and area_acres > 0:
        total = round(dose_val * area_acres, 2)
        opt["total_for_area"] = f"{total} kg"
