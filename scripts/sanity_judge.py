import json
from judge_answers import judge

res = json.load(open("evaluation/results/judged.json", encoding="utf-8"))
items = [r for r in res if r["type"] == "in_kb" and r["judge"]["verdict"] == "faithful"][:10]

bad = 0
for i, r in enumerate(items):
    wrong_answer = items[(i + 1) % len(items)]["answer"]   # پاسخ سؤال بعدی
    v = judge(r["question"], r["chunks"], wrong_answer)["verdict"]
    print(i + 1, v)
    if v == "unfaithful":
        bad += 1

print("داور از ۱۰ پاسخ اشتباه، این تعداد رو گرفت:", bad)