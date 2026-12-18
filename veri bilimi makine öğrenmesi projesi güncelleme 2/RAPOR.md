# Güncelleme 2 Raporu — Modelleme, Değerlendirme ve Uygulama

**Proje:** Sosyal Medya Etkileşim Tahmini — YouTube Trend Videolarında Beğeni Tahmini
**Öğrenci:** Ömer Yasin Ekici — 363425022
**Ders:** Veri Bilimi ve Uygulamalı Makine Öğrenmesi
**Tarih:** 17 Aralık 2026

---

## 1. Özet

Güncelleme 1'de veri hazırlanmış ve keşifsel veri analizi (EDA) yapılmıştı (Aşama 1–2). Bu güncellemede projenin kalan üç aşaması tamamlandı:

| Aşama | Yapılanlar | Dosya |
|---|---|---|
| **3. Modelleme** | Sızıntısız ön işleme (`Pipeline` + `ColumnTransformer`), Doğrusal Regresyon, Polinomsal Regresyon, Karar Ağacı Regresörü | `notebooks/02_modelleme_ve_degerlendirme.ipynb` |
| **4. Değerlendirme** | R², RMSE, MAE; 5 katlı çapraz doğrulama; aşırı öğrenme analizi; `GridSearchCV` ile hiperparametre ayarı | aynı notebook, `reports/model_sonuclari.csv` |
| **5. Sunum ve API** | Model kaydı (`joblib`), FastAPI tahmin servisi, masaüstü uygulaması, uygulama testi | `models/`, `api/`, `uygulama/`, `test videolari/` |

**Ana sonuç:** En iyi model, ayarlanmış **Karar Ağacı Regresörüdür** (`max_depth=25`, `min_samples_leaf=30`). Test setinde **R² = 0,377** elde etti. Bu değer, yalnızca yükleme öncesi bilgiler kullanılarak ve veri sızıntısı olmadan elde edilen gerçekçi bir sonuçtur.

---

## 2. Aşama 3 — Modelleme

### 2.1 Veri ve hedef
- **Girdi:** `data/processed/youtube_cleaned_for_modeling.csv`. Güncelleme 1'de temizlenen 180.500 video ve 14 yayın öncesi özellik içerir.
- **Hedef:** `log1p(likes)`. Beğeni dağılımı aşırı sağa çarpık olduğu için (çarpıklık 37,8) log dönüşümü uygulandı. Tahminler `expm1` ile tekrar beğeni sayısına çevrilir.
- **Eğitim / test ayrımı:** %80 / %20 (144.400 / 36.100 video), `random_state=42`. Aynı videonun farklı ülkelerdeki kayıtları Güncelleme 1'de teke indirildiği için aynı video hem eğitim hem test setine düşemez.

### 2.2 Ön işleme (sızıntı kontrolü)
| Özellik türü | Özellikler | İşlem |
|---|---|---|
| Kategorik | `country`, `category_name`, `time_of_day` | One-Hot Encoding |
| Sayısal | `publish_hour`, `publish_day_of_week`, `tag_count`, `title_length`, `title_word_count`, `desc_length` | `log1p` + standart ölçekleme |
| İkili (0/1) | `is_weekend`, `has_uppercase_word`, `has_punctuation`, `has_link`, `comments_disabled` | standart ölçekleme |

Ölçekleme ve kodlama adımları bir `Pipeline` içinde tutuldu. Böylece bu adımlar **yalnızca eğitim verisinden öğrenilir.** Çapraz doğrulamada her katın ön işlemesi de sadece o katın eğitim kısmından öğrenilir.

### 2.3 Modeller
| Model | Açıklama |
|---|---|
| Taban çizgisi | Her videoya eğitim ortalamasını tahmin eder (karşılaştırma için) |
| Doğrusal Regresyon | Her özelliğin beğeniye doğrusal bir etkisi olduğunu varsayar |
| Polinomsal Regresyon | Sayısal özelliklerin kuvvetleri ve ikili etkileşimleri eklenir (derece ayarlandı) |
| Karar Ağacı Regresörü | Veriyi kurallarla böler; doğrusal olmayan ilişkileri ve etkileşimleri yakalar |

---

## 3. Aşama 4 — Değerlendirme ve İyileştirme

