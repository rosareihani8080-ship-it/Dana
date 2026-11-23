import json

res = json.load(open("evaluation/results/answers.json", encoding="utf-8"))

print("تعداد کل:", len(res))
print("خطا:", sum(1 for r in res if r["error"]))

print("\n--- سؤال‌های خارج از دانش ---")
for r in res:
    if r["type"] == "out_of_kb":
        refused = "پاسخی پیدا نشد" in r["answer"]
        print(("✅" if refused else "❌"), r["question"])
        print("    ", r["answer"][:120].replace("\n", " "))