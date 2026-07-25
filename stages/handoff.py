import json
import os
from typing import List
from pydantic import BaseModel
from google.genai import types
from utils import get_gemini_client


class QualificationStatus(BaseModel):
    framework: str
    score: int
    known_summary: str
    key_unknowns: List[str]


class RecommendedCaseStudyHandoff(BaseModel):
    name: str
    url: str
    why: str


class HandoffOutput(BaseModel):
    buyer_context: str
    qualification_status: QualificationStatus
    top_3_research_highlights: List[str]
    recommended_case_study: RecommendedCaseStudyHandoff
    recommended_motion: str
    suggested_next_step: str
    next_step_rationale: str


def run(all_stage_outputs: dict) -> dict:
    try:
        prompt_path = os.path.join(
            os.path.dirname(__file__), "..", "prompts", "handoff.txt"
        )
        with open(prompt_path, "r", encoding="utf-8") as f:
            system_prompt = f.read()

        gemini_client = get_gemini_client()

        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
            response_schema=HandoffOutput,
        )

        user_content = f"""Combined Pipeline Outputs (Stages 1 through 5):
{json.dumps(all_stage_outputs, indent=2)}"""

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
