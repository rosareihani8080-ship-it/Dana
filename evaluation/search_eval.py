import json
import chromadb
import sys

from dana.rag import retrieve_hybrid
from dana.config import CHROMA_DIR, EVAL_PATH, RESULTS_DIR
from sentence_transformers import SentenceTransformer

e5 = SentenceTransformer("intfloat/multilingual-e5-small")  #دریافت متن و تبدیل ان به بردار عددی
client = chromadb.PersistentClient(path=str(CHROMA_DIR))
COLLECTION = sys.argv[1] if len(sys.argv) > 1 else "dana_wiki"
MODE = sys.argv[2] if len(sys.argv) > 2 else "semantic"
collection = client.get_collection(COLLECTION)

def search(question, k=5):
    if MODE == "hybrid":
        chunks = retrieve_hybrid(question, k)
        return {
            "metadatas": [[{"title": c["title"]} for c in chunks]], #دیکشنری تایتل 
            "documents": [[c["text"] for c in chunks]], #دیکشنری متن چانک
        }
    vec = e5.encode(["query: " + question], normalize_embeddings=True)
    return collection.query(query_embeddings=vec.tolist(), n_results=k)


with open(EVAL_PATH, "r", encoding="utf-8") as f:
    sample = json.load(f)

def norm(t):
    for ch in ["\u200c", " ", "\u0654", "\u0652", "\u064e", "\u064f", "\u0650"]:
        t = t.replace(ch, "")
    t = t.replace("ي", "ی").replace("ك", "ک")
    return t


def find_rank(item, k=10):
    res = search(item["question"], k) # ده نتیجه اول ایتم را در RES ذخیره میکنیم 
    titles = [norm(m["title"]) for m in res["metadatas"][0]]
    target = norm(item["title"])
    if target in titles:
        return titles.index(target) + 1
    return None

def find_rank_strict(item, k=10):
    res = search(item["question"], k)
    target = norm(item["title"])
    answer = norm(item["answer"])
    for i in range(len(res["documents"][0])):
        title = norm(res["metadatas"][0][i]["title"])
        doc = norm(res["documents"][0][i])
        if title == target and answer in doc:
            return i + 1
    return None

def report(ranks, name):
    n = len(ranks)
    print("=====", name, "=====")
    for k in [1, 3, 5, 10]:
        hits = sum(1 for r in ranks if r is not None and r <= k)
        print(f"Hit@{k}:", hits / n)
    rr = [1 / r if r is not None else 0 for r in ranks]
    print("MRR:", sum(rr) / n)


ranks_title = [find_rank(item) for item in sample]
ranks_strict = [find_rank_strict(item) for item in sample]

report(ranks_title, "فقط عنوان")
report(ranks_strict, "عنوان + جواب داخل chunk")
results = {
    "n_questions": len(sample),
    "title_only": {
        f"hit@{k}": sum(1 for r in ranks_title if r is not None and r <= k) / len(sample)
        for k in [1, 3, 5, 10]
    },
    "title_and_answer": {
        f"hit@{k}": sum(1 for r in ranks_strict if r is not None and r <= k) / len(sample)
        for k in [1, 3, 5, 10]
    },
}

with open(RESULTS_DIR / f"eval_results_{COLLECTION}_{MODE}.json", "w", encoding="utf-8") as f:    json.dump(results, f, ensure_ascii=False, indent=2)

print("نتیجه ذخیره شد.")