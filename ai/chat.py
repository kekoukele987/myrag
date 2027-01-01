import chromadb

from sentence_transformers import CrossEncoder

reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)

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

import jieba
from rank_bm25 import BM25Okapi

# 从 Chroma 获取全部 Chunk
all_data = collection_cosine.get(
    include=["documents", "metadatas"]
)

# 提取文本和 ID
bm25_documents = all_data["documents"]
bm25_ids = all_data["ids"]

# 中文分词
tokenized_docs = []

for doc in bm25_documents:
    words = jieba.lcut(doc)
    tokenized_docs.append(words)

# 创建 BM25 索引
bm25 = BM25Okapi(tokenized_docs)

print("BM25 文档数量：", len(bm25_documents))
print("BM25 索引数量：", len(tokenized_docs))
    

import ollama

# 用户提问
query_text = "网站的开发、运营、推广和业务四个阶段分别负责什么？"


# BM25 关键词检索
query_tokens = jieba.lcut(query_text)

bm25_scores = bm25.get_scores(query_tokens)

# 获取 BM25 得分最高的 3 个文档索引
import numpy as np

top_k = 3

bm25_top_indices = np.argsort(bm25_scores)[::-1][:top_k]

print("\nBM25 检索结果：")

for index in bm25_top_indices:
    print("文档 ID：", bm25_ids[index])
    print("BM25 分数：", bm25_scores[index])
    print("文档内容：", bm25_documents[index])
    print("-" * 50)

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

chroma_ids = results["ids"][0]

print("\nChroma 检索结果：")

for rank, doc_id in enumerate(chroma_ids, start=1):
    print("排名：", rank)
    print("文档 ID：", doc_id)

# 打印检索结果
# for i, text in enumerate(results["documents"][0]):
#     print(f"\n========== 检索结果 {i + 1} ==========")
#     print("文本：", text)
#     print("来源：", results["metadatas"][0][i]["source"])
#     print("距离：", results["distances"][0][i])
    
    


def rrf(rankings, k=60):
    scores = {}

    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):

            if doc_id not in scores:
                scores[doc_id] = 0

            scores[doc_id] += 1 / (k + rank)

    return scores

# BM25 排名：将索引转换为 Chroma 文档 ID
bm25_ranking = [
    bm25_ids[index]
    for index in bm25_top_indices
]

# Chroma 排名
chroma_ranking = results["ids"][0]

# RRF 融合
rankings = [bm25_ranking, chroma_ranking]

rrf_scores = rrf(rankings)

# 按 RRF 分数从高到低排序
final_ranking = sorted(
    rrf_scores.items(),
    key=lambda item: item[1],
    reverse=True
)

print("\nRRF 融合结果：")

for doc_id, score in final_ranking:
    print("文档 ID：", doc_id)
    print("RRF 分数：", score)
    
# 提取最终排名中的文档 ID
final_ids = []

for doc_id, score in final_ranking:
    final_ids.append(doc_id)

# 根据 ID 从 Chroma 获取对应文本
final_results = collection_cosine.get(
    ids=final_ids,
    include=["documents", "metadatas"]
)

# 建立 ID 与文本的对应关系
documents_by_id = dict(
    zip(final_results["ids"], final_results["documents"])
)

# 严格按照 RRF 排名组织参考资料
# context = "\n\n".join(
#     documents_by_id[doc_id]
#     for doc_id in final_ids
# )

# 构造 Rerank 输入
pairs = []

for doc_id in final_ids:
    doc = documents_by_id[doc_id]
    pairs.append((query_text, doc))

# Cross-Encoder 计算相关性分数
rerank_scores = reranker.predict(pairs)

# 根据分数从高到低排序
rerank_indices = rerank_scores.argsort()[::-1]

#1. 设置 top_n = 2。
# 2. 创建 reranked_ids，只保存 Rerank 排名前两名的文档 ID。
top_n = 3
reranked_ids = [final_ids[i] for i in rerank_indices[:top_n]]

reranked_context = "\n\n".join(
    documents_by_id[doc_id]
    for doc_id in reranked_ids
)

print("\nRerank 排序结果：")

for index in rerank_indices:
    print("文档 ID：", final_ids[index])
    print("相关性分数：", rerank_scores[index])
    print("文档内容：", documents_by_id[final_ids[index]])
    print("-" * 50)

print("\n最终参考资料：")
print(reranked_context)

prompt = f"""
请严格根据下面的参考资料回答问题。

参考资料：
{reranked_context}

问题：
{query_text}

回答要求：
1. 按照开发、运营、推广、业务四个阶段分别回答。
2. 尽量保留参考资料中的关键细节和数字。
3. 不要添加参考资料中没有的信息。
4. 如果某个阶段没有找到相关信息，请明确说明。
"""

from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

deepseek_client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

response = deepseek_client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "user", "content": prompt}
    ]
)

answer = response.choices[0].message.content

print("AI 回答：")
print(answer)