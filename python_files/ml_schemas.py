"""
ml_schemas.py
Frozen data schemas for ML components in Donna AI.

These schemas define the structure for documents, classifications, and rankings.
They are frozen to ensure consistency across the ML pipeline.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum


class DocumentCategory(str, Enum):
    """Document classification categories."""
    NEWS = "news"
    BLOG = "blog"
    FORUM = "forum"
    MARKETPLACE = "marketplace"
    IRRELEVANT = "irrelevant"


@dataclass(frozen=True)
class DocumentSchema:
    """
    Frozen schema for a document in the Donna AI pipeline.
    
    This schema represents a normalized document after scraping.
    All fields are required to ensure data consistency.
    """
    # Core identifiers
    url: str
    title: str
    content: str  # Full scraped content
    
    # Metadata
    source_type: str  # 'dark_web', 'surface_web', 'deep_web'
    scraped_at: datetime
    snippet: Optional[str] = None  # Original snippet from search results
    
    # Source information
    domain: Optional[str] = None
    source_engine: Optional[str] = None  # Which search engine found it
    
    # Extracted features (populated during processing)
    entities: Dict[str, List[str]] = field(default_factory=dict)
    word_count: int = 0
    language: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'url': self.url,
            'title': self.title,
            'content': self.content,
            'source_type': self.source_type,
            'scraped_at': self.scraped_at.isoformat(),
            'snippet': self.snippet,
            'domain': self.domain,
            'source_engine': self.source_engine,
            'entities': self.entities,
            'word_count': self.word_count,
            'language': self.language,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DocumentSchema':
        """Create from dictionary."""
        data = data.copy()
        if isinstance(data.get('scraped_at'), str):
            data['scraped_at'] = datetime.fromisoformat(data['scraped_at'])
        return cls(**data)


@dataclass(frozen=True)
class ClassificationResult:
    """
    Frozen schema for document classification result.
    
    Contains the predicted category and confidence scores for all categories.
    """
    category: DocumentCategory
    confidence: float  # Confidence for the predicted category (0.0 to 1.0)
    all_scores: Dict[DocumentCategory, float]  # Scores for all categories
    model_version: str  # Version of the classifier used
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'category': self.category.value,
            'confidence': self.confidence,
            'all_scores': {k.value: v for k, v in self.all_scores.items()},
            'model_version': self.model_version,
        }


@dataclass(frozen=True)
class RelevanceFeatures:
    """
    Frozen schema for relevance ranking features.
    
    These features are computed from the document and query to determine
    organic relevance ranking.
    """
    # Semantic similarity (0.0 to 1.0)
    semantic_similarity: float
    
    # Freshness (0.0 to 1.0, where 1.0 is most recent)
    freshness_score: float
    
    # Source trust (0.0 to 1.0)
    source_trust_score: float
    
    # Signal density (0.0 to 1.0)
    # Measures how much relevant information is packed into the document
    signal_density: float
    
    # Additional features
    entity_match_count: int  # Number of query-related entities found
    title_match_score: float  # How well query matches title
    content_length_score: float  # Normalized content length (0.0 to 1.0)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'semantic_similarity': self.semantic_similarity,
            'freshness_score': self.freshness_score,
            'source_trust_score': self.source_trust_score,
            'signal_density': self.signal_density,
            'entity_match_count': self.entity_match_count,
            'title_match_score': self.title_match_score,
            'content_length_score': self.content_length_score,
        }


@dataclass(frozen=True)
class OrganicRelevanceScore:
    """
    Frozen schema for organic relevance ranking result.
    
    Combines all relevance features into a final ranking score.
    """
    final_score: float  # Combined organic relevance score (0.0 to 1.0)
    features: RelevanceFeatures
    ranking_position: Optional[int] = None  # Position in ranked list
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'final_score': self.final_score,
            'features': self.features.to_dict(),
            'ranking_position': self.ranking_position,
        }


@dataclass(frozen=True)
class LabeledDocument:
    """
    Frozen schema for labeled training data.
    
    Used for collecting and storing labeled examples for classifier training.
    """
    document: DocumentSchema
    true_category: DocumentCategory
    labeled_by: Optional[str] = None  # User ID or 'system'
    labeled_at: Optional[datetime] = None
    notes: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'document': self.document.to_dict(),
            'true_category': self.true_category.value,
            'labeled_by': self.labeled_by,
            'labeled_at': self.labeled_at.isoformat() if self.labeled_at else None,
            'notes': self.notes,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'LabeledDocument':
        """Create from dictionary."""
        data = data.copy()
        data['document'] = DocumentSchema.from_dict(data['document'])
        data['true_category'] = DocumentCategory(data['true_category'])
        if data.get('labeled_at'):
            data['labeled_at'] = datetime.fromisoformat(data['labeled_at'])
        return cls(**data)


@dataclass(frozen=True)
class ProcessedDocument:
    """
    Frozen schema for a fully processed document.
    
    Combines document, classification, and relevance ranking.
    This is the final output of the ML pipeline.
    """
    document: DocumentSchema
    classification: ClassificationResult
    relevance: OrganicRelevanceScore
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'document': self.document.to_dict(),
            'classification': self.classification.to_dict(),
            'relevance': self.relevance.to_dict(),
        }

