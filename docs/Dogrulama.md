# Yerel doğrulama

GitHub için hazırlanan Flask sürümü Windows üzerinde Python 3.14.4 ile doğrulandı. Yedi Python testi ve iki JavaScript testi başarılı oldu.

| Kapsam | Sonuç |
|---|---|
| Veri ve model | 395 kayıt, 316 eğitim ve 79 test örneği doğrulandı. Model 79 örneğin 69'unu doğru sınıflandırdı. |
| Flask rotaları | Arama, filtreler, sayfalama, tahmin formu, hata yanıtları ve güvenlik başlıkları doğrulandı. |
| PostgreSQL entegrasyonu | Ayrı ve boş bir doğrulama veritabanına 395 kayıt yüklendi. İkinci başlatma kayıtları çoğaltmadı. Formdan gönderilen bir tahmin kaydedildi ve geçmişte görüntülendi. |
| Tema | Tema tercihi yenileme sonrasında korundu. Depolama kullanılamadığında sistem tercihi uygulandı. |

Test komutları ve doğrulama veritabanının hazırlanması için [çalıştırma kılavuzuna](../README.md#run-the-tests) bakın.
