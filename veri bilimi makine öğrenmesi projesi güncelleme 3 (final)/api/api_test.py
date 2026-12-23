"""API'yi uçtan uca test eder: çalışan servise istek atar, sonucu ekrana ve api_test_sonucu.txt dosyasına yazar.
Önce 'API Baslat.bat' ile servisi açın, sonra:  py api/api_test.py
"""
import json
import urllib.request
from pathlib import Path

URL = "http://127.0.0.1:8000"
ORNEK = {
    "ulke": "US", "kategori": "Science & Technology", "saat": 18, "gun": 4,
    "baslik": "Proje Sureci - YouTube Begeni Tahmini",
    "etiketler": "veri bilimi|makine ogrenmesi|python|proje|youtube|tahmin|egitim|yapay zeka|scikit-learn",
    "aciklama": "Bu videoda veri bilimi projemin tum surecini anlatiyorum. Kodlar: https://github.com/omerzacver/veri-bilimi-makine-ogrenmesi-projesi",
    "yorumlar_kapali": False,
}

def get(yol):
    with urllib.request.urlopen(URL + yol, timeout=20) as r:
        return r.status, json.loads(r.read().decode("utf-8"))

def post(yol, veri):
    req = urllib.request.Request(URL + yol, data=json.dumps(veri).encode("utf-8"),
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))

import sys, time
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

def bekle(sure=120):
    """Sunucu açılana kadar bekler (ilk açılışta model yüklemesi birkaç saniye sürebilir)."""
    bas = time.time()
    while time.time() - bas < sure:
        try:
            urllib.request.urlopen(URL + "/", timeout=3); return True
        except Exception:
            time.sleep(2)
    return False

if not bekle():
    print("API'ye ulaşılamadı. Önce 'API Baslat.bat' ile servisi açın (api_sunucu_log.txt dosyasına bakın).")
    sys.exit(1)

satirlar = []
def yaz(s): print(s); satirlar.append(s)

d, cevap = get("/"); yaz(f"GET /               -> {d}  {cevap}")
d, bilgi = get("/model-bilgisi"); yaz(f"GET /model-bilgisi  -> {d}  model={bilgi['model_adi']}  test R2={bilgi['test_metrikleri']['Test R2']:.3f}")
d, t = post("/tahmin", ORNEK)
yaz(f"POST /tahmin        -> {d}  tahmini_begeni={t['tahmini_begeni']:,}  en_iyi_saat={t['en_iyi_saat']}:00 ({t['en_iyi_saatte_tahmin']:,})")
d, h = post("/tahmin", dict(ORNEK, ulke="XX")); yaz(f"POST /tahmin (hatali ulke) -> {d}  {h.get('detail', h)}"[:160])
d, h = post("/tahmin", dict(ORNEK, saat=30)); yaz(f"POST /tahmin (saat=30)     -> {d}  (dogrulama hatasi bekleniyor)")
Path(__file__).with_name("api_test_sonucu.txt").write_text("\n".join(satirlar), encoding="utf-8")
