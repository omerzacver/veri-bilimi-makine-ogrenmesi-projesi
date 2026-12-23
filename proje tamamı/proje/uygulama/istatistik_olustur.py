"""
Uygulamanın kullandığı veri tabanlı istatistikleri üretir (istatistikler.json).
Kaynak: data/processed/youtube_cleaned_for_modeling.csv

- Her ülke × kategori için beğeni dağılımının yüzdelikleri (seviye karşılaştırması)
- Her ülke × kategori için saate ve güne göre tipik (log) beğeni (en iyi zaman önerisi)

Küçük gruplarda gürültüyü azaltmak için değerler ülke geneline doğru "büzülür"
(shrinkage): (grup_toplamı + K * genel_ortalama) / (grup_sayısı + K)

Çalıştırma (proje klasöründen):  python uygulama/istatistik_olustur.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

KOK = Path(__file__).resolve().parents[1]
K = 30  # büzülme gücü

df = pd.read_csv(KOK / "data" / "processed" / "youtube_cleaned_for_modeling.csv")
YUZDELIKLER = [5, 10, 25, 50, 75, 90, 95]


def buzulmus(grup, sutun, n_deger, onsel):
    g = grup.groupby(sutun)["log_likes"].agg(["sum", "count"]).reindex(range(n_deger), fill_value=0)
    return ((g["sum"] + K * onsel) / (g["count"] + K)).round(4).tolist()


sonuc = {"ulke_kategori": {}, "ulke": {}}
for ulke, du in df.groupby("country"):
    ulke_ort = du["log_likes"].mean()
    sonuc["ulke"][ulke] = {
        "n": int(len(du)),
        "yuzdelik": {str(p): float(np.percentile(du["likes"], p)) for p in YUZDELIKLER},
        "saat": buzulmus(du, "publish_hour", 24, ulke_ort),
        "gun": buzulmus(du, "publish_day_of_week", 7, ulke_ort),
    }
    for kategori, dk in du.groupby("category_name"):
        onsel = dk["log_likes"].mean() if len(dk) >= K else ulke_ort
        saat = buzulmus(dk, "publish_hour", 24, onsel)
        # Komşu saatlerle yumuşat (dairesel ±1 saat)
        saat = [round((saat[(h - 1) % 24] + 2 * saat[h] + saat[(h + 1) % 24]) / 4, 4) for h in range(24)]
        sonuc["ulke_kategori"][f"{ulke}|{kategori}"] = {
            "n": int(len(dk)),
            "yuzdelik": {str(p): float(np.percentile(dk["likes"], p)) for p in YUZDELIKLER} if len(dk) >= 20 else None,
            "saat": saat,
            "gun": buzulmus(dk, "publish_day_of_week", 7, onsel),
        }

hedef = Path(__file__).resolve().parent / "istatistikler.json"
hedef.write_text(json.dumps(sonuc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(f"Yazıldı: {hedef} ({hedef.stat().st_size / 1e3:.0f} KB, {len(sonuc['ulke_kategori'])} ülke×kategori grubu)")
