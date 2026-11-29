import json
from concurrent.futures import ThreadPoolExecutor

from dana.agent import client, MODEL

N = 1000
USE_JUDGE = False  # برای روشن کردن قاضی (نیاز به اعتبار API دارد) True کن

RESULTS = "evaluation/results/train_answers.jsonl"
OUT = "evaluation/results/train_judged.json"


def norm(s):
    s = s.replace("\u200c", "").replace(" ", "")
    s = s.replace("ي", "ی").replace("ك", "ک")
    table = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
    return s.translate(table).lower()


def judge(question, gold, model_answer):
    prompt = (
        "سوال: " + question + "\n"
        "پاسخ درست مرجع: " + gold + "\n"
        "پاسخ چت‌بات: " + model_answer + "\n\n"
        "آیا پاسخ چت‌بات از نظر معنی با پاسخ مرجع سازگار است؟ "
        "فقط یک کلمه بنویس: درست یا غلط."
    )
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )
    text = resp.choices[0].message.content.strip()
    if "غلط" in text:
        return "wrong"
    if "درست" in text:
        return "correct"
    return "unknown"


with open("data/eval/train_shuffled.json", "r", encoding="utf-8") as f:
    items = json.load(f)[:N]

results = {}
with open(RESULTS, "r", encoding="utf-8") as f:
    for line in f:
        r = json.loads(line)
        if not r["error"]:
            results[r["id"]] = r

rows = []
missing = 0
for it in items:
    r = results.get(it["id"])
    if r is None:
        missing += 1
        continue
    ans = r["model_answer"] or ""
    if "پاسخی پیدا نشد" in ans:
        verdict = "no_answer"
    elif norm(it["answer"]) in norm(ans):
        verdict = "simple_correct"
    else:
        verdict = None
    rows.append({"id": it["id"], "question": it["question"], "gold": it["answer"],
                 "answer": ans, "verdict": verdict})

todo = [r for r in rows if r["verdict"] is None]
print(f"به قاضی می‌رود: {len(todo)} از {len(rows)}")

if USE_JUDGE:
    with ThreadPoolExecutor(max_workers=8) as pool:
        outs = list(pool.map(lambda r: judge(r["question"], r["gold"], r["answer"]), todo))
    for r, v in zip(todo, outs):
        r["verdict"] = v
else:
    for r in todo:
        r["verdict"] = "unchecked"

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)

n = len(rows)
count = lambda v: sum(r["verdict"] == v for r in rows)
correct = count("simple_correct") + count("correct")
print(f"\nسوال‌های بدون نتیجه: {missing}")
print(f"ارزیابی شده: {n}")
print(f"درست (سنجش ساده): {count('simple_correct')}")
print(f"درست (قاضی): {count('correct')}")
print(f"غلط (قاضی): {count('wrong')}")
print(f"«پاسخی پیدا نشد»: {count('no_answer')}")
print(f"بررسی‌نشده: {count('unchecked')}")
print(f"نامشخص: {count('unknown')}")
print(f"\nدرصد درست (حد پایین): {100 * correct / n:.1f}%")
print(f"درصد خطا (حد بالا): {100 * (n - correct) / n:.1f}%")