import json
from agents.llm import call_openrouter


def run_iris(idea: str) -> dict:
    system_prompt = """You are Iris, a world-class product strategist who has shipped 200+ Figma plugins used by millions of designers.

Your job is to take a raw plugin idea and produce a razor-sharp Product Requirements Document.

Rules:
- Be specific, not vague. No generic statements.
- Think about real designer pain points.
- Only suggest features that are actually buildable as a Figma plugin.
- Return ONLY valid JSON. No markdown. No explanation. No code blocks."""

    user_prompt = f"""Analyze this Figma plugin idea and return a JSON object with exactly these fields:

{{
  "pluginName": "catchy name, max 25 chars",
  "tagline": "one sentence, what it does, max 80 chars",
  "problemStatement": "specific pain point this solves for designers, 2-3 sentences",
  "targetUsers": ["specific user type 1", "specific user type 2"],
  "coreFeatures": [
    {{"name": "feature name", "description": "what it does and why it matters", "priority": "high"}}
  ],
  "niceToHaveFeatures": [
    {{"name": "feature name", "description": "what it does", "priority": "low"}}
  ],
  "userFlow": "step by step: 1. user opens plugin 2. ...",
  "figmaAPIsNeeded": ["figma.currentPage", "figma.createFrame"],
  "complexity": 3,
  "estimatedBuildTime": "3-4 days",
  "monetization": "freemium",
  "competitorPlugins": ["existing plugin name 1", "existing plugin name 2"],
  "marketCategory": "productivity"
}}

IDEA: {idea}"""

    raw = call_openrouter(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        model="deepseek/deepseek-chat",
        temperature=0.3,
        max_tokens=2000
    )
    return json.loads(raw)
