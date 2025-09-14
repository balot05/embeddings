import requests
import time
from retry import retry
from config import Config
import numpy as np

class HuggingFaceEmbeddingClient:
    def __init__(self):
        self.config = Config()
        self.api_url = self.config.API_URL
        self.headers = {"Authorization": f"Bearer {self.config.HF_TOKEN}"}
        
        if not self.config.HF_TOKEN:
            raise ValueError("HF_TOKEN not found in environment variables. Please set your Hugging Face token.")
    
    @retry(tries=3, delay=10, backoff=2)
    def get_embeddings(self, texts):
        """
        Get embeddings for a list of texts using Hugging Face API
        
        Args:
            texts (list): List of text strings to embed
            
        Returns:
            list: List of embeddings (each embedding is a list of floats)
        """
        if isinstance(texts, str):
            texts = [texts]
        
        payload = {
            "inputs": texts,
            "options": {"wait_for_model": True}
        }
        
        try:
            print(f"🔄 Requesting embeddings for {len(texts)} text(s)...")
            response = requests.post(
                self.api_url, 
                headers=self.headers, 
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                embeddings = response.json()
                print(f"✅ Successfully received embeddings (shape: {len(embeddings)} x {len(embeddings[0]) if embeddings else 0})")
                return embeddings
            else:
                error_msg = f"API request failed with status {response.status_code}: {response.text}"
                print(f"❌ {error_msg}")
                raise Exception(error_msg)
                
        except requests.exceptions.Timeout:
            print("⏰ Request timed out. The model might be loading. Retrying...")
            raise
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
            raise
    
    def embed_text(self, text):
        """
        Get embedding for a single text
        
        Args:
            text (str): Text to embed
            
        Returns:
            list: Embedding vector
        """
        embeddings = self.get_embeddings([text])
        return embeddings[0] if embeddings else None
    
    def embed_batch(self, texts, batch_size=10):
        """
        Get embeddings for multiple texts in batches
        
        Args:
            texts (list): List of texts to embed
            batch_size (int): Number of texts to process in each batch
            
        Returns:
            list: List of all embeddings
        """
        all_embeddings = []
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            print(f"📦 Processing batch {i//batch_size + 1}/{(len(texts) + batch_size - 1)//batch_size}")
            
            batch_embeddings = self.get_embeddings(batch)
            all_embeddings.extend(batch_embeddings)
            
            # Small delay between batches to be respectful to the API
            if i + batch_size < len(texts):
                time.sleep(1)
        
        return all_embeddings
    
    def test_connection(self):
        """
        Test the API connection with a simple request
        
        Returns:
            bool: True if connection is successful, False otherwise
        """
        try:
            test_text = "This is a test"
            embedding = self.embed_text(test_text)
            if embedding and len(embedding) > 0:
                print("✅ Hugging Face API connection test successful")
                return True
            else:
                print("❌ Hugging Face API connection test failed: No embedding returned")
                return False
        except Exception as e:
            print(f"❌ Hugging Face API connection test failed: {e}")
            return False
