import json
from db_module.repository import BaseRepository
from utils_module.errors import DocumentNotFoundError

class DocumentStore(BaseRepository):
    """
    Handles JSONB document storage, replacing MongoDB.
    """
    
    async def insert(self, data: dict) -> str:
        """Insert a new JSON document and return its ID."""
        query = """
            INSERT INTO documents (data) 
            VALUES ($1) 
            RETURNING id;
        """
        result = await self.fetchrow(query, json.dumps(data))
        return str(result['id']) if result else ""

    async def get_by_id(self, doc_id: str) -> dict:
        """Retrieve a document by its ID."""
        query = "SELECT data FROM documents WHERE id = $1;"
        result = await self.fetchrow(query, doc_id)
        if not result:
            raise DocumentNotFoundError(f"Document with ID {doc_id} not found.")
        return json.loads(result['data'])

    async def get_all(self) -> list[dict]:
        """Retrieve all documents."""
        query = "SELECT id, data FROM documents;"
        results = await self.fetch(query)
        return [{"id": str(row['id']), "data": json.loads(row['data'])} for row in results]

    async def delete(self, doc_id: str) -> bool:
        """Delete a document by its ID."""
        query = "DELETE FROM documents WHERE id = $1 RETURNING id;"
        result = await self.fetchrow(query, doc_id)
        return bool(result)
