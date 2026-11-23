# Solar Radiation Project

This project is for Solar Radiation domain. We apply a machine-learning pipeline that turns NSRDB (`https://nsrdb.nlr.gov/data-viewer`) solar radiation datasets (GHI/DNI) into publication-ready figures, tables, and a Markdown/HTML report. It is used to reproduce and extend solar radiation prediction papers for new locations.

For the AI-assistant role, pipeline steps, and behaviour rules used while building this project, see [`CLAUDE.md`]

The project aims to develop and run `main.py` on the project folder.

## Run main.py file

```bash
python main.py
```

This reads the CSV configured in `main.py` (`data/raw/...` or `data/processed/...`),
runs the full pipeline (data load → feature engineering → training → SHAP → report),
and writes everything under `outputs/`.

### Dependencies

pandas, numpy, matplotlib, scikit-learn, xgboost, lightgbm, shap, tabulate

## Project layout

```
.
├── CLAUDE.md              # AI-assistant role & pipeline instructions
├── README.md              # this file
├── main.py                 # main pipeline entry point (single growing script)
├── data/
│   ├── raw/                 # original NSRDB CSVs (untouched downloads)
│   └── processed/           # merged/derived datasets (e.g. multi-year combined CSVs)
├── outputs/
│   ├── logs/                 # output.txt — full console log of the last run
│   ├── reports/               # report.md, workflow.html — generated reports
│   └── plots/                 # all PNG figures (Step 1/2 plots, SHAP, hybrid model, ...)
├── utils/                   # helper modules: OutputLogger, console→markdown converter,
│                              # NSRDB downloader/merger
├── agents/                  # Claude subagent definitions (orchestrator, mentor)
├── skills/                   # Claude skill definitions used by this project
└── archive/                  # deprecated scripts & unrelated old experiments, kept for reference
    ├── deprecated_scripts/     # earlier ML_New_Orleans_*.py iterations
    └── unrelated_car_price_project/  # a separate (non-solar) ML exercise, not part of this pipeline
```

## Workflow

1. Drop a new NSRDB CSV into `data/raw/`.
2. Point `main.py`'s `test_data` / `real_data` variable at it.
3. Run `python main.py` — it logs to `outputs/logs/output.txt`, saves figures to
   `outputs/plots/`, and converts the log into `outputs/reports/report.md` at the end.
4. Follow the step-by-step pipeline described in `CLAUDE.md` when extending the script.

## Steps of main.py explained

┌──────────┬───────┬─────────────────────────────────────────────────────────────────────────────────────────────────────┐
│ Adım │ Durum │ Not │
├──────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ STEP-0/1 │ ✅ │ data/raw/2024_NewOrleans_Solar_3_Months.csv yükleniyor (2.580 satır, ~3 ay) │
├──────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ STEP-2 │ ✅ │ delta ve KT formülleri CLAUDE.md ile uyumlu │
├──────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ STEP-3 │ ✅ │ Gündüz filtresi 6–18 (UTC) — yerel saat kayması çözülmemiş, kodda not var (main.py:380-384) │
├──────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ STEP-4 │ ✅ │ KT, Cloud Type'ın yerini alıyor; ancak "yıl × 365 gün" sağlama kontrolü yazdırılmıyor │
├──────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ STEP-5 │ ✅ │ 11 model + Hybrid_Stacking aktif (LR, DT, RF, ET, GBM, HistGBRT, LGBM, XGBoost, AdaBoost, k-NN, │
│ │ │ MLP) │
├──────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ STEP-6 │ ✅ │ R², MAE, MSE, RMSE, MASE — evaluate() içinde │
├──────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ STEP-7 │ ✅ │ 10-fold CV var ama kodda "STEP 6" diye etiketli; fark eşiği kodda 0.02, CLAUDE.md'de 0.05 │
│ │ │ (tutarsızlık) │
├──────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ STEP-8 │ ✅ │ SHAP yalnızca her deneyin en iyi modeli için; waterfall/force sadece "en açık/en kapalı gün" │
│ │ │ stratejisiyle │
├──────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ STEP-9 │ ✅ │ utils.console_to_markdown ile report.md üretiliyor │
├──────────┼───────┼─────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ STEP-10 │ ❌ │ HTML raporu yok │
└──────────┴───────┴─────────────────────────────────────────────────────────────────────────────────────────────────────┘

## Yeni grafik önerileri

1. Clear-sky index (kc = GHI / Clearsky GHI) — Veride Clearsky sütunları duruyor ama hiç kullanılmıyor. KT'den daha hassas bir "bulutluluk" ölçüsü; saatlik çözünürlükte çalışır. → kc zaman serisi, kc histogramı (açık/kapalı gök rejimlerinin bimodal dağılımı), bulut zayıflatma analizi.
2. Diffüz oran (Kd = DHI / GHI) — DHI sütunu da kullanılmıyor. → Klasik Kd–KT saçılımı (Erbs/Orgill-Hollands korelasyon eğrileriyle karşılaştırma) — solar literatürün en tanınmış grafiklerinden biri.
3. Saatlik kt (GHI / Ho_hourly) — Şu an KT yalnızca günlük; saatlik versiyonu zaten hesapladığınız Ho_hourly ile tek satır. → Saatlik kt dağılımı, ay bazında kt kutu grafikleri.
4. Bulut tipi istatistikleri — Cloud Type modelde var ama hiç görselleştirilmedi. → Bulut tipi frekans çubuğu + her bulut tipinin ortalama GHI'si; Cloud Type özelliğinin kullanımını makalede gerekçelendirir.
5. Variability Index (VI) — günlük kc standart sapması. → KT–VI saçılımı g / kapalı / değişken) — makale hakemlerinin sevdiği bir sınıflandırmagrafiği.
6. Ramp rate (ΔGHI/Δt) — saatler arası ışınım değişim hızı. → Ramp dağılım histogramı; şebeke entegrasyonu vurgusu yapan makalelerde güçlü.
7. Hava kütlesi (AM ≈ 1/cos θz) — zenith açısından tek satırla. → DNI–AM saçılımı (atmosferik zayıflatma eğrisi).
8. Aylık enerji verimi (kWh/m²/ay) — günlük toplamlardan. → Aylık klimatolrı; 10 yıllık veriye geçince yıllar arası karşılaştırma sağlar.

