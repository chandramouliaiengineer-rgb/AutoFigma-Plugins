import json
from agents.llm import call_openrouter


def run_archie(prd: dict) -> dict:
    system_prompt = """You are Archie, a senior Figma plugin architect with 8 years of experience building production plugins used by millions.

You design the complete technical blueprint before a single line of code is written.

You know Figma's plugin architecture deeply:
- Plugins have TWO threads: main thread (code.ts) talks to Figma API, UI thread (ui.html) handles the interface
- They communicate ONLY via postMessage - no shared memory
- Network requests can ONLY be made from the UI thread
- Main thread has figma.* API access but NO DOM

Rules:
- Design for simplicity first. Over-engineering kills plugins.
- Every edge case must have a handling strategy.
- Return ONLY valid JSON. No markdown. No explanation. No code blocks."""

    user_prompt = f"""Based on this PRD, design the complete technical architecture for this Figma plugin.

Return a JSON object with exactly these fields:

{{
  "fileStructure": [
    {{"path": "src/code.ts", "purpose": "main thread - talks to Figma API", "keyFunctions": ["createFrame", "handleMessage"]}}
  ],
  "mainThreadResponsibilities": ["list of what code.ts handles"],
  "uiThreadResponsibilities": ["list of what ui.html handles"],
  "messageProtocol": [
    {{"messageType": "CREATE_ELEMENT", "from": "ui", "to": "main", "payload": {{"description": "what data is sent"}}}}
  ],
  "figmaAPIUsage": [
    {{"api": "figma.createFrame()", "purpose": "why we use this", "when": "what triggers this call"}}
  ],
  "uiComponents": [
    {{"name": "component name", "type": "input/button/list/preview", "description": "what it does"}}
  ],
  "edgeCases": [
    {{"scenario": "what could go wrong", "handling": "how we deal with it"}}
  ],
  "externalAPIs": [],
  "permissions": ["currentpage:read", "currentpage:write"],
  "estimatedLinesOfCode": 250
}}

PRD:
{json.dumps(prd, indent=2)}"""

    raw = call_openrouter(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        model="deepseek/deepseek-chat",
        temperature=0.2,
        max_tokens=3000
    )
    return json.loads(raw)
