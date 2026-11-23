import json

with open("train.json", "r", encoding="utf-8") as f:
    data = json.load(f)

eval_set = []

for article in data["data"]:
    title = article["title"]
    for paragraph in article["paragraphs"]:
        for qa in paragraph["qas"]:
            if qa["is_impossible"]:
                continue
            eval_set.append({
                "question": qa["question"],
                "title": title,
                "answer": qa["answers"][0]["text"],
            })

print("تعداد سؤال‌ها:", len(eval_set))
print(eval_set[0]) 

#سه حلقه تو در تو در مقاله ها . پاراگراف های هر مقاله .سوال های هر پاراگراف 

import random

random.seed(42)
sample = random.sample(eval_set, 1000)

with open("eval_sample_1000.json", "w", encoding="utf-8") as f:
    json.dump(sample, f, ensure_ascii=False, indent=2)

print("نمونه ذخیره شد:", len(sample))