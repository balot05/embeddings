# Embeddings Project

A Python project that demonstrates how to use Hugging Face's embedding API to generate embeddings for text data and store them in a PostgreSQL database for semantic search.

This project is based on the [Hugging Face embeddings tutorial](https://huggingface.co/blog/getting-started-with-embeddings).

## Features

- 🔗 **Hugging Face API Integration**: Generate embeddings using the `sentence-transformers/all-MiniLM-L6-v2` model
- 🗄️ **PostgreSQL Storage**: Store embeddings in a local PostgreSQL database
- 🔍 **Semantic Search**: Find similar texts using cosine similarity
- 📊 **Batch Processing**: Process multiple texts efficiently
- 🧪 **Testing**: Built-in system testing and validation

## Project Structure

```
embeddings/
├── config.py              # Configuration management
├── database.py            # Database models and operations
├── huggingface_client.py  # Hugging Face API client
├── embedding_service.py   # Main service orchestrator
├── example_usage.py       # Example usage and demo
├── setup_database.py      # Database setup script
├── pyproject.toml         # Project configuration and dependencies
├── docker-compose.yml     # Docker Compose configuration
├── docker-setup.sh        # Automated Docker setup script
├── init-scripts/          # Database initialization scripts
└── README.md             # This file
```

## Prerequisites

1. **Python 3.9+**
2. **uv** package manager ([Install uv](https://docs.astral.sh/uv/getting-started/installation/))
3. **PostgreSQL** (can be installed locally or use Docker - see Docker Setup below)
4. **Hugging Face Account** with API token
5. **Docker & Docker Compose** (optional, for containerized PostgreSQL)

## Installation

1. **Clone or download this project**

2. **Install uv (if not already installed):**
   ```bash
   # On macOS and Linux
   curl -LsSf https://astral.sh/uv/install.sh | sh
   
   # On Windows
   powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
   
   # Or via pip
   pip install uv
   ```

3. **Install Python dependencies:**
   ```bash
   uv sync
   ```

4. **Set up environment variables:**
   Create a `.env` file in the project root:
   ```env
   # Hugging Face API Configuration
   HF_TOKEN=your_huggingface_token_here
   HF_MODEL_ID=sentence-transformers/all-MiniLM-L6-v2

   # PostgreSQL Database Configuration
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=embeddings_db
   DB_USER=postgres
   DB_PASSWORD=your_password_here
   ```

5. **Get your Hugging Face token:**
   - Go to [Hugging Face Settings](https://huggingface.co/settings/tokens)
   - Create a new token with "Read" permissions
   - Add it to your `.env` file

6. **Set up PostgreSQL database:**

   **Option A: Using Docker (Recommended)**
   ```bash
   # Run the automated setup script
   ./docker-setup.sh
   
   # Or manually:
   docker-compose up -d
   ```

   **Option B: Local PostgreSQL Installation**
   ```bash
   uv run python setup_database.py
   ```

## Usage

### Basic Example

```python
from embedding_service import EmbeddingService

# Initialize the service
service = EmbeddingService()
service.initialize()

# Sample texts to embed
texts = [
    "How do I get a replacement Medicare card?",
    "What is the monthly premium for Medicare Part B?",
    "How do I sign up for Medicare?"
]

# Generate and store embeddings
record_ids = service.embed_and_store(texts)

# Search for similar texts
results = service.search_similar("How can Medicare help me?", limit=3)
for result in results:
    print(f"Similarity: {result['similarity']:.3f}")
    print(f"Text: {result['text']}")

# Clean up
service.close()
```

### Run the Complete Example

```bash
uv run python example_usage.py
```

This will:
1. Test system components
2. Generate embeddings for sample FAQ texts
3. Store them in the database
4. Perform semantic searches
5. Display results

## API Reference

### EmbeddingService

Main service class that orchestrates embedding generation and storage.

#### Methods

- `initialize()`: Connect to the database
- `embed_and_store(texts, batch_size=10)`: Generate embeddings and store in database
- `search_similar(query_text, limit=5)`: Find similar texts using semantic search
- `get_all_embeddings()`: Retrieve all stored embeddings
- `get_embeddings_by_model(model_id)`: Get embeddings for a specific model
- `test_system()`: Test API and database connections
- `close()`: Close database connections

### HuggingFaceEmbeddingClient

Client for interacting with Hugging Face's embedding API.

#### Methods

- `get_embeddings(texts)`: Get embeddings for a list of texts
- `embed_text(text)`: Get embedding for a single text
- `embed_batch(texts, batch_size=10)`: Process texts in batches
- `test_connection()`: Test API connectivity

### DatabaseManager

Manages PostgreSQL database operations.

#### Methods

- `connect()`: Establish database connection
- `store_embedding(text, embedding, model_id)`: Store an embedding
- `get_all_embeddings()`: Retrieve all embeddings
- `search_similar(query_embedding, model_id, limit=5)`: Find similar embeddings
- `close()`: Close database connection

## Database Schema

The project creates a single table `embeddings` with the following structure:

```sql
CREATE TABLE embeddings (
    id SERIAL PRIMARY KEY,
    text TEXT NOT NULL,
    embedding FLOAT[] NOT NULL,
    model_id VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Configuration

All configuration is managed through environment variables in the `.env` file:

- `HF_TOKEN`: Your Hugging Face API token
- `HF_MODEL_ID`: The embedding model to use (default: sentence-transformers/all-MiniLM-L6-v2)
- `DB_HOST`: PostgreSQL host (default: localhost)
- `DB_PORT`: PostgreSQL port (default: 5432)
- `DB_NAME`: Database name (default: embeddings_db)
- `DB_USER`: Database user (default: postgres)
- `DB_PASSWORD`: Database password (required)

## Troubleshooting

### Common Issues

1. **"HF_TOKEN not found"**
   - Make sure you've created a `.env` file with your Hugging Face token
   - Verify the token has read permissions

2. **Database connection errors**
   - Ensure PostgreSQL is running
   - Check your database credentials in the `.env` file
   - Run `python setup_database.py` to create the database

3. **API timeout errors**
   - The first request to Hugging Face API may take 20+ seconds as the model loads
   - The retry mechanism will handle this automatically

4. **Import errors**
   - Make sure all dependencies are installed: `uv sync`

### Testing Individual Components

```bash
# Test just the Hugging Face API
uv run python -c "from huggingface_client import HuggingFaceEmbeddingClient; HuggingFaceEmbeddingClient().test_connection()"

# Test just the database
uv run python -c "from database import DatabaseManager; DatabaseManager().connect()"
```

## Performance Notes

- The first API request may take 20+ seconds as the model loads
- Subsequent requests are much faster
- Batch processing is more efficient than individual requests
- PostgreSQL arrays are used for storing embeddings efficiently

## Development

### Using uv for Development

This project uses `uv` for fast and reliable dependency management. Here are some useful commands:

```bash
# Install dependencies
uv sync

# Add a new dependency
uv add package-name

# Add a development dependency
uv add --dev package-name

# Run Python scripts
uv run python script.py

# Run with specific Python version
uv run --python 3.9 python script.py

# Update dependencies
uv lock --upgrade

# Show dependency tree
uv tree
```

### Development Dependencies

The project includes optional development dependencies:
- `pytest` - Testing framework
- `black` - Code formatting
- `flake8` - Linting
- `mypy` - Type checking

Install them with:
```bash
uv sync --dev
```

## Docker Setup

### Quick Start with Docker

The easiest way to get started is using Docker Compose:

```bash
# 1. Run the automated setup script
./docker-setup.sh

# 2. Edit .env file with your Hugging Face token
# 3. Set up the database schema
uv run python setup_database.py

# 4. Run the example
uv run python example_usage.py
```

### Docker Services

The `docker-compose.yml` includes:

- **PostgreSQL 15**: Main database server
- **pgAdmin**: Web-based database management interface

### Database Configuration (Docker)

When using Docker, the database configuration is:

- **Host**: `localhost`
- **Port**: `5432`
- **Database**: `embeddings_db`
- **Username**: `postgres`
- **Password**: `********` 

### pgAdmin Access

Access the web interface at: http://localhost:8080
- **Email**: `admin@embeddings.local`
- **Password**: `admin123`

### Docker Commands

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs

# Reset database (removes all data)
docker-compose down -v && docker-compose up -d

# Access PostgreSQL shell
docker exec -it embeddings_postgres psql -U postgres -d embeddings_db
```

### Local Data Persistence

Data is stored in local directories:
- `./postgres_data/` - PostgreSQL data files
- `./pgadmin_data/` - pgAdmin configuration

These directories are created automatically and persist between container restarts.

## License

This project is for educational and testing purposes. Please respect Hugging Face's API terms of service.