### 3.1 5 katlı çapraz doğrulama (başlangıç ayarları, eğitim seti)
| Model | Eğitim R² | CV R² (ort.) | CV R² (std) | CV RMSE | CV MAE |
|---|---:|---:|---:|---:|---:|
| Taban çizgisi | 0,000 | 0,000 | 0,000 | 1,979 | 1,596 |
| Doğrusal Regresyon | 0,285 | 0,284 | 0,004 | 1,674 | 1,338 |
| Polinomsal Regresyon (d=2) | 0,302 | 0,300 | 0,004 | 1,656 | 1,321 |
| Karar Ağacı (derinlik=10) | 0,329 | 0,296 | 0,006 | 1,661 | 1,311 |

Üç model de taban çizgisini belirgin şekilde geçiyor. Standart sapmaların çok küçük olması, modellerin farklı veri parçalarında tutarlı sonuç verdiğini gösteriyor.

### 3.2 Aşırı öğrenme analizi
Karar ağacının derinliği artırıldıkça eğitim ve doğrulama başarısı:

| max_depth | 4 | 8 | 12 | **14** | 18 | 25 | 30 | sınırsız |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Eğitim R² | 0,181 | 0,282 | 0,380 | 0,437 | 0,568 | 0,818 | 0,937 | **1,000** |
| Doğrulama R² | 0,180 | 0,268 | 0,309 | **0,313** | 0,276 | 0,138 | 0,044 | **−0,013** |

Sınırsız ağaç eğitim verisini tamamen ezberliyor (R² = 1,00), yeni videolarda ise hiçbir şey bilemiyor (R² ≈ 0). Bu, **aşırı öğrenmenin (overfitting)** açık bir örneği.

![Aşırı öğrenme](reports/figures/10_asiri_ogrenme_derinlik.png)

### 3.3 Hiperparametre optimizasyonu (`GridSearchCV`, 5 katlı)
- **Polinomsal Regresyon:** derece ∈ {1, 2, 3} → en iyi **derece 3** (CV R² = 0,309)
- **Karar Ağacı:** `max_depth` ∈ {14, 16, 18, 20, 22, 25, 30} × `min_samples_leaf` ∈ {10, 20, 30, 50, 100} → 35 kombinasyon, 175 model eğitildi → en iyi **`max_depth=25`, `min_samples_leaf=30`** (CV R² = 0,367)

Yaprak başına en az 30 video şartı, derin ağacın birkaç videoya özel kurallar ezberlemesini engelliyor (düzenlileştirme). Bu sayede derinlik 25 olmasına rağmen doğrulama başarısı 0,138'den 0,367'ye çıkıyor.

![GridSearch](reports/figures/11_gridsearch_agac.png)

### 3.4 Test seti sonuçları (final)
| Model | Eğitim R² | **Test R²** | Test RMSE | Test MAE | Tipik sapma |
|---|---:|---:|---:|---:|---:|
| Taban çizgisi | 0,000 | 0,000 | 1,987 | 1,600 | 4,96 kat |
| Doğrusal Regresyon | 0,285 | 0,281 | 1,685 | 1,345 | 3,84 kat |
| Polinomsal Regresyon (d=3) | 0,312 | 0,306 | 1,656 | 1,317 | 3,73 kat |
| **Karar Ağacı (ayarlı)** | 0,481 | **0,377** | **1,568** | **1,194** | **3,30 kat** |

*RMSE ve MAE log ölçeğindedir. "Tipik sapma" = e^MAE, yani tahminin gerçek beğeni sayısından tipik olarak kaç kat saptığı.*

![Model karşılaştırma](reports/figures/12_model_karsilastirma.png)

**Yorum:**
- Karar ağacı üç metrikte de en iyi model. Kategori, ülke ve açıklama gibi değişkenler arasındaki **etkileşimleri** yakalayabildiği için doğrusal modellerden üstün.
- Polinom terimleri doğrusal modele küçük ama tutarlı bir iyileşme sağlıyor (0,281 → 0,306).
- Artıklar sıfır etrafında simetrik (ortalama −0,016). Model sistematik olarak fazla ya da az tahmin etmiyor. Tahminlerin yarısı gerçek değerin yaklaşık 2,5 katı içinde.

### 3.5 Özelliklerin önemi
| Özellik | Önem |
|---|---:|
| Açıklamada link | %22 |
| Ülke | %21 |
| Kategori | %17 |
| Açıklama uzunluğu | %11 |
| Etiket sayısı | %7 |
| Başlık uzunluğu | %6 |
| Yükleme saati | %5 |

