import json
from agents.llm import call_openrouter
from scraper.figma_scraper import scrape_competitors


def run_penny(prd: dict, review: dict) -> dict:
    category = prd.get("marketCategory", "productivity")
    plugin_name = prd.get("pluginName", "")

    real_competitors = scrape_competitors(category, limit=5)

    if not real_competitors:
        real_competitors = [{"name": "Could not scrape live data", "url": ""}]

    system_prompt = """You are Penny, a ruthless product analyst who has studied every successful Figma plugin.
You compare new plugins against real market data and give honest, actionable feedback.
Return ONLY valid JSON. No markdown. No explanation."""

    user_prompt = f"""Compare this new Figma plugin against these REAL competitor plugins scraped live from the Figma marketplace.

Return JSON:
{{
  "marketCategory": "string",
  "topCompetitors": [
    {{
      "name": "competitor name",
      "url": "their figma community url",
      "theirStrengths": ["what makes them successful"],
      "ourAdvantageOverThem": "how our plugin is better"
    }}
  ],
  "missingFeatures": ["features top plugins have that we don't"],
  "uniqueAdvantages": ["what makes our plugin stand out"],
  "marketReadiness": "not_ready | needs_work | ready | exceptional",
  "overallScore": 0-10,
  "topRecommendation": "single most important improvement to make",
  "verdict": "2-3 sentence honest assessment"
}}

OUR PLUGIN:
Name: {plugin_name}
PRD: {json.dumps(prd, indent=2)}

REAL COMPETITORS FROM FIGMA MARKETPLACE:
{json.dumps(real_competitors, indent=2)}

REVIEW SCORES:
UI: {review['uma']['score']}
Code: {review['rex']['score']}
Security: {review['sage']['score']}
Combined: {review['combined_score']}"""

    raw = call_openrouter(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        model="deepseek/deepseek-chat",
        temperature=0.3,
        max_tokens=2000
    )

    result = json.loads(raw)
    result["scrapedCompetitors"] = real_competitors
    return result
