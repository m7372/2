AlameeereCinema — طريقة رفع المشروع

1) أنشئ مستودع GitHub جديداً باسم AlameeereCinema.
2) ارفع إلى المجلد الرئيسي (Root) الملفات التالية معاً:
   app.py
   requirements.txt
   akwam.py
   myseed.py
   We Sima.py
   شوف فري.py
   سيما وبس.py
   شوف لايف.py
   aloytv سكربت موقع.py
3) لا تضع الملفات داخل مجلد فرعي؛ يجب أن تكون بجانب app.py مباشرة.
4) في Render أنشئ Web Service واربط مستودع GitHub.
5) Runtime: Python
6) Build Command:
   pip install -r requirements.txt && playwright install chromium
7) Start Command:
   gunicorn app:app --bind 0.0.0.0:$PORT

ملاحظات مهمة:
- app.py هو ملف الربط والواجهة الموحدة، والملفات السبعة الأصلية هي محركات المصادر.
- سيما وبس يعتمد على Playwright/Chromium لاستخراج الفيديو؛ لذلك أضفنا أمر تثبيت Chromium.
- AloyTV في السكربت المرفق مخصص لاستخراج رابط التشغيل، ولا يحتوي على فهرس أفلام مستقل.
- لا يمكن ضمان عمل كل مصدر طوال الوقت؛ المواقع الخارجية قد تغيّر صفحاتها أو تمنع الطلبات.
- الموقع لا يصنع جودات غير موجودة في رابط المصدر. إذا أعاد المصدر جودة واحدة فستظهر جودة واحدة فقط.
- لم يتم اختبار استخراج الروابط فعلياً من المواقع الخارجية في هذه البيئة؛ تم فحص صياغة ملفات Python الأصلية وصياغة app.py فقط.
