import os
import json
import requests

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

PROMPT_TEMPLATE = """
You are a support ticket classifier.

Given a support ticket description, classify it into exactly ONE category from:
billing, technical, account, general

And assign exactly ONE priority from:
low, medium, high, critical

Return ONLY valid JSON in this exact format:
{"category": "...", "priority": "..."}

Ticket description:
{description}
"""


def classify_ticket(description: str):
    if not OPENAI_API_KEY:
        return None

    try:
        prompt = PROMPT_TEMPLATE.format(description=description)

        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENAI_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": "You must output ONLY valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.2
            },
            timeout=10
        )

        data = response.json()
        content = data["choices"][0]["message"]["content"]

        parsed = json.loads(content)

        category = parsed.get("category")
        priority = parsed.get("priority")

        valid_categories = {"billing", "technical", "account", "general"}
        valid_priorities = {"low", "medium", "high", "critical"}

        if category not in valid_categories or priority not in valid_priorities:
            return None

        return {"category": category, "priority": priority}

    except Exception:
        return None
