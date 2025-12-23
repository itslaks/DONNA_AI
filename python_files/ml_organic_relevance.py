"""
ml_organic_relevance.py
Organic relevance ranking for Donna AI.

Computes relevance scores using:
- Semantic similarity (query-document similarity)
- Freshness (how recent the document is)
- Source trust (reliability of the source)
- Signal density (information density in the document)
"""

from __future__ import annotations

import os
import pickle
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
import numpy as np

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("[ORGANIC_RELEVANCE] scikit-learn not available. Using fallback ranking.")

from python_files.ml_schemas import (
    DocumentSchema,
    RelevanceFeatures,
    OrganicRelevanceScore,
)


class SourceTrustRegistry:
    """
    Registry for source trust scores.
    
    Maintains trust scores for domains based on historical performance
    and manual annotations.
    """
    
    def __init__(self, registry_path: Optional[str] = None):
        self.registry_path = registry_path or "models/source_trust_registry.pkl"
        self.trust_scores: Dict[str, float] = {}  # domain -> trust score (0.0 to 1.0)
        self._load_registry()
    
    def _load_registry(self):
        """Load trust registry from disk."""
        try:
            if os.path.exists(self.registry_path):
                with open(self.registry_path, 'rb') as f:
                    data = pickle.load(f)
                    self.trust_scores = data.get('trust_scores', {})
        except Exception as e:
            print(f"[SOURCE_TRUST] Error loading registry: {e}")
    
    def _save_registry(self):
        """Save trust registry to disk."""
        try:
            os.makedirs(os.path.dirname(self.registry_path), exist_ok=True)
            with open(self.registry_path, 'wb') as f:
                pickle.dump({'trust_scores': self.trust_scores}, f)
        except Exception as e:
            print(f"[SOURCE_TRUST] Error saving registry: {e}")
    
    def get_trust_score(self, domain: Optional[str]) -> float:
        """
        Get trust score for a domain.
        
        Args:
            domain: Domain name (e.g., 'example.com')
            
        Returns:
            Trust score between 0.0 and 1.0
        """
        if not domain:
            return 0.5  # Default for unknown domains
        
        # Check registry
        if domain in self.trust_scores:
            return self.trust_scores[domain]
        
        # Heuristic-based trust scoring
        domain_lower = domain.lower()
        
        # High trust: known news sources, academic domains
        high_trust_domains = [
            'reuters.com', 'bbc.com', 'nytimes.com', 'washingtonpost.com',
            'edu', '.gov', 'wikipedia.org', 'github.com'
        ]
        if any(trust_domain in domain_lower for trust_domain in high_trust_domains):
            return 0.9
        
        # Medium trust: common TLDs, established domains
        if domain_lower.endswith('.com') or domain_lower.endswith('.org'):
            return 0.6
        
        # Lower trust: .onion domains (dark web)
        if '.onion' in domain_lower:
            return 0.4
        
        # Very low trust: suspicious patterns
        suspicious_patterns = ['bit.ly', 'tinyurl', 't.co']
        if any(pattern in domain_lower for pattern in suspicious_patterns):
            return 0.3
        
        # Default
        return 0.5
    
    def update_trust_score(self, domain: str, score: float, save: bool = True):
        """
        Update trust score for a domain.
        
        Args:
            domain: Domain name
            score: Trust score (0.0 to 1.0)
            save: Whether to save to disk
        """
        self.trust_scores[domain] = max(0.0, min(1.0, score))
        if save:
            self._save_registry()


