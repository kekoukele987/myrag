from langchain_text_splitters import RecursiveCharacterTextSplitter

text = """员工请假制度：
员工因个人原因需要请假的，应当提前向直属领导提交请假申请。
请假申请经过批准后，方可离岗。
特殊情况下，员工无法提前申请的，应当及时电话通知直属领导。"""

splitter = RecursiveCharacterTextSplitter(
    chunk_size=50,
    chunk_overlap=10
)

chunks = splitter.split_text(text)

for i, chunk in enumerate(chunks):
    print(f"\nChunk {i}:")
    print(chunk)
    print("长度：", len(chunk))