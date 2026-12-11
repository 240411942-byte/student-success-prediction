# Uygulama mimarisi

```mermaid
flowchart TD
    WEB["Tarayıcı · üç dil ve tema"] --> FL["Flask · oturum ve doğrulama"]
    FL --> UI["Jinja · HTML ve CSS"]
    FL --> PG["PostgreSQL · Psycopg"]
    FL --> MODEL["Joblib · lojistik regresyon"]
    CSV["Orijinal matematik CSV"] --> EVAL["Sabit 79 kayıtla değerlendirme"]
    MODEL --> EVAL
    EVAL --> FL
```

| Akış | İşleyiş |
| --- | --- |
| Başlatma | PG işleminde mevcut şema korunur. Eksik tablolar oluşturulur. Öğrenci tablosu boşsa CSV yüklenir. |
| Listeleme | Flask, numara ve başarı filtresini PostgreSQL sorgusuna uygular ve 25 satırlık sayfa çizer. |
| Tahmin | Sunucu CSRF ve girdi aralıklarını denetler. Model sonucu ve olasılığı hesaplar. PostgreSQL işlemi tamamlanınca istemci 303 ile kayıt detayına gider. |
| Performans | Paketlenen CSV'nin sırası ve sabit eğitim/test ayarları kullanılır. Kaydedilen model yeniden eğitilmeden değerlendirilir. |

## Veritabanı modeli

```mermaid
erDiagram
    STUDENT_DATA ||--o| PREDICTIONS : "test sonucu"
    STUDENT_DATA {
        int student_id PK
        int studytime
        int absences
        int failures
        int g1
        int g2
        int g3
    }
    PREDICTIONS {
        int prediction_id PK
        int student_id FK, UK
        int actual_result
        int predicted_result
        boolean is_correct
    }
    WEB_PREDICTIONS {
        bigint id PK
        int studytime
        int absences
        int failures
        int g1
        int g2
        int predicted_result
        double pass_probability
        timestamptz created_at
    }
```

`web_predictions` bağımsızdır çünkü tahmin formuna öğrenci numarası girilmez. `predictions` satırları orijinal test kümesinin gerçek ve tahmin edilen sınıflarını saklar. Uygulama üzerinden yapılan her tahmin olasılığı ve UTC olarak gösterilen kayıt zamanıyla geçmişe eklenir.
