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
    Enhanced with performance monitoring and query optimization
    Production-grade with comprehensive error handling and validation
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
    from python_files.performance_monitor import track_operation, get_performance_monitor
    from python_files.validators import validate_search_query, validate_search_mode
    from python_files.query_enhancer import detect_query_intent
    
    # Validate inputs
    try:
        query = validate_search_query(query)
        mode = validate_search_mode(mode)
    except Exception as e:
        logger.error(f"[{search_id}] Validation error: {e}")
        emit_search_progress(search_id, {
            'phase': 'failed',
            'progress': 0,
            'message': f'Validation error: {str(e)}',
            'status': 'failed'
        })
        raise

    # Understand what the user is looking for (email, IP, username, company, etc.)
    # so we can route searches and boost results accordingly.
    try:
        intent = detect_query_intent(query)
    except Exception as intent_error:
        logger.debug(f"[{search_id}] Query intent detection failed (non-critical): {intent_error}")
        intent = {"type": "generic", "value": query}
    
    logger.info(f"Search orchestrator starting: {search_id} | Query: '{query[:50]}...' | Mode: {mode}")
    
    # Track overall search performance
    perf_tracker = track_operation("full_search", {"query": query, "mode": mode, "search_id": search_id})
    perf_tracker.__enter__()
    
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
        
        # Search deep web sources (databases, APIs, specialized sources) - ALWAYS search deep web
        emit_search_progress(search_id, {
            'phase': 'searching',
            'progress': 38,
            'message': 'Querying deep web sources (databases, APIs, GitHub, archives)...',
            'status': 'running'
        })
        try:
            from python_files.advanced_scraper import search_deep_web
            from python_files.config import Config

            # Pick deep‑web sources based on what kind of thing the user is searching for.
            # This makes searches for IPs, domains, emails, usernames, or companies
            # much more targeted and accurate.
            intent_type = intent.get("type", "generic")
            deep_sources = ["github", "archive", "pastebin", "pwnedpasswords", "urlscan", "whois", "dns"]

            # Always prefer TI / infra sources for IPs & domains
            if intent_type in ("ip", "domain"):
                deep_sources = ["whois", "dns", "shodan", "virustotal", "censys", "otx", "urlscan", "github", "archive"]

            # Breach / credential style lookups
            if intent_type in ("email", "username"):
                deep_sources = ["pastebin", "pwnedpasswords", "github", "archive", "otx", "urlscan"]

            # Company / organisation – focus on github, archives, and infra
            if intent_type == "company":
                deep_sources = ["github", "archive", "shodan", "censys", "whois", "dns"]

            # Hash or crypto addresses → threat‑intel heavy
            if intent_type in ("hash", "crypto_btc", "crypto_eth"):
                deep_sources = ["virustotal", "otx", "github", "archive"]

            # Respect available API keys
            if Config.SHODAN_API_KEY and "shodan" not in deep_sources:
                deep_sources.append("shodan")
            if Config.VIRUSTOTAL_API_KEY and "virustotal" not in deep_sources:
                deep_sources.append("virustotal")
            if Config.CENSYS_API_KEY and "censys" not in deep_sources:
                deep_sources.append("censys")
            if Config.OTX_API_key and "otx" not in deep_sources:
                deep_sources.append("otx")

            logger.info(f"[{search_id}] Searching deep web with intent={intent_type}, sources: {deep_sources}")
            deep_web_results = search_deep_web(query, sources=deep_sources)
            
            # Always add deep web results, even if empty (for reporting)
            if deep_web_results:
                all_results.extend(deep_web_results)
                logger.info(f"[{search_id}] Found {len(deep_web_results)} deep web results")
            else:
                logger.info(f"[{search_id}] Deep web search completed with 0 results (still included in report)")
                # Add a placeholder result to indicate deep web was searched
                all_results.append({
                    'title': f'Deep Web Search: {query}',
                    'link': 'deep_web_search',
                    'snippet': 'Deep web sources were queried but no results found',
                    'source': 'deep_web',
                    'type': 'deep_web',
                    'relevance_score': 0.1
                })
        except Exception as e:
            logger.warning(f"[{search_id}] Deep web search error: {e}", exc_info=True)
            # Add error indicator to results
            all_results.append({
                'title': f'Deep Web Search Error',
                'link': 'deep_web_error',
                'snippet': f'Deep web search encountered an error: {str(e)[:100]}',
                'source': 'deep_web',
                'type': 'deep_web',
                'relevance_score': 0.0,
                'error': True
            })
        
        # Normalize and deduplicate results, with relevance scoring
        all_results = normalize_results(all_results, query=query)

        # If the user searched for a specific entity (email, IP, domain, username, company),
        # strongly boost results that contain the exact value in title, snippet, or URL.
        intent_value = intent.get("value") or query
        intent_value_lower = intent_value.lower()
        if intent.get("type") != "generic" and intent_value_lower and all_results:
            boosted_results: List[Dict[str, Any]] = []
            for r in all_results:
                title = (r.get("title") or "").lower()
                snippet = (r.get("snippet") or "").lower()
                link = (r.get("link") or "").lower()
                score = r.get("relevance_score", 0.5) or 0.5

                if (intent_value_lower in title) or (intent_value_lower in snippet) or (intent_value_lower in link):
                    score = min(1.0, score + 0.25)  # strong boost for direct matches

                r["relevance_score"] = score
                boosted_results.append(r)

            # Re‑sort after boosting so the most on‑target hits come first
            boosted_results.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)
            all_results = boosted_results
        
        # Enrich results with social engineering intelligence
        try:
            from python_files.social_engineering import get_social_engineering_intelligence
            se_intel = get_social_engineering_intelligence()
            all_results = se_intel.enrich_search_results(query, all_results)
            logger.info(f"[{search_id}] Enriched results with social engineering intelligence")
        except Exception as e:
            logger.debug(f"[{search_id}] Social engineering enrichment error (non-critical): {e}")
        
        # Enrich results with threat intelligence
        try:
            from python_files.config import Config
            if Config.ENABLE_THREAT_INTEL:
                from python_files.threat_intelligence import get_threat_intel
                threat_intel = get_threat_intel()
                all_results = threat_intel.enrich_results(all_results, query)
                logger.info(f"[{search_id}] Enriched results with threat intelligence")
        except Exception as e:
            logger.debug(f"[{search_id}] Threat intelligence enrichment error (non-critical): {e}")
        
        # ML-powered duplicate detection
        try:
            from python_files.ml_duplicate_detector import get_duplicate_detector
            detector = get_duplicate_detector()
            all_results = detector.detect_duplicates(all_results, similarity_threshold=0.85)
            logger.info(f"[{search_id}] ML duplicate detection: {len(all_results)} unique results")
        except Exception as e:
            logger.debug(f"[{search_id}] ML duplicate detection error (non-critical): {e}")
        
        # Filter out low-relevance results (less aggressive filtering)
        # Only filter if we have many results, and use a lower threshold
        if all_results and len(all_results) > 20:
            # For many results, keep top 70% or minimum 0.2 relevance
            all_results.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)
            threshold_index = int(len(all_results) * 0.3)  # Keep top 70%
            threshold = max(0.2, all_results[threshold_index].get("relevance_score", 0) if threshold_index < len(all_results) else 0.2)
            all_results = [r for r in all_results if r.get("relevance_score", 0) >= threshold]
            logger.info(f"[{search_id}] Filtered to {len(all_results)} relevant results (threshold: {threshold:.2f})")
        elif all_results and len(all_results) > 5:
            # For medium results, only filter very low scores (< 0.15)
            all_results = [r for r in all_results if r.get("relevance_score", 0) >= 0.15]
            logger.info(f"[{search_id}] Filtered to {len(all_results)} relevant results (threshold: 0.15)")
        # For 5 or fewer results, keep all of them
        
        emit_search_progress(search_id, {
            'phase': 'searching',
            'progress': 40,
            'message': f'Found {len(all_results)} total results',
            'status': 'running',
            'results_count': len(all_results),
            'sources': all_results[:50]  # Send initial results with relevance scores
        })
        
        if not all_results:
            logger.warning(f"[{search_id}] No results found for query: {query}")
            emit_search_progress(search_id, {
                'phase': 'searching',
                'progress': 40,
                'message': 'No results from primary search, trying Google fallback...',
                'status': 'running',
                'results_count': 0
            })
            
            # Last resort: Try Google fallback search
            try:
                from python_files.scraper import search_google_fallback
                logger.info(f"[{search_id}] Attempting Google fallback search")
                google_results, google_content = search_google_fallback(query, limit=10)
                if google_results:
                    all_results.extend(google_results)
                    # Normalize Google results too
                    all_results = normalize_results(all_results, query=query)
                    scraped_content.update(google_content)
                    logger.info(f"[{search_id}] Google fallback found {len(google_results)} results")
                    emit_search_progress(search_id, {
                        'phase': 'searching',
                        'progress': 40,
                        'message': f'Google fallback found {len(all_results)} results',
                        'status': 'running',
                        'results_count': len(all_results)
                    })
                else:
                    logger.warning(f"[{search_id}] Google fallback also returned no results")
            except Exception as e:
                logger.error(f"[{search_id}] Google fallback error: {e}", exc_info=True)
        
        # Phase 3: Scraping (40-65%)
        emit_search_progress(search_id, {
            'phase': 'scraping',
            'progress': 45,
            'message': f'Scraping {len(all_results)} discovered sources...',
            'status': 'running'
        })
        logger.info(f"[{search_id}] Phase 3: Scraping sources")
        
        # Initialize scraped_content if not already set (may have been populated by Google fallback)
        if not scraped_content:
            scraped_content = {}
        if not sources:
            sources = []
        
        if all_results:
            # Scrape more results, prioritizing by relevance
            # Sort by relevance if not already sorted
            all_results.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)
            
            # Scrape top relevant results (increased for better coverage and performance)
            max_scrape = min(len(all_results), 50)  # Increased from 30 to 50 for better coverage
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
            'scraped_count': len(scraped_content),
            'sources': sources[:30]  # Send sources with relevance scores for analytics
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
        with track_operation("extract_entities", {"sources_count": len(scraped_content)}):
            entities = extract_entities(scraped_content)
            logger.info(f"[{search_id}] Extracted entities: {len(entities.get('emails', []))} emails, "
                       f"{len(entities.get('domains', []))} domains, "
                       f"{len(entities.get('ips', []))} IPs, "
                       f"{len(entities.get('hashes', []))} hashes")
        
        # ML Pipeline: Document Classification and Organic Relevance Ranking
        processed_documents = []
        try:
            from python_files.ml_document_processor import process_search_results
            from python_files.config import Config
            
            if Config.ENABLE_ML_RELEVANCE:
                emit_search_progress(search_id, {
                    'phase': 'processing',
                    'progress': 75,
                    'message': 'Classifying documents and computing organic relevance...',
                    'status': 'running'
                })
                logger.info(f"[{search_id}] Processing documents through ML pipeline")
                
                # Determine source type for each result
                source_type_map = {}
                for result in sources:
                    url = result.get('link') or result.get('url') or ''
                    if '.onion' in url.lower():
                        source_type_map[url] = 'dark_web'
                    elif any(term in url.lower() for term in ['github', 'archive', 'pastebin']):
                        source_type_map[url] = 'deep_web'
                    else:
                        source_type_map[url] = 'surface_web'
                
                # Process through ML pipeline
                processed_documents = process_search_results(
                    results=sources,
                    scraped_content=scraped_content,
                    query=query,
                    source_type='mixed'  # Will be determined per document
                )
                
                # Update sources with classification and relevance scores
                for i, processed in enumerate(processed_documents):
                    url = processed.document.url
                    # Find corresponding source and update it
                    for source in sources:
                        if (source.get('link') == url or source.get('url') == url):
                            source['classification'] = processed.classification.to_dict()
                            source['organic_relevance'] = processed.relevance.to_dict()
                            source['relevance_score'] = processed.relevance.final_score
                            source['category'] = processed.classification.category.value
                            source['category_confidence'] = processed.classification.confidence
                            break
                
                # Re-sort sources by organic relevance
                sources.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
                
                logger.info(f"[{search_id}] ML pipeline processed {len(processed_documents)} documents")
                logger.info(f"[{search_id}] Document categories: " + 
                           ", ".join([f"{d.classification.category.value}: {d.classification.confidence:.2f}" 
                                     for d in processed_documents[:10]]))
        except Exception as e:
            logger.warning(f"[{search_id}] ML pipeline error (non-critical): {e}", exc_info=True)
            # Continue without ML processing
        
        # Advanced entity relationship analysis
        try:
            from python_files.entity_relationships import build_entity_graph, analyze_entity_patterns, find_entity_clusters
            entity_graph = build_entity_graph(entities, sources)
            entity_patterns = analyze_entity_patterns(entities)
            entity_clusters = find_entity_clusters(entities, sources)
            
            # Add to entities dict
            entities["relationships"] = entity_graph
            entities["patterns"] = entity_patterns
            entities["clusters"] = entity_clusters
            
            logger.info(f"[{search_id}] Found {len(entity_clusters)} entity clusters and {len(entity_graph.get('email_to_domain', []))} relationships")
        except Exception as e:
            logger.warning(f"[{search_id}] Entity relationship analysis failed: {e}")
            entities["relationships"] = {}
            entities["patterns"] = {}
            entities["clusters"] = []
        
        # Aggregate statistics
        statistics = aggregate_statistics(sources, scraped_content, entities)
        
        # Build confidence scores
        confidence = build_confidence_scores(entities, statistics)
        
        emit_search_progress(search_id, {
            'phase': 'processing',
            'progress': 80,
            'message': 'Data processing complete',
            'status': 'running',
            'entities_count': sum(len(v) if isinstance(v, list) else 0 for v in entities.values()),
            'sources': sources[:30]  # Send processed sources with relevance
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
        ai_report = None
        
        # Prepare metadata if available
        metadata = getattr(run_search, '_metadata', None) if hasattr(run_search, '_metadata') else None
        
        try:
            ai_report = generate_structured_report(
                query=query,
                sources=sources,
                scraped_content=scraped_content,
                entities=entities,
                statistics=statistics,
                confidence=confidence,
                provider=provider_mode,
                metadata=metadata
            )
            logger.info(f"[{search_id}] AI report generated successfully")
        except Exception as e:
            error_msg = str(e)[:200]
            logger.error(f"[{search_id}] AI report generation error: {error_msg}", exc_info=True)
            
            # Update progress to show we're using fallback
            emit_search_progress(search_id, {
                'phase': 'ai_analysis',
                'progress': 90,
                'message': 'AI processing unavailable, generating advanced report from raw data...',
                'status': 'running'
            })
            logger.info(f"[{search_id}] Falling back to advanced structured report from raw data")
            
            # Always create a report from raw data - never fail completely
            from python_files.ai_provider import _fallback_structured_report
            try:
                ai_report = _fallback_structured_report(
                    query, entities, statistics, confidence, sources,
                    scraped_content=scraped_content,
                    metadata=metadata if 'metadata' in locals() else None
                )
                logger.info(f"[{search_id}] Fallback report created successfully")
            except Exception as fallback_error:
                logger.error(f"[{search_id}] Fallback report creation error: {fallback_error}", exc_info=True)
                # Last resort: minimal report structure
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
        
        # Ensure we always have a report
        if not ai_report:
            logger.warning(f"[{search_id}] No AI report generated, creating minimal report")
            from python_files.ai_provider import _fallback_structured_report
            ai_report = _fallback_structured_report(query, entities, statistics, confidence, sources, scraped_content)
        
        # If still no report and no results, create a minimal report with Google fallback
        if not ai_report and not all_results:
            logger.warning(f"[{search_id}] No results and AI failed, attempting final Google search")
            try:
                from python_files.scraper import search_google_fallback
                google_results, google_content = search_google_fallback(query, limit=5)
                if google_results:
                    # Re-process with Google results
                    all_results = google_results
                    scraped_content = google_content
                    sources = google_results
                    
                    # Re-extract entities from Google content
                    entities = extract_entities(scraped_content)
                    statistics = aggregate_statistics(sources, scraped_content, entities)
                    confidence = build_confidence_scores(entities, statistics)
                    
                    # Try to generate report again with Google data
                    try:
                        ai_report = generate_structured_report(
                            query=query,
                            sources=sources,
                            scraped_content=scraped_content,
                            entities=entities,
                            statistics=statistics,
                            confidence=confidence,
                            provider='local'  # Try local first to avoid quota issues
                        )
                    except Exception as ai_error:
                        logger.warning(f"[{search_id}] AI report generation failed, using fallback: {ai_error}")
                        from python_files.ai_provider import _fallback_structured_report
                        ai_report = _fallback_structured_report(
                    query, entities, statistics, confidence, sources,
                    scraped_content=scraped_content,
                    metadata=metadata if 'metadata' in locals() else None
                )
                else:
                    # Last resort: create a minimal report with query info
                    ai_report = {
                        'executive_summary': (
                            f"Search for '{query}' was executed but no results were found from any search engine. "
                            "This may indicate that the search term is not present in indexed sources, "
                            "or the search engines may have rate-limited or blocked the request. "
                            "Please try different search terms or check back later."
                        ),
                        'methodology': {
                            'overview': 'Multiple search engines were queried including fallback methods',
                            'dark_web_sources': '0 sources',
                            'surface_web_sources': '0 sources',
                            'timeframe': 'Current search session',
                            'limitations': ['No results found from any search engine', 'All fallback methods exhausted']
                        },
                        'dark_web_findings': [],
                        'surface_web_findings': [{
                            'title': 'No Results Found',
                            'summary': f"Search for '{query}' did not return any results.",
                            'evidence_snippet': 'No sources were discovered during the search process.',
                            'source_ref': 'DONNA AI Search System',
                            'confidence': 'low'
                        }],
                        'extracted_data': {'emails': [], 'domains': [], 'ips': [], 'hashes': [], 'other': []},
                        'pattern_analysis': {
                            'timeline': 'No temporal data available',
                            'source_map': 'No sources discovered',
                            'entity_graph': 'No entities extracted'
                        },
                        'low_confidence_signals': ['No results found from any search method'],
                        'source_index': [],
                        'recommendations': [
                            'Try different search terms or keywords',
                            'Check if the search term is spelled correctly',
                            'Consider using more general or specific terms'
                        ]
                    }
            except Exception as e:
                logger.error(f"[{search_id}] Final Google fallback error: {e}", exc_info=True)
                # Create absolute minimal report
                ai_report = {
                    'executive_summary': f"Search for '{query}' completed but encountered errors. Please try again.",
                    'methodology': {'overview': 'Search attempted with multiple methods'},
                    'dark_web_findings': [],
                    'surface_web_findings': [],
                    'extracted_data': {'emails': [], 'domains': [], 'ips': [], 'hashes': [], 'other': []},
                    'pattern_analysis': {'timeline': '', 'source_map': '', 'entity_graph': ''},
                    'low_confidence_signals': [],
                    'source_index': [],
                    'recommendations': ['Please try the search again']
                }
        
        # Final validation: ensure ai_report exists and is valid
        if not ai_report:
            logger.error(f"[{search_id}] CRITICAL: No AI report generated, creating emergency fallback")
            from python_files.ai_provider import _fallback_structured_report
            ai_report = _fallback_structured_report(query, entities, statistics, confidence, sources, scraped_content)
        
        # Ensure ai_report has required fields
        if not isinstance(ai_report, dict):
            logger.error(f"[{search_id}] CRITICAL: AI report is not a dict, creating fallback")
            from python_files.ai_provider import _fallback_structured_report
            ai_report = _fallback_structured_report(query, entities, statistics, confidence, sources, scraped_content)
        
        # Ensure required fields exist
        if 'executive_summary' not in ai_report:
            ai_report['executive_summary'] = f'Intelligence analysis for query "{query}" completed. Found {statistics.get("results_total", 0)} results.'
        if 'surface_web_findings' not in ai_report:
            ai_report['surface_web_findings'] = []
        if 'dark_web_findings' not in ai_report:
            ai_report['dark_web_findings'] = []
        
        emit_search_progress(search_id, {
            'phase': 'ai_analysis',
            'progress': 95,
            'message': 'Report generation complete',
            'status': 'running'
        })
        
        # Build final result structure
        try:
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
                'recommendations': _extract_recommendations(ai_report, entities, statistics),
                # Expose detected query intent to the frontend for richer UI
                'query_intent': intent,
            }

            # Build an "Occurrences for this identifier" view when user searched for a concrete identifier
            try:
                if intent.get('type') != 'generic':
                    identifier = intent.get('value') or query
                    identifier_lower = (identifier or '').lower()
                    if identifier_lower and sources:
                        by_source: Dict[str, Dict[str, Any]] = {}

                        # Human‑friendly names for sources where identifiers often appear
                        friendly_names = {
                            'pastebin': 'Pastebin',
                            'github': 'GitHub',
                            'archive.org': 'Archive.org',
                            'archive': 'Archive.org',
                            'pwnedpasswords': 'Pwned Passwords',
                            'urlscan': 'URLScan.io',
                            'whois': 'WHOIS',
                            'dns': 'DNS Records',
                            'shodan': 'Shodan',
                            'virustotal': 'VirusTotal',
                            'censys': 'Censys',
                            'otx': 'OTX AlienVault',
                            'deep_web': 'Deep Web',
                            'dark_web': 'Dark Web',
                            'clearnet': 'Surface Web',
                        }

                        total_matches = 0
                        for s in sources:
                            title = (s.get('title') or '').lower()
                            snippet = (s.get('snippet') or '').lower()
                            link = (s.get('link') or s.get('url') or '').lower()

                            if not identifier_lower or (
                                identifier_lower not in title
                                and identifier_lower not in snippet
                                and identifier_lower not in link
                            ):
                                continue

                            # Derive a compact source key
                            raw_source = (s.get('source') or s.get('source_engine') or s.get('type') or 'unknown').lower()
                            source_key = raw_source.split(':', 1)[0]

                            # Try to normalize some common domains
                            if 'pastebin' in source_key:
                                source_key = 'pastebin'
                            elif 'github' in source_key:
                                source_key = 'github'
                            elif 'archive' in source_key:
                                source_key = 'archive.org'
                            elif 'urlscan' in source_key:
                                source_key = 'urlscan'

                            group = by_source.setdefault(
                                source_key,
                                {
                                    'source': source_key,
                                    'display_name': friendly_names.get(source_key, source_key.capitalize() or 'Unknown'),
                                    'count': 0,
                                    'example_urls': [],
                                },
                            )

                            group['count'] += 1
                            total_matches += 1
                            url_for_example = s.get('link') or s.get('url') or ''
                            if url_for_example and len(group['example_urls']) < 5:
                                group['example_urls'].append(url_for_example)

                        if total_matches > 0:
                            # Sort groups by count descending
                            grouped_list = sorted(
                                by_source.values(),
                                key=lambda g: g.get('count', 0),
                                reverse=True,
                            )
                            result['identifier_occurrences'] = {
                                'identifier': identifier,
                                'type': intent.get('type'),
                                'total_matches': total_matches,
                                'by_source': grouped_list,
                            }
                            logger.info(
                                f"[{search_id}] Identifier occurrences built for '{identifier}' "
                                f"with {total_matches} matches across {len(grouped_list)} sources"
                            )
            except Exception as occ_error:
                logger.debug(f"[{search_id}] Identifier occurrence analysis failed (non-critical): {occ_error}")

            logger.info(f"[{search_id}] Final result structure created with {len(result.get('sources', []))} sources")
        except Exception as e:
            logger.error(f"[{search_id}] Error building final result structure: {e}", exc_info=True)
            # Create minimal result structure
            result = {
                'query': query,
                'mode': mode,
                'search_id': search_id,
                'statistics': statistics,
                'entities': entities,
                'confidence': confidence,
                'sources': sources[:100],
                'scraped_content_count': len(scraped_content),
                'ai_report': ai_report,
                'report': ai_report,
                'summary': ai_report.get('executive_summary', f'Report for query: "{query}"'),
                'findings': [],
                'timeline': [{'date': 'Current', 'event': 'Search completed'}],
                'recommendations': []
            }
        
        # Add performance metrics to result
        try:
            perf_stats = get_performance_monitor().get_stats()
            result['performance_metrics'] = perf_stats
            logger.info(f"[{search_id}] Performance metrics collected: {list(perf_stats.keys())}")
        except Exception as e:
            logger.warning(f"[{search_id}] Could not collect performance metrics: {e}")
        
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
        error_msg = str(e)[:500]  # Limit error message length
        logger.error(f"[{search_id}] Search orchestration failed: {e}", exc_info=True)
        
        # Emit failure status
        try:
            emit_search_progress(search_id, {
                'phase': 'failed',
                'progress': 0,
                'message': f'Search failed: {error_msg}',
                'status': 'failed',
                'error': error_msg
            })
        except Exception as emit_error:
            logger.debug(f"[{search_id}] Failed to emit error status (non-critical): {emit_error}")
        
        # Update search record with error
        try:
            from python_files.models import get_search, save_search
            from datetime import datetime
            record = get_search(search_id)
            if record:
                record.status = 'failed'
                record.error = error_msg
                record.completed_at = datetime.utcnow()
                save_search(record)
        except Exception as save_error:
            logger.error(f"[{search_id}] Failed to save error status: {save_error}")
        
        # Finish performance tracking on error
        try:
            perf_tracker.__exit__(type(e), e, None)
        except Exception as perf_error:
            logger.debug(f"[{search_id}] Performance tracker cleanup error (non-critical): {perf_error}")
        
        # Re-raise with limited message
        raise RuntimeError(error_msg) from e
    finally:
        # Finish performance tracking
        try:
            perf_tracker.__exit__(None, None, None)
        except Exception as perf_error:
            logger.debug(f"[{search_id}] Performance tracker cleanup error (non-critical): {perf_error}")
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