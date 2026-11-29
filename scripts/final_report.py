import csv
import json

# شماره‌ی موردها در فهرست peek_unchecked.py (قضاوت دستی)
WRONG_REAL = [1, 2, 16, 19, 37, 67, 69, 103]
AMBIGUOUS = [31, 41, 47, 54, 104]

with open("evaluation/results/train_judged.json", "r", encoding="utf-8") as f:
    rows = json.load(f)

unchecked = [r for r in rows if r["verdict"] == "unchecked"]
assert len(unchecked) == 104, "فایل عوض شده و شماره‌ها معتبر نیستند"

errors = []


def add(r, kind):
    errors.append({"نوع": kind, "id": r["id"], "سوال": r["question"],
                   "مرجع": r["gold"], "جواب چت‌بات": r["answer"]})


for r in rows:
    if r["verdict"] == "no_answer":
        add(r, "پاسخی پیدا نشد")
for i, r in enumerate(unchecked, 1):
    if i in WRONG_REAL:
        add(r, "جواب غلط")
    elif i in AMBIGUOUS:
        add(r, "سوال مبهم یا مرجع مشکوک")

n = len(rows)
simple = sum(r["verdict"] == "simple_correct" for r in rows)
manual = len(unchecked) - len(WRONG_REAL) - len(AMBIGUOUS)
correct = simple + manual
no_answer = sum(r["verdict"] == "no_answer" for r in rows)
wrong = len(WRONG_REAL)
ambiguous = len(AMBIGUOUS)
total_err = wrong + ambiguous + no_answer

p = correct / n
margin = 1.96 * (p * (1 - p) / n) ** 0.5
pct = lambda x: f"{100 * x / n:.1f}%"

print(f"کل سوال‌های ارزیابی‌شده: {n}\n")
print(f"درست - تطبیق خودکار:      {simple:4d}  {pct(simple)}")
print(f"درست - بررسی دستی:        {manual:4d}  {pct(manual)}")
print(f"درست (جمع):               {correct:4d}  {pct(correct)}\n")
print(f"غلط - جواب نادرست:        {wrong:4d}  {pct(wrong)}")
print(f"غلط - پاسخی پیدا نشد:      {no_answer:4d}  {pct(no_answer)}")
print(f"غلط - سوال مبهم/مشکوک:     {ambiguous:4d}  {pct(ambiguous)}")
print(f"خطا (جمع):                {total_err:4d}  {pct(total_err)}\n")
print(f"حاشیه‌ی خطای نمونه‌گیری: ±{100 * margin:.1f}%")

with open("evaluation/results/final_errors.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["نوع", "id", "سوال", "مرجع", "جواب چت‌بات"])
    w.writeheader()
    w.writerows(errors)
print(f"\nفهرست {len(errors)} خطا در evaluation/results/final_errors.csv ذخیره شد")