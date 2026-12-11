# Olası savunma soruları · أسئلة المناقشة

| Soru | Türkçe cevap | الشرح بالعربي |
| --- | --- | --- |
| Projenin amacı nedir? | Matematik dersinde başarı sınıfını beş girdiyle tahmin etmek ve sonuçları web üzerinden incelemektir. | الهدف تنبؤ النجاح من خمس مدخلات وعرض البيانات والنتائج بالويب. |
| Neden lojistik regresyon? | Hedef iki sınıflı. Lojistik regresyon sınıf ve olasılık üretir. Web sürümü orijinal eğitilmiş modeli kullanıyor. | عندنا ناجح أو راسب. النموذج بيعطي تصنيف واحتمال، واستخدمنا نفس النموذج المدرّب. |
| G3 neden girişte yok? | G3 hedef sınıfı oluşturur. Girdi olarak verilseydi final sonucunun bilgisi modele sızardı. | G3 هي العلامة اللي منحدد منها النجاح. لو دخلناها للنموذج منكشفله الجواب. |
| Hedef nasıl oluşturuldu? | G3 en az 10 ise hedef 1, diğer durumlarda 0 olarak tanımlandı. | من 10 وفوق نجاح، وتحت 10 رسوب. |
| Bölümleme nasıl yapıldı? | Kayıtların yüzde 20'si test için ayrıldı. random_state 42 ve tabakalı bölümleme kullanıldı. Eğitimde 316, testte 79 kayıt var. | التقسيم ثابت ونسبة النجاح والرسوب تقريباً محفوظة بالمجموعتين. |
| 87,34 nasıl hesaplandı? | 79 test kaydının 69'u doğru sınıflandırıldı. 69'u 79'a bölüp yüzdeye çevirdik. | قسّمنا عدد التوقعات الصحيحة على إجمالي الاختبار. |
| Model hangi hataları yaptı? | Başarısız üç öğrenciyi başarılı ve başarılı yedi öğrenciyi başarısız tahmin etti. | 3 رسوب توقعهن نجاح، و7 نجاح توقعهن رسوب. |
| Kesinlik ile duyarlılık farkı nedir? | Kesinlik, başarılı tahminlerinin ne kadarının doğru olduğunu gösterir. Duyarlılık, gerçekten başarılı öğrencilerin ne kadarının bulunduğunu gösterir. | الإحكام من بين اللي توقعنا نجاحهم، والاسترجاع من بين كل الناجحين فعلياً. |
| Flask ve PostgreSQL ne yapıyor? | Flask HTTP isteğini işler ve sayfayı üretir. PostgreSQL öğrenci kayıtlarını ve tahmin geçmişini saklar. | Flask مسؤول عن الموقع والطلبات، وPostgreSQL مسؤول عن تخزين البيانات. |
| İki tahmin tablosunun amacı nedir? | predictions gerçek sınıfı bilinen orijinal test çıktılarıdır. web_predictions kullanıcının girdilerini, tahmini ve zamanı kaydeder. | جدول نتائج اختبار النموذج فيه الحقيقة المعروفة، وجدول الموقع فيه التوقعات الجديدة. |
| Web tahminleri doğruluğu değiştirir mi? | Hayır. Web girdilerinin gerçek final sonucu yok. Performans ölçümleri her zaman sabit test bölümüyle hesaplanır. | تنبؤ جديد ما بيغير الدقة، لأنو ما منعرف نتيجته الفعلية. |
| Geçersiz giriş nasıl engelleniyor? | Tarayıcı sınırları gösteriyor, Flask tam sayı ve aralık kontrolü yapıyor. Geçersiz form 422 ile geri dönüyor. | التحقق موجود بالواجهة وبالخادم، والخادم بيرفض الإدخال حتى لو تجاوزنا تحقق المتصفح. |
| init-db tekrar çalışınca ne olur? | Eksik tablolar oluşturulur. Öğrenci tablosu doluysa veri tekrar eklenmez. | إعادة التهيئة ما بتكرر الطلاب إذا الجدول فيه سجلات. |
| Uygulamanın sınırı nedir? | Ölçüm 79 matematik test kaydına dayanır. Farklı okullarda yeniden değerlendirme gerekir ve G1 ile G2 henüz yoksa model aynı girdilerle çalıştırılamaz. | الدقة خاصة بهاي البيانات. لازم اختبار جديد على مدارس أخرى، ولازم العلامتين قبل التنبؤ. |
