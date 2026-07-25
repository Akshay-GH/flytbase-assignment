import json
import os
from typing import List, Optional
from pydantic import BaseModel
from google.genai import types
from utils import get_gemini_client, get_tavily_client


class CandidateItem(BaseModel):
    name: str
    url: str
    relevance_note: str


class RecommendedCaseStudy(BaseModel):
    name: Optional[str] = None
    url: Optional[str] = None
    why_best_fit: str


class CaseStudyOutput(BaseModel):
    candidates_considered: List[CandidateItem]
    recommended_case_study: RecommendedCaseStudy
    anglo_american_connection_found: bool
    anglo_american_connection_detail: Optional[str] = None


def run(lead_context: dict, research: dict) -> dict:
    try:
        tavily_client = get_tavily_client()
        queries = [
            "site:flytbase.com case studies",
            "FlytBase case study mining inspection",
            "FlytBase Anglo American",
            "FlytBase case study 24/7 hazardous site inspection",
        ]

        combined_results = []
        raw_sources = set()

        for q in queries:
            try:
                search_res = tavily_client.search(
                    query=q, max_results=5, search_depth="advanced"
                )
                items = search_res.get("results", [])
                for item in items:
                    url = item.get("url")
                    title = item.get("title", "")
                    snippet = item.get("content", "")
                    if url:
                        raw_sources.add(url)
                        combined_results.append(
                            {"title": title, "url": url, "content": snippet}
                        )
            except Exception:
                pass

        if not combined_results:
            return {
                "candidates_considered": [],
                "recommended_case_study": {
                    "name": None,
                    "url": None,
                    "why_best_fit": "No FlytBase case studies found in search results.",
                },
                "anglo_american_connection_found": False,
                "anglo_american_connection_detail": "No Tavily search results were returned.",
            }

        # Build raw text block for Gemini synthesis
        formatted_results = []
        for idx, item in enumerate(combined_results, 1):
            formatted_results.append(
                f"Result #{idx}:\nTitle: {item['title']}\nURL: {item['url']}\nSnippet: {item['content']}\n"
            )
        search_text_block = "\n---\n".join(formatted_results)

        prompt_path = os.path.join(
            os.path.dirname(__file__), "..", "prompts", "case_study.txt"
        )
        with open(prompt_path, "r", encoding="utf-8") as f:
            system_prompt = f.read()

        gemini_client = get_gemini_client()

        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
            response_schema=CaseStudyOutput,
        )

        user_content = f"""Lead Qualification Context:
{json.dumps(lead_context, indent=2)}

Company Research Context:
{json.dumps(research, indent=2)}

FlytBase Case Study Search Results:
{search_text_block}"""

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
