import json
import os
from typing import List, Optional
from pydantic import BaseModel
from google.genai import types
from utils import get_gemini_client, get_tavily_client


class FindingWithSource(BaseModel):
    finding: Optional[str] = None
    source_url: Optional[str] = None


class NewsItem(BaseModel):
    finding: str
    source_url: str


class ResearchOutput(BaseModel):
    org_structure: FindingWithSource
    budget_signals: FindingWithSource
    recent_news: List[NewsItem]
    stakeholder_priorities: FindingWithSource
    positioning_recommendation: str
    raw_sources_consulted: List[str]


def run(company_name: str, lead_context: dict) -> dict:
    try:
        if not company_name or not str(company_name).strip():
            company_name = "Sociedad Quimica y Minera de Chile SQM"

        # PART A — Search with Tavily
        tavily_client = get_tavily_client()
        queries = [
            f"{company_name} organizational structure operations leadership",
            f"{company_name} capex opex technology investment",
            f"{company_name} news press release 2026",
            f"{company_name} investor letter shareholder priorities",
        ]

        combined_results = []
        raw_sources = set()

        for q in queries:
            try:
                search_response = tavily_client.search(
                    query=q, max_results=5, search_depth="advanced"
                )
                results = search_response.get("results", [])
                for item in results:
                    url = item.get("url")
                    title = item.get("title", "")
                    content = item.get("content", "")
                    if url:
                        raw_sources.add(url)
                        combined_results.append(
                            {"title": title, "url": url, "content": content}
                        )
            except Exception:
                pass

        if not combined_results:
            return {
                "error": f"No search results returned for company: {company_name}",
                "raw_sources_consulted": list(raw_sources),
            }

        # Build raw text representation of search results for Gemini synthesis
        formatted_results = []
        for idx, item in enumerate(combined_results, 1):
            formatted_results.append(
                f"Source #{idx}:\nTitle: {item['title']}\nURL: {item['url']}\nSnippet: {item['content']}\n"
            )
        search_text_block = "\n---\n".join(formatted_results)

        # PART B — Synthesize with Gemini
        prompt_path = os.path.join(
            os.path.dirname(__file__), "..", "prompts", "research.txt"
        )
        with open(prompt_path, "r", encoding="utf-8") as f:
            system_prompt = f.read()

        gemini_client = get_gemini_client()

        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
            response_schema=ResearchOutput,
        )

        user_content = (
            f"Target Company: {company_name}\n\nSearch Results:\n{search_text_block}"
        )

        response = gemini_client.models.generate_content(
            model="gemini-3.6-flash",
            contents=user_content,
            config=config,
        )

        if not response.text:
            return {"error": "Empty response received from Gemini."}

        output = json.loads(response.text)

        # Ensure raw_sources_consulted contains all Tavily URLs
        all_sources = sorted(
            list(raw_sources.union(set(output.get("raw_sources_consulted", []))))
        )
        output["raw_sources_consulted"] = all_sources

        return output

    except Exception as e:
        return {"error": str(e)}
