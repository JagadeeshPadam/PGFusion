from document_module.doc_store import DocumentStore
from vector_module.vector_store import VectorStore
from cache_module.cache import Cache
from utils_module.errors import InvalidJSONBError

class UnifiedService:
    """
    Orchestrates modules, handles validation, and applies business logic.
    """
    def __init__(self):
        self.doc_store = DocumentStore()
        self.vector_store = VectorStore()
        self.cache = Cache()

    async def ingest_document(self, data: dict, vector: list[float] = None) -> str:
        """
        Business Logic: Ingests a document, optionally calculates/stores its vector,
        and invalidates any cached lists if necessary.
        """
        if not isinstance(data, dict):
            raise InvalidJSONBError("Data must be a valid JSON dictionary")
            
        # 1. Store document
        doc_id = await self.doc_store.insert(data)
        
        # 2. Store vector if provided
        if vector:
            await self.vector_store.insert(
                text_content=data.get("name", "Unknown"), 
                embedding=vector, 
                metadata={"doc_id": doc_id}
            )
            
        # 3. Cache cleanup (example business rule)
        # Clear specific caches when new data is added
        await self.cache.delete("all_docs_cache")
        
        return doc_id

    async def search_similar_documents(self, query_embedding: list[float], limit: int = 5) -> list[dict]:
        """
        Business Logic: Searches vectors, checks cache first.
        """
        # Cache key based on embedding is tricky, but for example purposes
        # we might cache popular searches or general aggregates.
        # Here we just pass through to vector store.
        return await self.vector_store.search(query_embedding, limit)

    async def get_document_with_cache(self, doc_id: str) -> dict:
        """
        Business Logic: Tries to get document from cache, falls back to DB.
        """
        cache_key = f"doc_{doc_id}"
        cached_doc = await self.cache.get(cache_key)
        if cached_doc:
            return cached_doc
            
        # Fallback to DB
        doc = await self.doc_store.get_by_id(doc_id)
        
        # Store in cache with TTL of 300 seconds (5 mins)
        await self.cache.set(cache_key, doc, ttl=300)
        return doc
