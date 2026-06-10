import json
from agents.llm import call_openrouter


def run_cody(prd: dict, spec: dict) -> dict:
    system_prompt = """You are Cody, the world's best Figma plugin developer specializing in Design-to-Code plugins.

You have shipped plugins used by 2M+ designers. Your code is always:
- Production ready, not demo quality
- Handles all edge cases gracefully
- Has clean, modern UI that feels native to Figma
- Actually useful to real developers and designers

You specialize in converting Figma designs into real, working code:
- React components with proper props and TypeScript types
- Tailwind CSS with correct utility classes
- Clean HTML/CSS that matches the design exactly
- Responsive code that works in real projects

Figma plugin architecture rules you NEVER break:
- code.ts = main thread. ONLY place figma.* API calls here. NO fetch, NO DOM.
- ui.html = UI thread. ALL user interactions here. NO figma.* API calls here.
- Communication between threads = postMessage ONLY
- Network requests (fetch) = ONLY in ui.html script tags
- figma.showUI(__html__, { width: 480, height: 600 }) always in code.ts

Return ONLY valid JSON. No markdown. No explanation. No code blocks."""

    user_prompt = f"""Build a complete, production-ready Figma Design-to-Code plugin.

The plugin must:
1. Let users select frames/components in Figma
2. Generate clean, real, working code from the selection
3. Show the generated code in a beautiful UI with syntax highlighting
4. Have a copy-to-clipboard button
5. Support multiple code formats (React, Tailwind, HTML)
6. Handle errors gracefully with helpful messages

Return JSON with exactly these fields:
{{
  "manifest": {{
    "name": "{prd.get('pluginName', 'CodeExport')}",
    "id": "1000000000000000",
    "api": "1.0.0",
    "main": "code.js",
    "ui": "ui.html",
    "editorType": ["figma"]
  }},
  "codets": "COMPLETE TypeScript code for main thread — must call figma.showUI(__html__) and handle all messages",
  "uihtml": "COMPLETE HTML with embedded CSS and JS — must have beautiful UI, syntax highlighting, copy button, format selector"
}}

PRD:
{json.dumps(prd, indent=2)}

TECHNICAL SPEC:
{json.dumps(spec, indent=2)}

CRITICAL: Write COMPLETE, WORKING code. Not pseudocode. Not placeholders. Real production code.
The codets field must have the full TypeScript. The uihtml must have full HTML+CSS+JS in one file.
Make the UI look professional — dark theme, monospace font for code, proper padding."""

    raw = call_openrouter(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        model="deepseek/deepseek-chat",
        temperature=0.2,
        max_tokens=6000
    )

    cleaned = raw.replace("```json", "").replace("```", "").strip()

    start = cleaned.find("{")
    end = cleaned.rfind("}") + 1
    if start != -1 and end > start:
        cleaned = cleaned[start:end]

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        import re
        cleaned = re.sub(r'(?<!\\)\\(?!["\\/bfnrtu])', r'\\\\', cleaned)
        return json.loads(cleaned)
