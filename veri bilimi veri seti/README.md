# Sosyal Medya Etkileşim Tahmini — Veri Seti

**Öğrenci:** Ömer Yasin Ekici — 363425022
**Ders:** Veri Bilimi ve Uygulamalı Makine Öğrenmesi
**Proje:** Sosyal Medya Etkileşim Tahmini (Proje 20)

## Projenin amacı
Bir YouTube videosunun **yüklenmeden önce bilinen** özelliklerinden (yükleme saati/günü, kategori, etiket sayısı, başlık, ülke) videonun alacağı **beğeni (likes) sayısını** tahmin eden bir regresyon modeli geliştirmek.

## Kaynak
- **Trending YouTube Video Statistics** — Mitchell J., Kaggle
  https://www.kaggle.com/datasets/datasnaek/youtube-new
- Lisans: **CC0: Public Domain**
- Veri YouTube API ile toplanmış; 14.11.2017 – 14.06.2018 arasında 10 ülkenin günlük trend listelerini içerir.

## Hazırlık (karma veri seti)
Orijinal veri her ülke için ayrı CSV dosyası olarak geliyor (toplam 375.942 satır, ~540 MB). Projede kullanılmak üzere şu adımlarla tek bir dosyada birleştirildi:

1. 10 ülkenin dosyaları (CA, DE, FR, GB, IN, JP, KR, MX, RU, US) birleştirildi ve **`country`** sütunu eklendi.
2. Aynı video trend listesinde birden fazla gün kaldığı için tekrar eden satırlar bulunuyordu. Her ülke + video için **son trend günündeki** kayıt tutuldu (375.942 → **208.685 satır**).
3. Kategori numaraları, veri setindeki JSON dosyalarından **`category_name`** sütunu olarak isimlendirildi.
4. Dosya boyutunu küçültmek için `description` ve `thumbnail_link` sütunları çıkarıldı; `tags` metni yerine **`tag_count`** (etiket sayısı) sütunu bırakıldı.

Eksik değer temizliği, aykırı değer analizi, özellik türetme (saat, gün vb.) ve modelleme proje notebook'unda yapılacaktır.

## Dosyalar
| Dosya | Açıklama |
|---|---|
| `youtube_trending_karma.zip` | Tam veri seti (içinde `youtube_trending_karma.csv`, 208.685 satır × 18 sütun) |
| `ornek_ilk_1000_satir.csv` | GitHub'da önizleme için ilk 1000 satır |

## Sütunlar
| Sütun | Açıklama |
|---|---|
| `video_id` | YouTube video kimliği |
| `country` | Videonun trend olduğu ülke |
| `title` | Video başlığı |
| `channel_title` | Kanal adı |
| `category_id` / `category_name` | Video kategorisi (Music, Gaming, Entertainment…) |
| `publish_time` | Yükleme zamanı (UTC) |
| `tag_count` | Videodaki etiket sayısı |
| `views` | İzlenme sayısı |
| `likes` | Beğeni sayısı — **hedef değişken** |
| `dislikes` | Beğenmeme sayısı |
| `comment_count` | Yorum sayısı |
| `comments_disabled` | Yorumlar kapalı mı |
| `ratings_disabled` | Beğeniler kapalı mı |
| `video_error_or_removed` | Video kaldırılmış mı |
| `first_trending_date` / `last_trending_date` | Trend listesine ilk/son girdiği gün |
| `trending_days` | Trend listesinde kaldığı gün sayısı |

## Notlar
- `views`, `dislikes`, `comment_count` ve trend sütunları video **yayımlandıktan sonra** oluşur; veri sızıntısını önlemek için modele girdi olarak verilmeyecektir.
- `ratings_disabled = True` olan 4.870 videoda beğeni sayısı 0 görünür; bunlar modelleme öncesinde çıkarılacaktır.
- Aynı video birden fazla ülkede trend olabilmektedir (184.287 benzersiz video); eğitim/test ayrımında bu durum dikkate alınacaktır.
