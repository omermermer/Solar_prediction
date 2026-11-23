# Makale notları

Bu dosyayı `paper-writer` ajanı tutar. Yazılacak makale için önemli şeyleri hatırlatır. Günlük olarak çalışmaz. Sadece `paper-writer` agent'i çağrılıdığında gereklidir.

## Not alma mantığı:

Başlıklardaki ayrıntılar makale planlama ve yazmada kullanılır.

## Backlog

## Pipeline drawing

┌─────────────────────────────────────────────────────────────────────────────┐
│ 1. VERİ EDİNİMİ (Data Acquisition)                                          │
│    • NSRDB (Ulusal Güneş Radyasyonu Veritabanı) üzerinden 18 yıllık veri     │
│    • 9 farklı il için koordinat bazlı saatlik meteorolojik parametreler       │
└─────────────────────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ 2. GÜNDÜZ FİLTRELEMESİ (Data Pruning)                                       │
│    • Gece saatlerindeki sıfır (0) GHI değerlerinin elenmesi                 │
│    • Verinin sadece 06:00 - 18:00 saatleri arasına sınırlandırılması        │
└─────────────────────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ 3. ÖZNİTELİK MÜHENDİSLİĞİ (Feature Engineering)                              │
│    • Deklinasyon Açısı (δ) hesaplama (Formül 1)                             │
│    • Günlük Netlik İndeksi (KT) hesaplama (Formül 2)                        │
│    • "Bulut Tipi" kategorik verilerinin One-Hot Encoding ile dönüştürülmesi │
└─────────────────────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ 4. VERİ BÖLÜMLEME (Dataset Partitioning)                                    │
│    • Veri kümesinin %70'i modellerin eğitilmesi (Training) için ayrılır      │
│    • Kalan %30'u tahmin başarısını ölçmek (Testing) için saklanır            │
└─────────────────────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ 5. ALGORİTMA VE HİPERPARAMETRE SEÇİMİ                                       │
│    • 9 farklı algoritmanın (Lineer, Ağaç Tabanlı, Ensembles, MLP vb.) seçimi│
│    • Her model için optimum hiperparametre setlerinin tanımlanması          │
└─────────────────────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ 6. MODEL EĞİTİMİ (Model Training & Fitting)                                 │
│    • Ayrılan %70'lik eğitim verisi seçilen makine öğrenmesi modellerine verilir│
│    • Meteorolojik girdiler ile hedef GHI arasındaki ilişkiler öğrenilir     │
└─────────────────────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ 7. TAHMİN / ÇIKARIM (Inference)                                             │
│    • Eğitilen modeller, hiç görmedikleri %30'luk test girdilerini kullanır  │
│    • Her model test kümesindeki saatler için GHI tahminlerini üretir        │
└─────────────────────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ 8. PERFORMANS DEĞERLENDİRMESİ (Evaluation)                                  │
│    • Gerçek GHI değerleri ile tahminler karşılaştırılır                    │
│    • R², MAE, MSE, RMSE ve sıfıra duyarlı MASE metrikleri hesaplanır        │
└─────────────────────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│ 9. AÇIKLANABİLİRLİK VE ETKİ ANALİZİ (SHAP Analysis)                         │
│    • En iyi model (Extra Trees) için SHAP değerleri hesaplanır              │
│    • Sıcaklık, Zenith açısı vb. parametrelerin tahmine etkisi görselleştirilir│
└─────────────────────────────────────────────────────────────────────────────┘