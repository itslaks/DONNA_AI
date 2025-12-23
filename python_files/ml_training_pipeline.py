"""
ml_training_pipeline.py
Training pipeline for collecting labeled data and training ML models.

Provides infrastructure for:
1. Collecting labeled training data
2. Training document classifier
3. Managing training datasets
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional
from pathlib import Path

from python_files.ml_schemas import (
    DocumentSchema,
    LabeledDocument,
    DocumentCategory,
)
from python_files.ml_document_classifier import DocumentClassifier, get_document_classifier


class TrainingDataCollector:
    """
    Collects and manages labeled training data for document classification.
    """
    
    def __init__(self, data_path: Optional[str] = None):
        self.data_path = data_path or "data/labeled_documents.jsonl"
        self.labeled_documents: List[LabeledDocument] = []
        self._load_data()
    
    def _load_data(self):
        """Load labeled documents from disk."""
        try:
            if os.path.exists(self.data_path):
                os.makedirs(os.path.dirname(self.data_path), exist_ok=True)
                with open(self.data_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        if line.strip():
                            data = json.loads(line)
                            labeled_doc = LabeledDocument.from_dict(data)
                            self.labeled_documents.append(labeled_doc)
                print(f"[TRAINING_DATA] Loaded {len(self.labeled_documents)} labeled documents")
        except Exception as e:
            print(f"[TRAINING_DATA] Error loading data: {e}")
    
    def _save_data(self):
        """Save labeled documents to disk (JSONL format)."""
        try:
            os.makedirs(os.path.dirname(self.data_path), exist_ok=True)
            with open(self.data_path, 'w', encoding='utf-8') as f:
                for labeled_doc in self.labeled_documents:
                    json.dump(labeled_doc.to_dict(), f, ensure_ascii=False)
                    f.write('\n')
        except Exception as e:
            print(f"[TRAINING_DATA] Error saving data: {e}")
    
    def add_labeled_document(
        self,
        document: DocumentSchema,
        category: DocumentCategory,
        labeled_by: Optional[str] = None,
        notes: Optional[str] = None
    ) -> LabeledDocument:
        """
        Add a labeled document to the training dataset.
        
        Args:
            document: Document to label
            category: True category for the document
            labeled_by: User ID or 'system'
            notes: Optional notes about the labeling
            
        Returns:
            Created LabeledDocument
        """
        labeled_doc = LabeledDocument(
            document=document,
            true_category=category,
            labeled_by=labeled_by or 'system',
            labeled_at=datetime.utcnow(),
            notes=notes
        )
        
        self.labeled_documents.append(labeled_doc)
        self._save_data()
        
        print(f"[TRAINING_DATA] Added labeled document: {category.value} - {document.url[:50]}")
        
        return labeled_doc
    
    def get_labeled_documents(
        self,
        category: Optional[DocumentCategory] = None
    ) -> List[LabeledDocument]:
        """
        Get labeled documents, optionally filtered by category.
        
        Args:
            category: Optional category filter
            
        Returns:
            List of labeled documents
        """
        if category:
            return [doc for doc in self.labeled_documents if doc.true_category == category]
        return self.labeled_documents.copy()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about the labeled dataset."""
        stats = {
            'total': len(self.labeled_documents),
            'by_category': {},
            'by_labeler': {},
        }
        
        for doc in self.labeled_documents:
            category = doc.true_category.value
            stats['by_category'][category] = stats['by_category'].get(category, 0) + 1
            
            labeler = doc.labeled_by or 'unknown'
            stats['by_labeler'][labeler] = stats['by_labeler'].get(labeler, 0) + 1
        
        return stats


class TrainingPipeline:
    """
    Complete training pipeline for ML models.
    """
    
    def __init__(self):
        self.data_collector = TrainingDataCollector()
        self.classifier = get_document_classifier()
    
    def train_classifier(self, test_size: float = 0.2) -> Dict[str, Any]:
        """
        Train the document classifier on collected labeled data.
        
        Args:
            test_size: Fraction of data to use for testing
            
        Returns:
            Training statistics
        """
        labeled_docs = self.data_collector.get_labeled_documents()
        
        if len(labeled_docs) < 20:
            return {
                'success': False,
                'error': f'Need at least 20 labeled documents, got {len(labeled_docs)}',
                'statistics': self.data_collector.get_statistics()
            }
        
        print(f"[TRAINING_PIPELINE] Training classifier on {len(labeled_docs)} labeled documents")
        
        # Train classifier
        self.classifier.train(labeled_docs, test_size=test_size)
        
        return {
            'success': True,
            'training_samples': len(labeled_docs),
            'model_version': self.classifier.model_version,
            'training_stats': self.classifier.training_stats,
            'statistics': self.data_collector.get_statistics()
        }
    
    def add_training_example(
        self,
        document: DocumentSchema,
        category: DocumentCategory,
        labeled_by: Optional[str] = None,
        notes: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Add a training example and optionally retrain.
        
        Args:
            document: Document to label
            category: True category
            labeled_by: User ID
            notes: Optional notes
            
        Returns:
            Result dictionary
        """
        labeled_doc = self.data_collector.add_labeled_document(
            document, category, labeled_by, notes
        )
        
        stats = self.data_collector.get_statistics()
        
        # Auto-retrain if we have enough data
        if stats['total'] >= 50 and stats['total'] % 50 == 0:
            print(f"[TRAINING_PIPELINE] Auto-retraining with {stats['total']} examples")
            train_result = self.train_classifier()
            return {
                'added': True,
                'auto_retrained': True,
                'training_result': train_result,
                'statistics': stats
            }
        
        return {
            'added': True,
            'auto_retrained': False,
            'statistics': stats
        }


# Global instance
_training_pipeline: Optional[TrainingPipeline] = None


def get_training_pipeline() -> TrainingPipeline:
    """Get or create global training pipeline instance."""
    global _training_pipeline
    if _training_pipeline is None:
        _training_pipeline = TrainingPipeline()
    return _training_pipeline

