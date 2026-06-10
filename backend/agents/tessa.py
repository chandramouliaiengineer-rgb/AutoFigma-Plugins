import os
import json


def run_tessa_playwright(job_id: str) -> dict:
    build_dir = f"/builds/{job_id}"
    issues = []
    passed = []

    # Check all required files exist
    for fname in ["code.js", "ui.html", "manifest.json"]:
        fpath = f"{build_dir}/{fname}"
        if os.path.exists(fpath):
            passed.append(f"{fname} exists")
        else:
            issues.append(f"{fname} missing")

    # Check manifest has required fields
    try:
        with open(f"{build_dir}/manifest.json") as f:
            manifest = json.load(f)
        for field in ["name", "id", "api", "main"]:
            if field in manifest:
                passed.append(f"manifest.{field} present")
            else:
                issues.append(f"manifest.{field} missing")
    except Exception as e:
        issues.append(f"manifest invalid: {str(e)}")

    # Check code.js is not empty
    try:
        size = os.path.getsize(f"{build_dir}/code.js")
        if size > 100:
            passed.append(f"code.js has content ({size} bytes)")
        else:
            issues.append("code.js too small, likely empty")
    except:
        issues.append("code.js unreadable")

    # Check ui.html has basic structure
    try:
        with open(f"{build_dir}/ui.html") as f:
            html = f.read()
        if "postMessage" in html:
            passed.append("ui.html has postMessage communication")
        else:
            issues.append("ui.html missing postMessage — UI cannot talk to plugin")
    except:
        issues.append("ui.html unreadable")

    score = len(passed) / (len(passed) + len(issues)) * 100

    return {
        "status": "passed" if len(issues) == 0 else "issues_found",
        "score": round(score),
        "passed": passed,
        "issues": issues,
        "job_id": job_id
    }