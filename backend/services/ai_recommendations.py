import requests
import logging
import json
from config import settings
from typing import Dict, Any

logger = logging.getLogger(__name__)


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
    if not getattr(settings, "HUGGINGFACE_API_KEY", None):
        logger.debug(
            "HUGGINGFACE_API_KEY not configured. Falling back to static recommendations."
        )
        return fallback_data

    # Use the official Hugging Face Serverless API router URL
    api_url = "https://router.huggingface.co/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.HUGGINGFACE_API_KEY}",
        "Content-Type": "application/json",
    }

    # Build the comprehensive agronomist prompt
    area_context = (
        f" across {area_acres:.2f} acres" if area_acres else ""
    )

    prompt = (
        f"You are an expert agronomist specializing in crop nutrition and fertilizer management in India. "
        f"A farmer's '{crop_type}' crop has been diagnosed with '{deficiency}' "
        f"(Severity: {severity.lower()}){area_context}.\n\n"
        "Generate a COMPREHENSIVE, REALISTIC fertilizer prescription. "
        "Return ONLY valid JSON, no markdown. Must parse as valid JSON.\n\n"
        "STRICT RULES:\n"
        "1. NEVER exceed realistic doses (max 50-60 kg nutrient/acre per application)\n"
        "2. ALWAYS split application across growth stages\n"
        "3. Base on actual Indian farming practices and current market rates (INR)\n"
        "4. Include nutrient composition for every fertilizer (e.g. Urea 46-0-0)\n\n"
        "Required JSON structure:\n"
        "{\n"
        '  "summary": "2-3 sentence treatment strategy for this specific case",\n'
        '  "nutrient_requirement": {\n'
        '    "nutrient": "Nitrogen/Phosphorus/Potassium/etc",\n'
        '    "required_per_acre_kg": <realistic number>,\n'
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
        '      "application_method": "broadcast/band/fertigation details",\n'
        '      "pros": ["Advantage 1", "Advantage 2"],\n'
        '      "cons": ["Disadvantage 1"]\n'
        "    },\n"
        "    {\n"
        '      "name": "Cost-effective option (NPK)",\n'
        '      "tag": "Cost-Effective",\n'
        '      "composition": "...", "dose_per_acre": "...",\n'
        '      "total_for_area": "...", "application_method": "...",\n'
        '      "pros": ["..."], "cons": ["..."]\n'
        "    },\n"
        "    {\n"
        '      "name": "Organic option",\n'
        '      "tag": "Eco-Friendly",\n'
        '      "composition": "...", "dose_per_acre": "...",\n'
        '      "total_for_area": "...", "application_method": "...",\n'
        '      "pros": ["..."], "cons": ["..."]\n'
        "    }\n"
        "  ],\n"
        '  "cost_estimate": {\n'
        '    "per_acre_inr": <number>,\n'
        '    "total_inr": <number>,\n'
        '    "breakdown": "Brief cost breakdown"\n'
        "  },\n"
        '  "warnings": ["3-4 practical warnings about over-fertilization, environmental concerns"],\n'
        '  "monitoring": {\n'
        '    "visual_signs": "What improvement to look for and when",\n'
        '    "reapply_after": "When to reassess and possibly reapply",\n'
        '    "success_indicator": "What successful treatment looks like"\n'
        "  },\n"
        '  "urgency": "low/medium/high",\n'
        '  "timing": "Overall timing strategy summary",\n'
        '  "estimated_cost_per_hectare": "Total cost string with INR symbol",\n'
        '  "safety_reminders": ["3 safety precautions"],\n'
        '  "notes": "Practical monitoring advice"\n'
        "}"
    )

    payload = {
        "model": settings.HUGGINGFACE_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 1000,
        "temperature": 0.2,
    }

    try:
        response = requests.post(api_url, headers=headers, json=payload, timeout=45.0)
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
                # Try extracting JSON block
                try:
                    start_idx = generated_text.find("{")
                    end_idx = generated_text.rfind("}") + 1
                    if start_idx != -1 and end_idx != 0:
                        ai_data = json.loads(generated_text[start_idx:end_idx])
                    else:
                        raise ValueError("No JSON object found in the response.")
                except Exception:
                    logger.warning(
                        f"Failed to parse AI response as JSON: {generated_text}"
                    )
                    return fallback_data

            # Extract primary option for backward compatibility
            ai_options = ai_data.get("fertilizer_options", [])
            primary_opt = ai_options[0] if ai_options else {}

            # Build comprehensive ai_insights from full response
            ai_insights = {
                "summary": ai_data.get("summary", ""),
                "nutrient_requirement": ai_data.get("nutrient_requirement", {}),
                "split_application": ai_data.get("split_application", []),
                "fertilizer_options": ai_options,
                "cost_estimate": ai_data.get("cost_estimate", {}),
                "warnings": ai_data.get("warnings", []),
                "monitoring": ai_data.get("monitoring", {}),
                "urgency": ai_data.get("urgency", "medium"),
            }

            return {
                # Backward-compatible top-level keys
                "fertilizer": primary_opt.get(
                    "name", fallback_data.get("fertilizer")
                ),
                "dose": primary_opt.get(
                    "dose_per_acre",
                    primary_opt.get(
                        "dose_per_hectare", fallback_data.get("dose")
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
                # Full structured insights for the frontend
                "ai_insights": ai_insights,
            }

    except Exception as e:
        logger.warning(
            f"Failed to generate AI recommendation using Hugging Face "
            f"(falling back to static): {str(e)}"
        )

    return fallback_data
