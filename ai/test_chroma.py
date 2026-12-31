import chromadb

chroma_client = chromadb.PersistentClient(
    path="./chroma_db"
)

collection_cosine = chroma_client.get_or_create_collection(
    name="employee_knowledge_cosine",
    metadata={"hnsw:space": "cosine"}
)

print("数据库数量：", collection_cosine.count())