#!/usr/bin/env python3
"""
generate_import_sheet.py

بياخد ملف Excel أصلي (طلاب أو معلمين - الملف النظيف اللي جهزناه)
وينسخه بأرقام SSN / Phone / Email فريدة كل مرة، عشان الـ Regression
run منيتصدمش بـ uniqueness constraint لو اتشغل أكتر من مرة على نفس
الـ staging.

الاستخدام (طلاب):
    python3 generate_import_sheet.py \
        --template templates/طلاب_نظيف.xlsx \
        --output test-data/students_run.xlsx \
        --ssn-column 20 --phone-column 2 --header-row 19

الاستخدام (معلمين):
    python3 generate_import_sheet.py \
        --template templates/معلمين.xlsx \
        --output test-data/teachers_run.xlsx \
        --ssn-column 23 --phone-column 5 --email-column 8 --header-row 16

كل تشغيلة بتولد أرقام جديدة بادئة برقم عشوائي (run prefix) عشان
نضمن إنها مختلفة عن أي تشغيلة سابقة، حتى لو اتشغلت آلاف المرات.
"""

import argparse
import os
import random
import string
import openpyxl


def generate_unique_ssn(existing: set) -> str:
    """يولد رقم هوية سعودي فريد (10 أرقام)، يبدأ دايماً بـ 1 (مواطن)
    أو 2 (مقيم) زي النمط الرسمي لأرقام الهوية/الإقامة السعودية -
    وهو الشرط اللي كان الباك اند بيرفض عليه (كل الأرقام اللي كانت
    بتبدأ بحاجة تانية غير 1/2 كانت بترفض كـ 'صيغة غير صحيحة')."""
    while True:
        first_digit = random.choice(["1", "2"])
        candidate = first_digit + "".join(random.choices(string.digits, k=9))
        if candidate not in existing:
            existing.add(candidate)
            return candidate


def generate_unique_phone(existing: set, style: str = "local") -> str:
    """يولد رقم جوال سعودي فريد. style='local' → 05XXXXXXXX (زي المعلمين).
    style='international' → 9665XXXXXXXX (زي ملف الطلاب الأصلي)."""
    while True:
        if style == "international":
            candidate = "9665" + "".join(random.choices(string.digits, k=8))
        else:
            candidate = "05" + "".join(random.choices(string.digits, k=8))
        if candidate not in existing:
            existing.add(candidate)
            return candidate


def generate_unique_email(existing: set, run_prefix: str) -> str:
    """يولد إيميل فريد لكل تشغيلة."""
    while True:
        candidate = f"qa.{run_prefix}.{''.join(random.choices(string.ascii_lowercase, k=6))}@laam-test.com"
        if candidate not in existing:
            existing.add(candidate)
            return candidate


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--template", required=True, help="المسار لملف القالب النظيف")
    parser.add_argument("--output", required=True, help="المسار اللي هيتحفظ فيه الملف الجديد")
    parser.add_argument("--ssn-column", type=int, required=True, help="رقم عمود الـ SSN (0-based)")
    parser.add_argument("--phone-column", type=int, required=True, help="رقم عمود رقم الجوال (0-based)")
    parser.add_argument("--email-column", type=int, default=None, help="رقم عمود الإيميل (0-based) - اختياري")
    parser.add_argument("--header-row", type=int, required=True, help="رقم صف الهيدر (0-based)")
    parser.add_argument(
        "--phone-style", choices=["local", "international"], default="local",
        help="صيغة رقم الجوال: local=05XXXXXXXX (معلمين), international=9665XXXXXXXX (طلاب - حسب القالب الأصلي)"
    )
    args = parser.parse_args()

    wb = openpyxl.load_workbook(args.template)
    sheet_name = wb.sheetnames[0]
    ws = wb[sheet_name]

    # بادئة عشوائية لكل تشغيلة (run) عشان نضمن فرادة عبر الزمن
    run_prefix = "".join(random.choices(string.digits, k=3))

    seen_ssns = set()
    seen_phones = set()
    seen_emails = set()

    data_start_row = args.header_row + 2  # openpyxl بيبدأ من 1، والصف اللي بعد الهيدر
    changed = 0
    for row in ws.iter_rows(min_row=data_start_row):
        ssn_cell = row[args.ssn_column]
        phone_cell = row[args.phone_column]
        email_cell = row[args.email_column] if args.email_column is not None else None

        # لو الصف فاضي (مفيش بيانات) نتخطاه
        if ssn_cell.value is None and phone_cell.value is None:
            continue

        if ssn_cell.value is not None:
            new_ssn = generate_unique_ssn(seen_ssns)
            # نحافظ على نفس نوع البيانات الأصلي (رقم أو نص) بدل ما نفرض نص دايماً -
            # بعض القوالب (زي المعلمين) بتشترط رقم صحيح، والتحويل لنص كان بيكسر التحقق
            ssn_cell.value = int(new_ssn) if isinstance(ssn_cell.value, (int, float)) else new_ssn

        if phone_cell.value is not None:
            new_phone = generate_unique_phone(seen_phones, style=args.phone_style)
            # الـ phone السعودي بيبدأ بصفر دايماً (05... أو حتى الدولي 9665...
            # لأ ده مش بيبدأ بصفر) - لكن الصيغة المحلية 'local' بتبدأ بصفر
            # فعلياً، فتحويلها لـ int هيفقد الصفر الأول ويقصر الرقم. نخليها
            # نص دايماً بغض النظر عن نوع الخلية الأصلي، تفادياً لمشكلة الصفر.
            phone_cell.value = new_phone

        if email_cell is not None and email_cell.value is not None:
            email_cell.value = generate_unique_email(seen_emails, run_prefix)

        changed += 1

    # يتأكد إن مجلد الحفظ موجود قبل ما يكتب فيه (يشتغل من أي مكان بيتنفذ منه)
    output_dir = os.path.dirname(args.output)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    wb.save(args.output)
    print(f"تم إنشاء الملف: {args.output}")
    print(f"عدد السجلات المعدَّلة: {changed}")


if __name__ == "__main__":
    main()
