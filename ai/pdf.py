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
    chunk_size=300,
    chunk_overlap=50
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

chroma_client = chromadb.PersistentClient(
    path="./chroma_db"
)

chroma_client.delete_collection("employee_knowledge_cosine")

collection_cosine = chroma_client.get_or_create_collection(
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



context = "\n".join(results["documents"][0])

prompt = f"""
请根据下面的参考资料回答问题。

参考资料：
{context}

问题：
{query_text}

如果参考资料没有相关信息，请明确说明，不要编造。
"""

print(prompt)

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


print("========== 检索结果 ==========")

for i, text in enumerate(results["documents"][0]):

    metadata = results["metadatas"][0][i]
    distance = results["distances"][0][i]

    print(f"\n========== 检索结果 {i + 1} ==========")
    print("文本：", text)
    print("来源：", metadata["source"])
    print("Chunk：", metadata["chunk_id"])
    print("距离：", distance)