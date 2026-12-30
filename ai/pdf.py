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

documents = {"易速鲜花员工手册.pdf": pdf_text, "易速鲜花运营指南.docx": docx_text}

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
print(all_chunks[400])

