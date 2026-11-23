import json
import numpy as np
import chromadb

from dana.config import CHUNKS_PATH, EMBEDDINGS_PATH, CHROMA_DIR

# ---- تنظیمات ----
DB_PATH = str(CHROMA_DIR)
COLLECTION_NAME = "dana_wiki"
BATCH_SIZE = 500


def load_data():
    with open(CHUNKS_PATH, encoding="utf-8") as f:
        chunks = json.load(f)
    embeddings = np.load(EMBEDDINGS_PATH)
    assert len(chunks) == len(embeddings), "تعداد چانک‌ها و بردارها برابر نیست!"
    return chunks, embeddings


def build_records(chunks):
    ids, documents, metadatas = [], [], []
    counter = {}
    for i, chunk in enumerate(chunks):
        title = chunk["title"]
        idx = counter.get(title, 0)
        counter[title] = idx + 1
        ids.append(f"chunk_{i}")
        documents.append(chunk["text"])
        metadatas.append({"title": title, "chunk_idx": idx})
    return ids, documents, metadatas


def main():
    chunks, embeddings = load_data()
    ids, documents, metadatas = build_records(chunks)

    client = chromadb.PersistentClient(path=DB_PATH)
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        configuration={"hnsw": {"space": "cosine"}},
    )

    total = len(ids)
    for start in range(0, total, BATCH_SIZE):
        end = start + BATCH_SIZE
        collection.upsert(
            ids=ids[start:end],
            embeddings=embeddings[start:end].tolist(),
            documents=documents[start:end],
            metadatas=metadatas[start:end],
        )
        print(f"{min(end, total)} / {total}")

    print("تعداد رکوردها در collection:", collection.count())


if __name__ == "__main__":
    main()