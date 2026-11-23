from .tools import calculator, years_between, convert_date, get_article
from .rag import retrieve_hybrid

def search_chunks(query, k=6):
    return retrieve_hybrid(query, k)


def format_chunks(chunks):
    return "\n\n".join(
        f"[{i}] (مقاله: {c['title']})\n{c['text']}"
        for i, c in enumerate(chunks, start=1)
    )


def search_wiki(query, k=6):
    return format_chunks(search_chunks(query, k))

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_wiki",
            "description": "در ویکی‌پدیای فارسی جست‌وجو می‌کند و چند تکه‌ی مرتبط با شماره و عنوان مقاله برمی‌گرداند. برای هر سؤال دانشی و واقعی از این ابزار استفاده کن.",
            "parameters": {
                "type": "object",
                "properties": {
                   "query": {"type": "string", "description": "سؤال کاربر را عیناً و کامل بنویس، بدون کوتاه کردن یا حذف کلمه"},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "یک عبارت ریاضی را حساب می‌کند (جمع، تفریق، ضرب، تقسیم، توان). برای هر محاسبه‌ی عددی از این ابزار استفاده کن و خودت حدس نزن.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "عبارت ریاضی، مثلاً (10 + 5) / 3"},
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "years_between",
            "description": "فاصله‌ی سال بین دو سال را برمی‌گرداند. مثلاً برای «چند سال از X تا Y».",
            "parameters": {
                "type": "object",
                "properties": {
                    "year1": {"type": "integer", "description": "سال اول"},
                    "year2": {"type": "integer", "description": "سال دوم"},
                },
                "required": ["year1", "year2"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "convert_date",
            "description": "یک تاریخ کامل را بین تقویم شمسی، میلادی و قمری تبدیل می‌کند.",
            "parameters": {
                "type": "object",
                "properties": {
                    "date_str": {"type": "string", "description": "تاریخ به شکل YYYY-MM-DD"},
                    "from_calendar": {"type": "string", "enum": ["shamsi", "miladi", "qamari"]},
                    "to_calendar": {"type": "string", "enum": ["shamsi", "miladi", "qamari"]},
                },
                "required": ["date_str", "from_calendar", "to_calendar"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_article",
            "description": "متن کامل یک مقاله‌ی ویکی‌پدیا را با عنوان دقیقش برمی‌گرداند. وقتی چند تکه‌ی جست‌وجو برای جواب کافی نیست و کل مقاله لازم است استفاده کن.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "عنوان مقاله"},
                },
                "required": ["title"],
            },
        },
    },
]

FUNCTIONS = {
    "search_wiki": search_wiki,
    "calculator": calculator,
    "years_between": years_between,
    "convert_date": convert_date,
    "get_article": get_article,
}