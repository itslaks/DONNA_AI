"""
ml_document_classifier.py
Supervised document classification for Donna AI.

Classifies documents into categories: news, blog, forum, marketplace, irrelevant.
Uses supervised learning with a proper training pipeline.
"""

from __future__ import annotations

import json
import os
import pickle
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
import numpy as np

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
    from sklearn.preprocessing import LabelEncoder
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("[DOCUMENT_CLASSIFIER] scikit-learn not available. Classification disabled.")

from python_files.ml_schemas import (
    DocumentSchema,
    DocumentCategory,
    ClassificationResult,
    LabeledDocument,
)


class DocumentClassifier:
    """
    Supervised document classifier.
    
    Trains on labeled data to classify documents into:
    - news
    - blog
    - forum
    - marketplace
    - irrelevant
    """
    
    def __init__(self, model_path: Optional[str] = None):
        self.model_path = model_path or "models/document_classifier.pkl"
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.classifier: Optional[Any] = None
        self.label_encoder: Optional[LabelEncoder] = None
        self.is_trained = False
        self.model_version = "1.0.0"
        self.training_stats: Dict[str, Any] = {}
        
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
                    self.classifier = data.get('classifier')
                    self.label_encoder = data.get('label_encoder')
                    self.is_trained = data.get('is_trained', False)
                    self.model_version = data.get('model_version', '1.0.0')
                    self.training_stats = data.get('training_stats', {})
                print(f"[DOCUMENT_CLASSIFIER] Loaded model version {self.model_version} from {self.model_path}")
        except Exception as e:
            print(f"[DOCUMENT_CLASSIFIER] Error loading model: {e}")
    
    def _save_model(self):
        """Save trained model to disk."""
        if not SKLEARN_AVAILABLE or not self.classifier:
            return
        
        try:
            data = {
                'vectorizer': self.vectorizer,
                'classifier': self.classifier,
                'label_encoder': self.label_encoder,
                'is_trained': self.is_trained,
                'model_version': self.model_version,
                'training_stats': self.training_stats,
            }
            with open(self.model_path, 'wb') as f:
                pickle.dump(data, f)
            print(f"[DOCUMENT_CLASSIFIER] Saved model to {self.model_path}")
        except Exception as e:
            print(f"[DOCUMENT_CLASSIFIER] Error saving model: {e}")
    
    def _extract_text_features(self, document: DocumentSchema) -> str:
        """Extract text features from document for classification."""
        # Combine title, content, and URL for feature extraction
        text_parts = []
        
        if document.title:
            text_parts.append(document.title)
        
        if document.content:
            # Use first 2000 chars of content to avoid memory issues
            text_parts.append(document.content[:2000])
        
        if document.snippet:
            text_parts.append(document.snippet)
        
        # Add domain as a feature indicator
        if document.domain:
            text_parts.append(document.domain)
        
        return " ".join(text_parts)
    
    def _extract_structural_features(self, document: DocumentSchema) -> List[float]:
        """Extract structural features that help with classification."""
        features = []
        
        # Word count (normalized)
        features.append(min(document.word_count / 1000.0, 1.0))
        
        # URL patterns
        url_lower = document.url.lower()
        features.append(1.0 if 'forum' in url_lower or '/forum/' in url_lower else 0.0)
        features.append(1.0 if 'blog' in url_lower or '/blog/' in url_lower else 0.0)
        features.append(1.0 if '.onion' in url_lower else 0.0)
        features.append(1.0 if 'marketplace' in url_lower or 'shop' in url_lower else 0.0)
        
        # Entity counts (normalized)
        entity_count = sum(len(v) if isinstance(v, list) else 0 for v in document.entities.values())
        features.append(min(entity_count / 50.0, 1.0))
        
        # Content length indicators
        content_len = len(document.content)
        features.append(1.0 if content_len > 1000 else 0.0)
        features.append(1.0 if content_len < 200 else 0.0)
        
        return features
    
    def train(self, labeled_documents: List[LabeledDocument], test_size: float = 0.2):
        """
        Train the classifier on labeled documents.
        
        Args:
            labeled_documents: List of labeled documents for training
            test_size: Fraction of data to use for testing
        """
        if not SKLEARN_AVAILABLE:
            print("[DOCUMENT_CLASSIFIER] scikit-learn not available, cannot train")
            return
        
        if len(labeled_documents) < 20:
            print(f"[DOCUMENT_CLASSIFIER] Need at least 20 labeled documents, got {len(labeled_documents)}")
            return
        
        try:
            # Prepare training data
            texts = []
            labels = []
            structural_features_list = []
            
            for labeled_doc in labeled_documents:
                text = self._extract_text_features(labeled_doc.document)
                structural = self._extract_structural_features(labeled_doc.document)
                
                texts.append(text)
                labels.append(labeled_doc.true_category.value)
                structural_features_list.append(structural)
            
            # Initialize vectorizer
            self.vectorizer = TfidfVectorizer(
                max_features=5000,
                ngram_range=(1, 2),
                stop_words='english',
                min_df=2,
                max_df=0.95
            )
            
            # Vectorize texts
            text_vectors = self.vectorizer.fit_transform(texts)
            
            # Combine text vectors with structural features
            structural_array = np.array(structural_features_list)
            combined_features = np.hstack([
                text_vectors.toarray(),
                structural_array
            ])
            
            # Encode labels
            self.label_encoder = LabelEncoder()
            encoded_labels = self.label_encoder.fit_transform(labels)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                combined_features, encoded_labels, test_size=test_size, random_state=42, stratify=encoded_labels
            )
            
            # Train classifier (using RandomForest for better interpretability)
            self.classifier = RandomForestClassifier(
                n_estimators=100,
                max_depth=20,
                random_state=42,
                class_weight='balanced'  # Handle class imbalance
            )
            
            self.classifier.fit(X_train, y_train)
            
            # Evaluate
            train_score = self.classifier.score(X_train, y_train)
            test_score = self.classifier.score(X_test, y_test)
            
            y_pred = self.classifier.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            
            # Store training statistics
            self.training_stats = {
                'training_samples': len(X_train),
                'test_samples': len(X_test),
                'train_accuracy': float(train_score),
                'test_accuracy': float(test_score),
                'overall_accuracy': float(accuracy),
                'trained_at': datetime.utcnow().isoformat(),
                'categories': list(self.label_encoder.classes_),
            }
            
            self.is_trained = True
            self.model_version = f"1.0.{int(datetime.utcnow().timestamp())}"
            
            # Save model
            self._save_model()
            
            print(f"[DOCUMENT_CLASSIFIER] Training complete:")
            print(f"  - Training samples: {len(X_train)}")
            print(f"  - Test samples: {len(X_test)}")
            print(f"  - Test accuracy: {test_score:.3f}")
            print(f"  - Model version: {self.model_version}")
            
            # Print classification report
            if hasattr(self, 'label_encoder'):
                class_names = self.label_encoder.classes_
                print("\nClassification Report:")
                print(classification_report(y_test, y_pred, target_names=class_names))
            
        except Exception as e:
            print(f"[DOCUMENT_CLASSIFIER] Training error: {e}")
            import traceback
            traceback.print_exc()
    
    def classify(self, document: DocumentSchema) -> ClassificationResult:
        """
        Classify a document into one of the categories.
        
        Args:
            document: Document to classify
            
        Returns:
            ClassificationResult with predicted category and confidence scores
        """
        if not SKLEARN_AVAILABLE:
            # Fallback: rule-based classification
            return self._fallback_classify(document)
        
        if not self.is_trained or not self.classifier:
            # Not trained yet, use fallback
            return self._fallback_classify(document)
        
        try:
            # Extract features
            text = self._extract_text_features(document)
            structural = self._extract_structural_features(document)
            
            # Vectorize text
            text_vector = self.vectorizer.transform([text])
            
            # Combine features
            structural_array = np.array([structural])
            combined_features = np.hstack([
                text_vector.toarray(),
                structural_array
            ])
            
            # Predict
            probabilities = self.classifier.predict_proba(combined_features)[0]
            predicted_idx = self.classifier.predict(combined_features)[0]
            
            # Get category names
            category_names = self.label_encoder.inverse_transform([predicted_idx])[0]
            predicted_category = DocumentCategory(category_names)
            
            # Get confidence scores for all categories
            all_scores = {}
            for idx, category_name in enumerate(self.label_encoder.classes_):
                category = DocumentCategory(category_name)
                all_scores[category] = float(probabilities[idx])
            
            confidence = float(probabilities[predicted_idx])
            
            return ClassificationResult(
                category=predicted_category,
                confidence=confidence,
                all_scores=all_scores,
                model_version=self.model_version
            )
            
        except Exception as e:
            print(f"[DOCUMENT_CLASSIFIER] Classification error: {e}")
            return self._fallback_classify(document)
    
    def _fallback_classify(self, document: DocumentSchema) -> ClassificationResult:
        """Fallback rule-based classification when ML model is not available."""
        url_lower = document.url.lower()
        title_lower = document.title.lower() if document.title else ""
        content_lower = document.content.lower()[:500]  # First 500 chars
        
        # Rule-based heuristics
        scores = {
            DocumentCategory.NEWS: 0.2,
            DocumentCategory.BLOG: 0.2,
            DocumentCategory.FORUM: 0.2,
            DocumentCategory.MARKETPLACE: 0.2,
            DocumentCategory.IRRELEVANT: 0.2,
        }
        
        # Forum indicators
        if any(term in url_lower or term in title_lower for term in ['forum', 'thread', 'discussion', 'board']):
            scores[DocumentCategory.FORUM] = 0.7
        
        # Blog indicators
        if any(term in url_lower or term in title_lower for term in ['blog', 'post', 'article', 'author']):
            scores[DocumentCategory.BLOG] = 0.7
        
        # Marketplace indicators
        if any(term in url_lower or term in title_lower for term in ['market', 'shop', 'store', 'buy', 'sell', 'price']):
            scores[DocumentCategory.MARKETPLACE] = 0.7
        
        # News indicators
        if any(term in url_lower or term in title_lower for term in ['news', 'report', 'breaking', 'headline']):
            scores[DocumentCategory.NEWS] = 0.7
        
        # Irrelevant if very short content
        if len(document.content) < 100:
            scores[DocumentCategory.IRRELEVANT] = 0.8
        
        # Find best category
        best_category = max(scores.items(), key=lambda x: x[1])[0]
        confidence = scores[best_category]
        
        return ClassificationResult(
            category=best_category,
            confidence=confidence,
            all_scores=scores,
            model_version="fallback-1.0"
        )


# Global instance
_classifier_instance: Optional[DocumentClassifier] = None


def get_document_classifier(model_path: Optional[str] = None) -> DocumentClassifier:
    """Get or create global document classifier instance."""
    global _classifier_instance
    if _classifier_instance is None:
        _classifier_instance = DocumentClassifier(model_path)
    return _classifier_instance


def classify_document(document: DocumentSchema) -> ClassificationResult:
    """
    Classify a document.
    
    Args:
        document: Document to classify
        
    Returns:
        ClassificationResult
    """
    from python_files.config import Config
    
    classifier = get_document_classifier(Config.ML_MODEL_PATH.replace('relevance_model.pkl', 'document_classifier.pkl'))
    return classifier.classify(document)

