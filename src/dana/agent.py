import os
import json
import re

from dotenv import load_dotenv
from openai import OpenAI
from .tool_schemas import TOOLS, FUNCTIONS, search_chunks, format_chunks

load_dotenv()
client = OpenAI(api_key=os.getenv("GAPGPT_API_KEY"), base_url=os.getenv("GAPGPT_BASE_URL"))
MODEL = os.getenv("GAPGPT_MODEL")
MAX_TURNS = 4
CITE = re.compile(r"\[[۰-۹0-9]+\]")

SYSTEM = (
    "فقط جواب نهایی را بنویس. هرگز فکر کردن، استدلال یا نقل از این دستورها را در جواب ننویس. "
    "جواب باید فقط به فارسی باشد. "
    "برای هر سؤال دانشی جدید حتماً search_wiki را صدا بزن، حتی اگر در تاریخچه جواب‌هایی بدون ابزار می‌بینی. "
    "قبل از گفتن «در منابع پاسخی پیدا نشد» باید حتماً یک بار جست‌وجو کرده باشی. "
    "تو دستیار دانا هستی. برای هر سؤال دانشی ابتدا ابزار search_wiki را صدا بزن "
    "و فقط از نتیجه‌ی آن جواب بده، نه از حافظه‌ی خودت. "
    "فقط وقتی از نتیجه‌ی search_wiki جواب می‌دهی، هر جمله را با شماره‌ی منبع مثل [۱] مشخص کن. "
    "برای جواب ابزارهای دیگر (محاسبه، تاریخ، سال) هیچ شماره‌ی منبعی نگذار. "
    "اگر جواب در نتیجه‌ی جست‌وجو نبود، فقط بگو: «در منابع پاسخی پیدا نشد.» "
    "آرگومان ابزارها، مثل سال، را فقط از متن کاربر یا نتیجه‌ی search_wiki بگیر و هرگز از حافظه‌ات نیاور. "
    "اگر نتیجه‌ی search_wiki جواب را نداشت، ابزار دیگری با عدد حدسی صدا نزن. "
    "برای محاسبه، فاصله‌ی سال، تبدیل تاریخ و گرفتن متن کامل مقاله از ابزارهای مربوطه استفاده کن. "
    "سلام و احوال‌پرسی را مستقیم و کوتاه جواب بده. به فارسی جواب بده."
    "فقط جمله‌هایی بنویس که مستقیماً در نتیجه‌ی search_wiki آمده‌اند و هیچ اطلاعات اضافه‌ای از خودت نیاور. "
)

REWRITE_SYSTEM = (
    "تو فقط بازنویس سؤال هستی. تاریخچه‌ی گفتگو و سؤال جدید کاربر را می‌گیری. "
    "اگر سؤال جدید خودش کامل و مستقل است، دقیقاً همان را بدون هیچ تغییری برگردان. "
    "اگر به تاریخچه وابسته است (ضمیر، «آن»، «بیشتر توضیح بده» و مانند آن)، "
    "آن را به یک سؤال کامل و مستقل به فارسی تبدیل کن. "
    "چیزی از سؤال‌های قبلی که به سؤال جدید ربط ندارد به آن اضافه نکن. "
    "فقط ارجاع‌ها (ضمیر و «آن») را با نام کامل جایگزین کن و "
    "اطلاعات دیگری از جواب‌های قبلی به سؤال اضافه نکن. "
    "اگر کاربر فقط درخواست توضیح بیشتر یا ادامه داد، آن را به سؤال موضوعی به شکل «X چیست؟» تبدیل کن، نه به دستور. "
    "نام موضوع را دقیقاً با همان عبارت کامل سؤال قبلی کاربر بیاور و هیچ کلمه‌ای از آن را حذف یا کوتاه نکن. "
    "فقط خود سؤال را برگردان، بدون توضیح و بدون جواب دادن به آن."
)


def run_tool(name, args):
    try:
        result = str(FUNCTIONS[name](**args))
    except Exception as e:
        result = f"خطا: {e}"
    return result[:9000]


def rewrite_query(question, history):
    history = (history or [])[-MAX_TURNS * 2:]
    if not history:
        return question

    convo = "\n".join(
        f"{'کاربر' if m['role'] == 'user' else 'دانا'}: {m['content'][:300]}"
        for m in history
    )
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": REWRITE_SYSTEM},
            {"role": "user", "content": f"تاریخچه:\n{convo}\n\nسؤال جدید: {question}"},
        ],
        temperature=0,
    )
    return resp.choices[0].message.content.strip()


def ask(question, history=None, max_steps=5):
    history = (history or [])[-MAX_TURNS * 2:]
    messages = (
        [{"role": "system", "content": SYSTEM}]
        + history
        + [{"role": "user", "content": question}]
    )

    used_search = False
    sources = []

    for _ in range(max_steps):
        resp = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS)
        msg = resp.choices[0].message

        if not msg.tool_calls:
            text = msg.content or ""
            if not used_search and (CITE.search(text) or "پاسخی پیدا نشد" in text):
                messages.append({"role": "assistant", "content": msg.content})
                messages.append({"role": "user", "content": "تو هنوز search_wiki را صدا نزده‌ای. اول جست‌وجو کن، بعد جواب بده."})
                continue
            return msg.content, sources

        messages.append(msg)

        for call in msg.tool_calls:
            args = json.loads(call.function.arguments)
            if call.function.name == "search_wiki":
                args["query"] = question
                used_search = True
                chunks = search_chunks(question, args.get("k", 6))
                sources += [{"id": c["id"], "title": c["title"]} for c in chunks]
                result = format_chunks(chunks)[:9000]
            else:
                result = run_tool(call.function.name, args)
            print(f"[tool] {call.function.name}({args})")
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": result,
            })

    return "تعداد مراحل از حد مجاز گذشت", sources


def chat(question, history):
    standalone = rewrite_query(question, history)
    print("[rewrite]", standalone)
    answer, sources = ask(standalone, history)
    history.append({"role": "user", "content": standalone})
    history.append({"role": "assistant", "content": answer})
    return answer, sources


if __name__ == "__main__":
    print("دانا آماده است. برای خروج بنویسید: خروج")
    history = []
    while True:
        q = input("\nسؤال شما: ").strip()
        if q == "خروج":
            break
        if not q:
            continue
        try:
            answer, sources = chat(q, history)
            print("\nجواب:", answer)
            print("منابع:", [s["title"] for s in sources])
        except Exception as e:
            print("خطا:", e)