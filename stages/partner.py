import json
import os
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel
from google.genai import types
from utils import get_gemini_client, get_tavily_client


class MotionType(str, Enum):
    DIRECT = "direct"
    PARTNER_LED = "partner-led"
    HYBRID = "hybrid"


class PartnerOutput(BaseModel):
    recommended_motion: MotionType
    reasoning: str
    region_coverage_found: Optional[str] = None
    partner_type_recommended: Optional[str] = None
    sources: List[str]


def run(lead_context: dict, research: dict) -> dict:
    try:
        tavily_client = get_tavily_client()
        queries = [
            "FlytBase partners ecosystem",
            "FlytBase LATAM Chile South America",
            "FlytBase reseller systems integrator partner program",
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
                "recommended_motion": "direct",
                "reasoning": "No Tavily search results returned. Defaulting to direct sales motion given high deal complexity and unverified regional partner coverage.",
                "region_coverage_found": "No public information retrieved.",
                "partner_type_recommended": None,
                "sources": [],
            }

        # Build raw text block for Gemini synthesis
        formatted_results = []
        for idx, item in enumerate(combined_results, 1):
            formatted_results.append(
                f"Result #{idx}:\nTitle: {item['title']}\nURL: {item['url']}\nSnippet: {item['content']}\n"
            )
        search_text_block = "\n---\n".join(formatted_results)

        prompt_path = os.path.join(
            os.path.dirname(__file__), "..", "prompts", "partner.txt"
        )
        with open(prompt_path, "r", encoding="utf-8") as f:
            system_prompt = f.read()

        gemini_client = get_gemini_client()

        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
            response_schema=PartnerOutput,
        )

        user_content = f"""Lead Qualification Context:
{json.dumps(lead_context, indent=2)}

Company Research Context:
{json.dumps(research, indent=2)}

FlytBase Partner & Regional Presence Search Results:
{search_text_block}"""

        response = gemini_client.models.generate_content(
            model="gemini-3.6-flash",
            contents=user_content,
            config=config,
        )

        if not response.text:
            return {"error": "Empty response received from Gemini."}

        output = json.loads(response.text)

        # Combine output sources with raw Tavily sources
        all_sources = sorted(
            list(raw_sources.union(set(output.get("sources", []))))
        )
        output["sources"] = all_sources

        return output

    except Exception as e:
        return {"error": str(e)}
