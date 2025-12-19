"""
AI provider integration for DONNA AI.

Primary goals:
- Use **Gemini (cloud LLM)** when available
- Fallback transparently to **Ollama (local LLM)** when Gemini is unavailable / errors
- Allow the user to toggle default mode between "Cloud LLM" and "Local LLM"
- Provide deterministic, non-LLM fallback for fully offline deployments
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

import requests

try:
    import google.generativeai as genai  # type: ignore

    GEMINI_AVAILABLE = True
except Exception:  # pragma: no cover - best effort import
    genai = None
    GEMINI_AVAILABLE = False

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
GEMINI_MODEL_DEFAULT = os.environ.get("GEMINI_MODEL", "gemini-3-pro-preview")

OLLAMA_ENDPOINT = os.environ.get("OLLAMA_ENDPOINT", "http://localhost:11434")
OLLAMA_MODEL_DEFAULT = os.environ.get("OLLAMA_MODEL", "llama3.2:3b")

# 'cloud' → prefer Gemini (with Ollama fallback)
# 'local' → only use Ollama
_ACTIVE_PROVIDER_MODE: str = os.environ.get("AI_PROVIDER_MODE", "cloud").lower()


def get_active_provider_name() -> str:
    return "cloud" if _ACTIVE_PROVIDER_MODE == "cloud" else "local"


def get_default_model() -> str:
    return GEMINI_MODEL_DEFAULT if _ACTIVE_PROVIDER_MODE == "cloud" else OLLAMA_MODEL_DEFAULT


def set_active_provider(name: Optional[str]) -> None:
    """
    Set active provider mode: 'cloud' (Gemini with fallback) or 'local' (Ollama only).
    """
    global _ACTIVE_PROVIDER_MODE
    if not name:
        _ACTIVE_PROVIDER_MODE = "cloud"
        return
    mode = name.lower().strip()
    if mode not in {"cloud", "local"}:
        raise ValueError("provider must be 'cloud' or 'local'")
    _ACTIVE_PROVIDER_MODE = mode


def get_active_provider_mode() -> str:
    return _ACTIVE_PROVIDER_MODE


def _build_llm_prompt(
    query: str,
    entities: Dict[str, Any],
    statistics: Dict[str, Any],
    confidence: Dict[str, Any],
    sources: List[Dict[str, Any]],
    scraped_content: Dict[str, str],
) -> str:
    """
    Unified prompt used for both Gemini (cloud) and Ollama (local).

    The model is instructed to return **strict JSON** only.
    """
    source_summaries: List[str] = []
    for i, src in enumerate(sources[:20], 1):
        url = src.get("link") or src.get("url") or "Unknown"
        src_type = src.get("type") or "unknown"
        preview = (scraped_content.get(url) or "")[:800]
        source_summaries.append(f"{i}. [{src_type.upper()}] {url}\n{preview}")

    entity_summary = json.dumps(entities, indent=2, default=str)
    stats_summary = json.dumps(statistics, indent=2, default=str)
    confidence_summary = json.dumps(confidence, indent=2, default=str)

    return f"""
You are an OSINT intelligence analyst. You will receive:
- A research query
- Extracted entities and statistics from scraped content
- Confidence metrics and a set of raw source excerpts

Your task is to produce a **structured JSON object** describing an intelligence report
for a professional analyst UI. Do **not** include markdown, only JSON.

RESEARCH QUERY:
{query}

ENTITIES (PRE-EXTRACTED):
{entity_summary}

STATISTICS:
{stats_summary}

CONFIDENCE METRICS:
{confidence_summary}

SOURCE EXCERPTS:
{chr(10).join(source_summaries)}

RESPONSE FORMAT (STRICT JSON):
{{
  "executive_summary": "2-3 paragraph human-readable summary of key findings.",
  "methodology": {{
    "overview": "Short description of approach.",
    "dark_web_sources": "Count and qualitative description.",
    "surface_web_sources": "Count and qualitative description.",
    "timeframe": "Describe apparent timeframe if observable, else 'Unknown'.",
    "limitations": ["Short bullet-style limitations"]
  }},
  "dark_web_findings": [
    {{
      "title": "Finding title",
      "summary": "Short narrative summary.",
      "evidence_snippet": "Direct quote or paraphrase from sources.",
      "source_ref": "Primary .onion or description if redacted.",
      "confidence": "high|medium|low"
    }}
  ],
  "surface_web_findings": [
    {{
      "title": "Finding title",
      "summary": "Short narrative summary.",
      "evidence_snippet": "Direct quote or paraphrase from web sources.",
      "source_ref": "Primary URL.",
      "confidence": "high|medium|low"
    }}
  ],
  "extracted_data": {{
    "emails": [],
    "domains": [],
    "ips": [],
    "hashes": [],
    "other": []
  }},
  "pattern_analysis": {{
    "timeline": "Narrative of temporal patterns, if any.",
    "source_map": "Narrative of how sources relate.",
    "entity_graph": "Narrative description of key entity relationships."
  }},
  "low_confidence_signals": [
    "Free-text descriptions of weak or ambiguous signals."
  ],
  "source_index": [
    {{
      "url": "https://... or onion",
      "type": "dark_web|surface_web",
      "credibility": "high|medium|low",
      "accessed_at": "ISO timestamp or 'unknown'"
    }}
  ]
}}

