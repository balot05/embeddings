import numpy as np
from typing import List, Dict, Any
from huggingface_client import HuggingFaceEmbeddingClient
from database import DatabaseManager
from config import Config

class EmbeddingService:
    def __init__(self):
        self.hf_client = HuggingFaceEmbeddingClient()
        self.db_manager = DatabaseManager()
        self.config = Config()
        
    def initialize(self):
        """Initialize the service by connecting to the database"""
        return self.db_manager.connect()
    
    def embed_and_store(self, texts: List[str], batch_size: int = 10) -> List[int]:
        """
        Generate embeddings for texts and store them in the database
        
        Args:
            texts (List[str]): List of texts to embed and store
            batch_size (int): Batch size for processing
            
        Returns:
            List[int]: List of database record IDs
        """
        print(f"🚀 Starting embedding process for {len(texts)} texts...")
        
        # Generate embeddings
        embeddings = self.hf_client.embed_batch(texts, batch_size)
        
        # Store in database
        record_ids = []
        for text, embedding in zip(texts, embeddings):
            record_id = self.db_manager.store_embedding(
                text=text,
                embedding=embedding,
                model_id=self.config.HF_MODEL_ID
            )
            record_ids.append(record_id)
        
        print(f"✅ Successfully processed and stored {len(record_ids)} embeddings")
        return record_ids
    
    def search_similar(self, query_text: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar texts using semantic similarity
        
        Args:
            query_text (str): Query text to search for
            limit (int): Maximum number of results to return
            
        Returns:
            List[Dict]: List of similar texts with similarity scores
        """
        print(f"🔍 Searching for texts similar to: '{query_text}'")
        
        # Get embedding for query
        query_embedding = self.hf_client.embed_text(query_text)
        
        if not query_embedding:
            print("❌ Failed to generate embedding for query")
            return []
        
        # Search database for similar embeddings
        results = self.db_manager.search_similar(
            query_embedding=query_embedding,
            model_id=self.config.HF_MODEL_ID,
            limit=limit
        )
        
        print(f"✅ Found {len(results)} similar texts")
        return results
    
    def get_all_embeddings(self) -> List[Dict[str, Any]]:
        """
        Retrieve all embeddings from the database
        
        Returns:
            List[Dict]: List of all embedding records
        """
        records = self.db_manager.get_all_embeddings()
        return [
            {
                'id': record.id,
                'text': record.text,
                'model_id': record.model_id,
                'created_at': record.created_at,
                'embedding_dimension': len(record.embedding)
            }
            for record in records
        ]
    
    def get_embeddings_by_model(self, model_id: str = None) -> List[Dict[str, Any]]:
        """
        Retrieve embeddings for a specific model
        
        Args:
            model_id (str): Model ID to filter by. If None, uses current model.
            
        Returns:
            List[Dict]: List of embedding records for the model
        """
        if model_id is None:
            model_id = self.config.HF_MODEL_ID
            
        records = self.db_manager.get_embeddings_by_model(model_id)
        return [
            {
                'id': record.id,
                'text': record.text,
                'model_id': record.model_id,
                'created_at': record.created_at,
                'embedding_dimension': len(record.embedding)
            }
            for record in records
        ]
    
    def test_system(self) -> bool:
        """
        Test the entire system (API connection and database)
        
        Returns:
            bool: True if all tests pass, False otherwise
        """
        print("🧪 Testing system components...")
        
        # Test Hugging Face API
        if not self.hf_client.test_connection():
            return False
        
        # Test database connection
        if not self.db_manager.connect():
            return False
        
        print("✅ All system tests passed!")
        return True
    
    def close(self):
        """Close database connections"""
        self.db_manager.close()
