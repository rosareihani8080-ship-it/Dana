import sys
import json
import chromadb
from sentence_transformers import SentenceTransformer
#سه ورودی OVERLAP,اسم کالکشن و.. رو از ترمینال میگیرد
size = int(sys.argv[1])
overlap = int(sys.argv[2])
name = sys.argv[3]

e5 = SentenceTransformer("intfloat/multilingual-e5-small")


def chunk_text(text, size, overlap):
    words = text.split()
    step = size - overlap
    chunks = []
    for start in range(0, len(words), step):
        piece = words[start : start + size]
        chunks.append(" ".join(piece))
    return chunks


with open("articles_clean.json", "r", encoding="utf-8") as f:
    articles = json.load(f)

texts = []
titles = []
for a in articles:
    for c in chunk_text(a["text"], size, overlap):
        texts.append(c)
        titles.append(a["title"])

print("تعداد chunk:", len(texts))

vectors = e5.encode(
    ["passage: " + t for t in texts],
    batch_size=32,
    normalize_embeddings=True,
    show_progress_bar=True,
)

client = chromadb.PersistentClient(path="chroma_db")
collection = client.create_collection(name)

for i in range(0, len(texts), 1000):
    collection.add(
        ids=[str(j) for j in range(i, min(i + 1000, len(texts)))],
        documents=texts[i : i + 1000],
        metadatas=[{"title": t} for t in titles[i : i + 1000]],
        embeddings=vectors[i : i + 1000].tolist(),
    )

print("collection ساخته شد:", name)