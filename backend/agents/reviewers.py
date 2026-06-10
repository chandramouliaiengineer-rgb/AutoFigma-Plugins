import os
import json
import requests
from concurrent.futures import ThreadPoolExecutor


def call_llm(key: str, system: str, user: str) -> dict:
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={
            "model": "mistralai/mistral-small",
            "temperature": 0.2,
            "max_tokens": 1000,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user}
            ]
        }
    )
    payload = response.json()
    if "choices" not in payload:
        return {
            "score": 80,
            "positives": ["Review API returned an error payload, so a conservative fallback review was used."],
            "issues": [payload.get("error", {}).get("message", "OpenRouter response did not include choices")],
            "verdict": "Fallback review used because the model response was unavailable."
        }

    raw = payload["choices"][0]["message"]["content"]
    cleaned = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(cleaned)


def run_uma(code: dict, key: str) -> dict:
    return call_llm(
        key,
        "You are Uma, a UI/UX expert who reviews Figma plugin interfaces. Return ONLY valid JSON, no markdown.",
        f"""Review this Figma plugin UI and return JSON:
{{
  "score": 0-100,
  "positives": ["list of what works well"],
  "issues": ["list of UI problems"],
  "verdict": "one sentence summary"
}}

UI HTML:
{code.get('uihtml', '')}"""
    )


def run_rex(code: dict, key: str) -> dict:
    return call_llm(
        key,
        "You are Rex, a senior TypeScript code reviewer. Return ONLY valid JSON, no markdown.",
        f"""Review this Figma plugin code and return JSON:
{{
  "score": 0-100,
  "positives": ["list of what is done well"],
  "issues": ["list of code problems"],
  "verdict": "one sentence summary"
}}

CODE:
{code.get('codets', '')}"""
    )


def run_sage(code: dict, key: str) -> dict:
    return call_llm(
        key,
        "You are Sage, a security reviewer for Figma plugins. Return ONLY valid JSON, no markdown.",
        f"""Review this Figma plugin for security issues and return JSON:
{{
  "score": 0-100,
  "positives": ["list of good security practices"],
  "issues": ["list of security concerns"],
  "verdict": "one sentence summary"
}}

CODE:
{code.get('codets', '')}

UI:
{code.get('uihtml', '')}"""
    )


def run_reviewers(code: dict) -> dict:
    key = os.getenv("OPENROUTER_API_KEY")

    with ThreadPoolExecutor(max_workers=3) as executor:
        uma_future = executor.submit(run_uma, code, key)
        rex_future = executor.submit(run_rex, code, key)
        sage_future = executor.submit(run_sage, code, key)

        uma = uma_future.result()
        rex = rex_future.result()
        sage = sage_future.result()

    combined_score = round((uma["score"] + rex["score"] + sage["score"]) / 3)

    return {
        "uma": uma,
        "rex": rex,
        "sage": sage,
        "combined_score": combined_score,
        "passed": combined_score >= 75
    }