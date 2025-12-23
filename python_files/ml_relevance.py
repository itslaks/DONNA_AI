"""
ml_relevance.py
Machine Learning-based relevance scoring for search results.

Uses TF-IDF vectorization and cosine similarity to improve relevance scoring.
Can be trained on user feedback to improve over time.
"""

from __future__ import annotations

import json
import os
import pickle
from typing import Any, Dict, List, Optional
import numpy as np
from collections import defaultdict

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    from sklearn.preprocessing import StandardScaler
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("[ML_RELEVANCE] scikit-learn not available. Using fallback scoring.")


class MLRelevanceScorer:
    """
    Machine Learning-based relevance scorer.
    Uses TF-IDF + cosine similarity for semantic relevance.
    """
    
    def __init__(self, model_path: Optional[str] = None):
        self.model_path = model_path or "models/relevance_model.pkl"
        self.vectorizer = None
        self.scaler = None
        self.is_trained = False
        self.training_data = []
        
        # Create models directory if it doesn't exist
        if self.model_path:
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        
        # Try to load existing model
        self._load_model()
    
    def _load_model(self):
        """Load trained model from disk."""
        if not SKLEARN_AVAILABLE:
            return
        
        try:
            if os.path.exists(self.model_path):
                with open(self.model_path, 'rb') as f:
                    data = pickle.load(f)
                    self.vectorizer = data.get('vectorizer')
                    self.scaler = data.get('scaler')
                    self.is_trained = data.get('is_trained', False)
                    self.training_data = data.get('training_data', [])
                print(f"[ML_RELEVANCE] Loaded model from {self.model_path}")
        except Exception as e:
            print(f"[ML_RELEVANCE] Error loading model: {e}")
    
    def _save_model(self):
        """Save trained model to disk."""
        if not SKLEARN_AVAILABLE or not self.vectorizer:
            return
        
        try:
            data = {
                'vectorizer': self.vectorizer,
                'scaler': self.scaler,
                'is_trained': self.is_trained,
                'training_data': self.training_data[-1000:]  # Keep last 1000 samples
            }
            with open(self.model_path, 'wb') as f:
                pickle.dump(data, f)
        except Exception as e:
            print(f"[ML_RELEVANCE] Error saving model: {e}")
    
    def _initialize_model(self):
        """Initialize TF-IDF vectorizer if not already initialized."""
        if not SKLEARN_AVAILABLE:
            return False
        
        if self.vectorizer is None:
            self.vectorizer = TfidfVectorizer(
                max_features=5000,
                ngram_range=(1, 2),
                stop_words='english',
                min_df=1,
                max_df=0.95
            )
            self.scaler = StandardScaler()
        return True
    
    def calculate_relevance(self, result: Dict[str, Any], query: str) -> float:
        """
        Calculate ML-based relevance score for a search result.
        
        Args:
            result: Search result dictionary
            query: Search query
            
        Returns:
            Relevance score between 0.0 and 1.0
        """
        if not SKLEARN_AVAILABLE:
            # Fallback to rule-based scoring
            return self._fallback_scoring(result, query)
        
        # Initialize model if needed
        if not self._initialize_model():
            return self._fallback_scoring(result, query)
        
        # Extract text features
        title = (result.get("title") or "").lower()
        snippet = (result.get("snippet") or result.get("description") or "").lower()
        url = (result.get("link") or result.get("url") or "").lower()
        
        # Combine text
        result_text = f"{title} {snippet} {url}"
        
        if not result_text.strip():
            return 0.3
        
        try:
            # If model is trained, use it
            if self.is_trained and len(self.training_data) > 10:
                # Vectorize query and result
                query_vec = self.vectorizer.transform([query.lower()])
                result_vec = self.vectorizer.transform([result_text])
                
                # Calculate cosine similarity
                similarity = cosine_similarity(query_vec, result_vec)[0][0]
                
                # Normalize to 0-1 range (cosine similarity is already -1 to 1, but typically 0 to 1)
                ml_score = max(0.0, min(1.0, similarity))
                
                # Combine with rule-based features for robustness
                rule_score = self._rule_based_features(result, query)
                
                # Weighted combination: 70% ML, 30% rule-based
                final_score = 0.7 * ml_score + 0.3 * rule_score
                
                return max(0.0, min(1.0, final_score))
            else:
                # Not trained yet, use rule-based with TF-IDF boost
                base_score = self._fallback_scoring(result, query)
                
                # Try to get TF-IDF similarity even without training
                try:
                    # Use a temporary vectorizer
                    temp_vectorizer = TfidfVectorizer(
                        max_features=1000,
                        ngram_range=(1, 2),
                        stop_words='english'
                    )
                    texts = [query.lower(), result_text]
                    vectors = temp_vectorizer.fit_transform(texts)
                    similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
                    ml_boost = max(0.0, similarity) * 0.2  # Up to 20% boost
                    return min(1.0, base_score + ml_boost)
                except Exception as ml_error:
                    logger.debug(f"ML similarity calculation failed, using base score: {ml_error}")
                    return base_score
        except Exception as e:
            print(f"[ML_RELEVANCE] Error calculating relevance: {e}")
            return self._fallback_scoring(result, query)
    
    def _rule_based_features(self, result: Dict[str, Any], query: str) -> float:
        """Extract rule-based features for hybrid scoring."""
        query_lower = query.lower()
        title = (result.get("title") or "").lower()
        snippet = (result.get("snippet") or "").lower()
        url = (result.get("link") or "").lower()
        
        score = 0.5
        
        # Title match bonus
        if query_lower in title:
            score += 0.2
        elif any(word in title for word in query_lower.split() if len(word) > 3):
            score += 0.1
        
        # URL match bonus
        if any(word in url for word in query_lower.split() if len(word) > 3):
            score += 0.1
        
        # Snippet match bonus
        if query_lower in snippet:
            score += 0.1
        
        return min(1.0, score)
    
    def _fallback_scoring(self, result: Dict[str, Any], query: str) -> float:
        """Fallback rule-based scoring when ML is not available."""
        from python_files.data_processor import calculate_relevance_score
        return calculate_relevance_score(result, query)
    
    def train(self, training_data: List[Dict[str, Any]]):
        """
        Train the model on labeled data.
        
        Args:
            training_data: List of dicts with 'query', 'result', and 'relevance_score' keys
        """
        if not SKLEARN_AVAILABLE or len(training_data) < 10:
            print("[ML_RELEVANCE] Not enough training data or sklearn not available")
            return
        
        try:
            self._initialize_model()
            
            # Prepare training data
            queries = []
            texts = []
            scores = []
            
            for sample in training_data:
                query = sample.get('query', '').lower()
                result = sample.get('result', {})
                relevance = sample.get('relevance_score', 0.5)
                
                title = (result.get("title") or "").lower()
                snippet = (result.get("snippet") or "").lower()
                url = (result.get("link") or "").lower()
                text = f"{title} {snippet} {url}"
                
                if text.strip():
                    queries.append(query)
                    texts.append(text)
                    scores.append(relevance)
            
            if len(texts) < 10:
                print("[ML_RELEVANCE] Not enough valid training samples")
                return
            
            # Fit vectorizer on all texts
            all_texts = queries + texts
            self.vectorizer.fit(all_texts)
            
            # Store training data
            self.training_data.extend(training_data)
            self.is_trained = True
            
            # Save model
            self._save_model()
            
            print(f"[ML_RELEVANCE] Model trained on {len(texts)} samples")
        except Exception as e:
            print(f"[ML_RELEVANCE] Training error: {e}")
    
    def add_feedback(self, query: str, result: Dict[str, Any], user_score: float):
        """
        Add user feedback to improve the model.
        
        Args:
            query: Search query
            result: Search result
            user_score: User-provided relevance score (0.0 to 1.0)
        """
        training_sample = {
            'query': query,
            'result': result,
            'relevance_score': user_score
        }
        
        self.training_data.append(training_sample)
        
        # Retrain if we have enough new data
        if len(self.training_data) >= 50 and len(self.training_data) % 50 == 0:
            print(f"[ML_RELEVANCE] Retraining with {len(self.training_data)} samples")
            self.train(self.training_data)


# Global instance
_ml_scorer = None

def get_ml_scorer(model_path: Optional[str] = None) -> MLRelevanceScorer:
    """Get or create global ML relevance scorer instance."""
    global _ml_scorer
    if _ml_scorer is None:
        _ml_scorer = MLRelevanceScorer(model_path)
    return _ml_scorer

def calculate_ml_relevance(result: Dict[str, Any], query: str) -> float:
    """
    Calculate ML-based relevance score.
    
    Args:
        result: Search result dictionary
        query: Search query
        
    Returns:
        Relevance score between 0.0 and 1.0
    """
    from python_files.config import Config
    
    if Config.ENABLE_ML_RELEVANCE:
        scorer = get_ml_scorer(Config.ML_MODEL_PATH)
        return scorer.calculate_relevance(result, query)
    else:
        # Fallback to rule-based
        from python_files.data_processor import calculate_relevance_score
        return calculate_relevance_score(result, query)

