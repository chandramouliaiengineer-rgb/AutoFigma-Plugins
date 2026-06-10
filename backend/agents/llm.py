import requests
import time
import os


def call_openrouter(messages: list, model: str, temperature: float = 0.3, max_tokens: int = 2000) -> str:
    key = os.getenv("OPENROUTER_API_KEY")

    for attempt in range(3):
        try:
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                    "messages": messages
                },
                timeout=120
            )
            data = response.json()

            if "choices" not in data:
                raise Exception(f"Bad response: {data}")

            raw = data["choices"][0]["message"]["content"]
            cleaned = raw.replace("```json", "").replace("```", "").strip()
            return cleaned

        except Exception as e:
            if attempt < 2:
                print(f"Attempt {attempt + 1} failed: {e}. Retrying in 3s...")
                time.sleep(3)
            else:
                raise e
