from FlagEmbedding import FlagReranker

# 加载中文、多语言 Reranker
reranker = FlagReranker(
    "BAAI/bge-reranker-base",
    use_fp16=False
)

query = "员工请假需要遵守什么规定？"

documents = [
    "员工请假需要提前申请，并获得领导批准。",
    "公司每年组织员工旅游，员工可以报名参加。",
    "员工请假必须按照公司规定提交申请。"
]

# 构造问题与文本对
pairs = []

for doc in documents:
    pairs.append([query, doc])

# 计算相关性分数
scores = reranker.compute_score(pairs)

print("Reranker 分数：")
print(scores)