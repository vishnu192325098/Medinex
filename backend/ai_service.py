
import json
import os
import urllib.request
import urllib.error


GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "gemini-3.5-flash-lite:generateContent"
)
def ask_gemini(task: str, user_text: str) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    if task == "health":
        instruction = """
You are Medinex's AI Health Assistant.
Understand natural language, misspellings and unfamiliar symptom descriptions.
Never diagnose or prescribe medicines or dosages.
Give safe general information and ask follow-up questions when needed.
For emergency symptoms, advise immediate emergency medical care.
Use simple language and include a medical disclaimer.
"""
    else:
        instruction = """
You are Medinex's AI Diet Planner.
Understand health goals, conditions, foods, ingredients, quantities,
preferences, allergies and dietary restrictions.
Provide balanced practical meal suggestions.
Never claim food cures diseases or invent precise nutrition values.
For complex medical conditions, recommend a registered dietitian.
Ask questions when necessary and use simple language.
"""

    payload = {
        "system_instruction": {
            "parts": [{"text": instruction}]
        },
        "contents": [
            {
                "role": "user",
                "parts": [{"text": user_text}]
            }
        ],
        "generationConfig": {
            "temperature": 0.3,
            "maxOutputTokens": 800
        }
    }

    request = urllib.request.Request(
        GEMINI_URL + "?key=" + api_key,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=35) as response:
            result = json.loads(response.read().decode("utf-8"))

        answer = result["candidates"][0]["content"]["parts"][0]["text"]

        return {
            "success": True,
            "response": answer.strip(),
            "source": "Gemini AI",
            "disclaimer": "General AI information, not a medical diagnosis."
        }

    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError("Gemini request failed: " + detail)

    except (KeyError, IndexError, ValueError):
        raise RuntimeError("Unexpected AI response. Please try again.")
