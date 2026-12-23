"""
Tahmin servisinin iş mantığı (FastAPI'den bağımsız, test edilebilir).
Kaydedilen scikit-learn Pipeline'ını (models/en_iyi_model.joblib) yükler.
"""
import json
import math
import sys
from pathlib import Path

import joblib
import pandas as pd

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "uygulama"))
from tahmin_motoru import ozellikleri_hesapla, gun_dilimi  # noqa: E402  (özellik üretimi tek yerde)

MODEL = joblib.load(KOK / "models" / "en_iyi_model.joblib")
BILGI = json.loads((KOK / "models" / "model_bilgisi.json").read_text(encoding="utf-8"))
OZELLIK_SIRASI = BILGI["ozellikler"]["kategorik"] + BILGI["ozellikler"]["sayisal"] + BILGI["ozellikler"]["ikili"]


def _tahmin_et(ozellik_listesi):
    X = pd.DataFrame(ozellik_listesi)[OZELLIK_SIRASI]
    return [max(0, round(math.expm1(v))) for v in MODEL.predict(X)]


def tahmin_yap(ulke, kategori, saat, gun_no, baslik, etiketler, aciklama, yorumlar_kapali=False):
    oz = ozellikleri_hesapla(ulke, kategori, saat, gun_no, baslik, etiketler, aciklama, yorumlar_kapali)
    saatlik_oz = [dict(oz, publish_hour=s, time_of_day=gun_dilimi(s)) for s in range(24)]
    sonuclar = _tahmin_et([oz] + saatlik_oz)
    saatlik = sonuclar[1:]
    en_yuksek = max(saatlik)
    en_iyi_saatler = [s for s in range(24) if saatlik[s] == en_yuksek]
    # Birden fazla saat eşitse kullanıcının seçtiği saati (eşitlerdense) tercih et
    en_iyi_saat = int(saat) if int(saat) in en_iyi_saatler else en_iyi_saatler[0]
    return {
        "tahmini_begeni": sonuclar[0],
        "en_iyi_saat": en_iyi_saat,
        "en_iyi_saatte_tahmin": saatlik[en_iyi_saat],
        "saat_etkisi_var": max(saatlik) != min(saatlik),
        "saatlik_tahmin": saatlik,
        "hesaplanan_ozellikler": oz,
    }
