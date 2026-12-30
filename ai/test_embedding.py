import ollama
import numpy as np

texts = [
    "员工请假需要提前申请",
    "员工请假必须获得领导批准",
    "公司每年组织员工旅游"
]

# 一次性生成三个文本的向量
response = ollama.embed(
    model="bge-m3",
    input=texts
)

vectors = response["embeddings"]

# 计算余弦相似度
def cosine_similarity(a, b):
    a = np.array(a)
    b = np.array(b)

    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


# 分别计算 A-B、A-C
similarity_ab = cosine_similarity(vectors[0], vectors[1])
similarity_ac = cosine_similarity(vectors[0], vectors[2])

print("A 和 B 的相似度：", similarity_ab)
print("A 和 C 的相似度：", similarity_ac)