import psycopg2
from psycopg2.extras import RealDictCursor
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.postgresql import ARRAY
import numpy as np
from datetime import datetime
from config import Config

Base = declarative_base()

class EmbeddingRecord(Base):
    __tablename__ = 'embeddings'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    text = Column(Text, nullable=False)
    embedding = Column(ARRAY(Float), nullable=False)
    model_id = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<EmbeddingRecord(id={self.id}, text='{self.text[:50]}...', model_id='{self.model_id}')>"

class DatabaseManager:
    def __init__(self):
        self.config = Config()
        self.engine = None
        self.Session = None
        
    def connect(self):
        """Establish database connection"""
        try:
            self.engine = create_engine(self.config.database_url)
            Base.metadata.create_all(self.engine)
            self.Session = sessionmaker(bind=self.engine)
            print("✅ Database connection established successfully")
            return True
        except Exception as e:
            print(f"❌ Database connection failed: {e}")
            return False
    
    def get_session(self):
        """Get a database session"""
        if not self.Session:
            raise Exception("Database not connected. Call connect() first.")
        return self.Session()
    
    def store_embedding(self, text, embedding, model_id):
        """Store an embedding in the database"""
        session = self.get_session()
        try:
            # Convert numpy array to list for PostgreSQL
            if isinstance(embedding, np.ndarray):
                embedding = embedding.tolist()
            
            record = EmbeddingRecord(
                text=text,
                embedding=embedding,
                model_id=model_id
            )
            session.add(record)
            session.commit()
            print(f"✅ Stored embedding for text: '{text[:50]}...'")
            return record.id
        except Exception as e:
            session.rollback()
            print(f"❌ Failed to store embedding: {e}")
            raise
        finally:
            session.close()
    
    def get_all_embeddings(self):
        """Retrieve all embeddings from the database"""
        session = self.get_session()
        try:
            records = session.query(EmbeddingRecord).all()
            return records
        except Exception as e:
            print(f"❌ Failed to retrieve embeddings: {e}")
            raise
        finally:
            session.close()
    
    def get_embeddings_by_model(self, model_id):
        """Retrieve embeddings for a specific model"""
        session = self.get_session()
        try:
            records = session.query(EmbeddingRecord).filter_by(model_id=model_id).all()
            return records
        except Exception as e:
            print(f"❌ Failed to retrieve embeddings for model {model_id}: {e}")
            raise
        finally:
            session.close()
    
    def search_similar(self, query_embedding, model_id, limit=5):
        """Search for similar embeddings using cosine similarity"""
        session = self.get_session()
        try:
            # Get all embeddings for the model
            records = session.query(EmbeddingRecord).filter_by(model_id=model_id).all()
            
            if not records:
                return []
            
            # Convert query embedding to numpy array
            query_emb = np.array(query_embedding)
            
            similarities = []
            for record in records:
                # Convert database embedding to numpy array
                db_embedding = np.array(record.embedding)
                
                # Calculate cosine similarity
                similarity = np.dot(query_emb, db_embedding) / (
                    np.linalg.norm(query_emb) * np.linalg.norm(db_embedding)
                )
                
                similarities.append({
                    'id': record.id,
                    'text': record.text,
                    'similarity': float(similarity),
                    'created_at': record.created_at
                })
            
            # Sort by similarity (descending) and return top results
            similarities.sort(key=lambda x: x['similarity'], reverse=True)
            return similarities[:limit]
            
        except Exception as e:
            print(f"❌ Failed to search similar embeddings: {e}")
            raise
        finally:
            session.close()
    
    def close(self):
        """Close database connection"""
        if self.engine:
            self.engine.dispose()
            print("✅ Database connection closed")
