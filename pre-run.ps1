# pre-run.ps1
# بيولّد نسخ جديدة (SSN/Phone/Email فريدة) من ملفات الطلاب والمعلمين
# قبل ما تشغّل الكولكشن في Postman.
#
# الاستخدام (من داخل PowerShell):
#   cd المسار\بتاع\school-registration-collection
#   .\pre-run.ps1

# إيقاف السكريبت لو حصل أي خطأ
$ErrorActionPreference = "Stop"

Write-Host "-> جاري التأكد من وجود Python..." -ForegroundColor Cyan
python --version

if (-not (Test-Path "test-data")) {
    New-Item -ItemType Directory -Path "test-data" | Out-Null
}

Write-Host "-> توليد ملف الطلاب (المدرسة 1)..." -ForegroundColor Cyan
python scripts/generate_import_sheet.py `
  --template "templates/students_template.xlsx" `
  --output "test-data/students_run.xlsx" `
  --ssn-column 20 --phone-column 2 --header-row 19 --phone-style international

Write-Host "-> توليد ملف المعلمين (المدرسة 1)..." -ForegroundColor Cyan
python scripts/generate_import_sheet.py `
  --template "templates/teachers_template.xlsx" `
  --output "test-data/teachers_run.xlsx" `
  --ssn-column 23 --phone-column 5 --email-column 8 --header-row 16 --phone-style local

Write-Host "-> توليد ملف الطلاب (المدرسة 2 - Shared)..." -ForegroundColor Cyan
python scripts/generate_import_sheet.py `
  --template "templates/students_template.xlsx" `
  --output "test-data/students_run_2.xlsx" `
  --ssn-column 20 --phone-column 2 --header-row 19 --phone-style international

Write-Host "-> توليد ملف المعلمين (المدرسة 2 - Shared)..." -ForegroundColor Cyan
python scripts/generate_import_sheet.py `
  --template "templates/teachers_template.xlsx" `
  --output "test-data/teachers_run_2.xlsx" `
  --ssn-column 23 --phone-column 5 --email-column 8 --header-row 16 --phone-style local

Write-Host "✓ الملفات جاهزة في test-data\" -ForegroundColor Green
