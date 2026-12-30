import chromadb
import ollama

# 1. 创建数据库
client = chromadb.PersistentClient(
    path="./chroma_db"
)

# 2. 创建集合
collection = client.get_or_create_collection(
    name="employee_knowledge"
)

# 3. 准备一条文本
text = "员工请假需要提前向直属领导提交申请"

# 4. 使用 Ollama 生成向量
response = ollama.embed(
    model="bge-m3",
    input=text
)

vector = response["embeddings"][0]
print("文本向量：", vector)

print(type(vector))
print(len(vector))
print(vector[0])
print(vector[1])

# # 5. 添加到 Chroma
# collection.add(
#     ids=["chunk_001"],
#     documents=[text],
#     embeddings=[vector],
#     metadatas=[{
#         "source": "易速鲜花员工手册.pdf",
#         "chunk_id": 0
#     }]
# )

print("数据添加成功！")
print("当前数据数量：", collection.count())