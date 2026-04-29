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
) -> Dict[str, Any]:
    """
    Generate dynamic fertilizer recommendations using Hugging Face Inference API.
    Provides detailed quantities and best fertilizer options.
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

    prompt = (
        f"You are an expert agronomist specializing in crop nutrition and fertilizer management in India. "
        f"A farmer's '{crop_type}' crop has been diagnosed with '{deficiency}' (Severity: {severity.lower()}). "
        "Generate a REALISTIC, FIELD-PRACTICAL fertilizer prescription in JSON format EXACTLY matching the structure below. "
        "Do NOT include any markdown formatting, only pure JSON. The output must parse as valid JSON.\n\n"
        "IMPORTANT RULES (STRICT):\n"
        "1. NEVER recommend unrealistic bulk fertilizer amounts in a single application. Ensure total quantity aligns with real-world agronomic ranges (e.g. 20-60 kg/acre max per dose).\n"
        "2. ALWAYS split nutrient application across crop growth stages (Basal, Vegetative, Flowering).\n"
        "3. ALWAYS mention nutrient content (e.g., Urea 46-0-0, DAP 18-46-0).\n"
        "4. INCLUDE realistic cost estimates based on Indian market rates (in INR).\n"
        "5. Provide specific actionable details for a typical hectare or acre.\n\n"
        "Required JSON format:\n"
        "{\n"
        '  "fertilizer_options": [\n'
        "    {\n"
        '      "name": "Specific fertilizer name with NPK (Must include \'[Most Efficient Blend]\').",\n'
        '      "dose_per_hectare": "Realistic quantity per hectare (e.g. \'45 kg/ha\')",\n'
        '      "application_method": "Split application instructions (e.g., 50% basal, 50% vegetative via broadcast)"\n'
        "    },\n"
        "    {\n"
        '      "name": "Specific cost-effective fertilizer (Must include \'[Cost-Effective]\')",\n'
        '      "dose_per_hectare": "Realistic quantity per hectare",\n'
        '      "application_method": "Split application instructions"\n'
        "    },\n"
        "    {\n"
        '      "name": "Specific Organic/Eco-Friendly alternative (Must include \'[Organic/Eco-Friendly]\')",\n'
        '      "dose_per_hectare": "Realistic quantity per hectare",\n'
        '      "application_method": "Application instructions"\n'
        "    }\n"
        "  ],\n"
        '  "timing": "Exact split application timing strategy (e.g., Basal + 30 DAS + 60 DAS)",\n'
        '  "estimated_cost_per_hectare": "Realistic total cost in INR (e.g., \'₹4500\')",\n'
        '  "urgency": "low, medium, or high",\n'
        '  "safety_reminders": ["List 3 real-world safety/environmental precautions for handling this fertilizer"],\n'
        '  "notes": "Practical warnings, over-fertilization risks, and how the farmer should monitor improvement"\n'
        "}"
    )

    payload = {
        "model": settings.HUGGINGFACE_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 450,
        "temperature": 0.2,
    }

    try:
        response = requests.post(api_url, headers=headers, json=payload, timeout=45.0)
        response.raise_for_status()

        result = response.json()
        if "choices" in result and len(result["choices"]) > 0:
            generated_text = result["choices"][0]["message"]["content"].strip()

            # Clean up the output if the model added markdown blocks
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
                # If it's not valid JSON, try finding JSON block inside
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

            # Process the array of options
            ai_options = ai_data.get("fertilizer_options", [])
            primary_opt = ai_options[0] if ai_options else {}

            # Format a string that combines all options nicely for the frontend, or pass it as an array
            # We'll pass the primary items to the top level for backward compatibility
            # and include 'alternative_options' for the frontend to render explicitly

            return {
                "fertilizer": primary_opt.get("name", fallback_data.get("fertilizer")),
                "dose": primary_opt.get("dose_per_hectare", fallback_data.get("dose")),
                "application_method": primary_opt.get(
                    "application_method", fallback_data.get("application_method")
                ),
                "alternative_options": ai_options[1:] if len(ai_options) > 1 else [],
                "timing": ai_data.get("timing", fallback_data.get("timing")),
                "estimated_cost": ai_data.get("estimated_cost_per_hectare", "N/A"),
                "urgency": ai_data.get("urgency", fallback_data.get("urgency")),
                "safety_reminders": ai_data.get(
                    "safety_reminders",
                    [
                        "Wear protective gear during handling",
                        "Wash hands after application",
                        "Store away from intense heat",
                    ],
                ),
                "notes": ai_data.get("notes", fallback_data.get("notes")),
                "source": "Hugging Face AI",  # Mark that it was generated by AI
            }

    except Exception as e:
        logger.warning(
            f"Failed to generate AI recommendation using Hugging Face (falling back to static): {str(e)}"
        )

    return fallback_data
