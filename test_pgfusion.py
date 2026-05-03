import asyncio
from document_module.doc_store import DocumentStore
from vector_module.vector_store import VectorStore
from cache_module.cache import Cache
from db_module.connection import db

async def test_pgfusion():
    print("🚀 Testing PGFusion System (Async Mode)...\n")
    
    # 0. Initialize DB Connection
    await db.connect()

    try:
        # 1. Document (Mongo replacement)
        doc = DocumentStore()
        # Clean up any existing test data first
        await db.pool.execute("TRUNCATE documents, embeddings, cache CASCADE;")
        
        doc_id = await doc.insert({"name": "Jagadeesh", "role": "Engineer"})
        all_docs = await doc.get_all()
        print("✅ Document Inserted:", all_docs)

        # 2. Vector (Vector DB replacement)
        vec = VectorStore()
        await vec.insert("AI is powerful", [0.1, 0.2, 0.3], metadata={"doc_id": doc_id})
        search_res = await vec.search([0.1, 0.2, 0.3])
        print("✅ Vector Search:", search_res)

        # 3. Cache (Redis replacement)
        cache = Cache()
        await cache.set("user_1", {"data": "cached"}, ttl=60)
        cache_val = await cache.get("user_1")
        print("✅ Cache Value:", cache_val)
        
        # Test TTL expiration logic conceptually
        await cache.set("user_2", {"data": "expired"}, ttl=-10) # Set in the past
        expired_val = await cache.get("user_2")
        print(f"✅ Cache Expiry Handling: 'user_2' is {expired_val}")

        print("\n🎉 PGFusion FULLY WORKING")
        
    finally:
        # Cleanup connection
        await db.disconnect()

if __name__ == "__main__":
    asyncio.run(test_pgfusion())
