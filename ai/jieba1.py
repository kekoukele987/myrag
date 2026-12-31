import jieba
from rank_bm25 import BM25Okapi

documents = [
    "员工请假需要提前申请",
    "员工请假必须获得领导批准",
    "公司每年组织员工旅游"
]

documents = [
    "员工请假需要提前申请",
    "员工请假必须获得领导批准",
    "员工员工员工员工员工旅游"
]



tokenized_docs = []

for doc in documents:
    words = jieba.lcut(doc)
    tokenized_docs.append(words)

print(tokenized_docs)

bm25 = BM25Okapi(tokenized_docs)

query = "员工请假"
query = "员工 旅游"
query = "员工"
query = "员工请假"

query_tokens = jieba.lcut(query)

scores = bm25.get_scores(query_tokens)

print(scores)

best_index = scores.argmax()

print("最相关的文档下标：", best_index)
print("最相关的文档内容：", documents[best_index])

print("k1 =", bm25.k1)
print("b =", bm25.b)


import numpy as np

top_k = 3

top_indices = np.argsort(scores)[::-1][:top_k]

for index in top_indices:
    print("分数：", scores[index])
    print("文档：", documents[index])