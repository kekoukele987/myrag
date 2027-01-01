from sentence_transformers import CrossEncoder

model = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)

query = "What are the rules for employee leave?"

documents = [
    "Employees must apply for leave in advance and obtain approval.",
    "The company organizes employee travel every year.",
    "Employees must submit a leave application according to company rules."
]

pairs = []

for doc in documents:
    pairs.append((query, doc))

scores = model.predict(pairs)

print(scores)

# 获取分数从高到低的索引
rerank_indices = scores.argsort()[::-1]

print("\nRerank 排序结果：")

for index in rerank_indices:
    print("分数：", scores[index])
    print("文本：", documents[index])
    print("-" * 50)