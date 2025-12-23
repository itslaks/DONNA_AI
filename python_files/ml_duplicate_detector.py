"""
ml_duplicate_detector.py
Machine learning-powered duplicate detection to eliminate redundant findings.
Uses semantic similarity and content hashing.
"""

import logging
import hashlib
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re

logger = logging.getLogger(__name__)


class DuplicateDetector:
    """Detect and eliminate duplicate search results."""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=1,
            max_df=0.95
        )
        self.content_hashes = {}  # Store content hashes for exact duplicates
    
    def detect_duplicates(self, results: List[Dict[str, Any]], similarity_threshold: float = 0.85) -> List[Dict[str, Any]]:
        """
        Detect and remove duplicate results.
        
        Args:
            results: List of search results
            similarity_threshold: Similarity threshold (0-1) for considering duplicates
            
        Returns:
            List of unique results
        """
        if not results:
            return []
        
        try:
            # Step 1: Remove exact duplicates by content hash
            unique_results = self._remove_exact_duplicates(results)
            
            # Step 2: Remove semantic duplicates using ML
            unique_results = self._remove_semantic_duplicates(unique_results, similarity_threshold)
            
            logger.info(f"Duplicate detection: {len(results)} -> {len(unique_results)} unique results")
            return unique_results
            
        except Exception as e:
            logger.error(f"Error in duplicate detection: {e}", exc_info=True)
            return results  # Return original if detection fails
    
    def _remove_exact_duplicates(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove exact duplicates using content hashing."""
        seen_hashes = set()
        unique_results = []
        
        for result in results:
            # Create content hash from title + snippet + url
            content = f"{result.get('title', '')} {result.get('snippet', '')} {result.get('url', '')}"
            content_hash = hashlib.md5(content.encode()).hexdigest()
            
            if content_hash not in seen_hashes:
                seen_hashes.add(content_hash)
                result['_content_hash'] = content_hash
                unique_results.append(result)
            else:
                logger.debug(f"Exact duplicate detected: {result.get('url', 'unknown')}")
        
        return unique_results
    
    def _remove_semantic_duplicates(self, results: List[Dict[str, Any]], threshold: float) -> List[Dict[str, Any]]:
        """Remove semantically similar results using TF-IDF and cosine similarity."""
        if len(results) < 2:
            return results
        
        try:
            # Prepare text content
            texts = []
            for result in results:
                text = f"{result.get('title', '')} {result.get('snippet', '')}"
                # Clean text
                text = re.sub(r'[^\w\s]', ' ', text)
                text = ' '.join(text.split())
                texts.append(text)
            
            # Vectorize texts
            if not texts or all(not t.strip() for t in texts):
                return results
            
            try:
                vectors = self.vectorizer.fit_transform(texts)
            except ValueError as e:
                logger.warning(f"Vectorization failed: {e}, returning results as-is")
                return results
            
            # Calculate similarity matrix
            similarity_matrix = cosine_similarity(vectors)
            
            # Find duplicates
            to_remove = set()
            for i in range(len(results)):
                if i in to_remove:
                    continue
                
                for j in range(i + 1, len(results)):
                    if j in to_remove:
                        continue
                    
                    similarity = similarity_matrix[i][j]
                    if similarity >= threshold:
                        # Keep the result with higher relevance score or more content
                        score_i = results[i].get('relevance_score', 0) or 0
                        score_j = results[j].get('relevance_score', 0) or 0
                        content_i = len(results[i].get('snippet', ''))
                        content_j = len(results[j].get('snippet', ''))
                        
                        if score_j > score_i or (score_j == score_i and content_j > content_i):
                            to_remove.add(i)
                            logger.debug(f"Semantic duplicate: removing result {i} (similarity: {similarity:.2f})")
                            break
                        else:
                            to_remove.add(j)
                            logger.debug(f"Semantic duplicate: removing result {j} (similarity: {similarity:.2f})")
            
            # Return unique results
            unique_results = [r for i, r in enumerate(results) if i not in to_remove]
            return unique_results
            
        except Exception as e:
            logger.error(f"Error in semantic duplicate detection: {e}", exc_info=True)
            return results
    
    def group_similar_results(self, results: List[Dict[str, Any]], threshold: float = 0.75) -> List[List[Dict[str, Any]]]:
        """
        Group similar results together.
        
        Args:
            results: List of search results
            threshold: Similarity threshold for grouping
            
        Returns:
            List of groups, each containing similar results
        """
        if not results:
            return []
        
        try:
            texts = []
            for result in results:
                text = f"{result.get('title', '')} {result.get('snippet', '')}"
                text = re.sub(r'[^\w\s]', ' ', text)
                text = ' '.join(text.split())
                texts.append(text)
            
            if not texts or all(not t.strip() for t in texts):
                return [[r] for r in results]
            
            try:
                vectors = self.vectorizer.fit_transform(texts)
            except ValueError:
                return [[r] for r in results]
            
            similarity_matrix = cosine_similarity(vectors)
            
            # Group similar results
            groups = []
            assigned = set()
            
            for i in range(len(results)):
                if i in assigned:
                    continue
                
                group = [results[i]]
                assigned.add(i)
                
                for j in range(i + 1, len(results)):
                    if j in assigned:
                        continue
                    
                    if similarity_matrix[i][j] >= threshold:
                        group.append(results[j])
                        assigned.add(j)
                
                groups.append(group)
            
            return groups
            
        except Exception as e:
            logger.error(f"Error grouping results: {e}", exc_info=True)
            return [[r] for r in results]


def get_duplicate_detector() -> DuplicateDetector:
    """Get singleton DuplicateDetector instance."""
    global _detector
    if '_detector' not in globals():
        _detector = DuplicateDetector()
    return _detector

