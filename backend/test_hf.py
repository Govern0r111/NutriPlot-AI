import logging

logging.basicConfig(level=logging.DEBUG)
from services.ai_recommendations import generate_ai_recommendation

res = generate_ai_recommendation(
    "Nitrogen Deficiency", {"dose": "fallback", "fertilizer": "fallback"}
)
print("Result from HF:", res)
