"""
search_orchestrator.py
Search orchestration - coordinates searches across dark/surface web
"""
import logging
import time
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

def run_search(query: str, mode: str, advanced: Dict[str, Any], search_id: str) -> Dict[str, Any]:
    """
    Main search orchestration function
    Coordinates the entire intelligence gathering process
    """
    from app import emit_search_progress
    from python_files.tor_manager import get_tor_manager
    from python_files.scraper import build_search_results, scrape_batch
    from python_files.data_processor import (
        extract_entities, 
        aggregate_statistics, 
        build_confidence_scores,
        normalize_results
    )
    from python_files.ai_provider import generate_structured_report
    from python_files.config import Config
    
    logger.info(f"Search orchestrator starting: {search_id} | Query: '{query}' | Mode: {mode}")
    
    tor_manager = None
    all_results: List[Dict[str, Any]] = []
    scraped_content: Dict[str, str] = {}
    sources: List[Dict[str, Any]] = []
    
    try:
        # Phase 1: Tor Circuit Setup (5-15%)
        emit_search_progress(search_id, {
            'phase': 'tor',
            'progress': 5,
            'message': 'Initializing Tor connection...',
            'status': 'running'
        })
        logger.info(f"[{search_id}] Phase 1: Establishing Tor circuit")
        
        # Initialize Tor manager if needed for dark web
        use_dark = mode in ['dark', 'both']
        if use_dark:
            try:
                tor_manager = get_tor_manager(auto_start=True)
                if tor_manager.ensure_circuit():
                    emit_search_progress(search_id, {
                        'phase': 'tor',
                        'progress': 15,
                        'message': 'Tor circuit established successfully',
                        'status': 'running'
                    })
                    logger.info(f"[{search_id}] Tor circuit ready")
                else:
                    logger.warning(f"[{search_id}] Tor circuit not available, continuing without dark web")
                    emit_search_progress(search_id, {
                        'phase': 'tor',
                        'progress': 12,
                        'message': 'Tor not available, continuing with surface web only',
                        'status': 'running'
                    })
                    if mode == 'dark':
                        raise Exception("Tor connection required for dark web search but could not be established")
            except Exception as e:
                logger.error(f"[{search_id}] Tor setup error: {e}")
                emit_search_progress(search_id, {
                    'phase': 'tor',
                    'progress': 10,
                    'message': f'Tor setup issue: {str(e)[:100]}',
                    'status': 'running'
                })
                if mode == 'dark':
                    raise Exception(f"Failed to establish Tor connection: {str(e)}")
                logger.warning(f"[{search_id}] Continuing without Tor for surface web only")
        else:
            emit_search_progress(search_id, {
                'phase': 'tor',
                'progress': 15,
                'message': 'Skipping Tor (surface web only)',
                'status': 'running'
            })
        
        # Phase 2: Searching (15-40%)
        emit_search_progress(search_id, {
            'phase': 'searching',
            'progress': 20,
            'message': f'Querying search engines for: {query}...',
            'status': 'running'
        })
        logger.info(f"[{search_id}] Phase 2: Querying search engines")
        
        # Determine search limits
        dark_limit = advanced.get('dark_limit', Config.DEFAULT_DARK_WEB_LIMIT)
        surface_limit = advanced.get('surface_limit', Config.DEFAULT_SURFACE_WEB_LIMIT)
        
        # Search dark web if needed
        if use_dark and tor_manager:
            emit_search_progress(search_id, {
                'phase': 'searching',
                'progress': 25,
                'message': 'Searching dark web via Tor...',
                'status': 'running'
            })
            try:
                dark_results = build_search_results(
                    query=query,
                    use_dark=True,
                    limit=dark_limit,
                    tor_client=tor_manager
                )
                all_results.extend(dark_results)
                logger.info(f"[{search_id}] Found {len(dark_results)} dark web results")
            except Exception as e:
                logger.error(f"[{search_id}] Dark web search error: {e}", exc_info=True)
                emit_search_progress(search_id, {
                    'phase': 'searching',
                    'progress': 30,
                    'message': f'Dark web search encountered issues: {str(e)[:100]}'
                })
        
        # Search surface web if needed
        if mode in ['surface', 'both']:
            emit_search_progress(search_id, {
                'phase': 'searching',
                'progress': 35,
                'message': 'Searching surface web...',
                'status': 'running'
            })
            try:
                surface_results = build_search_results(
                    query=query,
                    use_dark=False,
                    limit=surface_limit,
                    tor_client=None
                )
                all_results.extend(surface_results)
                logger.info(f"[{search_id}] Found {len(surface_results)} surface web results")
            except Exception as e:
                logger.error(f"[{search_id}] Surface web search error: {e}", exc_info=True)
        
        # Normalize and deduplicate results
        all_results = normalize_results(all_results)
        
        emit_search_progress(search_id, {
            'phase': 'searching',
            'progress': 40,
            'message': f'Found {len(all_results)} total results',
            'status': 'running',
            'results_count': len(all_results)
        })
        
        if not all_results:
            logger.warning(f"[{search_id}] No results found for query: {query}")
            emit_search_progress(search_id, {
                'phase': 'searching',
                'progress': 40,
                'message': 'No results found, generating minimal report...',
                'status': 'running',
                'results_count': 0
            })
        
        # Phase 3: Scraping (40-65%)
        emit_search_progress(search_id, {
            'phase': 'scraping',
            'progress': 45,
            'message': f'Scraping {len(all_results)} discovered sources...',
            'status': 'running'
        })
        logger.info(f"[{search_id}] Phase 3: Scraping sources")
        
        # Initialize scraped_content to avoid errors
        scraped_content = {}
        sources = []
        
        if all_results:
            # Limit scraping to top results to avoid timeout
            max_scrape = min(len(all_results), 20)
            results_to_scrape = all_results[:max_scrape]
            
            emit_search_progress(search_id, {
                'phase': 'scraping',
                'progress': 50,
                'message': f'Scraping top {max_scrape} sources...',
                'status': 'running',
                'sources_count': max_scrape
            })
            
            try:
                scraped_content, sources = scrape_batch(
                    entries=results_to_scrape,
                    max_workers=Config.MAX_CONCURRENT_WORKERS,
                    tor_client=tor_manager,
                    search_id=search_id
                )
                logger.info(f"[{search_id}] Scraped {len(scraped_content)} sources successfully")
                
                # Add unscraped results to sources list
                for result in all_results[max_scrape:]:
                    sources.append(result)
                    
            except Exception as e:
                logger.error(f"[{search_id}] Scraping error: {e}", exc_info=True)
                # Continue with search results even if scraping fails
                sources = all_results
                scraped_content = {}
        else:
            sources = []
            scraped_content = {}
            logger.info(f"[{search_id}] No results to scrape")
        
        emit_search_progress(search_id, {
            'phase': 'scraping',
            'progress': 65,
            'message': f'Completed scraping {len(scraped_content)} sources',
            'status': 'running',
            'scraped_count': len(scraped_content)
        })
        
        # Phase 4: Data Processing (65-80%)
        emit_search_progress(search_id, {
            'phase': 'processing',
            'progress': 70,
            'message': 'Extracting entities and processing data...',
            'status': 'running'
        })
        logger.info(f"[{search_id}] Phase 4: Processing data")
        
        # Extract entities
        entities = extract_entities(scraped_content)
        logger.info(f"[{search_id}] Extracted entities: {len(entities.get('emails', []))} emails, "
                   f"{len(entities.get('domains', []))} domains, "
                   f"{len(entities.get('ips', []))} IPs, "
                   f"{len(entities.get('hashes', []))} hashes")
        
        # Aggregate statistics
        statistics = aggregate_statistics(sources, scraped_content, entities)
        
        # Build confidence scores
        confidence = build_confidence_scores(entities, statistics)
        
        emit_search_progress(search_id, {
            'phase': 'processing',
            'progress': 80,
            'message': 'Data processing complete',
            'status': 'running',
            'entities_count': sum(len(v) if isinstance(v, list) else 0 for v in entities.values())
        })
        
        # Phase 5: AI Report Generation (80-95%)
        emit_search_progress(search_id, {
            'phase': 'ai_analysis',
            'progress': 85,
            'message': 'Generating professional intelligence report...',
            'status': 'running'
        })
        logger.info(f"[{search_id}] Phase 5: Generating AI report")
        
        provider_mode = advanced.get('provider_mode', 'cloud')
        try:
            ai_report = generate_structured_report(
                query=query,
                sources=sources,
                scraped_content=scraped_content,
                entities=entities,
                statistics=statistics,
                confidence=confidence,
                provider=provider_mode
            )
            logger.info(f"[{search_id}] AI report generated successfully")
        except Exception as e:
            logger.error(f"[{search_id}] AI report generation error: {e}", exc_info=True)
            # Use fallback report structure
            ai_report = {
                'executive_summary': f'Analysis for query "{query}" found {statistics.get("results_total", 0)} results.',
                'methodology': {
                    'overview': 'Automated search and scraping',
                    'dark_web_sources': f'{statistics.get("results_by_type", {}).get("dark_web", 0)} dark web sources',
                    'surface_web_sources': f'{statistics.get("results_by_type", {}).get("clearnet", 0)} surface web sources',
                    'timeframe': 'Unknown',
                    'limitations': ['AI analysis unavailable']
                },
                'dark_web_findings': [],
                'surface_web_findings': [],
                'extracted_data': {
                    'emails': entities.get('emails', [])[:50],
                    'domains': entities.get('domains', [])[:50],
                    'ips': entities.get('ips', [])[:50],
                    'hashes': entities.get('hashes', [])[:50],
                    'other': []
                },
                'pattern_analysis': {
                    'timeline': 'No temporal analysis available',
                    'source_map': 'Sources grouped by type',
                    'entity_graph': 'Entity relationships not analyzed'
                },
                'low_confidence_signals': [],
                'source_index': [{
                    'url': s.get('link') or s.get('url') or 'unknown',
                    'type': s.get('type', 'unknown'),
                    'credibility': 'medium',
                    'accessed_at': 'unknown'
                } for s in sources[:100]]
            }
        
        emit_search_progress(search_id, {
            'phase': 'ai_analysis',
            'progress': 95,
            'message': 'Report generation complete',
            'status': 'running'
        })
        
        # Build final result structure
        result = {
            'query': query,
            'mode': mode,
            'search_id': search_id,
            'statistics': statistics,
            'entities': entities,
            'confidence': confidence,
            'sources': sources[:100],  # Limit to top 100 sources
            'scraped_content_count': len(scraped_content),
            'ai_report': ai_report,
            'report': ai_report,  # Also include as 'report' for frontend compatibility
            'summary': ai_report.get('executive_summary', f'Intelligence report for query: "{query}"'),
            'findings': _format_findings_for_ui(ai_report),
            'timeline': _extract_timeline(ai_report),
            'recommendations': _extract_recommendations(ai_report, entities, statistics)
        }
        
        # Phase 6: Completed (100%)
        emit_search_progress(search_id, {
            'phase': 'completed',
            'progress': 100,
            'message': 'Intelligence gathering complete!',
            'status': 'completed',
            'result': result
        })
        
        logger.info(f"[{search_id}] Search completed successfully - {statistics.get('results_total', 0)} results, "
                   f"{len(scraped_content)} scraped, {sum(len(v) if isinstance(v, list) else 0 for v in entities.values())} entities")
        return result
        
    except Exception as e:
        logger.error(f"[{search_id}] Search orchestration failed: {e}", exc_info=True)
        emit_search_progress(search_id, {
            'phase': 'failed',
            'progress': 0,
            'message': f'Search failed: {str(e)}'
        })
        raise
    finally:
        # Cleanup: Tor manager shutdown is handled by global manager lifecycle
        pass


