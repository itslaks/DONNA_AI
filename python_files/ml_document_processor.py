"""
ml_document_processor.py
Document processor that converts search results to DocumentSchema
and processes them through the ML pipeline.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

from python_files.ml_schemas import (
    DocumentSchema,
    ProcessedDocument,
    DocumentCategory,
)
from python_files.ml_document_classifier import classify_document
from python_files.ml_organic_relevance import compute_organic_relevance


def extract_domain(url: str) -> Optional[str]:
    """Extract domain from URL."""
    try:
        parsed = urlparse(url)
        domain = parsed.netloc
        if domain.startswith('www.'):
            domain = domain[4:]
        return domain if domain else None
    except Exception:
        return None


def convert_to_document_schema(
    result: Dict[str, Any],
    scraped_content: Optional[str] = None,
    source_type: str = "unknown"
) -> DocumentSchema:
    """
    Convert a search result to DocumentSchema.
    
    Args:
        result: Search result dictionary (from search engines)
        scraped_content: Full scraped content (if available)
        source_type: Type of source ('dark_web', 'surface_web', 'deep_web')
        
    Returns:
        DocumentSchema
    """
    url = result.get('link') or result.get('url') or ''
    title = result.get('title') or ''
    snippet = result.get('snippet') or result.get('description') or ''
    
    # Use scraped content if available, otherwise use snippet
    content = scraped_content or snippet
    
    # Extract domain
    domain = extract_domain(url)
    
    # Extract entities if available
    entities = result.get('entities', {})
    if not entities:
        entities = {}
    
    # Count words
    word_count = len(content.split()) if content else 0
    
    # Determine source type if not provided
    if source_type == "unknown":
        if '.onion' in url.lower():
            source_type = 'dark_web'
        elif any(engine in url.lower() for engine in ['github', 'archive', 'pastebin']):
            source_type = 'deep_web'
        else:
            source_type = 'surface_web'
    
    return DocumentSchema(
        url=url,
        title=title,
        content=content,
        source_type=source_type,
        scraped_at=datetime.utcnow(),
        snippet=snippet,
        domain=domain,
        source_engine=result.get('source', 'unknown'),
        entities=entities,
        word_count=word_count,
        language=None,  # Could add language detection later
    )


def process_document(
    document: DocumentSchema,
    query: str
) -> ProcessedDocument:
    """
    Process a document through the ML pipeline.
    
    This includes:
    1. Classification (news, blog, forum, marketplace, irrelevant)
    2. Organic relevance ranking
    
    Args:
        document: Document to process
        query: Search query
        
    Returns:
        ProcessedDocument with classification and relevance scores
    """
    # Classify document
    classification = classify_document(document)
    
    # Compute organic relevance
    relevance = compute_organic_relevance(document, query)
    
    return ProcessedDocument(
        document=document,
        classification=classification,
        relevance=relevance,
    )


def process_search_results(
    results: List[Dict[str, Any]],
    scraped_content: Dict[str, str],
    query: str,
    source_type: str = "unknown"
) -> List[ProcessedDocument]:
    """
    Process a batch of search results through the ML pipeline.
    
    Args:
        results: List of search result dictionaries
        scraped_content: Dictionary mapping URLs to scraped content
        query: Search query
        source_type: Type of source
        
    Returns:
        List of ProcessedDocument sorted by relevance
    """
    processed_docs = []
    
    for result in results:
        url = result.get('link') or result.get('url') or ''
        content = scraped_content.get(url, None)
        
        # Convert to DocumentSchema
        document = convert_to_document_schema(result, content, source_type)
        
        # Process through ML pipeline
        processed = process_document(document, query)
        
        processed_docs.append(processed)
    
    # Sort by relevance score (descending)
    processed_docs.sort(key=lambda x: x.relevance.final_score, reverse=True)
    
    # Update ranking positions
    updated_docs = []
    for i, processed in enumerate(processed_docs):
        # Create new relevance score with updated position
        from python_files.ml_schemas import OrganicRelevanceScore
        new_relevance = OrganicRelevanceScore(
            final_score=processed.relevance.final_score,
            features=processed.relevance.features,
            ranking_position=i + 1
        )
        updated_docs.append(ProcessedDocument(
            document=processed.document,
            classification=processed.classification,
            relevance=new_relevance,
        ))
    processed_docs = updated_docs
    
    return processed_docs


def filter_by_category(
    processed_docs: List[ProcessedDocument],
    categories: List[DocumentCategory],
    exclude_irrelevant: bool = True
) -> List[ProcessedDocument]:
    """
    Filter processed documents by category.
    
    Args:
        processed_docs: List of processed documents
        categories: Categories to include
        exclude_irrelevant: Whether to exclude irrelevant documents
        
    Returns:
        Filtered list of processed documents
    """
    filtered = []
    
    for doc in processed_docs:
        category = doc.classification.category
        
        if exclude_irrelevant and category == DocumentCategory.IRRELEVANT:
            continue
        
        if category in categories:
            filtered.append(doc)
    
    return filtered

