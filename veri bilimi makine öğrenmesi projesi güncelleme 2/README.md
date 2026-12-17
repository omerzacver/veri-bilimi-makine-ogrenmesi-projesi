# Sosyal Medya Etkileşim Tahmini — YouTube Trend Videolarında Beğeni Tahmini

**Öğrenci:** Ömer Yasin Ekici — 363425022
**Ders:** Veri Bilimi ve Uygulamalı Makine Öğrenmesi

## Projenin Amacı
Bir YouTube videosunun **yüklenmeden önce bilinen** özelliklerinden (yükleme saati ve günü, kategori, etiket sayısı, başlık ve açıklama özellikleri, ülke) videonun alacağı **beğeni (`likes`) sayısını** tahmin eden bir regresyon modeli geliştirmek.

## Veri Seti
- **Kaynak:** [Trending YouTube Video Statistics](https://www.kaggle.com/datasets/datasnaek/youtube-new) — Mitchell J., Kaggle (Lisans: CC0)
- **Kapsam:** 14.11.2017 – 14.06.2018 arası, 10 ülkenin (CA, DE, FR, GB, IN, JP, KR, MX, RU, US) günlük trend listeleri
- **Ham veri:** 375.942 satır → ülke bazında tekrarlar silindikten sonra **208.685 satır, 17 sütun**
- **Konum:** `veri bilimi veri seti/` (GitHub'ın 25 MB sınırı nedeniyle 3 parça halinde `.csv.xz`, notebook parçaları otomatik birleştirir)

## Proje İlerlemesi

| Faz | Aşama | Durum |
|---|---|---|
| **Faz 1** | 1. Veri Hazırlama ve Temizleme | ✅ Tamamlandı |
| | 2. İstatistik ve Keşifsel Veri Analizi (EDA) | ✅ Tamamlandı |
| **Faz 2** | 3. Modelleme (Doğrusal, Polinomsal Regresyon, Karar Ağacı) | ✅ Tamamlandı |
| | 4. Değerlendirme (R², RMSE, MAE, 5-katlı CV, GridSearchCV) | ✅ Tamamlandı |
| | 5. Model kaydı, FastAPI tahmin servisi, masaüstü uygulaması | ✅ Tamamlandı |
| | Sonuç raporu ([RAPOR.md](RAPOR.md)) ve uygulama testi ([test videolari/](test%20videolari/)) | ✅ Tamamlandı |

## Faz 2 Özeti — Modelleme ve Değerlendirme

`notebooks/02_modelleme_ve_degerlendirme.ipynb` · %80 eğitim (144.400) / %20 test (36.100) · hedef: `log1p(likes)` · ön işleme `Pipeline` + `ColumnTransformer` içinde (sızıntısız)

| Model | Eğitim R² | **Test R²** | Test RMSE | Test MAE | Tipik sapma |
|---|---:|---:|---:|---:|---:|
| Taban çizgisi (ortalama) | 0,000 | 0,000 | 1,987 | 1,600 | 4,96 kat |
| Doğrusal Regresyon | 0,285 | 0,281 | 1,685 | 1,345 | 3,84 kat |
| Polinomsal Regresyon (derece 3) | 0,312 | 0,306 | 1,656 | 1,317 | 3,73 kat |
| **Karar Ağacı** (`max_depth=25`, `min_samples_leaf=30`) | 0,481 | **0,377** | **1,568** | **1,194** | **3,30 kat** |

- **5-katlı çapraz doğrulama** ile tüm modeller kararlı (std ≈ 0,004-0,006).
- **GridSearchCV:** polinom derecesi {1,2,3} ve ağaç için 7×5 = 35 kombinasyon (175 model) denendi.
- **Aşırı öğrenme:** Sınırsız derinlikteki ağaç eğitimde R² = 1,00, doğrulamada ≈ 0 verdi; ayar ile bu fark kapatıldı (`reports/figures/10_asiri_ogrenme_derinlik.png`).
- **En önemli özellikler:** açıklamada link (%22), ülke (%21), kategori (%17), açıklama uzunluğu (%11), etiket sayısı (%7).
- R² ≈ 0,38 sızıntısız, gerçekçi bir sonuç: kanal abone sayısı gibi asıl belirleyiciler yükleme öncesi verilerde yok.

| | |
|---|---|
| ![](reports/figures/12_model_karsilastirma.png) | ![](reports/figures/10_asiri_ogrenme_derinlik.png) |
| ![](reports/figures/11_gridsearch_agac.png) | ![](reports/figures/15_ozellik_onemi.png) |

## Uygulama

### Masaüstü uygulaması (`uygulama/`)
**`YouTube Begeni Tahmini.bat`** dosyasına çift tıklayın. Sade bir sihirbaz açılır:

1. **Video Yükle** — video dosyası seçilir (MP4/MOV süresi otomatik okunur, başlık dosya adından doldurulur)
2. Kategori → Kısa/Uzun → Ülke → Başlık ve etiketler → Açıklama → Yükleme zamanı (veya "Sen öner")
3. **Analiz ekranı:** tahmini beğeni ve olası aralık · aynı ülke ve kategorideki videolara göre seviye · en iyi yükleme günü ve saati · modelle yapılan "ne olur eğer" denemelerinden çıkan 3 öneri

Uygulama yalnızca Python'un standart kütüphanesini (tkinter) kullanır. Eğitilmiş karar ağacı `model_agaci.json` dosyasına aktarılmıştır ve scikit-learn modeliyle **birebir aynı** tahminleri verdiği notebook'ta doğrulanmıştır. Model yükleme saatini önemsemediğinde en iyi saat önerisi gerçek veriden (`istatistikler.json`, `istatistik_olustur.py` ile üretilir) hesaplanır. Not: video süresi eğitim verisinde bulunmadığından kısa/uzun seçimi tahmini etkilemez.

### Tahmin API'si (`api/`, FastAPI)
```bash
pip install -r api/requirements.txt
uvicorn api.main:app --reload
```
Tarayıcıda **http://127.0.0.1:8000/docs** adresinden test edilebilir. `POST /tahmin` ham video bilgilerini alır, kaydedilmiş modeli (`models/en_iyi_model.joblib`) kullanarak tahmini beğeni, saatlik tahminler ve en iyi yükleme saatini döndürür.

## Faz 1 Özeti

### Aşama 1 — Veri Hazırlama ve Temizleme
| Adım | Çıkarılan satır | Gerekçe |
|---|---:|---|
| `ratings_disabled == True` | 4.870 | Beğeni butonu kapalı, `likes` yapay olarak 0 |
| `video_error_or_removed == True` | 102 | Kaldırılmış/hatalı video |
| Yükleme tarihi > trend tarihi | 7 | Mantıksal olarak imkânsız |
| 30 günden geç trend olan eski videolar | 527 | Beğeniler yıllarca birikmiş, kıyaslanamaz |
| Ülkeler arası mükerrer video | 22.622 | Beğeni küresel bir sayaç; aynı video train+test'e düşmesin (sızıntı) |
| Mantıksal olarak hatalı beğeni kaydı | 57 | Beğeni açıkken 0 beğeni / imkânsız oran |
| **Sonuç** | **208.685 → 180.500** | %86,5 korundu |

- **Eksik değerler:** `description` sütunundaki 13.997 eksik değer silinmedi, boş metin ile dolduruldu (açıklama yazmamak da bir bilgi).
- **Veri sızıntısı önleme:** `views`, `dislikes`, `comment_count` ve trend tarihleri yayın **sonrası** oluştuğu için model girdisinden çıkarıldı (sadece EDA'da kullanıldı).
- **Yerel saat düzeltmesi:** `publish_time` UTC'dir. Her ülke kendi saat dilimine çevrilerek yerel yükleme saati hesaplandı.
- **Özellik üretimi (14 girdi):** `publish_hour`, `publish_day_of_week`, `is_weekend`, `time_of_day`, `tag_count`, `title_length`, `title_word_count`, `has_uppercase_word`, `has_punctuation`, `desc_length`, `has_link`, `comments_disabled`, `category_name`, `country`
- **Viral uç değerler:** Hatalı kayıtlar ayrıldı, organik viral videolar (BTS, Drake, Marvel vb.) korundu. Çarpıklık 37,8 → `log1p` sonrası 0,03. Modelleme `log_likes` üzerinden yapılacak.

### Aşama 2 — EDA Bulguları
1. Hedef değişken aşırı sağa çarpık; log dönüşümü dağılımı simetrik hale getiriyor.
2. **Kategori ve ülke** en ayırt edici değişkenler (medyan beğenide 12-26 kata varan farklar).
3. İzlenme/beğenmeme/yorum beğeniyle çok güçlü ilişkili (Spearman 0,77-0,86). Sızıntı olarak modelden çıkarılmaları bu yüzden kritik.
4. En güçlü yayın öncesi sayısal sinyaller: açıklamada link (0,33), açıklama uzunluğu (0,31), etiket sayısı (0,25).
5. Yükleme saatinin etkisi sınırlı ama var: öğleden sonra yüklenen videolar daha yüksek medyana sahip.

### Grafikler (`reports/figures/`)
| | |
|---|---|
| ![](reports/figures/01_hist_likes_ham_ve_log.png) | ![](reports/figures/04_heatmap_korelasyon.png) |
| ![](reports/figures/02_boxplot_kategori_log_likes.png) | ![](reports/figures/03_boxplot_ulke_log_likes.png) |
| ![](reports/figures/05_scatter_views_ve_tagcount.png) | ![](reports/figures/07_yukleme_saati_ve_gunu.png) |

## Klasör Yapısı
```
├── README.md
├── RAPOR.md                            # Güncelleme 2 sonuç raporu
├── YouTube Begeni Tahmini.bat          # Masaüstü uygulamasını başlatır
├── Masaustune Kisayol Olustur.bat      # Masaüstüne ikonlu kısayol ekler
├── test videolari/                     # Test videosu ve uygulama testi kaydı
├── veri bilimi veri seti/              # Ham veri (3 parça .csv.xz + kategori isimleri)
├── notebooks/
│   ├── 01_veri_hazirlama_ve_eda.ipynb          # Aşama 1 + 2
│   └── 02_modelleme_ve_degerlendirme.ipynb     # Aşama 3 + 4
├── data/processed/
│   └── youtube_cleaned_for_modeling.csv  # 180.500 satır, modellemeye hazır
├── models/
│   ├── en_iyi_model.joblib             # Kaydedilmiş Pipeline (ön işleme + karar ağacı)
│   └── model_bilgisi.json              # Parametreler, metrikler, kategori listeleri
├── api/                                # FastAPI tahmin servisi
├── uygulama/                           # Masaüstü uygulaması (tkinter) + tahmin motoru
└── reports/
    ├── model_sonuclari.csv             # Test metrikleri tablosu
    └── figures/                        # 17 grafik ve ekran görüntüsü (EDA, modelleme, uygulama)
```

## Çalıştırma
```bash
pip install pandas numpy matplotlib seaborn scikit-learn joblib jupyter
jupyter notebook notebooks/01_veri_hazirlama_ve_eda.ipynb   # sonra 02
```
Notebook'lar klasörleri otomatik bulur; veri setini, grafikleri, modeli ve uygulamanın model dosyasını yeniden üretir.