def _format_findings_for_ui(ai_report: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Format AI report findings for UI display."""
    findings = []
    
    # Add dark web findings
    for finding in ai_report.get('dark_web_findings', []):
        findings.append({
            'title': finding.get('title', 'Dark Web Finding'),
            'description': finding.get('summary', '') + '\n\n' + finding.get('evidence_snippet', ''),
            'severity': finding.get('confidence', 'medium'),
            'source': finding.get('source_ref', 'Dark Web'),
            'type': 'dark_web'
        })
    
    # Add surface web findings
    for finding in ai_report.get('surface_web_findings', []):
        findings.append({
            'title': finding.get('title', 'Surface Web Finding'),
            'description': finding.get('summary', '') + '\n\n' + finding.get('evidence_snippet', ''),
            'severity': finding.get('confidence', 'medium'),
            'source': finding.get('source_ref', 'Surface Web'),
            'type': 'surface_web'
        })
    
    # If no findings, create a summary finding
    if not findings:
        findings.append({
            'title': 'Search Completed',
            'description': ai_report.get('executive_summary', 'Search completed successfully.'),
            'severity': 'info',
            'source': 'DONNA AI',
            'type': 'summary'
        })
    
    return findings


def _extract_timeline(ai_report: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Extract timeline from AI report."""
    timeline_text = ai_report.get('pattern_analysis', {}).get('timeline', '')
    
    # Try to parse timeline from text (simple heuristic)
    timeline = []
    if timeline_text and timeline_text != 'No temporal analysis available':
        # Look for date patterns
        import re
        date_pattern = r'(\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{4})'
        dates = re.findall(date_pattern, timeline_text)
        
        if dates:
            for i, date in enumerate(dates[:10]):  # Limit to 10 events
                timeline.append({
                    'date': date,
                    'event': f'Timeline event {i+1}'
                })
    
    if not timeline:
        timeline = [
            {'date': 'Current', 'event': 'Search completed'}
        ]
    
    return timeline


def _extract_recommendations(ai_report: Dict[str, Any], entities: Dict[str, Any], statistics: Dict[str, Any]) -> List[str]:
    """Extract recommendations from AI report or generate defaults."""
    recommendations = []
    
    # Check for recommendations in AI report
    if 'recommendations' in ai_report and isinstance(ai_report['recommendations'], list):
        recommendations.extend(ai_report['recommendations'])
    
    # Generate default recommendations based on findings
    if entities.get('emails'):
        recommendations.append(f'Monitor {len(entities["emails"])} discovered email addresses for suspicious activity')
    
    if statistics.get('results_by_type', {}).get('dark_web', 0) > 0:
        recommendations.append('Review dark web findings and assess potential data exposure')
        recommendations.append('Consider enabling multi-factor authentication for affected accounts')
    
    if entities.get('hashes'):
        recommendations.append(f'Analyze {len(entities["hashes"])} discovered hash values for potential password breaches')
    
    if not recommendations:
        recommendations = [
            'Review all discovered sources for relevance',
            'Validate extracted entities for accuracy',
            'Consider additional targeted searches based on findings'
        ]
    
    return recommendations[:10]  # Limit to 10 recommendations