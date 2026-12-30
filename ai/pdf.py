from pathlib import Path
from pypdf import PdfReader
from docx import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

pdf_text = ""
docx_text = ""


# 相对路径是相对“当前工作目录”解析的，不是相对脚本所在目录。
# 用 __file__ 把路径绑定到本脚本所在目录，从任何目录运行都能读到。
pdf_path = Path(__file__).with_name("易速鲜花员工手册.pdf")

reader = PdfReader(pdf_path)


for page in reader.pages:
    pdf_text += (page.extract_text() or "") + "\n\n"

# print(pdf_text)

# print("PDF 页数：", len(reader.pages))
# print("提取文字长度：", len(pdf_text))
# print("提取文字前 500 个字符：", pdf_text[:500])


docx_path = Path(__file__).with_name("易速鲜花运营指南.docx")

doc = Document(docx_path)

docx_text = ""

for paragraph in doc.paragraphs:
    docx_text += paragraph.text + "\n"

# 提取表格
for table in doc.tables:
    for row in table.rows:
        row_text = []
        for cell in row.cells:
            row_text.append(cell.text)

        docx_text += " | ".join(row_text) + "\n"

# print(docx_text)

documents = {
    # "易速鲜花员工手册.pdf": pdf_text,
    "易速鲜花运营指南.docx": docx_text
    }

all_chunks = []

splitter = RecursiveCharacterTextSplitter(
    chunk_size=50,
    chunk_overlap=10
)

for filename, content in documents.items():

    chunks = splitter.split_text(content)
    print(f"{filename}：生成了 {len(chunks)} 个 Chunk")

    for chunk_id, chunk in enumerate(chunks):

        all_chunks.append({
            "text": chunk,
            "metadata": {
                "source": filename,
                "chunk_id": chunk_id
            }
        })

print("总 Chunk 数量：", len(all_chunks))

print("\n第一个 Chunk：")
print(all_chunks[0])

texts = []

for chunk in all_chunks:
    texts.append(chunk["text"])

print("文本块数量：", len(texts))
print("第一个文本块：", texts[0])

import ollama

response = ollama.embed(
    model="bge-m3",
    input=texts
)

vectors = response["embeddings"]

print("向量数量：", len(vectors))
print("第一个向量维度：", len(vectors[0]))

ids = []

for i in range(len(all_chunks)):
    ids.append(f"chunk_{i}")
    

metadatas = []

for chunk in all_chunks:
    metadatas.append(chunk["metadata"])
    
import chromadb

client = chromadb.PersistentClient(
    path="./chroma_db"
)

# collection = client.get_or_create_collection(
#     name="employee_knowledge"
# )

collection_cosine = client.get_or_create_collection(
    name="employee_knowledge_cosine",
    metadata={"hnsw:space": "cosine"}
)

collection_cosine.add(
    ids=ids,
    documents=texts,
    embeddings=vectors,
    metadatas=metadatas
)

print("存储成功！")
print("数据库数据数量：", collection_cosine.count())


print("数据库总数量：", collection_cosine.count())

result = collection_cosine.get(
    include=["documents", "metadatas"]
)

print("实际取出的数量：", len(result["ids"]))

print("第一条记录：")
print("ID：", result["ids"][0])
print("文本：", result["documents"][0])
print("Metadata：", result["metadatas"][0])


query_text = "易速鲜花网站是做什么的？"

query_response = ollama.embed(
    model="bge-m3",
    input=query_text
)

query_vector = query_response["embeddings"][0]

print("问题向量维度：", len(query_vector))

results = collection_cosine.query(
    query_embeddings=[query_vector],
    n_results=3
)

print("距离：")

for distance in results["distances"][0]:
    print(distance)

print("匹配文本：")

for i, text in enumerate(results["documents"][0]):
    print(f"\n第 {i + 1} 条：")
    print(text)
    
import numpy as np


def cosine_similarity(a, b):
    a = np.array(a)
    b = np.array(b)

    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


    
# 文本1 和 文本2
print(cosine_similarity(vectors[0], vectors[1]))

# 文本1 和 文本3
print(cosine_similarity(vectors[0], vectors[2]))

# 文本2 和 文本3
print(cosine_similarity(vectors[1], vectors[2]))