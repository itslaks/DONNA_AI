"""
ai_provider.py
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
        
        # Include ML metadata if available
        ml_metadata = []
        if src.get("classification"):
            cat = src.get("classification", {}).get("category", "unknown")
            conf = src.get("classification", {}).get("confidence", 0.0)
            ml_metadata.append(f"Category: {cat} (confidence: {conf:.2f})")
        if src.get("organic_relevance"):
            rel_score = src.get("organic_relevance", {}).get("final_score", 0.0)
            ml_metadata.append(f"Relevance: {rel_score:.2f}")
        if src.get("relevance_score"):
            ml_metadata.append(f"Relevance Score: {src['relevance_score']:.2f}")
        
        metadata_str = f" | {' | '.join(ml_metadata)}" if ml_metadata else ""
        source_summaries.append(f"{i}. [{src_type.upper()}]{metadata_str}\nURL: {url}\nContent: {preview}")

    entity_summary = json.dumps(entities, indent=2, default=str)
    stats_summary = json.dumps(statistics, indent=2, default=str)
    confidence_summary = json.dumps(confidence, indent=2, default=str)

    return f"""
You are an OSINT intelligence analyst performing CONTROLLED NARRATION. You will receive:
- A research query
- Extracted entities and statistics from scraped content (PRE-COMPUTED)
- Confidence metrics (PRE-COMPUTED)
- Document classifications and relevance scores (PRE-COMPUTED)
- A set of source excerpts with structured metadata

CRITICAL INSTRUCTIONS - CONTROLLED NARRATION ONLY:
1. You MUST ONLY explain and synthesize the structured evidence provided below
2. DO NOT invent, infer, or create findings that are not directly supported by the evidence
3. DO NOT add information that is not present in the source excerpts or entity lists
4. Your role is to provide clear, professional narration of the structured data, not to discover new information
5. If evidence is weak or missing, state that clearly - do not fill gaps with speculation
6. All findings MUST be traceable to the source excerpts or entities provided

RESEARCH QUERY:
{query}

ENTITIES (PRE-EXTRACTED - USE THESE EXACTLY AS PROVIDED):
{entity_summary}

STATISTICS (PRE-COMPUTED - USE THESE EXACTLY AS PROVIDED):
{stats_summary}

CONFIDENCE METRICS (PRE-COMPUTED - USE THESE EXACTLY AS PROVIDED):
{confidence_summary}

SOURCE EXCERPTS WITH METADATA (ONLY USE INFORMATION FROM THESE):
{chr(10).join(source_summaries)}

