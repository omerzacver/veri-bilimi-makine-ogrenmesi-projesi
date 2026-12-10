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
| **Faz 1 (%35)** | 1. Veri Hazırlama ve Temizleme | ✅ Tamamlandı |
| | 2. İstatistik ve Keşifsel Veri Analizi (EDA) | ✅ Tamamlandı |
| Faz 2 | 3. Modelleme (Doğrusal, Polinomsal Regresyon, Karar Ağacı) | ⏳ Sırada |
| | 4. Değerlendirme (R², RMSE, MAE, Cross-Validation, hiperparametre) | ⏳ |
| | 5. Model kaydı ve FastAPI tahmin servisi | ⏳ |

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
├── veri bilimi veri seti/              # Ham veri (3 parça .csv.xz + kategori isimleri)
├── notebooks/
│   └── 01_veri_hazirlama_ve_eda.ipynb  # Faz 1: Aşama 1 + Aşama 2 (açıklamalı, çıktılarıyla)
├── data/processed/
│   └── youtube_cleaned_for_modeling.csv  # 180.500 satır, modellemeye hazır
└── reports/figures/                    # 9 adet yüksek çözünürlüklü PNG grafik
```

## Çalıştırma
```bash
pip install pandas numpy matplotlib seaborn jupyter
jupyter notebook notebooks/01_veri_hazirlama_ve_eda.ipynb
```
Notebook, veri klasörünü otomatik bulur. Çıktı veri setini ve grafikleri yeniden üretir.
