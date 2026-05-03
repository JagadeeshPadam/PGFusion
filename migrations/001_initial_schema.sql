-- Enable the pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- 1. Document Store (JSONB)
CREATE TABLE IF NOT EXISTS documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    data JSONB NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Index for querying JSONB keys
CREATE INDEX IF NOT EXISTS idx_documents_data ON documents USING GIN (data);

-- 2. Vector Store (pgvector)
-- Note: You should adjust the vector dimensions based on your embedding model (e.g., 1536 for OpenAI)
CREATE TABLE IF NOT EXISTS embeddings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    text_content TEXT NOT NULL,
    embedding VECTOR(3) NOT NULL, -- Assuming dimension 3 for the test file
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- IVFFlat Index for faster cosine similarity searches
-- Note: 'lists' should ideally be adjusted based on row count
CREATE INDEX IF NOT EXISTS idx_embeddings_vector ON embeddings USING ivfflat (embedding vector_cosine_ops);

-- 3. Cache Store (TTL)
CREATE TABLE IF NOT EXISTS cache (
    key VARCHAR(255) PRIMARY KEY,
    value JSONB NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE
);

-- Index for efficient TTL cleanup and querying
CREATE INDEX IF NOT EXISTS idx_cache_expiry ON cache (expires_at);
