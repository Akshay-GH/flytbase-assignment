import json
import os
from typing import List
from pydantic import BaseModel
from google.genai import types
from utils import get_gemini_client


class EmailItem(BaseModel):
    sequence_number: int
    subject: str
    body: str
    targets_unknown: str
    progression_logic: str


class OutreachOutput(BaseModel):
    emails: List[EmailItem]


def run(qualification: dict, research: dict, case_study: dict) -> dict:
    try:
        prompt_path = os.path.join(
            os.path.dirname(__file__), "..", "prompts", "outreach.txt"
        )
        with open(prompt_path, "r", encoding="utf-8") as f:
            system_prompt = f.read()

        gemini_client = get_gemini_client()

        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
            response_schema=OutreachOutput,
        )

        user_content = f"""Stage 1 — Qualification Output (MEDDPICC):
{json.dumps(qualification, indent=2)}

Stage 2 — Company Research Output:
{json.dumps(research, indent=2)}

Stage 3 — Case Study Selection Output:
{json.dumps(case_study, indent=2)}"""

        response = gemini_client.models.generate_content(
            model="gemini-3.6-flash",
            contents=user_content,
            config=config,
        )

        if not response.text:
            return {"error": "Empty response received from Gemini."}

        return json.loads(response.text)

    except Exception as e:
        return {"error": str(e)}
