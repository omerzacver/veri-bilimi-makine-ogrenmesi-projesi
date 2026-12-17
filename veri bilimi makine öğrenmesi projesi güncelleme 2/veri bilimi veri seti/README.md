# Veri Seti — YouTube Trend Videoları (10 ülke, karma)

**Öğrenci:** Ömer Yasin Ekici — 363425022

**Kaynak:** [Trending YouTube Video Statistics](https://www.kaggle.com/datasets/datasnaek/youtube-new) — Mitchell J., Kaggle · Lisans: CC0
**Dönem:** 14.11.2017 – 14.06.2018 · **Ülkeler:** CA, DE, FR, GB, IN, JP, KR, MX, RU, US

## Dosyalar
| Dosya | İçerik |
|---|---|
| `youtube_ham_veri_part1.csv.xz` | CA, DE, FR — 84.635 satır |
| `youtube_ham_veri_part2.csv.xz` | GB, IN, JP, KR — 48.980 satır |
| `youtube_ham_veri_part3.csv.xz` | MX, RU, US — 75.070 satır |
| `kategori_isimleri.json` | `category_id` → kategori adı eşlemesi (Kaggle JSON dosyalarının birleşimi) |
| `youtube_trending_karma.zip`, `ornek_ilk_1000_satir.csv` | İlk yüklenen sürüm (`tags`/`description` metinleri olmadan) |

Toplam **208.685 satır × 17 sütun**. Orijinal veride (375.942 satır) aynı video trend listesinde kaldığı her gün için tekrar ettiğinden, ülke bazında videonun son trend günündeki kaydı tutulmuştur.

GitHub'ın 25 MB dosya sınırı nedeniyle veri `.csv.xz` (sıkıştırılmış CSV) olarak 3 parçaya bölünmüştür. `pandas.read_csv()` bu dosyaları doğrudan okur; notebook parçaları otomatik birleştirir.

## Sütunlar
`video_id`, `country`, `title`, `channel_title`, `category_id`, `publish_time` (UTC), `tags` (`|` ile ayrılmış), `views`, `likes` (**hedef**), `dislikes`, `comment_count`, `comments_disabled`, `ratings_disabled`, `video_error_or_removed`, `description`, `first_trending_date`, `last_trending_date`
