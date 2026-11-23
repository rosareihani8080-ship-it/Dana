import ast
import operator 
import jdatetime
import json

from .config import CHUNKS_PATH
from datetime import date
from hijri_converter import Hijri, Gregorian
FA_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def _eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_eval(node.operand))
    raise ValueError("عبارت نامعتبر")
   
def calculator(expression: str):
    expression = str(expression).translate(FA_DIGITS)
    tree = ast.parse(expression, mode="eval")
    return _eval(tree.body)


def _to_int(value):
    return int(str(value).translate(FA_DIGITS))


def years_between(year1, year2):
    return abs(_to_int(year2) - _to_int(year1))

def convert_date(date_str, from_calendar, to_calendar):
    parts = str(date_str).translate(FA_DIGITS).replace("/", "-").split("-")
    y, m, d = (int(p) for p in parts)

    # مرحله ۱: هر تقویمی که هست را به میلادی ببر
    if from_calendar == "shamsi":
        g = jdatetime.date(y, m, d).togregorian()
    elif from_calendar == "qamari":
        g = Hijri(y, m, d).to_gregorian().datetime()
    elif from_calendar == "miladi":
        g = date(y, m, d)
    else:
        raise ValueError("تقویم مبدا نامعتبر")

    # مرحله ۲: از میلادی به تقویم مقصد ببر
    if to_calendar == "miladi":
        return f"{g.year}-{g.month:02d}-{g.day:02d}"
    if to_calendar == "shamsi":
        r = jdatetime.date.fromgregorian(date=g)
        return f"{r.year}-{r.month:02d}-{r.day:02d}"
    if to_calendar == "qamari":
        r = Gregorian(g.year, g.month, g.day).to_hijri()
        return f"{r.year}-{r.month:02d}-{r.day:02d}"
    raise ValueError("تقویم مقصد نامعتبر") 


with open(CHUNKS_PATH, encoding="utf-8") as f:
    _CHUNKS = json.load(f)

_ARTICLES = {}
for c in _CHUNKS:
    _ARTICLES.setdefault(c["title"], []).append(c["text"])


def _norm(s):
    return s.replace(" ", "").replace("\u200c", "")


_BY_NORM = {_norm(t): t for t in _ARTICLES}


def get_article(title):
    real = title if title in _ARTICLES else _BY_NORM.get(_norm(title))
    if real is None:
        return "مقاله‌ای با این عنوان پیدا نشد"
    parts = _ARTICLES[real]
    words = parts[0].split()
    for p in parts[1:]:
        words += p.split()[30:]
    return " ".join(words)


if __name__ == "__main__":
    print(years_between(1304, 1403))      # 99
    print(years_between("۱۴۰۳", "۱۳۰۴"))  # 99
    print(calculator("2 + 3 * 4"))        # 14
    print(calculator("(10 + 5) / 3"))     # 5.0
    print(calculator("۲۰ * ۵"))           # 100

    print(convert_date("1403-01-01", "shamsi", "miladi"))   # 2024-03-20
    print(convert_date("2024-03-20", "miladi", "shamsi"))   # 1403-01-01
    print(convert_date("2024-03-20", "miladi", "qamari"))   # حدود 1445-09-09 یا 1445-09-10 
    first_title = next(iter(_ARTICLES))
    print(first_title)
    print(get_article(first_title)[:300])
    print(get_article("مقاله‌ای که وجود ندارد"))