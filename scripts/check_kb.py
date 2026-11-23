import json

def norm(s):
    for ch in (" ", "\u200c", "\u0654"):
        s = s.replace(ch, "")
    return s

chunks = json.load(open("data/processed/all_chunks.json", encoding="utf-8"))
train = json.load(open("data/raw/train.json", encoding="utf-8"))
test = json.load(open("data/raw/test.json", encoding="utf-8"))

kb_titles = {norm(c["title"]) for c in chunks}
train_titles = {norm(a["title"]) for a in train["data"]}
test_titles = {norm(a["title"]) for a in test["data"]}

n_q = sum(len(p["qas"]) for a in test["data"] for p in a["paragraphs"])

print("مقاله‌های پایگاه دانش:", len(kb_titles))
print("عنوان‌های train:", len(train_titles))
print("عنوان‌های test:", len(test_titles))
print("test ∩ پایگاه دانش:", len(test_titles & kb_titles))
print("test ∩ train:", len(test_titles & train_titles))
print("تعداد سؤال‌های test:", n_q)

missing = test_titles - kb_titles
print("مقاله‌های test که در پایگاه نیستن:", missing)
n_missing = sum(len(p["qas"]) for a in test["data"]
                if norm(a["title"]) in missing for p in a["paragraphs"])
print("تعداد سؤال‌های این مقاله‌ها:", n_missing)

art_text = {}
for c in chunks:
    t = norm(c["title"])
    art_text[t] = art_text.get(t, "") + norm(c["text"])

found = total = 0
for a in test["data"]:
    t = norm(a["title"])
    if t not in art_text:
        continue
    for p in a["paragraphs"]:
        for qa in p["qas"]:
            total += 1
            if any(norm(x["text"]) in art_text[t] for x in qa.get("answers", [])):
                found += 1
print("پاسخ داخل متن پایگاه:", found, "از", total)