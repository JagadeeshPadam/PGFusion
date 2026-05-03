from db_module.repository import BaseRepository
from utils_module.config import settings
from utils_module.errors import VectorDimensionMismatch
import json

class VectorStore(BaseRepository):
    """
    Handles vector storage and similarity search, replacing Vector DBs.
    """

    async def insert(self, text_content: str, embedding: list[float], metadata: dict = None) -> str:
        """Insert a new vector embedding with optional metadata."""
        if len(embedding) != settings.vector_dimension:
            raise VectorDimensionMismatch(
                f"Expected dimension {settings.vector_dimension}, got {len(embedding)}"
            )
            
        # Format the embedding list into a string representation that pgvector accepts: '[0.1, 0.2, 0.3]'
        embedding_str = f"[{','.join(map(str, embedding))}]"
        metadata_json = json.dumps(metadata) if metadata else None
        
        query = """
            INSERT INTO embeddings (text_content, embedding, metadata)
            VALUES ($1, $2, $3)
            RETURNING id;
        """
        result = await self.fetchrow(query, text_content, embedding_str, metadata_json)
        return str(result['id']) if result else ""

    async def search(self, query_embedding: list[float], limit: int = 5) -> list[dict]:
        """Perform a cosine similarity search."""
        if len(query_embedding) != settings.vector_dimension:
            raise VectorDimensionMismatch(
                f"Expected dimension {settings.vector_dimension}, got {len(query_embedding)}"
            )
            
        embedding_str = f"[{','.join(map(str, query_embedding))}]"
        
        # <=>: Cosine distance
        query = """
            SELECT id, text_content, metadata, 1 - (embedding <=> $1) AS similarity
            FROM embeddings
            ORDER BY embedding <=> $1
            LIMIT $2;
        """
        results = await self.fetch(query, embedding_str, limit)
        return [
            {
                "id": str(row['id']),
                "text_content": row['text_content'],
                "metadata": json.loads(row['metadata']) if row['metadata'] else None,
                "similarity": row['similarity']
            }
            for row in results
        ]