class OrganicRelevanceRanker:
    """
    Computes organic relevance scores using multiple features.
    
    Features:
    1. Semantic similarity: How well the document matches the query semantically
    2. Freshness: How recent the document is
    3. Source trust: Reliability of the source domain
    4. Signal density: Information density in the document
    """
    
    def __init__(self, model_path: Optional[str] = None):
        self.model_path = model_path or "models/relevance_vectorizer.pkl"
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.source_trust = SourceTrustRegistry()
        self._load_vectorizer()
    
    def _load_vectorizer(self):
        """Load or initialize TF-IDF vectorizer for semantic similarity."""
        if not SKLEARN_AVAILABLE:
            return
        
        try:
            if os.path.exists(self.model_path):
                with open(self.model_path, 'rb') as f:
                    data = pickle.load(f)
                    self.vectorizer = data.get('vectorizer')
        except Exception as e:
            print(f"[ORGANIC_RELEVANCE] Error loading vectorizer: {e}")
        
        if self.vectorizer is None:
            # Initialize new vectorizer
            self.vectorizer = TfidfVectorizer(
                max_features=5000,
                ngram_range=(1, 2),
                stop_words='english',
                min_df=1,
                max_df=0.95
            )
    
    def _save_vectorizer(self):
        """Save vectorizer to disk."""
        if not SKLEARN_AVAILABLE or not self.vectorizer:
            return
        
        try:
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            with open(self.model_path, 'wb') as f:
                pickle.dump({'vectorizer': self.vectorizer}, f)
        except Exception as e:
            print(f"[ORGANIC_RELEVANCE] Error saving vectorizer: {e}")
    
    def compute_semantic_similarity(self, document: DocumentSchema, query: str) -> float:
        """
        Compute semantic similarity between query and document.
        
        Args:
            document: Document to score
            query: Search query
            
        Returns:
            Similarity score between 0.0 and 1.0
        """
        if not SKLEARN_AVAILABLE:
            # Fallback: simple keyword matching
            query_lower = query.lower()
            text = f"{document.title} {document.content[:1000]}".lower()
            query_words = set(query_lower.split())
            text_words = set(text.split())
            if not query_words:
                return 0.0
            overlap = len(query_words & text_words) / len(query_words)
            return min(1.0, overlap * 1.5)  # Boost for full matches
        
        try:
            # Prepare text
            doc_text = f"{document.title} {document.content[:2000]}"
            
            # Fit vectorizer if needed (on first use)
            if not hasattr(self.vectorizer, 'vocabulary_') or len(self.vectorizer.vocabulary_) == 0:
                # Fit on query and document
                self.vectorizer.fit([query, doc_text])
            
            # Vectorize
            query_vec = self.vectorizer.transform([query.lower()])
            doc_vec = self.vectorizer.transform([doc_text.lower()])
            
            # Compute cosine similarity
            similarity = cosine_similarity(query_vec, doc_vec)[0][0]
            
            # Normalize to 0-1 range
            return max(0.0, min(1.0, float(similarity)))
            
        except Exception as e:
            print(f"[ORGANIC_RELEVANCE] Semantic similarity error: {e}")
            return 0.5
    
    def compute_freshness_score(self, document: DocumentSchema) -> float:
        """
        Compute freshness score based on document age.
        
        Args:
            document: Document to score
            
        Returns:
            Freshness score between 0.0 and 1.0 (1.0 = most recent)
        """
        try:
            scraped_at = document.scraped_at
            now = datetime.utcnow()
            age_days = (now - scraped_at).total_seconds() / 86400.0
            
            # Exponential decay: very recent = 1.0, older = lower score
            # Half-life of 30 days
            half_life_days = 30.0
            freshness = np.exp(-age_days / half_life_days)
            
            return float(max(0.0, min(1.0, freshness)))
            
        except Exception as e:
            print(f"[ORGANIC_RELEVANCE] Freshness calculation error: {e}")
            return 0.5  # Default if date unavailable
    
    def compute_signal_density(self, document: DocumentSchema, query: str) -> float:
        """
        Compute signal density: how much relevant information is in the document.
        
        Args:
            document: Document to score
            query: Search query
            
        Returns:
            Signal density score between 0.0 and 1.0
        """
        try:
            query_lower = query.lower()
            content_lower = document.content.lower()
            title_lower = document.title.lower() if document.title else ""
            
            # Count query term occurrences
            query_terms = [t for t in query_lower.split() if len(t) > 2]
            if not query_terms:
                return 0.5
            
            # Term frequency in content
            term_counts = sum(content_lower.count(term) for term in query_terms)
            
            # Entity count (more entities = more signal)
            entity_count = sum(len(v) if isinstance(v, list) else 0 for v in document.entities.values())
            
            # Content length (normalized)
            content_length = len(document.content)
            length_score = min(1.0, content_length / 2000.0)  # Optimal around 2000 chars
            
            # Title match bonus
            title_matches = sum(1 for term in query_terms if term in title_lower)
            title_score = min(1.0, title_matches / len(query_terms))
            
            # Combine signals
            term_density = min(1.0, term_counts / (len(query_terms) * 10))  # Normalize
            entity_density = min(1.0, entity_count / 20.0)  # Normalize
            
            # Weighted combination
            signal_density = (
                0.3 * term_density +
                0.2 * entity_density +
                0.3 * length_score +
                0.2 * title_score
            )
            
            return float(max(0.0, min(1.0, signal_density)))
            
        except Exception as e:
            print(f"[ORGANIC_RELEVANCE] Signal density calculation error: {e}")
            return 0.5
    
    def compute_relevance_features(
        self,
        document: DocumentSchema,
        query: str
    ) -> RelevanceFeatures:
        """
        Compute all relevance features for a document.
        
        Args:
            document: Document to score
            query: Search query
            
        Returns:
            RelevanceFeatures with all computed features
        """
        semantic_sim = self.compute_semantic_similarity(document, query)
        freshness = self.compute_freshness_score(document)
        source_trust = self.source_trust.get_trust_score(document.domain)
        signal_density = self.compute_signal_density(document, query)
        
        # Additional features
        query_lower = query.lower()
        title_lower = document.title.lower() if document.title else ""
        
        # Entity match count
        query_terms = set(query_lower.split())
        entity_match_count = 0
        for entity_list in document.entities.values():
            if isinstance(entity_list, list):
                for entity in entity_list:
                    entity_lower = str(entity).lower()
                    if any(term in entity_lower for term in query_terms if len(term) > 2):
                        entity_match_count += 1
        
        # Title match score
        title_matches = sum(1 for term in query_lower.split() if len(term) > 2 and term in title_lower)
        title_match_score = min(1.0, title_matches / max(1, len(query_lower.split())))
        
        # Content length score (normalized)
        content_length = len(document.content)
        content_length_score = min(1.0, content_length / 2000.0)
        
        return RelevanceFeatures(
            semantic_similarity=semantic_sim,
            freshness_score=freshness,
            source_trust_score=source_trust,
            signal_density=signal_density,
            entity_match_count=entity_match_count,
            title_match_score=title_match_score,
            content_length_score=content_length_score,
        )
    
    def compute_organic_relevance(
        self,
        document: DocumentSchema,
        query: str
    ) -> OrganicRelevanceScore:
        """
        Compute final organic relevance score.
        
        Args:
            document: Document to score
            query: Search query
            
        Returns:
            OrganicRelevanceScore with final score and features
        """
        features = self.compute_relevance_features(document, query)
        
        # Weighted combination of features
        # These weights can be tuned based on performance
        final_score = (
            0.40 * features.semantic_similarity +  # Most important: semantic match
            0.20 * features.freshness_score +      # Recent content is more relevant
            0.15 * features.source_trust_score +   # Trusted sources are better
            0.15 * features.signal_density +       # Information density matters
            0.05 * min(1.0, features.entity_match_count / 5.0) +  # Entity matches
            0.03 * features.title_match_score +    # Title matches
            0.02 * features.content_length_score   # Content length
        )
        
        # Normalize to 0-1 range
        final_score = max(0.0, min(1.0, final_score))
        
        return OrganicRelevanceScore(
            final_score=final_score,
            features=features,
            ranking_position=None  # Set during ranking
        )
    
    def rank_documents(
        self,
        documents: List[DocumentSchema],
        query: str
    ) -> List[OrganicRelevanceScore]:
        """
        Rank documents by organic relevance.
        
        Args:
            documents: List of documents to rank
            query: Search query
            
        Returns:
            List of OrganicRelevanceScore sorted by final_score (descending)
        """
        scores = []
        
        for document in documents:
            score = self.compute_organic_relevance(document, query)
            scores.append(score)
        
        # Sort by final score (descending)
        scores.sort(key=lambda x: x.final_score, reverse=True)
        
        # Set ranking positions
        for i, score in enumerate(scores):
            # Create new score with position
            scores[i] = OrganicRelevanceScore(
                final_score=score.final_score,
                features=score.features,
                ranking_position=i + 1
            )
        
        return scores


# Global instance
_ranker_instance: Optional[OrganicRelevanceRanker] = None


def get_organic_relevance_ranker(model_path: Optional[str] = None) -> OrganicRelevanceRanker:
    """Get or create global organic relevance ranker instance."""
    global _ranker_instance
    if _ranker_instance is None:
        _ranker_instance = OrganicRelevanceRanker(model_path)
    return _ranker_instance


def compute_organic_relevance(
    document: DocumentSchema,
    query: str
) -> OrganicRelevanceScore:
    """
    Compute organic relevance score for a document.
    
    Args:
        document: Document to score
        query: Search query
        
    Returns:
        OrganicRelevanceScore
    """
    from python_files.config import Config
    
    ranker = get_organic_relevance_ranker(Config.ML_MODEL_PATH.replace('relevance_model.pkl', 'relevance_vectorizer.pkl'))
    return ranker.compute_organic_relevance(document, query)

