import json
import random

BATCH_SIZE = 500

with open("data/raw/train.json", "r", encoding="utf-8") as f:
    data = json.load(f)

items = []
for article in data["data"]:
    title = article["title"]
    for para in article["paragraphs"]:
        for qa in para["qas"]:
            if qa.get("is_impossible") or not qa["answers"]:
                continue
            items.append({
                "id": qa["id"],
                "question": qa["question"],
                "title": title,
                "answer": qa["answers"][0]["text"],
            })

print("تعداد کل سوال‌ها:", len(items))

random.Random(42).shuffle(items)

with open("data/eval/train_shuffled.json", "w", encoding="utf-8") as f:
    json.dump(items, f, ensure_ascii=False)

batches = [items[i:i + BATCH_SIZE] for i in range(0, len(items), BATCH_SIZE)]
print("تعداد دسته‌ها:", len(batches))
print("اندازه‌ی آخرین دسته:", len(batches[-1]))