Açıklamada link olması, genellikle sosyal medya ve sponsor bağlantıları paylaşan profesyonel kanalların işaretidir. Model bu özelliği, veride bulunmayan "kanal büyüklüğü" bilgisinin yerine kullanıyor gibi görünüyor.

![Özellik önemi](reports/figures/15_ozellik_onemi.png)

---

## 4. Aşama 5 — Model Kaydı ve Tahmin API'si

- **Model dosyası:** `models/en_iyi_model.joblib`. Ön işleme ve karar ağacının tamamını içeren `Pipeline`, scikit-learn 1.9.1 ile kaydedildi. Ağaçta 6.685 düğüm, 3.343 yaprak var.
- **Model bilgisi:** `models/model_bilgisi.json` (parametreler, test metrikleri, kategori listeleri)
- **API:** `api/main.py` (FastAPI)

```bash
pip install -r api/requirements.txt
uvicorn api.main:app --reload        # → http://127.0.0.1:8000/docs
```

| Uç nokta | Açıklama |
|---|---|
| `GET /` | Servis bilgisi |
| `GET /model-bilgisi` | Model parametreleri ve metrikleri |
| `POST /tahmin` | Ham video bilgilerini (ülke, kategori, saat, gün, başlık, etiketler, açıklama) alır. Tahmini beğeniyi, 24 saatlik tahminleri ve en iyi yükleme saatini döndürür |

Başlık uzunluğu, etiket sayısı ve link kontrolü gibi özellikler, hem API'de hem uygulamada aynı fonksiyonla (`uygulama/tahmin_motoru.py → ozellikleri_hesapla`) hesaplanır. Böylece iki taraf her zaman tutarlı sonuç verir.

Test videosu için API'nin hesapladığı sonuç (Bölüm 6'daki girdilerle, Pazar 17:00):

```json
{"tahmini_begeni": 22264, "en_iyi_saat": 17, "en_iyi_saatte_tahmin": 22264, "saat_etkisi_var": true, ...}
```

---

## 5. Masaüstü Uygulaması

**`YouTube Begeni Tahmini.bat`** ile ya da **`Masaustune Kisayol Olustur.bat`** ile oluşturulan masaüstü kısayoluyla açılır. Uygulamanın kendi ikonu vardır. Yalnızca Python'un standart kütüphanesini (tkinter) kullandığı için ek kurulum gerektirmez.

**Akış:** Video Yükle → kategori → kısa/uzun → ülke → başlık ve etiketler → açıklama → yükleme zamanı (veya "Sen öner") → **Analiz**

- **Video Yükle:** MP4/MOV dosyasının süresi dosyadan okunur ve 60 saniyeye kadar olan videolar otomatik "kısa video" seçilir. Başlık da dosya adından doldurulur.
- **Analiz ekranı:**
  - Tahmini beğeni ve olası aralık (benzer videoların alt ve üst çeyreği)
  - Aynı ülke ve kategorideki trend videolara göre seviye ("ortalamanın üstünde, %70'inden fazla" gibi)
  - En iyi yükleme günü ve saati, 24 saatlik grafikle. Model saati önemsemediğinde öneri gerçek veriden (`istatistikler.json`) hesaplanır.
  - "Ne olur eğer" analizi: model başlık, etiket, açıklama ve link değişikliklerini tek tek dener ve beğeniyi en çok artıran 3 öneriyi gösterir.
- **Doğruluk kontrolü:** Uygulama, karar ağacının JSON'a aktarılmış kopyasını (`uygulama/model_agaci.json`) kullanır. Notebook'ta 2.000 test videosunda scikit-learn modeliyle **birebir aynı** tahminleri verdiği doğrulandı (maksimum fark 5·10⁻⁷).

![Uygulama adımları](reports/figures/17_uygulama_adimlari.png)

---

## 6. Uygulama Testi (Test Videosu)

Sistemi uçtan uca denemek için projenin hazırlanışını anlatan 35 saniyelik bir video hazırlandı ve uygulamaya yüklendi. Test ekran ekran kaydedildi.

