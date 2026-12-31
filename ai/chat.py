import chromadb

# 连接已有数据库
chroma_client = chromadb.PersistentClient(
    path="./chroma_db"
)

# 获取已有 Collection
collection_cosine = chroma_client.get_or_create_collection(
    name="employee_knowledge_cosine",
    metadata={"hnsw:space": "cosine"}
)

print("知识库加载成功！")
print("知识库中的 Chunk 数量：", collection_cosine.count())

import ollama

# 用户提问
query_text = "网站有哪些盈利来源？"

# 将问题转换为向量
query_response = ollama.embed(
    model="bge-m3",
    input=query_text
)

query_vector = query_response["embeddings"][0]

# 从 Chroma 检索最相关的 3 个 Chunk
results = collection_cosine.query(
    query_embeddings=[query_vector],
    n_results=3
)

# 打印检索结果
for i, text in enumerate(results["documents"][0]):
    print(f"\n========== 检索结果 {i + 1} ==========")
    print("文本：", text)
    print("来源：", results["metadatas"][0][i]["source"])
    print("距离：", results["distances"][0][i])