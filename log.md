# Change Log

Bu dosya, projede yapılan dosya ekleme/çıkarma ve önemli değişiklikleri tarih sırasıyla kaydeder.

---

## 2026-12-24

- `requirements.txt` (ana dizin): eklendi. `.venv` kurulamadığından (GitHub'a yüklenemiyor),
  projeyi klonlayan kişinin bağımlılıkları kendi ortamına kurabilmesi için `main.py`,
  `revision_experiments.py` ve `revision_shap.py`'nin kullandığı tüm paketleri listeler
  (numpy, pandas, scipy, matplotlib, scikit-learn, xgboost sabit sürümle; lightgbm, shap,
  tabulate, requests sürümsüz — bu dördü yerel `.venv`'de kurulu değildi).
- `revision_experiments.py` ve `revision_shap.py` (ana dizinde, önceden `README_revision.txt`
  talimatıyla kopyalanmıştı) ilk kez tam olarak çalıştırıldı. `.venv`'e eksik olan scipy,
  scikit-learn, xgboost kuruldu. Çalışma iki kez (uyku/oturum kesintisi nedeniyle) yarıda
  durdu; `--blocks` parametresiyle sadece eksik kalan bloklardan devam edilerek
  (A,B,C → D → E,F,G sırasıyla) tamamlandı. Ardından `revision_shap.py` sorunsuz tamamlandı.
  Çıktılar `outputs/revision/` altında (blok A-G CSV/JSON'ları, `shap/*.csv`, `figures/*.png`)
  ve `outputs/revision.zip` olarak paylaşıma hazır hale getirildi.
- `.gitignore`: `.venv/` satırı eklendi. Daha önce `.venv` yalnızca kendi içindeki otomatik
  `.venv/.gitignore` (`*`) sayesinde izlenmiyordu; ana `.gitignore`'da açıkça belirtilmediği
  için bu sağlamlaştırıldı.
- `.claude/agents/code-to-methods-skill.md` ve `.claude/agents/software-mentor.md`: bu oturumda
  yapılmış bir değişiklik değildi (çalışma kopyasında zaten silinmiş haldeydiler), commit'e
  dahil edildi.
- Yukarıdaki tüm değişiklikler iki commit ile `revision_1` branch'ine push edildi
  (`6957e3f`, `a9410a2`).

## 2026-12-25

- `revision_experiments.py`: Reviewer 3'ün istediği ek analiz için `block_H` fonksiyonu
  eklendi (`README_H.txt`'deki talimata göre). k-NN, DT, GB, RF, XGBoost havuzundan 3'lü,
  4'lü ve 5'lü tüm stacking kombinasyonlarını kronolojik ayrımla (2015-2022 eğitim,
  2023-2024 test) dört görev için (Hourly/Daily × GHI/DNI) dener; her kombinasyon için
  R²/RMSE/fit süresini ve meta-learner (LinearRegression) ağırlıklarını kaydeder.
  `--blocks` varsayılan listesi `ABCDEFG` → `ABCDEFGH` olarak güncellendi.
  Çalıştırma: `python revision_experiments.py --blocks H` (~13 dakika sürdü).
- Çıktılar: `outputs/revision/H_combinations.csv`, `outputs/revision/H_meta_weights.csv`
  ve ikisini birleştiren `outputs/revision/H_outputs.zip` eklendi.
- `README_H.txt` (ana dizin): Reviewer 3'ün talimatı eklendi.
- `revision1/revision_experiments_rev1-2.py`: revizyon-1 çalışmasının eski (block H
  öncesi) hali arşivlendi.

## 2026-09-18

- `Kt_calculation.py`: `daily1` ve `daily2` Ho değerlerini tarih boyunca karşılaştıran PNG zaman serisi grafiği eklendi.

## 2026-07-29

- `LESSONS.html` (ana dizin): şablondaki lorem ipsum satırları silindi; `logs/log.md`'deki
  düzeltmelerden çıkarılan dersler sistematik olarak eklendi (Date / StepNo / Step / Issue /
  Cause / Fix / Lesson kolonları). Pipeline'ın 10 adımını kapsayacak şekilde adım-bazlı
  pastel renk kodları genişletildi (Step 7-8 ve altyapı için Step 0 eklendi). İşlenen dersler:
  gündüz filtresi UTC kayması (Step 3), Cloud Type one-hot + int cast (Step 3), k-NN
  StandardScaler pipeline (Step 5), SHAP `.predict` callable (Step 8), en iyi model-only SHAP
  döngüsü (Step 8), `group_onehot_shap` toplama (Step 8), matplotlib Agg backend (Step 8),
  TreeExplainer `silent` vs `check_additivity` (Step 8), subagent frontmatter/konum (altyapı).
- `LESSONS.html`: renk kodlarını açıklayan tıklanabilir bir **lejant** eklendi (Step 0/3/5/8,
  her biri kısa adım açıklamasıyla) — lejant öğesine tıklamak da tabloyu filtreliyor
  (`filterByStep` fonksiyonu yeniden kullanıldı).

## 2026-07-28

- İNCELEME (kod değişikliği yok): Step 8 ile Step 8.A arasındaki SHAP değerlerinde küçük
  farklar kontrol edildi. Sonuç: **beklenen davranış, hata değil**. Ağaç-tabanlı kazananlar
  (ör. Daily DNI → `GBM`) `TreeExplainer` (kesin/exact) kullandığı ve iki adım da aynı 300'lük
  örneklemi kullandığı için değerler birebir aynı olmalı. Ağaç-DIŞI kazananlar — Daily GHI →
  `Hybrid_4` (StackingRegressor), Hourly GHI → `Hybrid_6`, Hourly DNI → `Hybrid_3` — yaklaşık
  `PermutationExplainer` kullanıyor ve Step 8.A hız için farklı girdi veriyor: örneklem satır
  sayısı (Step 8: `min(300,len)`; Step 8.A ağaç-dışı: `min(100,len)`) ve farklı arka plan
  (background) kümesi. Bu yüzden `mean |SHAP|` farklı satırlar üzerinden ortalanıyor ve permütasyon
  tahmini küçük ondalıklarda oynuyor. Özellikle Daily GHI'de `KT` baskın özellik olduğu için fark
  orada göze çarpıyor. İstenirse Step 8.A ağaç-dışı 100 satır sınırı yalnızca büyük (hourly) veri
  setlerine uygulanıp daily'de Step 8 ile aynı örneklem kullanılarak farklar giderilebilir.

- `main.py` STEP 8.A (hata düzeltme): SHAP explainer çağrısındaki `try/except` bloğu
  `TreeExplainer.__call__() got an unexpected keyword argument 'silent'` hatası veriyordu.
  Sebep: ağaç modelleri (Daily kazananlar: `Hybrid_4`, `GBM`) `TreeExplainer` kullanıyor ve
  `silent` argümanını kabul etmiyor; `try/except`'in her iki dalı da `silent=True` geçtiği için
  ikinci deneme de aynı hatayla çöküyordu. Çözüm: `try/except` yerine `is_tree` bayrağına göre
  dallanma — ağaç modeli `check_additivity=False` alır (tqdm çubuğu zaten yok), ağaç-dışı model
  `silent=True` alır (tqdm çubuğunu gizler). Hem 8.A.3 (ana örneklem) hem 8.A.10 (decision plot
  penceresi) çağrılarında düzeltildi. İki explainer farklı anahtar kelime kabul ediyor:
  `TreeExplainer` → `check_additivity` (var), `silent` (yok); genel `Explainer` → tersi.

- `main.py` (import bloğu): matplotlib artık `matplotlib.use("Agg")` ile **etkileşimsiz
  backend** kullanıyor (pyplot import'undan önce). Sebep: Step 8.A yoğun SHAP çiziminde
  TkAgg backend'i `RuntimeError: main thread is not in main loop` ve `Tcl_AsyncDelete:
async handler deleted by the wrong thread` hatası verip süreci çökertiyordu. Betik
  yalnızca PNG kaydettiği (pencere açmadığı) için Agg doğru backend'dir; tüm adımları etkiler.
- `main.py` STEP 8.A: Basit tek bar plot'tan **tam SHAP açıklanabilirlik paketine**
  genişletildi. Her deney için kazanan model bir kez SHAP ile hesaplanıp (callable explainer
  → tek `shap.Explanation`, waterfall/force için gereken `base_values` dahil) şu figürler
  üretiliyor: **bar** (8.A.5), **bee swarm** (8.A.6), en açık/en kapalı gün için **waterfall**
  (8.A.8) ve **force** (8.A.9). Waterfall/force artık 4 deneyin hepsinde çalışıyor (Step 8'de
  yalnızca Daily). Uç günler örneklem içindeki hedef değerin max/min'inden seçiliyor.
- `main.py` STEP 8.A (8.A.10): 30 günlük (clearest güne göre ±15) **stacked SHAP decision
  plot** eklendi — Step 8'deki decision plot'un basit/standalone karşılığı.
- `main.py` STEP 8.A (8.A.11 / özet tablo): her deney için **kazanan model + ilk 3 SHAP
  özelliği** (isim ve değer) `tabulate` ile tablo olarak yazdırılıyor. Kolonlar: Experiment,
  Winner model, Rank1..3 feature/value.
- `main.py` STEP 8.A (hız/gürültü): ağaç-dışı modeller (Hybrid kazananlar) yavaş
  `PermutationExplainer` kullandığı için örneklem 300 yerine **100 satıra** düşürüldü
  (`is_tree` bayrağı; ağaç modelleri 300'de kalır). `silent=True` ile SHAP'in satır-satır
  tqdm ilerleme çubuğu (`6/300 ...` spam'i) gizlendi.
- `main.py` STEP 8.A (8.A.0 + 8.A.3b): yeni `merge_cloudtype()` yardımcı fonksiyonu eklendi —
  `CloudType_*` one-hot SHAP sütunlarını (SHAP toplanabilir olduğu için) toplayıp tek bir
  **"Cloud Type"** sütununa indiriyor. Ana açıklamaya (8.A.3b) ve decision plot penceresine
  uygulanıyor; böylece tüm 8.A figürleri ~10 küçük bar yerine tek birleşik Cloud Type gösteriyor.
  Daily deneyler (Cloud Type yok) değişmeden geçer. Step 8'deki `group_onehot_shap()` ile aynı fikir.

- `main.py` STEP 8: Daily deneyler için, 30 günlük stacked SHAP decision plot'un hemen
  ardına aynı pencereyi (clearest güne göre ±15 gün) kullanan bir **stacked SHAP force
  plot** eklendi. Force plot çoklu örnek (multi-instance) durumunu statik/matplotlib
  formunda desteklemediği için, `shap.plots.force(...)` çıktısı `shap.save_html()` ile
  interaktif bir HTML dosyasına kaydediliyor: `outputs/plots/{city}_{model}_force_
{experiment}_clearest_30d.html`. Zaten hesaplanmış olan `window_shap`/`window_X`
  (decision plot ile aynı) yeniden kullanıldı, ek SHAP hesaplaması yapılmadı.
  Test çalıştırmasında iki dosya üretildi: `NewOrleans_gbm_force_daily_dni_clearest_30d.html`
  ve `NewOrleans_hybrid_4_force_daily_ghi_clearest_30d.html` (best model'ler o deneyler için).

## 2026-07-23

- `main.py` STEP 3.2: Cloud Type artık **one-hot encode** ediliyor (`CloudType_0`...`CloudType_9`,
  `pd.get_dummies(...).astype(int)`). Önceden yalnızca `pd.to_numeric` ile sayıya çevriliyordu
  ve tek bir sıralı (ordinal) özellik gibi modele veriliyordu — halbuki Cloud Type kodları
  (açık, sirrus, kümülüs, vb.) sırasız kategorilerdir; `.astype(int)` kullanıldı çünkü
  `get_dummies`'in varsayılan `bool` çıktısı SHAP'in maskeleyicisinde (`np.isclose`/`isfinite`)
  dtype hatasına yol açtı. Ham sayısal `Cloud Type` sütunu da (özellik matrisine girmeden)
  saklanıyor — Step 3.4 özet tablosu ve Step 8 SHAP gruplama için kullanılıyor.
- `main.py` STEP 3.4: özet istatistik tablosu one-hot sütunlar yerine ham `Cloud Type`
  sütununu kullanacak şekilde güncellendi (one-hot sütunların min/mean/max'ı anlamsız olurdu).
- `main.py` STEP 8: yeni `group_onehot_shap()` yardımcı fonksiyonu eklendi — SHAP değerleri
  toplamsal (additive) olduğu için, `CloudType_*` sütunlarının SHAP değerleri örnek başına
  toplanarak tek bir "Cloud Type" katkısına indirgeniyor. Bu, Step 8.3'te `shap_vals`
  hesaplandıktan hemen sonra çağrılıyor; böylece bar/beeswarm/waterfall/force grafiklerinin
  hiçbiri değiştirilmeden hepsi tek bir "Cloud Type" satırı gösteriyor (10 ayrı
  `CloudType_X` satırı yerine). Doğrulandı: Hourly GHI için "Cloud Type (0-9)" mean
  |SHAP| = 101.18 (2. sırada), Hourly DNI için 235.43 (1. sırada) — tek satır olarak.
  Bilinen yan etki: Step 8.0 korelasyon ısı haritası hâlâ 10 ayrı `CloudType_X` satırı
  gösteriyor, çünkü Pearson korelasyonu SHAP gibi toplanabilir değil; ayrı bir iyileştirme
  olarak bırakıldı.

## 2026-07-18

- `main.py` STEP 3.1: gündüz filtresi 6–18'den **11–23'e** düzeltildi (UTC kayması).
  Veri kontrolüyle doğrulandı: GHI>0 saatleri UTC 12–23'te (zirve UTC 18 = yerel öğlen,
  New Orleans UTC−6). Eski 6–18 filtresi karanlık sabah saatlerini dahil edip parlak
  öğleden sonra saatlerini (UTC 19–23) dışlıyordu. 11–23 aynı zamanda CLAUDE.md
  varsayılanı. Not: Günlük KT>1 sorunu bu değişiklikle çözülmez — o, günlük
  toplamların UTC tarihine göre gruplanmasından (main.py:227 ve :563) kaynaklanıyor
  ve ayrı bir yerel-tarih düzeltmesi gerektiriyor.

- `utils/console_print_helpers.py`: `print_plot_comment(fig_name, comment)` fonksiyonu
  eklendi — her grafik kaydedildikten sonra konsola en fazla 3 cümlelik, 90 karakterde
  sarılan ">> Figure comment (...)" bloğu basar; output.txt → report.md → HTML
  zincirinden geçtiği için yorumlar rapora da girer.

- `main.py`: 8 aktif grafik noktasına veriye duyarlı (f-string ile gerçek değer gömülü,
  İngilizce) yorum eklendi: Step_1 (zirve ay + yıllık ortalamalar), Step_2 (delta ve KT
  aralıkları), hibrit scatter (en iyi/en kötü deney R²), hibrit bar (hibritin kazandığı
  deney sayısı), korelasyon heatmap (hedefle en güçlü +/- korelasyonlu özellik —
  `plot_corr_heatmap` fonksiyonuna `targets` parametresi eklendi), SHAP bar (en etkili
  özellik + mean |SHAP|), SHAP beeswarm (en etkili özelliğin yönü), SHAP waterfall/force
  (seçili günün KT'si + baskın özellik). Devre dışı bloklardaki savefig'lere dokunulmadı.

- `main.py` STEP 8.0 eklendi: korelasyon ısı haritaları. Saatlik (gündüz-filtreli,
  feature_cols + GHI/DNI) ve günlük (feature_cols_daily + günlük hedefler) Pearson
  korelasyon matrisleri matplotlib imshow ile çizilir (RdBu_r, sabit -1..+1 skala,
  hücre içi anotasyon) ve `outputs/plots/Step_8_correlation_hourly.png` /
  `Step_8_correlation_daily.png` olarak kaydedilir; hedef sütunlarıyla korelasyonlar
  konsola tablo olarak yazdırılır. CLAUDE.md STEP-8'de tanımlı olup eksik olan
  heatmap gereksinimi kapatıldı.

- `utils/report_to_html.py`: figür-sekme eşlemesi genelleştirildi — `Step_N_*`
  biçimindeki tüm dosya adları artık dinamik olarak STEP N sekmesine eşlenir
  (`FIGURE_STEP_GENERIC_RE`); Step_1/Step_2 özel kuralları kaldırıldı.

- `main.py` STEP 5.2.2 eklendi: iki yeni ensemble modeli. `Hybrid_Stacking_Trees`
  (ET + XGBoost + LGBM tabanlı StackingRegressor, meta=Ridge(alpha=1.0), cv=5) —
  bagging + iki farklı boosting ailesini harmanlayan, MLP/k-NN içermediği için
  hızlı ağaç-çeşitliliği stack'i. `Hybrid_Voting` (aynı taban modellerle
  VotingRegressor) — öğrenilmiş blend'in basit ortalamayı geçip geçmediğini
  gösteren karşılaştırma çizgisi; TEST STEP 5.6'daki elle 50/50 RF+XGBoost
  ortalamasının resmileştirilmiş hâli. `passthrough=True` varyantı yorum
  satırı olarak bırakıldı.

- `main.py`: yazdırılan adım etiketleri CLAUDE.md numaralandırmasıyla hizalandı
  (kod mantığı değişmedi, sadece print metinleri): saatlik veri hazırlama
  "STEP 4 starts" → "STEP 3 starts"; 10-fold CV "STEP 6" → "STEP 7"
  (starts/finished); STEP 1 sonundaki yanlış "Step 2 finished" → "STEP 1
  finished"; CV karşılaştırma tablosundaki kalıntı "Step 11/12" ve "Step 3/4"
  etiketleri "STEP 5 / STEP 7" olarak düzeltildi; STEP 9'a başlangıç print'i
  eklendi (HTML raporda kendi sekmesini oluşturur); dosya başındaki adım
  listesi docstring'i güncellendi. HTML rapor sekmeleri artık STEP 1-2-3-4-5-7-8-9
  olarak doğru ayrışır (STEP 6 metrikleri STEP 5 içinde hesaplanır).

- `utils/report_to_html.py` eklendi (STEP-10). `report.md`'yi tek dosyalık sekmeli
  HTML rapora çevirir: ilk sekme MathJax ile render edilen formüller (delta, Ho, KT,
  R², MAE, MSE, RMSE, MASE), her pipeline adımı ayrı sekme (`## STEP N ... starts`
  başlıklarına göre bölünür; aynı ana numaralı bölümler, ör. STEP 5 ve STEP 5.6,
  aynı sekmede birleşir), `outputs/plots/` içindeki tüm PNG'ler base64 gömülü —
  dosya tek başına taşınabilir. Harici bağımlılık yok (MathJax CDN hariç).

- `main.py` sonuna STEP-10 çağrısı eklendi: STEP-9 (report.md) sonrası
  `utils.report_to_html.convert_file` çağrılarak
  `outputs/reports/Report_NewOrleans_web.html` üretilir. Mevcut adımlara
  dokunulmadı.

## 2026-07-16

- `main.py` STEP-5: `models` sözlüğüne `HistGradientBoostingRegressor` (HistGBRT,
  max_iter=100, learning_rate=0.1, max_depth=None, random_state=42) eklendi. Import
  `sklearn.ensemble` satırına eklendi. STEP 8.3 SHAP döngüsündeki tree-based
  isinstance listesine de dahil edildi, çünkü `shap.TreeExplainer` histogram tabanlı
  gradient boosting modellerini destekliyor — bu sayede HistGBRT hızlı ağaç SHAP
  yolunu kullanacak, yavaş genel `.predict` explainer'a düşmeyecek.

- `main.py` STEP-5: `models` sözlüğüne `AdaBoostRegressor` (n_estimators=100,
  learning_rate=0.1, random_state=42) eklendi. `sklearn.ensemble` import satırına
  eklendi; SHAP tarafında tree-based isinstance listesine dahil edilmedi, zira
  `shap.TreeExplainer` AdaBoost'u desteklemiyor — genel `.predict` tabanlı explainer
  yoluna düşüyor.

- `main.py` satır 1243: STEP 8.3 SHAP hesaplama döngüsünde ağaç-dışı modeller için
  kullanılan `shap.Explainer(model, sample)` çağrısı `shap.Explainer(model.predict, sample)`
  olarak düzeltildi. k-NN modeli aktif edilince SHAP, `KNeighborsRegressor` nesnesini
  doğrudan çağırmaya çalışıp `TypeError: not callable` hatası veriyordu — SHAP yalnızca
  belirli tanıdığı model tiplerini (linear, ağaç tabanlı) çıplak nesne olarak kabul ediyor,
  diğerlerinde `.predict` fonksiyonunun verilmesi gerekiyor. Düzeltme tüm sklearn tabanlı
  modeller için genel geçer.

- `main.py` satır 755: `k-NN` modeli artık `MLP` ile aynı şekilde `StandardScaler` içeren
  bir `Pipeline` içine alındı (`KNeighborsRegressor` özellik ölçeklerine duyarlı, mesafe
  hesabı ölçeklenmemiş özelliklerde (ör. sıcaklık 0-40 vs. basınç 980-1000) yanlış komşu
  seçimine yol açıyordu). Düzeltme sonrası k-NN R² skoru önceki seviyesine döndü.

- `main.py` STEP 8.3 (satır ~1224-1285): SHAP hesaplama döngüsü, her deney (Hourly GHI,
  Hourly DNI, Daily GHI, Daily DNI) için **9 modelin tamamı yerine yalnızca en iyi modeli**
  (Step 5 R² skoruna göre `all_results`'tan seçilen) işleyecek şekilde yeniden yapılandırıldı.
  Bu, özellikle ağaç-dışı modellerde (k-NN, MLP, LR, DT, AdaBoost) yavaş çalışan genel SHAP
  explainer'ının gereksiz yere 9 kez değil, deney başına 1 kez çalışmasını sağlayarak
  çalışma süresini önemli ölçüde kısaltıyor. Sonraki bar/beeswarm/waterfall/force plot
  adımları da otomatik olarak yalnızca bu seçilen en iyi modeller için üretiliyor.

## 2026-07-15

- `log.md` oluşturuldu ve bu kaydın CLAUDE.md içinde zorunlu tutulması istendi.
- `.claude/agents/orchestrator.md` ve `.claude/agents/software-mentor.md` eklendi: eski
  `agents/` klasöründeki dosyalar Claude Code tarafından subagent olarak tanınmıyordu
  (yanlış konum + eksik/hatalı frontmatter). Doğru konuma ve `name:` alanı içeren
  frontmatter formatına taşındı.
- Eski `agents/orchestrator.md` ve `agents/software_mentor.md` dosyaları
  `archive/deprecated_scripts/` altına taşındı, `agents/` klasörü silindi.
- `archive/deprecated_scripts/orchestrator.md` tamamen silindi: içeriği CLAUDE.md'ye
  zaten geçmişti (superset doğrulandı), dosya hiç git'e commit edilmemişti, kayıp yok.
- `.claude/agents/orchestrator.md` (subagent) silindi: içeriğinin tamamı CLAUDE.md'de
  zaten mevcuttu, ayrı bir orchestrator subagent'ına gerek görülmedi. Artık pipeline
  ana konuşma akışında CLAUDE.md talimatlarıyla yürütülüyor; sadece `software-mentor`
  subagent'ı kaldı.