RESPONSE FORMAT (STRICT JSON - CONTROLLED NARRATION):
{{
  "executive_summary": "2-3 paragraph summary EXPLAINING the structured evidence provided. Reference specific entity counts, source counts, and key findings from the evidence. DO NOT add information not in the evidence.",
  "methodology": {{
    "overview": "Description based on the statistics and source metadata provided.",
    "dark_web_sources": "Count and description based on source metadata (count dark web sources from the source excerpts).",
    "surface_web_sources": "Count and description based on source metadata (count surface web sources from the source excerpts).",
    "timeframe": "Only describe timeframe if explicitly mentioned in source excerpts or metadata, else 'Unknown'.",
    "limitations": ["Limitations based on the confidence metrics and source quality provided"]
  }},
  "dark_web_findings": [
    {{
      "title": "Finding title derived from source excerpt",
      "summary": "Narrative summary EXPLAINING the evidence from source excerpts. Quote or reference specific evidence.",
      "evidence_snippet": "MUST be a direct quote or close paraphrase from the source excerpts provided above.",
      "source_ref": "URL or source identifier from the source excerpts.",
      "confidence": "high|medium|low based on the confidence metrics provided"
    }}
  ],
  "surface_web_findings": [
    {{
      "title": "Finding title derived from source excerpt",
      "summary": "Narrative summary EXPLAINING the evidence from source excerpts. Quote or reference specific evidence.",
      "evidence_snippet": "MUST be a direct quote or close paraphrase from the source excerpts provided above.",
      "source_ref": "URL from the source excerpts.",
      "confidence": "high|medium|low based on the confidence metrics provided"
    }}
  ],
  "extracted_data": {{
    "emails": ["List emails EXACTLY as provided in ENTITIES section above"],
    "domains": ["List domains EXACTLY as provided in ENTITIES section above"],
    "ips": ["List IPs EXACTLY as provided in ENTITIES section above"],
    "hashes": ["List hashes EXACTLY as provided in ENTITIES section above"],
    "other": []
  }},
  "pattern_analysis": {{
    "timeline": "Only describe temporal patterns if explicitly mentioned in source excerpts, else 'No temporal patterns identified in evidence'.",
    "source_map": "Describe relationships between sources based on the source excerpts and metadata provided.",
    "entity_graph": "Describe entity relationships based ONLY on the entities and statistics provided. Do not infer relationships not present in the data."
  }},
  "low_confidence_signals": [
    "Only list signals that are explicitly identified in the confidence metrics or source metadata. Do not invent low-confidence signals."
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
    
    try:
        resp = mdl.generate_content(prompt)
    except Exception as e:
        error_str = str(e).lower()
        # Check for quota/quote limit errors
        if any(keyword in error_str for keyword in ['quota', 'quote', 'limit', 'rate limit', '429', 'resource exhausted']):
            raise RuntimeError("API_QUOTA_LIMIT_REACHED") from e
        raise RuntimeError(f"Gemini API error: {e}") from e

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

    try:
        # Reduced timeout to 30 seconds to fail faster and use fallback
        resp = requests.post(url, json=payload, timeout=30)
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
    except requests.exceptions.Timeout:
        raise RuntimeError("Ollama request timed out after 30 seconds")
    except requests.exceptions.ConnectionError as e:
        raise RuntimeError(f"Ollama connection error: {str(e)}")
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Ollama request error: {str(e)}")


def _generate_entity_relationships(entities: Dict[str, Any]) -> str:
    """Generate a human-readable description of entity relationships."""
    emails = entities.get("emails", [])
    domains = entities.get("domains", [])
    ips = entities.get("ips", [])
    
    relationships = []
    
    # Analyze email-domain relationships
    if emails and domains:
        email_domains = set()
        for email in emails:
            if "@" in email:
                domain = email.split("@")[1]
                email_domains.add(domain)
        
        common_domains = email_domains.intersection(set(domains))
        if common_domains:
            relationships.append(
                f"Found {len(common_domains)} domain{'s' if len(common_domains) != 1 else ''} "
                f"that appear in both email addresses and domain lists, indicating potential organizational connections."
            )
    
    # Summary
    if relationships:
        return " ".join(relationships)
    else:
        total_entities = len(emails) + len(domains) + len(ips)
        if total_entities > 0:
            return (
                f"Extracted {total_entities} total entities. "
                "Manual analysis recommended to identify relationships and patterns."
            )
        return "No entity relationships identified. Review individual entities for connections."


def _fallback_structured_report(
    query: str,
    entities: Dict[str, Any],
    statistics: Dict[str, Any],
    confidence: Dict[str, Any],
    sources: List[Dict[str, Any]],
    scraped_content: Optional[Dict[str, str]] = None,
    metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Deterministic, non-LLM report for offline mode with human-readable formatting."""
    dark = [s for s in sources if s.get("type") == "dark_web"]
    surface = [s for s in sources if s.get("type") != "dark_web"]

    # Try to use advanced report generator if available
    try:
        from python_files.advanced_report_generator import generate_ultimate_report
        # Only pass metadata if it's provided and not None
        report_kwargs = {
            'query': query,
            'sources': sources,
            'scraped_content': scraped_content or {},
            'entities': entities,
            'statistics': statistics,
            'confidence': confidence,
        }
        if metadata:
            report_kwargs['metadata'] = metadata
        advanced_report = generate_ultimate_report(**report_kwargs)
        return advanced_report
    except (ImportError, TypeError) as e:
        # Fall back to basic report generation if advanced generator fails
        pass
    
    # Generate human-readable executive summary
    total_results = statistics.get('results_total', 0)
    scraped_count = statistics.get('scraped_sources_total', 0)
    email_count = len(entities.get("emails", []))
    domain_count = len(entities.get("domains", []))
    ip_count = len(entities.get("ips", []))
    hash_count = len(entities.get("hashes", []))
    
    # Generate appropriate executive summary based on results
    if total_results == 0:
        executive_summary = (
            f"Intelligence analysis for query '{query}' completed. "
            "No results were found from the configured search engines. "
            "This may indicate that the search term is not present in indexed sources, "
            "or the search engines may have rate-limited or blocked the request. "
            "Consider trying alternative search terms or checking search engine availability."
        )
    else:
        executive_summary = (
            f"Intelligence analysis for query '{query}' completed successfully. "
            f"The search identified {total_results} result entries from {scraped_count} successfully scraped sources. "
        )
        
        if email_count > 0 or domain_count > 0 or ip_count > 0 or hash_count > 0:
            entity_parts = []
            if email_count > 0:
                entity_parts.append(f"{email_count} email address{'es' if email_count > 1 else ''}")
            if domain_count > 0:
                entity_parts.append(f"{domain_count} domain{'s' if domain_count > 1 else ''}")
            if ip_count > 0:
                entity_parts.append(f"{ip_count} IP address{'es' if ip_count > 1 else ''}")
            if hash_count > 0:
                entity_parts.append(f"{hash_count} hash{'es' if hash_count > 1 else ''}")
            
            executive_summary += (
                f"Entity extraction identified {', '.join(entity_parts)}. "
            )
        
        executive_summary += (
            "This report was generated using automated data extraction and analysis techniques. "
            "Note: Advanced AI synthesis was unavailable due to API quota limits, but all discovered data "
            "has been properly structured and formatted for review."
        )

    # Generate findings from sources
    dark_web_findings = []
    if dark:
        for i, src in enumerate(dark[:10], 1):  # Top 10 dark web sources
            title = src.get("title", f"Dark Web Source #{i}")
            snippet = src.get("snippet", "")
            url = src.get("link") or src.get("url", "Unknown")
            
            # Use scraped content if available
            if scraped_content and url in scraped_content:
                scraped_text = scraped_content[url]
                if not snippet or len(scraped_text) > len(snippet):
                    snippet = scraped_text[:500]
            
            dark_web_findings.append({
                "title": title[:100] if title else f"Dark Web Source #{i}",  # Limit title length
                "summary": (
                    f"Discovered reference to '{query}' on dark web source. "
                    f"{snippet[:200] if snippet else 'Content extracted from source.'}"
                ),
                "evidence_snippet": snippet[:500] if snippet else "No snippet available.",
                "source_ref": url[:200] if url else "Unknown",
                "confidence": "medium"
            })

    surface_web_findings = []
    if surface:
        for i, src in enumerate(surface[:20], 1):  # Top 20 surface web sources
            title = src.get("title", f"Surface Web Source #{i}")
            snippet = src.get("snippet", "")
            url = src.get("link") or src.get("url", "Unknown")
            
            # Use scraped content if available
            if scraped_content and url in scraped_content:
                scraped_text = scraped_content[url]
                if not snippet or len(scraped_text) > len(snippet):
                    snippet = scraped_text[:500]
            
            # Create a meaningful summary
            summary = f"Found relevant information about '{query}' on surface web source. "
            if snippet:
                summary += f"{snippet[:200]}"
            else:
                summary += "Content was successfully scraped from the source."
            
            surface_web_findings.append({
                "title": title[:100] if title else f"Surface Web Source #{i}",  # Limit title length
                "summary": summary,
                "evidence_snippet": snippet[:500] if snippet else "No snippet available.",
                "source_ref": url[:200] if url else "Unknown",
                "confidence": "medium"
            })
    
    # If no sources found, create a helpful finding
    if not dark_web_findings and not surface_web_findings:
        surface_web_findings.append({
            "title": "Search Completed - No Results Found",
            "summary": (
                f"The search for '{query}' did not return any results from the configured search engines. "
                "This could indicate that the query term is not present in the indexed sources, "
                "or the search engines may have rate-limited or blocked the request."
            ),
            "evidence_snippet": "No sources were discovered during the search process.",
            "source_ref": "DONNA AI Search System",
            "confidence": "low"
        })

    # Generate pattern analysis from entities
    pattern_analysis = {
        "timeline": "Temporal analysis requires AI processing. All sources were accessed during the current search session.",
        "source_map": (
            f"Sources are categorized by type: {len(dark)} dark web source{'s' if len(dark) != 1 else ''} "
            f"and {len(surface)} surface web source{'s' if len(surface) != 1 else ''}. "
            "Sources are ranked by relevance to the search query."
        ),
        "entity_graph": _generate_entity_relationships(entities)
    }

    # Generate recommendations based on entities
    recommendations = []
    if email_count > 0:
        recommendations.append(f"Monitor {email_count} discovered email address{'es' if email_count > 1 else ''} for suspicious activity")
    if domain_count > 0:
        recommendations.append(f"Investigate {domain_count} discovered domain{'s' if domain_count > 1 else ''} for potential threats")
    if ip_count > 0:
        recommendations.append(f"Analyze {ip_count} discovered IP address{'es' if ip_count > 1 else ''} for geolocation and reputation")
    if hash_count > 0:
        recommendations.append(f"Verify {hash_count} discovered hash{'es' if hash_count > 1 else ''} against threat intelligence databases")
    if not recommendations:
        recommendations.append("Review all discovered sources for additional intelligence")

    return {
        "executive_summary": executive_summary,
        "methodology": {
            "overview": "Query was executed across configured dark web and surface meta-search engines, then scraped and normalized using automated extraction techniques.",
            "dark_web_sources": f"{len(dark)} Tor-accessible sources discovered and analyzed.",
            "surface_web_sources": f"{len(surface)} surface web sources discovered and analyzed.",
            "timeframe": "All sources accessed during current search session.",
            "limitations": [
                "Advanced AI semantic analysis was unavailable due to API quota limits.",
                "Findings are based on automated entity extraction and source categorization.",
                "Pattern analysis relies on structural relationships rather than semantic understanding.",
            ],
        },
        "dark_web_findings": dark_web_findings,
        "surface_web_findings": surface_web_findings,
        "extracted_data": {
            "emails": entities.get("emails", [])[:50],  # Limit to top 50
            "domains": entities.get("domains", [])[:50],
            "ips": entities.get("ips", [])[:50],
            "hashes": entities.get("hashes", [])[:50],
            "other": [],
        },
        "pattern_analysis": pattern_analysis,
        "low_confidence_signals": [
            "Some sources may require manual verification due to automated extraction limitations.",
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
        "recommendations": recommendations,
    }


def generate_text(prompt: str, provider: Optional[str] = None, model: Optional[str] = None) -> str:
    """
    Generate text from a prompt using available AI provider.
    Simple text generation for AI actions.
    """
    mode = (provider or _ACTIVE_PROVIDER_MODE or "cloud").lower()
    
    # Local-only mode
    if mode == "local":
        try:
            response = requests.post(
                f"{OLLAMA_ENDPOINT}/api/generate",
                json={
                    "model": model or OLLAMA_MODEL_DEFAULT,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=60
            )
            if response.status_code == 200:
                data = response.json()
                return data.get("response", "")
            return ""
        except Exception as exc:
            print(f"[AI] Local LLM (Ollama) failed: {exc}")
            return ""
    
    # Cloud mode: prefer Gemini, then fall back to Ollama
    try:
        if not (GEMINI_AVAILABLE and genai and GEMINI_API_KEY):
            raise RuntimeError("Gemini SDK or GEMINI_API_KEY not configured")
        
        genai.configure(api_key=GEMINI_API_KEY)
        model_name = model or GEMINI_MODEL_DEFAULT
        mdl = genai.GenerativeModel(model_name)
        
        resp = mdl.generate_content(prompt)
        if hasattr(resp, "text"):
            return resp.text or ""
        return str(resp)
    except Exception as cloud_exc:
        error_str = str(cloud_exc).lower()
        is_quota_error = "API_QUOTA_LIMIT_REACHED" in str(cloud_exc) or any(
            keyword in error_str for keyword in ['quota', 'quote', 'limit', 'rate limit', '429', 'resource exhausted']
        )
        
        if is_quota_error:
            print(f"[AI] ⚠️ Cloud LLM (Gemini) quota limit reached")
            print("[AI] Automatically switching to local Ollama...")
        else:
            print(f"[AI] ❌ Cloud LLM (Gemini) failed: {str(cloud_exc)[:200]}")
            print("[AI] Falling back to local Ollama...")
        
        try:
            response = requests.post(
                f"{OLLAMA_ENDPOINT}/api/generate",
                json={
                    "model": OLLAMA_MODEL_DEFAULT,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=60
            )
            if response.status_code == 200:
                data = response.json()
                return data.get("response", "")
            return ""
        except Exception as local_exc:
            print(f"[AI] ❌ Local LLM (Ollama) failed: {str(local_exc)[:200]}")
            return ""


def generate_structured_report(
    query: str,
    sources: List[Dict[str, Any]],
    scraped_content: Dict[str, str],
    entities: Dict[str, Any],
    statistics: Dict[str, Any],
    confidence: Dict[str, Any],
    provider: Optional[str] = None,
    model: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None,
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
            return _fallback_structured_report(
                query, entities, statistics, confidence, sources,
                scraped_content=scraped_content if 'scraped_content' in locals() else {},
                metadata=metadata if 'metadata' in locals() else None
            )

# Cloud mode: prefer Gemini, then fall back to Ollama
    try:
        print(f"[AI] Attempting Gemini API call with model: {model or GEMINI_MODEL_DEFAULT}")
        result = _call_gemini(prompt, model=model)
        print("[AI] ✅ Gemini API call successful")
        return result
    except Exception as cloud_exc:
        error_str = str(cloud_exc).lower()
        is_quota_error = "API_QUOTA_LIMIT_REACHED" in str(cloud_exc) or any(
            keyword in error_str for keyword in ['quota', 'quote', 'limit', 'rate limit', '429', 'resource exhausted']
        )
        
        if is_quota_error:
            print(f"[AI] ⚠️ Cloud LLM (Gemini) quota limit reached: {str(cloud_exc)[:200]}")
            print("[AI] Automatically switching to local Ollama...")
        else:
            print(f"[AI] ❌ Cloud LLM (Gemini) failed: {str(cloud_exc)[:200]}")
            print("[AI] Falling back to local Ollama...")
        
        try:
            result = _call_ollama(prompt, model=None)
            print("[AI] ✅ Ollama call successful")
            return result
        except Exception as local_exc:
            error_msg = str(local_exc)[:200]
            print(f"[AI] ❌ Local LLM (Ollama) failed: {error_msg}")
            print("[AI] Using deterministic fallback report with raw scraping data")
            # Always return fallback report - never fail completely
            return _fallback_structured_report(query, entities, statistics, confidence, sources, scraped_content)
