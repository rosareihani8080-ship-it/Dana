# دانا (DANA) - دستیار هوشمند ویکی‌پدیای فارسی

دستیاری مبتنی بر RAG که به پرسش‌های فارسی از روی مقالات ویکی‌پدیا (دیتاست PersianQuAD) پاسخ می‌دهد، منبع را ذکر می‌کند و برای محاسبه و تبدیل تاریخ از ابزار استفاده می‌کند.

## ساختار پروژه

```
dana/
├── .env                 # کلیدها (GAPGPT_API_KEY, GAPGPT_BASE_URL, GAPGPT_MODEL)
├── pyproject.toml       # تعریف پکیج dana
├── requirements.txt
├── data/
│   ├── raw/             # train.json (PersianQuAD)
│   ├── processed/       # articles_clean.json, all_chunks.json, chunk_embeddings.npy
│   └── eval/            # eval_sample_1000.json
├── chroma_db/           # دیتابیس برداری (collection: dana_wiki)
├── src/dana/            # هسته‌ی پروژه
│   ├── config.py        # همه‌ی مسیرها
│   ├── rag.py           # retrieve + تولید پاسخ
│   ├── tools.py         # calculator, years_between, convert_date, get_article
│   ├── tool_schemas.py  # معرفی ابزارها به مدل
│   └── agent.py         # دستیار با انتخاب خودکار ابزار
├── scripts/             # ingest.py, build_collection.py, build_eval.py
├── evaluation/          # search_eval.py و results/
└── notebooks/
```

## نصب

```
pip install -r requirements.txt
pip install -e .
```

یک فایل `.env` در ریشه بساز و سه متغیر بالا را در آن بگذار.

## اجرا

دستیار:
```
python -m dana.agent
```

ساخت دیتابیس برداری از چانک‌ها و بردارها:
```
python scripts/ingest.py
```

ارزیابی بازیابی (Hit@k و MRR) روی یک collection:
```
python evaluation/search_eval.py dana_wiki
```

## نکات

- مدل امبدینگ: `intfloat/multilingual-e5-small` (پیشوند `passage: ` برای متن‌ها و `query: ` برای پرسش‌ها).
- چانک‌ها ۱۵۰ کلمه با هم‌پوشانی ۳۰ کلمه‌اند.
- فایل‌های `data/processed/` در روز ۳ ساخته شده‌اند و اسکریپت ساختشان در پروژه نیست؛ از این پوشه نسخه‌ی پشتیبان نگه دار.