| Dosya | İçerik |
|---|---|
| `test videolari/Makine Ogrenmesi ile YouTube Begeni Tahmini - Proje Sureci.mp4` | Test girdisi: 35 sn, 1280×720, projenin hazırlanış aşamalarını anlatan tanıtım videosu |
| `test videolari/Uygulama Testi - Proje Sureci videosu ile.mp4` | Testin kaydı: kısayoldan açılış → video seçimi → 6 adım → analiz (47 sn, altyazılı) |
| `test videolari/Kullanici Testi - Omer Yasin Ekici.mp4` | Öğrencinin kendi bilgisayarında yaptığı ekran kaydı (40 sn): uygulamaya başka bir video ("Kayıt 2026-12-12 192636.mp4", 0:32) yüklenir; süreye göre otomatik "Kısa video" seçimi, ülke, başlık ve açıklama adımları gösterilir |

**Girdiler**
| Alan | Değer |
|---|---|
| Video | Proje Sureci.mp4, 0:35 → otomatik **Kısa video** |
| Kategori / Ülke | Bilim & Teknoloji / ABD |
| Başlık | "Makine Ogrenmesi ile YouTube Begeni Tahmini Proje Sureci" (dosya adından, 56 karakter, 8 kelime) |
| Etiketler | 7 etiket (makine öğrenmesi, veri bilimi, python, …) |
| Açıklama | 274 karakter, GitHub linki var |
| Yükleme zamanı | "Sen öner" |

**Sonuç**
| Çıktı | Değer |
|---|---|
| Tahmini beğeni | **≈ 22.300** (olası aralık 8.450 – 90.900) |
| Seviye | **Ortalamanın üstünde**: ABD · Bilim & Teknoloji trend videolarının yaklaşık %70'inden fazla |
| En iyi yükleme zamanı | **Pazar 17:00**. Model 12:00–17:00 arasını diğer saatlerden belirgin şekilde yüksek tahmin ediyor (≈ 22.300'e karşı ≈ 11.200) |
| Öneriler | "Başlık, etiket ve açıklama zaten iyi görünüyor": açıklama uzun, link içeriyor ve 7 etiket var |

![Test sonucu](reports/figures/16_uygulama_test_sonucu.png)

**Gözlemler**
- Video seçme, süre okuma, otomatik format seçimi ve başlığı dosya adından doldurma doğru çalıştı.
- Uygulama (≈ 22.300) ve API (22.264) aynı girdiler için tutarlı sonuç verdi.
- Önerilerin çıkmaması beklenen bir durum: modelin en önemli gördüğü iki yayın öncesi sinyal (açıklamada link ve uzun açıklama) bu videoda zaten mevcut.

---

## 7. Sınırlılıklar

- **R² ≈ 0,38.** Beğeniyi asıl belirleyen faktörler (kanalın abone sayısı, içeriğin kalitesi, gündem) yükleme öncesi verilerde yok. İzlenme sayısı modele eklenseydi R² çok daha yüksek çıkardı, ama o zaman tahmin yükleme öncesinde yapılamazdı (veri sızıntısı).
- **Video süresi veride yok.** 2017-2018 verisinde video süresi bulunmuyor, Shorts da 2020'de çıktı. Bu yüzden uygulamadaki kısa/uzun seçimi tahmini etkilemiyor. Uygulama analiz ekranında bunu belirtiyor.
- **Veri trend videolarından oluşuyor.** Model, trend listesine girmiş bir video için beğeni tahmin ediyor. Hiç trend olmayan videolar için tahminler muhtemelen yüksek kalır.
- **Dönem 2017-2018.** Bugünkü YouTube algoritması ve izleyici davranışı farklı olabilir.

---

## 8. Güncelleme 2 Klasör Yapısı

```
veri bilimi makine öğrenmesi projesi güncelleme 2/
├── RAPOR.md                                   ← bu rapor
├── README.md
├── YouTube Begeni Tahmini.bat                 ← uygulamayı başlatır
├── Masaustune Kisayol Olustur.bat             ← masaüstüne ikonlu kısayol ekler
├── test videolari/                            ← test girdisi + test kaydı
├── notebooks/
│   ├── 01_veri_hazirlama_ve_eda.ipynb         (Aşama 1–2)
│   └── 02_modelleme_ve_degerlendirme.ipynb    (Aşama 3–4)
├── data/processed/youtube_cleaned_for_modeling.csv
├── models/        en_iyi_model.joblib, model_bilgisi.json
├── api/           FastAPI tahmin servisi
├── uygulama/      masaüstü uygulaması, tahmin motoru, ikon
├── reports/       model_sonuclari.csv, figures/ (17 grafik ve ekran görüntüsü)
└── veri bilimi veri seti/   ham veri (3 parça .csv.xz) + kategori isimleri
```
