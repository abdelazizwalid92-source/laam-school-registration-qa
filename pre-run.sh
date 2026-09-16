#!/usr/bin/env bash
# pre-run.sh
# بيولّد نسخ جديدة (SSN/Phone/Email فريدة) من ملفات الطلاب والمعلمين
# قبل ما نشغّل الكولكشن، عشان الـ Regression run منيتصدمش بمشاكل
# uniqueness لو اتشغل أكتر من مرة على نفس الـ staging.
#
# الاستخدام:
#   bash pre-run.sh
#   newman run School-Registration-Journey.postman_collection.json -e environments/staging.json

set -e

mkdir -p test-data

echo "→ توليد ملف الطلاب..."
python3 scripts/generate_import_sheet.py \
  --template templates/students_template.xlsx \
  --output test-data/students_run.xlsx \
  --ssn-column 20 --phone-column 2 --header-row 19 --phone-style international

echo "→ توليد ملف المعلمين..."
python3 scripts/generate_import_sheet.py \
  --template templates/teachers_template.xlsx \
  --output test-data/teachers_run.xlsx \
  --ssn-column 23 --phone-column 5 --email-column 8 --header-row 16 --phone-style local

echo "✓ الملفات جاهزة في test-data/"
