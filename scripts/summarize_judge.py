import json
import random
from collections import Counter

res = json.load(open("evaluation/results/judged.json", encoding="utf-8"))
in_kb = [r for r in res if r["type"] == "in_kb"]

print("تعداد in_kb:", len(in_kb))
print(Counter(r["judge"]["verdict"] for r in in_kb))

print("\n=== موارد unfaithful ===")
for r in in_kb:
    if r["judge"]["verdict"] == "unfaithful":
        print("سؤال:", r["question"])
        print("پاسخ دانا:", r["answer"])
        print("دلیل داور:", r["judge"]["reason"])
        for c in r["chunks"]:
            print("  چانک:", c["text"][:300].replace("\n", " "))
        print("-" * 40)

print("\n=== ۳ نمونه‌ی faithful برای بازبینی دستی ===")
random.seed(1)
faithful = [r for r in in_kb if r["judge"]["verdict"] == "faithful"]
for r in random.sample(faithful, 3):
    print("سؤال:", r["question"])
    print("پاسخ دانا:", r["answer"][:250])
    print("دلیل داور:", r["judge"]["reason"])
    print("-" * 40)