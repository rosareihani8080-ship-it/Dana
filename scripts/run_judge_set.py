import json
import chromadb
from dana.agent import ask

judge_set = json.load(open("data/eval/judge_set.json", encoding="utf-8"))

client = chromadb.PersistentClient(path="chroma_db")
col = client.get_collection("dana_wiki")

OUT = "evaluation/results/answers.json"
results = []

def save():
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

for i, item in enumerate(judge_set):
    try:
        answer, sources = ask(item["question"])
        ids = list(dict.fromkeys(s["id"] for s in sources))   # حذف تکراری، با حفظ ترتیب
        chunks = []
        if ids:
            res = col.get(ids=ids)
            doc_by_id = dict(zip(res["ids"], res["documents"]))
            chunks = [{"id": i_, "text": doc_by_id[i_]} for i_ in ids if i_ in doc_by_id]
        results.append({**item, "answer": answer or "", "chunks": chunks, "error": None})
    except Exception as e:
        results.append({**item, "answer": "", "chunks": [], "error": str(e)})
    print(i + 1, "/", len(judge_set))
    if (i + 1) % 10 == 0:
        save()

save()
print("done")