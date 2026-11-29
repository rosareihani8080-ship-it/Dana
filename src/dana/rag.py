import os
import chromadb 

from .config import ENV_PATH, CHROMA_DIR 
from dotenv import load_dotenv
from openai import OpenAI
from sentence_transformers import SentenceTransformer
from .bm25 import bm25_search

load_dotenv( 
    ENV_PATH,
    override=True,
    encoding="utf-8-sig",
)

llm = OpenAI(
    api_key=os.getenv("GAPGPT_API_KEY"),
    base_url=os.getenv("GAPGPT_BASE_URL"),
)

model = SentenceTransformer("intfloat/multilingual-e5-small")
client = chromadb.PersistentClient(path=str(CHROMA_DIR))
col = client.get_collection("dana_wiki")


def retrieve(question, k=4):  #با روش جست و جو معنایی مربوط ترین چانک رو پیدا کن 
    vec = model.encode("query: " + question, normalize_embeddings=True)
    res = col.query(query_embeddings=[vec.tolist()], n_results=k)
    chunks = []
    for text, meta in zip(res["documents"][0], res["metadatas"][0]):
        chunks.append({"title": meta["title"], "text": text})
    return chunks

def retrieve_hybrid(question, k=4, pool=20, rrf_k=60): #جست و جو ترکیبی 
    vec = model.encode("query: " + question, normalize_embeddings=True)
    res = col.query(query_embeddings=[vec.tolist()], n_results=pool)
    sem = [
        {"id": i, "title": m["title"], "text": t}
        for i, t, m in zip(res["ids"][0], res["documents"][0], res["metadatas"][0])
    ]
    lex = bm25_search(question, k=pool)

    scores, items = {}, {}
    for ranking in (sem, lex):
        for rank, c in enumerate(ranking, start=1):
            scores[c["id"]] = scores.get(c["id"], 0) + 1 / (rrf_k + rank) #rff
            items[c["id"]] = {"id": c["id"], "title": c["title"], "text": c["text"]}
    best = sorted(scores, key=scores.get, reverse=True)[:k]
    return [items[i] for i in best]


def build_prompt(question, chunks):
    parts = []
    for i, c in enumerate(chunks, start=1):
        parts.append(f"[{i}] (مقاله: {c['title']})\n{c['text']}")
    context = "\n\n".join(parts)

    prompt = f"""شما دستیار دانا هستید و فقط از روی منابع زیر جواب می‌دهید.

قوانین:
۱. فقط از اطلاعات داخل منابع استفاده کن، نه از حافظهٔ خودت.
۲. هر جمله از جواب را با شمارهٔ منبع مشخص کن، مثل [۱].
۳. اگر جواب در منابع نبود، فقط بگو: «در منابع پاسخی پیدا نشد.»
۴. جواب را کوتاه و به فارسی بنویس.
۵. اگر کاربر فقط سلام یا احوال‌پرسی کرد، مؤدبانه و کوتاه جواب بده و بگو که می‌توانی دربارهٔ موضوعات ویکی‌پدیا کمک کنی. در این حالت به منبع نیازی نیست.
منابع:
{context}

سؤال: {question}

جواب:"""
    return prompt


def answer(question, k=4):
    chunks = retrieve(question, k)
    prompt = build_prompt(question, chunks)
    resp = llm.chat.completions.create(
        model=os.getenv("GAPGPT_MODEL"),
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )
    return resp.choices[0].message.content, chunks


if __name__ == "__main__":
    print("دانا آماده است. برای خروج بنویسید: خروج")
    while True:
        q = input("\nسؤال شما: ").strip()
        if q == "خروج":
            break
        if not q:
            continue
        reply, chunks = answer(q)
        print("\nجواب:", reply)
        print("منابع:", ", ".join(f"[{i}] {c['title']}" for i, c in enumerate(chunks, start=1)))