Make sure the JSON is syntactically valid and does not contain comments.
"""


def _extract_json(text: str) -> Dict[str, Any]:
    """Extract the first top-level JSON object from the model response."""
    text = text.strip()
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        text = text[start : end + 1]
    return json.loads(text)


def _call_gemini(prompt: str, model: Optional[str] = None) -> Dict[str, Any]:
    if not (GEMINI_AVAILABLE and genai and GEMINI_API_KEY):
        raise RuntimeError("Gemini SDK or GEMINI_API_KEY not configured")

    genai.configure(api_key=GEMINI_API_KEY)
    model_name = model or GEMINI_MODEL_DEFAULT
    mdl = genai.GenerativeModel(model_name)
    resp = mdl.generate_content(prompt)

    if hasattr(resp, "text"):
        raw = resp.text or ""
    else:
        raw = str(resp)

    if not raw.strip():
        raise RuntimeError("Gemini returned empty content")

    try:
        return _extract_json(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Gemini JSON parse error: {exc}") from exc


def _call_ollama(prompt: str, model: Optional[str] = None) -> Dict[str, Any]:
    """
    Call local Ollama HTTP API and parse structured JSON from the response.
    """
    model_name = model or OLLAMA_MODEL_DEFAULT
    url = f"{OLLAMA_ENDPOINT.rstrip('/')}/v1/chat/completions"
    payload = {
        "model": model_name,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 2048,
    }

    resp = requests.post(url, json=payload, timeout=60)
    resp.raise_for_status()
    data = resp.json()

    if "choices" in data and data["choices"]:
        content = data["choices"][0].get("message", {}).get("content", "")
    else:
        content = str(data)

    if not content.strip():
        raise RuntimeError("Ollama returned empty content")

    try:
        return _extract_json(content)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Ollama JSON parse error: {exc}") from exc


def _fallback_structured_report(
    query: str,
    entities: Dict[str, Any],
    statistics: Dict[str, Any],
    confidence: Dict[str, Any],
    sources: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Deterministic, non-LLM report for offline mode."""
    dark = [s for s in sources if s.get("type") == "dark_web"]
    surface = [s for s in sources if s.get("type") != "dark_web"]

    return {
        "executive_summary": (
            f"Automated analysis for query '{query}' identified "
            f"{statistics.get('results_total', 0)} result entries across "
            f"{statistics.get('scraped_sources_total', 0)} scraped sources. "
            "Entity extraction surfaced potential emails, domains, IPs and hashes; "
            "this report is generated without an external LLM and should be treated as a structural baseline."
        ),
        "methodology": {
            "overview": "Query was executed across configured dark web and surface meta-search engines, then scraped and normalized.",
            "dark_web_sources": f"{len(dark)} Tor-accessible sources discovered.",
            "surface_web_sources": f"{len(surface)} surface web sources discovered.",
            "timeframe": "Unknown (offline heuristic mode).",
            "limitations": [
                "No semantic AI synthesis was applied (Gemini not configured).",
                "Findings rely solely on regex-based entity extraction and simple heuristics.",
            ],
        },
        "dark_web_findings": [],
        "surface_web_findings": [],
        "extracted_data": {
            "emails": entities.get("emails", []),
            "domains": entities.get("domains", []),
            "ips": entities.get("ips", []),
            "hashes": entities.get("hashes", []),
            "other": [],
        },
        "pattern_analysis": {
            "timeline": "No temporal correlations inferred in offline mode.",
            "source_map": "Sources grouped as dark web vs surface web for analyst review.",
            "entity_graph": "Entity relationships were not inferred without AI; use visualization tools on raw entities instead.",
        },
        "low_confidence_signals": [
            "All synthesized narrative is skipped; only structural metadata is provided due to lack of Gemini provider.",
        ],
        "source_index": [
            {
                "url": s.get("link") or s.get("url") or "unknown",
                "type": "dark_web" if s.get("type") == "dark_web" else "surface_web",
                "credibility": "medium",
                "accessed_at": "unknown",
            }
            for s in sources[:100]
        ],
    }


def generate_structured_report(
    query: str,
    sources: List[Dict[str, Any]],
    scraped_content: Dict[str, str],
    entities: Dict[str, Any],
    statistics: Dict[str, Any],
    confidence: Dict[str, Any],
    provider: Optional[str] = None,
    model: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Main entrypoint: returns a structured intelligence report dict.

    Provider semantics:
    - provider == "cloud" (default): try Gemini, fall back to Ollama on error/unavailability
    - provider == "local": use Ollama only
    """
    mode = (provider or _ACTIVE_PROVIDER_MODE or "cloud").lower()

    prompt = _build_llm_prompt(
        query=query,
        entities=entities,
        statistics=statistics,
        confidence=confidence,
        sources=sources,
        scraped_content=scraped_content,
    )

    # Local-only mode
    if mode == "local":
        try:
            return _call_ollama(prompt, model=model)
        except Exception as exc:  # pragma: no cover
            print(f"[AI] Local LLM (Ollama) failed: {exc}")
            return _fallback_structured_report(query, entities, statistics, confidence, sources)

    # Cloud mode: prefer Gemini, then fall back to Ollama
    try:
        return _call_gemini(prompt, model=model)
    except Exception as cloud_exc:  # pragma: no cover
        print(f"[AI] Cloud LLM (Gemini) failed: {cloud_exc}, falling back to local Ollama")
        try:
            return _call_ollama(prompt, model=None)
        except Exception as local_exc:
            print(f"[AI] Local LLM (Ollama) also failed: {local_exc}")
            return _fallback_structured_report(query, entities, statistics, confidence, sources)
