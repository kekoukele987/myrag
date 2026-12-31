def rrf(rankings, k=60):
    scores = {}

    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):

            if doc_id not in scores:
                scores[doc_id] = 0

            scores[doc_id] += 1 / (k + rank)

    return scores


bm25_results = ["A", "B", "C"]
chroma_results = ["B", "C", "A"]

rankings = [
    bm25_results,
    chroma_results
]

result = rrf(rankings)

print("RRF 原始分数：", result)

sorted_results = sorted(
    result.items(),
    key=lambda item: item[1],
    reverse=True
)

for doc_id, score in sorted_results:
    print(doc_id, score)