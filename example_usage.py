#!/usr/bin/env python3
"""
Example usage of the Embedding Service

This script demonstrates how to use the embedding service to:
1. Generate embeddings for a set of texts
2. Store them in PostgreSQL
3. Perform semantic search
"""

from embedding_service import EmbeddingService
import os

def main():
    # Sample FAQ texts from the Hugging Face tutorial
    faq_texts = [
        "How do I get a replacement Medicare card?",
        "What is the monthly premium for Medicare Part B?",
        "How do I terminate my Medicare Part B (medical insurance)?",
        "How do I sign up for Medicare?",
        "Can I sign up for Medicare Part B if I am working and have health insurance through an employer?",
        "How do I sign up for Medicare Part B if I already have Part A?",
        "What are Medicare late enrollment penalties?",
        "What is Medicare and who can get it?",
        "How can I get help with my Medicare Part A and Part B premiums?",
        "What are the different parts of Medicare?",
        "Will my Medicare premiums be higher because of my higher income?",
        "What is TRICARE?",
        "Should I sign up for Medicare Part B if I have Veterans' Benefits?"
    ]
    
    # Initialize the embedding service
    service = EmbeddingService()
    
    print("🚀 Starting Embedding Service Example")
    print("=" * 50)
    
    # Test the system first
    if not service.test_system():
        print("❌ System test failed. Please check your configuration.")
        return
    
    # Initialize database connection
    if not service.initialize():
        print("❌ Failed to initialize database connection.")
        return
    
    try:
        # Step 1: Generate and store embeddings
        print("\n📝 Step 1: Generating and storing embeddings...")
        record_ids = service.embed_and_store(faq_texts, batch_size=5)
        print(f"✅ Stored {len(record_ids)} embeddings in database")
        
        # Step 2: Display stored embeddings info
        print("\n📊 Step 2: Retrieving stored embeddings info...")
        all_embeddings = service.get_all_embeddings()
        print(f"Total embeddings in database: {len(all_embeddings)}")
        
        for i, emb in enumerate(all_embeddings[:3]):  # Show first 3
            print(f"  {i+1}. ID: {emb['id']}, Text: '{emb['text'][:50]}...', Dimension: {emb['embedding_dimension']}")
        
        # Step 3: Perform semantic searches
        print("\n🔍 Step 3: Performing semantic searches...")
        
        test_queries = [
            "How can Medicare help me?",
            "What are the costs for Medicare?",
            "How do I enroll in Medicare?",
            "What is Medicare Part B?"
        ]
        
        for query in test_queries:
            print(f"\n🔎 Query: '{query}'")
            results = service.search_similar(query, limit=3)
            
            if results:
                print("Top similar FAQs:")
                for i, result in enumerate(results, 1):
                    print(f"  {i}. Similarity: {result['similarity']:.3f}")
                    print(f"     Text: '{result['text']}'")
            else:
                print("  No similar results found.")
        
        # Step 4: Show model-specific embeddings
        print(f"\n📈 Step 4: Model-specific embeddings...")
        model_embeddings = service.get_embeddings_by_model()
        print(f"Embeddings for model '{service.config.HF_MODEL_ID}': {len(model_embeddings)}")
        
    except Exception as e:
        print(f"❌ Error during execution: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Clean up
        service.close()
        print("\n✅ Example completed successfully!")

def test_individual_components():
    """Test individual components separately"""
    print("\n🧪 Testing Individual Components")
    print("=" * 40)
    
    # Test Hugging Face client
    from huggingface_client import HuggingFaceEmbeddingClient
    print("\n1. Testing Hugging Face Client...")
    try:
        hf_client = HuggingFaceEmbeddingClient()
        if hf_client.test_connection():
            print("✅ Hugging Face client test passed")
        else:
            print("❌ Hugging Face client test failed")
    except Exception as e:
        print(f"❌ Hugging Face client error: {e}")
    
    # Test database connection
    from database import DatabaseManager
    print("\n2. Testing Database Connection...")
    try:
        db_manager = DatabaseManager()
        if db_manager.connect():
            print("✅ Database connection test passed")
            db_manager.close()
        else:
            print("❌ Database connection test failed")
    except Exception as e:
        print(f"❌ Database connection error: {e}")

if __name__ == "__main__":
    # Check if environment variables are set
    if not os.getenv('HF_TOKEN'):
        print("❌ HF_TOKEN environment variable not set!")
        print("Please create a .env file with your Hugging Face token:")
        print("HF_TOKEN=your_token_here")
        print("DB_PASSWORD=your_db_password")
        exit(1)
    
    # Run individual component tests first
    test_individual_components()
    
    # Run main example
    main()
