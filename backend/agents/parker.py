import json
from agents.llm import call_openrouter


def run_parker(prd: dict, review: dict, pdr: dict) -> dict:
    system_prompt = """You are Parker, an expert at writing Figma plugin store listings that convert browsers into installers.
You write compelling, SEO-optimized descriptions that rank well and clearly communicate value.
Return ONLY valid JSON. No markdown. No explanation."""

    user_prompt = f"""Generate a complete Figma marketplace listing for this plugin.

Return JSON:
{{
  "storeName": "final plugin name",
  "shortDescription": "max 100 chars, shown in search results",
  "fullDescription": "3-4 paragraphs, what it does, who its for, key features, call to action",
  "tags": ["tag1", "tag2", "tag3", "tag4", "tag5"],
  "category": "category name",
  "version": "1.0.0",
  "changelog": "Initial release — list of features",
  "coverImagePrompt": "detailed prompt to generate a cover image with AI",
  "publishChecklist": [
    {{"item": "checklist item", "completed": true}}
  ]
}}

PRD:
{json.dumps(prd, indent=2)}

REVIEW SCORES:
Combined score: {review['combined_score']}

PDR:
Market readiness: {pdr['marketReadiness']}
Overall score: {pdr['overallScore']}
Top recommendation: {pdr['topRecommendation']}"""

    raw = call_openrouter(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        model="deepseek/deepseek-chat",
        temperature=0.4,
        max_tokens=2000
    )
    return json.loads(raw)
