-- Initialization script for embeddings database
-- This script runs when the PostgreSQL container starts for the first time

-- Create extensions that might be useful
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Create a user for the application (optional)
-- CREATE USER embeddings_user WITH PASSWORD 'embeddings_pass';
-- GRANT ALL PRIVILEGES ON DATABASE embeddings_db TO embeddings_user;

-- Set timezone
SET timezone = 'UTC';

-- Log successful initialization
DO $$
BEGIN
    RAISE NOTICE 'Embeddings database initialized successfully!';
END $$;
