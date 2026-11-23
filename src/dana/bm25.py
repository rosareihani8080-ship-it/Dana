import re
import chromadb

from rank_bm25 import BM25Okapi

from .config import CHROMA_DIR


_FIX = str.maketrans({
    "ي": "ی", "ك": "ک", "ۀ": "ه", "\u200c": " ",
    "٠": "0", "١": "1", "٢": "2", "٣": "3", "٤": "4",
    "٥": "5", "٦": "6", "٧": "7", "٨": "8", "٩": "9",
    "۰": "0", "۱": "1", "۲": "2", "۳": "3", "۴": "4",
    "۵": "5", "۶": "6", "۷": "7", "۸": "8", "۹": "9",
})


def tokenize(text):
    text = re.sub(r"[\u064B-\u0652]", "", text)
    text = text.translate(_FIX).lower()
    return re.findall(r"\w+", text)

_col = chromadb.PersistentClient(path=str(CHROMA_DIR)).get_collection("dana_wiki")
_data = _col.get(include=["documents", "metadatas"])    #همه چانک هارو میخواند 
ids = _data["ids"]
docs = _data["documents"]
metas = _data["metadatas"]

bm25 = BM25Okapi([tokenize(m["title"] + " " + d) for d, m in zip(docs, metas)])  #ایندکس را از رم میخواند 

def bm25_search(question, k=6):
    scores = bm25.get_scores(tokenize(question))
    top = scores.argsort()[::-1][:k]
    return [
        {"id": ids[i], "title": metas[i]["title"], "text": docs[i], "score": float(scores[i])}
        for i in top
    ]


if __name__ == "__main__":
    for q in ["استاندارد رمزنگاری پیشرفته چیست؟", "آتشفشان وزوویوس در چه سالی فوران کرد؟"]:
        print("\n", q)
        for r in bm25_search(q):
            print(f"  {r['score']:.1f} | {r['title']} | {r['text'][:60]}")