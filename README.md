# School Registration Journey — Postman Collection

كولكشن آلي بيغطي رحلة تسجيل مدرسة جديدة على Laam AI كاملة: من إنشاء حساب مدير جديد لحد إتمام التسجيل (7 خطوات)، بمسارين: **Not Shared** (مدرسة واحدة) و**Shared** (مدرستين).

## المحتويات

```
School-Registration-Journey.postman_collection.json   ← الكولكشن
School-Trip-Journey.postman_environment.json           ← Environment (hotfix-api)
scripts/generate_import_sheet.py                        ← يولّد ملفات استيراد الطلاب/المعلمين
templates/                                               ← القوالب الأصلية (منظّفة)
pre-run.sh / pre-run.ps1                                 ← تشغيل يدوي (Mac/Linux/Windows)
.github/workflows/school-trip-journey.yml                ← الأتمتة الكاملة (GitHub Actions)
```

## تشغيل سريع

**تلقائي (الطريقة الموصى بيها):** أي `push` على `main` بيشغّل الكولكشن كامل على GitHub Actions، ويبعت إيميل بالنتيجة (بيانات المدير الجديد لو نجحت الرحلة).

**يدوي محلي:**
```bash
bash pre-run.sh          # يولّد ملفات الإكسل الأربعة (مدرسة 1 + مدرسة 2)
newman run School-Registration-Journey.postman_collection.json \
  -e School-Trip-Journey.postman_environment.json
```

---

## الدروس المستفادة (Lessons Learned)

توثيق للمشاكل اللي واجهناها أثناء البناء، عشان محدش يكرر نفس رحلة التشخيص تاني.

### 1. صيغة الـ SSN (رقم الهوية/الإقامة) لازم تبدأ بـ 1 أو 2
الباك اند بيرفض أي SSN يبدأ برقم غير 1 أو 2 برسالة "صيغة غير صحيحة"، حتى لو الرقم 10 خانات صح. ده نمط رسمي لأرقام الهوية السعودية (1=مواطن، 2=مقيم) **مش موثّق كـ validation rule واضح** في أي مكان — اكتشفناه بالتجربة بعد رفض متكرر.

### 2. تحويل SSN/Phone لـ `int` بيفقد الصفر الأول
لو خزّنت رقم الهاتف كـ integer (`int('0522...')`)، بايثون بيشيل الصفر الأول تلقائياً فيصبح 9 أرقام بدل 10. **الحل:** خلّي الـ Phone نص (`string`) دايماً، والـ SSN يتولد بحيث يبدأ برقم من 1-9 (أو 1/2 تحديداً) عشان التحويل لرقم ميأثرش على الطول.

### 3. قوالب الإكسل الأصلية ممكن يكون فيها صفوف ناقصة من الأساس
القوالب اللي جهزناها كانت فيها صفوف (طالب واحد، 4 معلمين) بأسماء فاضية من البداية — مش حاجة سببها السكريبت. الفحص الأول قبل استخدام أي قالب: تأكد من اكتمال كل صف (SSN + Phone + Email + **Name**)، مش بس فحص التكرار.

### 4. رسائل الـ Response مش دايماً بتتبع منطق واضح
- Step 5 بيرجّع رسالة نجاح ("تمت العملية بنجاح") تحت مفتاح اسمه **`error`** مش `message` — تسمية غلط من الباك اند.
- بعض العمليات بترجع `updated` بدل `created` لو نفس البيانات (SSN) كانت اترفعت قبل كده في تشغيلة تانية — ده طبيعي مش خطأ، والفحص لازم يتقبل الاتنين كحالة نجاح.

### 5. بيئة الـ Staging ممكن يكون فيها bug مستقل عن الكولكشن
واجهنا `Undefined variable $teachingAssignmentEmployeesQuery` على `api-staging.laam.sa` تحديداً — بمجرد التحويل لـ `hotfix-api.laam.sa`، المشكلة اختفت. **قاعدة عملية:** لو خطأ غريب (PHP error متسرب، مش validation عادي) بيتكرر رغم إن كل حاجة من ناحيتنا سليمة، جرّب بيئة تانية قبل ما تفترض إن المشكلة في الكولكشن.

### 6. الـ Update Administrative endpoint بيستخدم PATCH مش POST
`school/adminstratives/update/{id}` بيرفض POST برسالة "method not supported" - الطريقة الصحيحة PATCH.

### 7. الرحلة المشتركة (Shared) لها endpoint إضافي
بعد ما مدرسة أولى تخلص الـ 7 خطوات، لازم تتنادى `GET school/get-school-next-step?school_id={{school_id_2}}` قبل ما تبدأ خطوات المدرسة التانية — ده بيرجع `next_step` يوضح منين تبدأ.

### 8. استخدم `pm.environment.set()` مش `pm.collectionVariables.set()`
لو الكولكشن بيتشغل مع أكتر من Environment (زي staging/hotfix)، لازم كل الـ dynamic variables تتخزن في الـ Environment نفسه، مش في الـ Collection، وإلا بتفضل قيم قديمة عالقة بتسبب تعارض بين تشغيلات مختلفة.

---

## أعطال معروفة (Known Issues)

- **`next_step` أحياناً بيرجع `null`** في بعض سياقات الرحلة المشتركة بدل رقم — الفحص اتظبط يتقبل الاتنين، بس السبب الجذري في الباك اند لسه مش موثّق.

## أفكار للتطوير القادم

- إضافة Edge Cases (Guard tests: step skipping، invalid school_id) بفحوصات مبنية على الأشكال الحقيقية اللي اتعلمناها (مش افتراضات أولية)
- توسيع نفس المنهجية على موديولات تانية (Student/Teacher Lifecycle) في نفس الـ repo
