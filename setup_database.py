#!/usr/bin/env python3
"""
Database setup script

This script helps you set up the PostgreSQL database for the embeddings project.
It creates the database if it doesn't exist and sets up the required tables.
"""

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from config import Config
import sys

def create_database():
    """Create the database if it doesn't exist"""
    config = Config()
    
    # Connect to PostgreSQL server (not to the specific database)
    try:
        conn = psycopg2.connect(
            host=config.DB_HOST,
            port=config.DB_PORT,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            database='postgres'  # Connect to default postgres database
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = '{config.DB_NAME}'")
        exists = cursor.fetchone()
        
        if not exists:
            print(f"📝 Creating database '{config.DB_NAME}'...")
            cursor.execute(f'CREATE DATABASE "{config.DB_NAME}"')
            print(f"✅ Database '{config.DB_NAME}' created successfully")
        else:
            print(f"✅ Database '{config.DB_NAME}' already exists")
        
        cursor.close()
        conn.close()
        return True
        
    except psycopg2.Error as e:
        print(f"❌ Error creating database: {e}")
        return False

def test_database_connection():
    """Test connection to the embeddings database"""
    config = Config()
    
    try:
        conn = psycopg2.connect(
            host=config.DB_HOST,
            port=config.DB_PORT,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            database=config.DB_NAME
        )
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        print(f"✅ Connected to PostgreSQL: {version[0]}")
        
        cursor.close()
        conn.close()
        return True
        
    except psycopg2.Error as e:
        print(f"❌ Error connecting to database: {e}")
        return False

def create_tables():
    """Create the required tables using SQLAlchemy"""
    from database import DatabaseManager
    
    try:
        db_manager = DatabaseManager()
        if db_manager.connect():
            print("✅ Database tables created successfully")
            db_manager.close()
            return True
        else:
            print("❌ Failed to create database tables")
            return False
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return False

def main():
    print("🚀 Setting up PostgreSQL database for embeddings project")
    print("=" * 60)
    
    # Check configuration
    config = Config()
    if not config.DB_PASSWORD:
        print("❌ DB_PASSWORD not set in environment variables")
        print("Please set your PostgreSQL password in the .env file")
        return False
    
    print(f"📋 Configuration:")
    print(f"  Host: {config.DB_HOST}")
    print(f"  Port: {config.DB_PORT}")
    print(f"  Database: {config.DB_NAME}")
    print(f"  User: {config.DB_USER}")
    
    # Step 1: Create database
    print(f"\n1️⃣ Creating database...")
    if not create_database():
        return False
    
    # Step 2: Test connection
    print(f"\n2️⃣ Testing database connection...")
    if not test_database_connection():
        return False
    
    # Step 3: Create tables
    print(f"\n3️⃣ Creating database tables...")
    if not create_tables():
        return False
    
    print(f"\n🎉 Database setup completed successfully!")
    print(f"You can now run the embedding service.")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
