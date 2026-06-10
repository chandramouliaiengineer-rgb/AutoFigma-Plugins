import os
import json
import subprocess


def run_bruno(job_id: str, code: dict) -> dict:
    build_dir = f"/builds/{job_id}"
    os.makedirs(f"{build_dir}/src", exist_ok=True)

    with open(f"{build_dir}/src/code.ts", "w") as f:
        f.write(code["codets"])

    with open(f"{build_dir}/ui.html", "w") as f:
        f.write(code["uihtml"])

    with open(f"{build_dir}/manifest.json", "w") as f:
        json.dump(code["manifest"], f, indent=2)

    result = subprocess.run(
        ["esbuild", f"{build_dir}/src/code.ts",
         "--bundle", f"--outfile={build_dir}/code.js"],
        capture_output=True,
        text=True,
        timeout=30
    )

    if result.returncode != 0:
        return {
            "status": "build_failed",
            "error": result.stderr,
            "job_id": job_id
        }

    return {
        "status": "build_success",
        "build_dir": build_dir,
        "job_id": job_id
    }
