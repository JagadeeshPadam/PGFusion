from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from service_module.unified_service import UnifiedService
from utils_module.errors import PGFusionError

router = APIRouter()
service = UnifiedService()

class DocumentCreate(BaseModel):
    data: dict
    vector: Optional[list[float]] = None

class VectorSearch(BaseModel):
    embedding: list[float]
    limit: int = 5

class CacheSet(BaseModel):
    key: str
    value: dict
    ttl: Optional[int] = None

@router.post("/document")
async def create_document(doc: DocumentCreate):
    try:
        doc_id = await service.ingest_document(doc.data, doc.vector)
        return {"id": doc_id, "status": "success"}
    except PGFusionError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/document/{doc_id}")
async def get_document(doc_id: str):
    try:
        doc = await service.get_document_with_cache(doc_id)
        return doc
    except PGFusionError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/vector/search")
async def search_vectors(search: VectorSearch):
    try:
        results = await service.search_similar_documents(search.embedding, search.limit)
        return {"results": results}
    except PGFusionError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/cache/set")
async def set_cache(item: CacheSet):
    await service.cache.set(item.key, item.value, item.ttl)
    return {"status": "success"}

@router.get("/cache/get/{key}")
async def get_cache(key: str):
    value = await service.cache.get(key)
    if value is None:
        raise HTTPException(status_code=404, detail="Key not found or expired")
    return value
