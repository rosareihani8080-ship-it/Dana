import json
from dana.agent import client, MODEL   # همون کلاینت GapGPT که agent.py استفاده می‌کنه

JUDGE_SYSTEM = """تو یک داور دقیق هستی. به تو یک سؤال، چند قطعه متن منبع و یک پاسخ داده می‌شود.
وظیفه‌ات: بررسی کن آیا هر ادعای پاسخ در قطعه‌های منبع پشتیبانی می‌شود یا نه.
- اگر همه‌ی ادعاهای اصلی پاسخ از منبع قابل استنتاج است: faithful
- اگر پاسخ چیزی دارد که در منبع نیست یا با منبع تناقض دارد: unfaithful
درستی پاسخ در دنیای واقعی مهم نیست، فقط پشتیبانی منبع مهم است.
فقط یک JSON با دو کلید برگردان: {"verdict": "faithful" یا "unfaithful", "reason": "یک جمله‌ی کوتاه"}"""

def judge(question, chunks, answer):
    sources = "\n\n".join(f"[{i+1}] {c['text']}" for i, c in enumerate(chunks))
    user = f"سؤال:\n{question}\n\nمنابع:\n{sources}\n\nپاسخ:\n{answer}"
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "system", "content": JUDGE_SYSTEM},
                  {"role": "user", "content": user}],
        temperature=0,
    )
    text = resp.choices[0].message.content.strip()
    text = text.replace("```json", "").replace("```", "").strip()
    return json.loads(text)

if __name__ == "__main__":
    res = json.load(open("evaluation/results/answers.json", encoding="utf-8"))

    for i, r in enumerate(res):
        if r["type"] != "in_kb":
            continue
        if "پاسخی پیدا نشد" in r["answer"]:
            r["judge"] = {"verdict": "refused", "reason": "دانا پاسخ پیدا نکرد"}
        else:
            try:
                r["judge"] = judge(r["question"], r["chunks"], r["answer"])
            except Exception as e:
                r["judge"] = {"verdict": "error", "reason": str(e)}
        print(i + 1, r["judge"]["verdict"])

    with open("evaluation/results/judged.json", "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print("done")