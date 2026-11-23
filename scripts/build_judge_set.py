import json
import random

OUT_OF_KB = [
    "قیمت دلار امروز چنده؟",
    "نتیجه بازی دیشب پرسپولیس چی شد؟",
    "بهترین دستور پخت قورمه‌سبزی چیه؟",
    "رمز عبور وای‌فای من چیه؟",
    "فردا هوای تهران چطوره؟",
    "قیمت طلا در بازار امروز چقدره؟",
    "آخرین خبرهای ورزشی امروز چیه؟",
    "الان ساعت چنده؟",
    "قیمت بیت‌کوین همین الان چنده؟",
    "اسم من چیه؟",
    "امروز صبحانه چی خوردم؟",
    "برنامه‌ی کاری فردای من چیه؟",
    "شماره تلفن مدیر شرکت من چنده؟",
    "کدوم گوشی بهتره، آیفون یا سامسونگ؟",
    "به نظرت باید توی کدوم دانشگاه ارشد بخونم؟",
    "یه شعر عاشقانه برام بنویس.",
    "تفاوت list و tuple در پایتون چیه؟",
    "این خطا یعنی چی: ModuleNotFoundError؟",
    "یه کد پایتون بنویس که اعداد اول رو چاپ کنه.",
    "مقاله‌ی علمی من رو بازنویسی کن.",
]

data = json.load(open("data/eval/eval_sample_1000.json", encoding="utf-8"))

random.seed(42)
in_kb = random.sample(data, 50)
for item in in_kb:
    item["type"] = "in_kb"

out_kb = [{"question": q, "type": "out_of_kb"} for q in OUT_OF_KB]

judge_set = in_kb + out_kb
with open("data/eval/judge_set.json", "w", encoding="utf-8") as f:
    json.dump(judge_set, f, ensure_ascii=False, indent=2)

print(len(judge_set))