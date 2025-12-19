"""
Search orchestrator for DONNA AI OSINT Platform.

Coordinates:
- Dark web and surface web search
- Tor circuit usage
- Scraping & normalization
- Entity extraction and pattern analysis
- AI-powered report generation

This module is executed inside RQ worker processes.
"""

from datetime import datetime
from typing import Any, Dict, List, Tuple

from app import emit_search_progress
from data_processor import (
    aggregate_statistics,
    build_confidence_scores,
    extract_entities,
    normalize_results,
)
import ai_provider
import scraper
import tor_manager


def run_search(
    search_id: str,
    query: str,
    mode: str = "both",
    advanced: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """
    Main entrypoint for background search jobs.

    Returns a fully structured intelligence report payload.
    """
    advanced = advanced or {}
    started_at = datetime.utcnow()

    def _progress(phase: str, progress: int, message: str, extra: Dict[str, Any] | None = None):
        payload: Dict[str, Any] = {
            "search_id": search_id,
            "phase": phase,
            "progress": progress,
            "message": message,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
        if extra:
            payload.update(extra)
        emit_search_progress(search_id, payload)

    _progress("initializing", 2, "Establishing Tor circuit and preparing search context")

    # 1. Prepare Tor and search context
    tor_client = tor_manager.TORManager()
    tor_client.ensure_circuit()

    _progress("searching", 10, "Executing dark web and surface web searches")

    # 2. Execute search on dark web + surface web
    dark_enabled = mode in ("both", "dark")
    surface_enabled = mode in ("both", "surface")

    raw_results: List[Dict[str, Any]] = []

    if dark_enabled:
        dark_results = scraper.build_search_results(
            query,
            use_dark=True,
            limit=advanced.get("dark_limit", 25),
            tor_client=tor_client,
        )
        raw_results.extend(dark_results)

    if surface_enabled:
        surface_results = scraper.build_search_results(
            query,
            use_dark=False,
            limit=advanced.get("surface_limit", 40),
            tor_client=None,
        )
        raw_results.extend(surface_results)

    normalized_results = normalize_results(raw_results)
    _progress(
        "searching",
        25,
        "Search results collected",
        {"result_count": len(normalized_results)},
    )

    # 3. Scrape content
    _progress("scraping", 30, "Scraping collected sources")
    scraped_content, sources = scraper.scrape_batch(
        normalized_results,
        max_workers=advanced.get("max_workers", 10),
        tor_client=tor_client,
    )

    _progress(
        "scraping",
        45,
        "Scraping complete",
        {"scraped_sources": len(scraped_content)},
    )

    # 4. Entity extraction & pattern analysis
    _progress("processing", 55, "Extracting entities and patterns")
    entities = extract_entities(scraped_content)
    stats = aggregate_statistics(normalized_results, scraped_content, entities)
    confidence = build_confidence_scores(entities, stats)

    _progress("processing", 70, "Running intelligence analysis with AI")

    # 5. AI-powered report generation
    report, ai_meta = _generate_ai_report(
        query=query,
        sources=sources,
        scraped_content=scraped_content,
        entities=entities,
        statistics=stats,
        confidence=confidence,
        advanced=advanced,
    )

    finished_at = datetime.utcnow()

    payload: Dict[str, Any] = {
        "search_id": search_id,
        "query": query,
        "mode": mode,
        "started_at": started_at.isoformat() + "Z",
        "finished_at": finished_at.isoformat() + "Z",
        "duration_seconds": (finished_at - started_at).total_seconds(),
        "results": normalized_results,
        "sources": sources,
        "scraped_content": scraped_content,
        "entities": entities,
        "statistics": stats,
        "confidence": confidence,
        "report": report,
        "ai": ai_meta,
    }

    _progress("completed", 100, "Intelligence report ready", {"summary": report.get("executive_summary")})

    return payload


def _generate_ai_report(
    query: str,
    sources: List[Dict[str, Any]],
    scraped_content: Dict[str, str],
    entities: Dict[str, Any],
    statistics: Dict[str, Any],
    confidence: Dict[str, Any],
    advanced: Dict[str, Any],
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """
    Delegate structured report generation to AI provider.

    Returns:
        report: Structured report sections
        ai_meta: Provider/model metadata
    """
    provider = advanced.get("provider_mode") or advanced.get("provider")
    model = advanced.get("model")

    report = ai_provider.generate_structured_report(
        query=query,
        sources=sources,
        scraped_content=scraped_content,
        entities=entities,
        statistics=statistics,
        confidence=confidence,
        provider=provider,
        model=model,
    )

    ai_meta = {
        "provider": provider or ai_provider.get_active_provider_name(),
        "model": model or ai_provider.get_default_model(),
        "generated_at": datetime.utcnow().isoformat() + "Z",
    }

    return report, ai_meta


