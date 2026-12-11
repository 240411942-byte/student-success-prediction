# Öğrenci Başarı Tahmini

**Güncellenmiş proje raporu**

Omar Badir · 240411942

Biruni Üniversitesi · Yazılım Mühendisliği

## Amaç

Öğrencinin matematik dersindeki başarı durumunu, final notu açıklanmadan önce mevcut beş değişkenle tahmin etmek. Masaüstü projesindeki eğitilmiş lojistik regresyon modeli korunarak Flask tabanlı bir web arayüzü geliştirildi. Arayüz öğrenci kayıtlarını, modelin test performansını ve yapılan web tahminlerini görüntüler.

## Veri seti ve hedef değişken

UCI Student Performance veri setinin matematik dosyasında 395 öğrenci kaydı vardır. CSV'deki 33 sütundan çalışma süresi (studytime), devamsızlık (absences), önceki başarısızlık sayısı (failures), ilk ve ikinci dönem notları (G1, G2) girdi olarak kullanılır. Final notu G3, 10 veya üzerindeyse hedef değer 1, aksi durumda 0'dır. G3 model girdileri arasında yer almaz. Orijinal CSV'de 265 başarılı ve 130 başarısız öğrenci vardır. G3 ortalaması 20 üzerinden 10,42'dir.

## Teknik mimari

Flask, HTTP isteklerini karşılar ve Jinja şablonlarını oluşturur. PostgreSQL'de `student_data` öğrenci listesini ve genel bakış metriklerini besler. Yeni tahminler girdileri, tahmin sınıfı, başarı olasılığı ve UTC zaman damgasıyla `web_predictions` tablosuna yazılır. Orijinal `predictions` tablosu eğitim betiğinin değerlendirme sonuçlarına ayrılmıştır. Şema ve veri akışları [Mimari.md](Mimari.md) dosyasındadır.

Tahmin formu tam sayı aralıklarını sunucuda denetler. CSRF belirteci doğrulandıktan sonra model çalışır. PostgreSQL işlemi tamamlanınca Flask kullanıcıyı kayıt detayına yönlendirir. Öğrenci numarası araması ve sayfalama parametreli sorgular kullanır.

## Model ve değerlendirme

Arşivdeki `student_model.pkl` kullanıldı. Orijinal eğitim betiğinin veri sırası, yüzde 20 test oranı, `random_state=42` ve tabakalı bölümleme ayarlarıyla test kümesi yeniden oluşturuldu. Model yeniden eğitilmeden 79 kayıt üzerinde çalıştırıldı. Aşağıdaki ölçümler başarıyı pozitif sınıf olarak kullanır.

| Ölçüm | Sonuç |
| --- | ---: |
| Eğitim kayıtları | 316 |
| Test kayıtları | 79 |
| Doğru tahmin | 69 |
| Hatalı tahmin | 10 |
| Doğruluk | %87,34 |
| Kesinlik | %93,88 |
| Duyarlılık | %86,79 |
| F1 skoru | %90,20 |

| Gerçek sınıf | Başarısız tahmini | Başarılı tahmini |
| --- | ---: | ---: |
| Başarısız | 23 | 3 |
| Başarılı | 7 | 46 |

Model başarısız olan üç öğrenciyi başarılı, başarılı olan yedi öğrenciyi başarısız olarak sınıflandırdı. Uygulamada bu değerler kaydedilmiş modelden hesaplanır. Yeni web tahminlerinin gerçek final sonucu bilinmediği için bunlar test ölçümlerine dahil edilmez.

## Kullanıcı arayüzü

Genel bakış sayfasında veritabanı sayımları ve G3 dağılımı, öğrenci sayfasında numara ve başarı durumu filtreleri vardır. Tahmin sayfası sınıf ve olasılığı gösterir. Geçmiş sayfası tahmin kayıtlarına erişim sağlar. Model performansı sayfasında ölçümler, çubuk grafikler ve karmaşıklık matrisi yer alır. Türkçe, İngilizce ve sağdan sola Arapça arayüzler ile açık ve koyu tema desteklenir.

## Sınırlar ve doğrulama

Sonuçlar tek veri setindeki 79 test kaydıyla sınırlıdır. Model G1 ve G2 notlarına ihtiyaç duyar, bu nedenle iki dönem notu oluşmadan aynı girdilerle çalıştırılamaz. Olasılık model tahminidir. Başka bir okul veya veri setinde performans ölçülmedi. Yerel doğrulama sonuçları [Dogrulama.md](Dogrulama.md) dosyasındadır.

## Kaynak

P. Cortez (2008), *Student Performance*, UCI Machine Learning Repository. [DOI](https://doi.org/10.24432/C5TG7T) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
## Çalışan Windows kurulumu ve doğrulama

Proje sahibi Windows üzerinde Flask ile PostgreSQL bağlantısını doğruladı. Arayüzde 395 öğrenci, 265 başarılı öğrenci ve 10,42 G3 ortalaması görüldü. pgAdmin ile mevcut `predictions` tablosunda 79 test sonucu, `web_predictions` tablosunda üç yeni web tahmini gözlendi. Başarı ve başarısızlık örnekleri denendi. Tarayıcı 25/20 girişini reddetti.

Teslim sürümünde HTTP testleri geçersiz girdileri doğrudan Flask'a gönderdi. Sunucu aralık dışı ve eksik girdilere 422, hatalı CSRF belirtecine 400, boyut sınırını aşan isteğe 413 döndürdü. Kontrollü veritabanı hatası 503 ile sonuçlandı ve bağlantı ayrıntıları yanıta eklenmedi. Tema seçiminin saklanması JavaScript testlerinde doğrulandı. Entegrasyon testi ayrı bir PostgreSQL doğrulama veritabanında tamamlandı. Bu doğrulama, farklı ekran boyutlarında tarayıcıyla yapılan görsel incelemeyi kapsamıyordu. Ayrıntılar [Dogrulama.md](Dogrulama.md) dosyasındadır.
