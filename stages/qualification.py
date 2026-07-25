import json
import os
from typing import List, Optional
from pydantic import BaseModel
from google.genai import types
from utils import get_gemini_client


class FieldDetail(BaseModel):
    value: Optional[str] = "UNKNOWN"
    evidence: Optional[str] = "UNKNOWN"


class KnownFields(BaseModel):
    metrics: FieldDetail
    economic_buyer: FieldDetail
    decision_criteria: FieldDetail
    decision_process: FieldDetail
    paper_process: FieldDetail
    identify_pain: FieldDetail
    champion: FieldDetail
    competition: FieldDetail


class QualificationOutput(BaseModel):
    framework_used: str
    framework_rationale: str
    known_fields: KnownFields
    missing_information: List[str]
    priority_score: int
    priority_reasoning: str
    fit_assessment: str


def run(email_text: str) -> dict:
    try:
        prompt_path = os.path.join(
            os.path.dirname(__file__), "..", "prompts", "qualification.txt"
        )
        with open(prompt_path, "r", encoding="utf-8") as f:
            system_prompt = f.read()

        client = get_gemini_client()

        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
            response_schema=QualificationOutput,
        )

        response = client.models.generate_content(
            model="gemini-3.6-flash",
            contents=f"Inbound Email:\n{email_text}",
            config=config,
        )

        if not response.text:
            return {"error": "Empty response received from Gemini"}

        return json.loads(response.text)
    except Exception as e:
        return {"error": str(e)}
