<div align="center">

# فلوس · Flous

**سجّل مصاريفك حسب الصنف وصدّرها**<br>
A small expense tracker (Flask and SQLite)

[![Tests](https://github.com/benchachourb/flous/actions/workflows/tests.yml/badge.svg)](https://github.com/benchachourb/flous/actions/workflows/tests.yml)

<img src="screenshots/screenshot.webp" width="640" alt="فلوس · Flous">

</div>

## ماذا يفعل

| | |
|---|---|
| **تسجيل** | المبلغ والصنف واليوم وملاحظة |
| **ملخص** | المجموع وحصة كل صنف |
| **تصدير** | ملف CSV |

## In English

- Add and delete expenses, totals per category, CSV export.
- Forms are protected against cross-site requests; amounts are stored in centimes.

It has no sign-in: run it on your own computer only.

## التشغيل · Run

Python, Flask, SQLite.

```bash
pip install -r requirements.txt
python app.py
python -m pytest
```
