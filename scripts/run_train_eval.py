import json
import sys
import time

from dana.agent import chat
from concurrent.futures import ThreadPoolExecutor, as_completed

BATCH_SIZE = 500
OUT = "evaluation/results/train_answers.jsonl"

batch_no = int(sys.argv[1])
limit = int(sys.argv[2]) if len(sys.argv) > 2 else BATCH_SIZE
WORKERS = int(sys.argv[3]) if len(sys.argv) > 3 else 1

with open("data/eval/train_shuffled.json", "r", encoding="utf-8") as f:
    items = json.load(f)

batch = items[batch_no * BATCH_SIZE:(batch_no + 1) * BATCH_SIZE][:limit]

# سوال‌هایی که قبلاً انجام شده‌اند
done = set()
try:
    with open(OUT, "r", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if not r["error"]:
                done.add(r["id"])
except FileNotFoundError:
    pass

todo = [it for it in batch if it["id"] not in done]
print(f"دسته {batch_no}: {len(todo)} سوال مانده از {len(batch)}")


def run_one(it):
    t0 = time.perf_counter()
    try:
        answer, sources = chat(it["question"], [])
        err = None
    except Exception as e:
        answer, sources, err = None, None, str(e)
    sec = time.perf_counter() - t0
    return {**it, "model_answer": answer, "sources": sources,
            "error": err, "seconds": round(sec, 2)}


with open(OUT, "a", encoding="utf-8") as out, \
        ThreadPoolExecutor(max_workers=WORKERS) as pool:
    futures = [pool.submit(run_one, it) for it in todo]
    for i, fut in enumerate(as_completed(futures), 1):
        record = fut.result()
        out.write(json.dumps(record, ensure_ascii=False) + "\n")
        out.flush()
        print(f"{i}/{len(todo)}  {record['seconds']}s")
