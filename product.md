# Ürün Backlog'u

Bu dosyayı `product-manager` ajanı tutar. Sabah scrum'ında backlog gözden geçirilir.
- En üstteki madde sıradaki iştir; tarih/süre yoktur. 
- Scrum'da ilk önce backlog'un tepesindeki ilk madde sorulur. Sonra sırasıyla devam edilir. 
- Tamamlanan işler silinir.

## Backlog
- 31Temmuz'daki toplantının ardından paper methods kısmının yazımı. 
- Waterfall grafiği düşünülecek. 
- Buradaki backlog elden geçecek.
- Google scholar arama terimler:Solar radiation prediction + NSRDB + New orleeans  +GHI + ML + ensemble
- Gradient Boosting (GB), eXtreme Grading Boosting (XGB), Light Gradient Boosting Machine (LightGBM), Adaptive Boosting
(AdaBoost), Histogram-based Gradient Boosting Regression Trees (HistGBRT), and Random Forest (RF),
- Bulunan makalelerin sıralanması
- En etkili 10 adet referans 
- Makalelerin okunması
- 10 ensemble modelinin programa eklenmesi (OH makalesinden)
- Ensamble modelleri için R2 tablosu
- Clearest day için force grafiği 100 tane en berrak gün için olması gerekiyor.
- Makalenin 3 tane key points'i var:
  a- Comprehensive ML with ensemble models
  b- Interpretation with xAI SHAP
  c- 4 different GHI targets, not only GHI
- data-inspector'in doldurulması
- software-mentor'un doldurulması
- SessionStart hook inceleme. düzeltme?
- Daily'de tüm gün mü toplanacak yoksa filtrelenmmiş data mı?
- Makale için yeni grafik türleri (STEP 8'e eklenecek; korelasyon heatmap tamamlandı):
  a- Spider (radar) chart — her modelin 4 deneydeki R² değerleri tek radarda
  b- Prediction scatter — en iyi modeller için y_gerçek vs y_tahmin, 45° referans çizgili
  c- Model karşılaştırma bar chart — tüm modellerin R²'si deney bazında gruplu
  d- Taylor diyagramı — korelasyon + std + RMSE tek kutupsal grafikte (solar literatür klasiği)
  e- CV boxplot — 10-fold R² dağılımı model başına kutu grafiği
  f- Carpet plot — gün × saat GHI ısı haritası (STEP 1'e eklenir)
  g- Residual analiz — artık vs tahmin saçılımı + artık histogramı
- Yeni türetilmiş değerler ve grafikleri (main.py; veride atıl duran DHI / Clearsky / Dew Point vb. sütunları kullanır):
  a- Clear-sky index kc = GHI / Clearsky GHI — kc zaman serisi, kc histogramı (bimodal gök rejimleri)
  b- Diffüz oran Kd = DHI / GHI — klasik Kd–KT saçılımı (Erbs/Orgill-Hollands karşılaştırması)
  c- Saatlik kt = GHI / Ho_hourly — saatlik kt dağılımı, ay bazında kutu grafikleri
  d- Bulut tipi istatistikleri — frekans çubuğu + bulut tipi başına ortalama GHI
  e- Variability Index (VI, günlük kc std) — KT–VI saçılımı ile gün sınıflandırma (açık/kapalı/değişken)
  f- Ramp rate ΔGHI/Δt — ramp dağılım histogramı (şebeke entegrasyonu vurgusu)
  g- Hava kütlesi AM ≈ 1/cos(θz) — DNI–AM saçılımı (atmosferik zayıflatma)
  h- Aylık enerji verimi kWh/m²/ay — klimatoloji çubuğu ± std (10 yıllık veriyle yıllar arası)
  Not: kc ve Kd, ML özelliği olarak da eklenebilir; ancak Clearsky GHI hedefle çok korele olduğundan veri sızıntısı tartışması riski var — analiz aracı olarak kullanmak daha güvenli.
- KT>1 sorunu düzeltmesi: günlük gruplamayı UTC tarihinden yerel tarihe çevir (main.py:227 daily0 ve main.py:563 daily):
  - Neden: Year/Month/Day sütunları UTC tarihi; New Orleans UTC−6 olduğundan yerel güneş günü iki UTC tarihine yayılıyor. Yaz akşamı 18:00–19:00 yerel ışınım, UTC'de ertesi günün 00:00–01:00'ine düşüp yanlış günün toplamına yazılıyor. GHI ve Ho toplamları aynı fiziksel güne ait olmayınca KT = GHI_daily/Ho_daily oranı bozuluyor (clip tavanı 1.50'ye çarpıyor) ve KT'yi özellik olarak kullanan günlük ML modellerinin eğitim verisi sessizce kirleniyor.
  - Çözüm: df["local_date"] = (df["datetime"] - pd.Timedelta(hours=6)).dt.date türet; her iki groupby(["Year","Month","Day"]) çağrısını groupby("local_date") yap; Year/Month/Day bekleyen takip satırlarını (tarih ekseni, örnek yazdırmalar) uyarla.
  - Doğrulama: düzeltme sonrası KT maximum 1.0'ın altına (tipik 0.75–0.85) inmeli; mevcut 1.50 kaybolmalı.
  - Not: STEP 3'teki gündüz filtresi (sunrise=11, sunset=23) 2026-07-18'de düzeltildi; bu madde onun tamamlayıcısıdır.