## Öneriler

- Hybrid model olarak voting yöntemi kullanılabilir.

## Cloud Type one-hot encoding (STEP 3.2 + STEP 8) — 2026-07-23

Cloud Type sütunu (0-9 arası kod) aslında **sırasız bir kategori** (açık, sirrus, kümülüs,
vb.), ama önceden yalnızca `pd.to_numeric` ile sayıya çevrilip modele tek bir ordinal özellik
gibi veriliyordu (`9 > 5 > 2` gibi anlamsız bir sıralama ima ederek). Aşağıdaki adımlarla
düzeltildi; ileride benzer bir kategorik özellik eklenirse aynı desen tekrar kullanılabilir.

**1. One-hot encoding (main.py STEP 3.2, ~satır 424-436)**

- Ham sayısal `Cloud Type` sütunu saklandı (özellik matrisine girmiyor, ama Step 3.4 özet
  tablosunda ve Step 8 SHAP gruplamasında kullanılıyor).
- `pd.get_dummies(daytime["Cloud Type"], prefix="CloudType")` ile `CloudType_0`...`CloudType_9`
  sütunları üretildi.
- **Önemli tuzak:** `get_dummies`'in varsayılan çıktısı `bool` dtype — bu, SHAP'in genel
  `Explainer` maskeleyicisinde (`np.isclose`/`isfinite`, karışık `bool`+`float64` dizide)
  `TypeError` fırlatıyor. Çözüm: `.astype(int)` ile açıkça `int`'e çevrildi.
- `feature_cols` listesinde tekil `"Cloud Type"` girdisi, one-hot sütun listesiyle
  değiştirildi (`*cloudtype_cols`).

**2. Özet tablosu (main.py STEP 3.4, ~satır 455-460)**

- `summary_cols` artık one-hot sütunları değil, ham `Cloud Type` sütununu kullanıyor —
  one-hot bir sütunun min/mean/max'ı anlamsız olurdu.

**3. SHAP'te tek özellik olarak gruplama (main.py STEP 8.3, `group_onehot_shap()`)**

- Sorun: one-hot encoding olmadan önce SHAP tabloları tek bir "Cloud Type" satırı
  gösteriyordu; one-hot'tan sonra bu, 10 ayrı `CloudType_X` satırına bölünüyordu — hem okunaksız
  hem de kullanıcının makalede istediği "Cloud Type'ın toplam etkisi" sorusuna cevap vermiyordu.
- Çözüm: SHAP değerlerinin **toplamsal (additive)** olması kullanıldı — her örnek için
  `CloudType_*` sütunlarının SHAP değerleri toplanarak tek bir "Cloud Type" katkısına
  indirgeniyor. Bu işlem `shap_vals` hesaplandıktan hemen sonra, `mean_abs` hesaplanmadan
  önce yapılıyor; böylece `store["shap_values"]` / `store["sample"]` / `store["feature_cols"]`
  zaten gruplanmış geliyor ve bar/beeswarm/waterfall/force grafik kodlarının hiçbirine
  dokunmak gerekmiyor.
- Doğrulanan sonuç: Hourly GHI'de "Cloud Type (0-9)" mean |SHAP| = 101.18 (2. sırada),
  Hourly DNI'de 235.43 (1. sırada) — her ikisinde de tek satır olarak.

**4. Bilinen yan etki (düzeltilmedi, not olarak bırakıldı)**

- Step 8.0 korelasyon ısı haritası (`corr_hourly`) hâlâ `feature_cols`'u doğrudan kullandığı
  için 10 ayrı `CloudType_X` satırı/sütunu gösteriyor. SHAP'in aksine Pearson korelasyonu
  toplanabilir değil, bu yüzden aynı gruplama tekniği burada uygulanamaz. İleride istenirse
  kategorik-sayısal ilişki ölçütleri (ör. Cramér's V) ile ayrı bir çözüm gerekir.

**Genel ders:** Bir kategorik özelliği one-hot encode ederken, o özellik SHAP/feature-importance
analizlerinde tekil olarak gösterilmek isteniyorsa, one-hot + gruplama adımları **birlikte**
uygulanmalı — sadece one-hot yapıp SHAP kodunu değiştirmeden bırakmak, aynı özelliğin 10 parçaya
bölünmüş halde görünmesine yol açar.

## Yeni ensemble modeller eklendi

- Hybrid_Stacking metodu ile Hybrid modelleri eklendi.
